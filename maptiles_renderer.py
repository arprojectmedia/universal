"""
DroneLike MapTiles Renderer - PHASE 10A
Texture haute qualité OpenMapTiles pour terrain 3D MODE PRESTIGE.

Ce module charge des tuiles OpenMapTiles (open-data redistribuable)
et les applique comme texture réaliste sur le terrain 3D.

Features:
- Chargement tuiles OpenMapTiles (routes, urbain, eau, parcs)
- Cache local (éviter re-téléchargement)
- Assemblage tuiles en texture unique
- Mapping texture → mesh 3D
- Adaptation daltonisme (contrastes renforcés)
- Fallback texture procédurale si échec
"""

import os
import numpy as np
from typing import Tuple, Optional, List
import hashlib
import time

# Import PIL pour manipulation images
try:
    from PIL import Image, ImageEnhance, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("[MAPTILES] ⚠ PIL non disponible")

# Import requests pour téléchargement tuiles
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("[MAPTILES] ⚠ requests non disponible")


# ============================================================================
# CONFIGURATION OPENMAPTILES
# ============================================================================

# Serveur OpenMapTiles (libre redistribution)
# Alternative: OpenStreetMap tiles
OPENMAPTILES_SERVER = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
OPENMAPTILES_USER_AGENT = "DroneLike/1.0 (Prestige Mode)"

# Cache local
CACHE_DIR = "cache/maptiles"
CACHE_ENABLED = True

# Zoom level (14 = bon détail urbain)
DEFAULT_ZOOM = 14

# Limite tuiles (éviter surcharge)
MAX_TILES_X = 4
MAX_TILES_Y = 4

# Texture finale
TEXTURE_SIZE = 1024  # Pixels

# Adaptation daltonisme
COLORBLIND_CONTRAST_BOOST = 1.4  # +40% contraste
COLORBLIND_EDGE_THICKNESS = 2    # Pixels contours routes

# Couleurs fallback (procédural)
COLOR_WATER = np.array([0.2, 0.4, 0.7])      # Bleu foncé
COLOR_FOREST = np.array([0.3, 0.5, 0.2])     # Vert olive
COLOR_URBAN = np.array([0.8, 0.8, 0.7])      # Beige clair
COLOR_ROAD = np.array([0.2, 0.2, 0.2])       # Gris foncé
COLOR_GRASS = np.array([0.6, 0.7, 0.4])      # Vert-jaune


# ============================================================================
# FONCTIONS UTILITAIRES GÉOGRAPHIQUES
# ============================================================================

def lat_lon_to_tile(lat: float, lon: float, zoom: int) -> Tuple[int, int]:
    """
    Convertit coordonnées GPS en indices tuile.
    
    Args:
        lat: Latitude
        lon: Longitude
        zoom: Niveau zoom
    
    Returns:
        (tile_x, tile_y)
    """
    import math
    
    lat_rad = math.radians(lat)
    n = 2.0 ** zoom
    
    tile_x = int((lon + 180.0) / 360.0 * n)
    tile_y = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    
    return tile_x, tile_y


def tile_to_lat_lon(tile_x: int, tile_y: int, zoom: int) -> Tuple[float, float]:
    """
    Convertit indices tuile en coordonnées GPS (coin NW).
    
    Args:
        tile_x: Index X tuile
        tile_y: Index Y tuile
        zoom: Niveau zoom
    
    Returns:
        (lat, lon)
    """
    import math
    
    n = 2.0 ** zoom
    lon = tile_x / n * 360.0 - 180.0
    lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * tile_y / n)))
    lat = math.degrees(lat_rad)
    
    return lat, lon


# ============================================================================
# GESTION CACHE
# ============================================================================

def get_tile_cache_path(tile_x: int, tile_y: int, zoom: int) -> str:
    """
    Génère chemin fichier cache pour tuile.
    
    Args:
        tile_x: Index X
        tile_y: Index Y
        zoom: Niveau zoom
    
    Returns:
        Chemin cache
    """
    os.makedirs(CACHE_DIR, exist_ok=True)
    filename = f"tile_{zoom}_{tile_x}_{tile_y}.png"
    return os.path.join(CACHE_DIR, filename)


def is_tile_cached(tile_x: int, tile_y: int, zoom: int) -> bool:
    """
    Vérifie si tuile en cache.
    
    Returns:
        True si cache valide
    """
    if not CACHE_ENABLED:
        return False
    
    cache_path = get_tile_cache_path(tile_x, tile_y, zoom)
    return os.path.exists(cache_path)


# ============================================================================
# TÉLÉCHARGEMENT TUILES OPENMAPTILES
# ============================================================================

def download_tile(tile_x: int, tile_y: int, zoom: int) -> Optional[Image.Image]:
    """
    Télécharge une tuile OpenMapTiles.
    
    Args:
        tile_x: Index X
        tile_y: Index Y
        zoom: Niveau zoom
    
    Returns:
        Image PIL ou None si échec
    """
    if not REQUESTS_AVAILABLE or not PIL_AVAILABLE:
        return None
    
    # Vérifier cache
    cache_path = get_tile_cache_path(tile_x, tile_y, zoom)
    
    if is_tile_cached(tile_x, tile_y, zoom):
        try:
            img = Image.open(cache_path)
            return img
        except Exception as e:
            print(f"[MAPTILES] ⚠ Cache corrompu: {e}")
            # Continuer téléchargement
    
    # Télécharger tuile
    url = OPENMAPTILES_SERVER.format(z=zoom, x=tile_x, y=tile_y)
    headers = {'User-Agent': OPENMAPTILES_USER_AGENT}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Sauvegarder en cache
        if CACHE_ENABLED:
            with open(cache_path, 'wb') as f:
                f.write(response.content)
        
        # Charger image
        from io import BytesIO
        img = Image.open(BytesIO(response.content))
        
        return img
    
    except Exception as e:
        print(f"[MAPTILES] ⚠ Échec téléchargement tuile ({tile_x}, {tile_y}): {e}")
        return None


def fetch_openmaptiles(bbox: Tuple[float, float, float, float], 
                       zoom: int = DEFAULT_ZOOM) -> Optional[np.ndarray]:
    """
    Télécharge tuiles OpenMapTiles pour bbox et assemble en texture.
    
    Args:
        bbox: (lat_min, lon_min, lat_max, lon_max)
        zoom: Niveau zoom (défaut 14)
    
    Returns:
        Texture RGB numpy [H, W, 3] ou None si échec
    """
    if not PIL_AVAILABLE or not REQUESTS_AVAILABLE:
        print("[MAPTILES] ⚠ PIL ou requests manquant - impossible charger OpenMapTiles")
        return None
    
    lat_min, lon_min, lat_max, lon_max = bbox
    
    print(f"[MAPTILES] Chargement OpenMapTiles (zoom {zoom})...")
    
    # Calculer tuiles nécessaires
    tile_nw_x, tile_nw_y = lat_lon_to_tile(lat_max, lon_min, zoom)
    tile_se_x, tile_se_y = lat_lon_to_tile(lat_min, lon_max, zoom)
    
    # Limiter nombre tuiles
    tile_count_x = min(tile_se_x - tile_nw_x + 1, MAX_TILES_X)
    tile_count_y = min(tile_se_y - tile_nw_y + 1, MAX_TILES_Y)
    
    print(f"[MAPTILES] Tuiles à charger: {tile_count_x}x{tile_count_y}")
    
    # Télécharger tuiles
    tiles = []
    total_tiles = tile_count_x * tile_count_y
    loaded = 0
    
    for ty in range(tile_count_y):
        row = []
        for tx in range(tile_count_x):
            tile_x = tile_nw_x + tx
            tile_y = tile_nw_y + ty
            
            # Progress
            loaded += 1
            progress = int((loaded / total_tiles) * 100)
            print(f"[MAPTILES] Chargement: {progress}%", end='\r')
            
            # Télécharger
            tile_img = download_tile(tile_x, tile_y, zoom)
            
            if tile_img:
                row.append(tile_img)
            else:
                # Tuile noire si échec
                row.append(Image.new('RGB', (256, 256), color=(0, 0, 0)))
            
            # Pause anti-spam
            time.sleep(0.1)
        
        tiles.append(row)
    
    print()  # Nouvelle ligne après progress
    
    # Assembler tuiles
    texture = assemble_tiles(tiles)
    
    if texture is not None:
        print(f"[MAPTILES] ✓ Texture OpenMapTiles assemblée ({texture.shape[0]}x{texture.shape[1]})")
    
    return texture


def assemble_tiles(tiles: List[List[Image.Image]]) -> Optional[np.ndarray]:
    """
    Assemble tuiles en texture unique.
    
    Args:
        tiles: Grille [Y][X] d'images PIL
    
    Returns:
        Texture RGB numpy [H, W, 3] ou None
    """
    if not tiles or not tiles[0]:
        return None
    
    tile_height = tiles[0][0].height
    tile_width = tiles[0][0].width
    
    rows = len(tiles)
    cols = len(tiles[0])
    
    # Dimensions texture finale
    full_height = rows * tile_height
    full_width = cols * tile_width
    
    # Créer image vide
    full_image = Image.new('RGB', (full_width, full_height))
    
    # Coller tuiles
    for row_idx, row in enumerate(tiles):
        for col_idx, tile in enumerate(row):
            x = col_idx * tile_width
            y = row_idx * tile_height
            full_image.paste(tile, (x, y))
    
    # Redimensionner à TEXTURE_SIZE
    full_image = full_image.resize((TEXTURE_SIZE, TEXTURE_SIZE), Image.LANCZOS)
    
    # Convertir numpy
    texture_array = np.array(full_image) / 255.0  # Normaliser [0, 1]
    
    return texture_array


# ============================================================================
# ADAPTATION DALTONISME
# ============================================================================

def enhance_for_colorblind(texture: np.ndarray) -> np.ndarray:
    """
    Améliore texture pour daltoniens.
    
    Augmente contrastes, renforce bords routes, éclaircit zones claires.
    
    Args:
        texture: RGB numpy [H, W, 3]
    
    Returns:
        Texture améliorée
    """
    if not PIL_AVAILABLE:
        return texture
    
    # Convertir PIL
    img = Image.fromarray((texture * 255).astype(np.uint8))
    
    # Boost contraste
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(COLORBLIND_CONTRAST_BOOST)
    
    # Boost netteté (bords routes)
    enhancer = ImageEnhance.Sharpness(img)
    img = enhancer.enhance(1.5)
    
    # Reconvertir numpy
    enhanced = np.array(img) / 255.0
    
    # Assombrir zones sombres (routes)
    dark_mask = np.mean(enhanced, axis=2) < 0.4
    enhanced[dark_mask] *= 0.7
    
    # Éclaircir zones claires (bâtiments)
    light_mask = np.mean(enhanced, axis=2) > 0.6
    enhanced[light_mask] = np.clip(enhanced[light_mask] * 1.2, 0, 1)
    
    return enhanced


# ============================================================================
# MAPPING TEXTURE → MESH
# ============================================================================

def map_texture_to_mesh(mesh_x: np.ndarray, mesh_y: np.ndarray,
                       texture: np.ndarray,
                       bounds: Tuple[float, float, float, float]) -> np.ndarray:
    """
    Applique texture sur mesh 3D.
    
    Args:
        mesh_x: Coordonnées X mesh [H, W]
        mesh_y: Coordonnées Y mesh [H, W]
        texture: Texture RGB [H, W, 3]
        bounds: (x_min, x_max, y_min, y_max) mesh
    
    Returns:
        Couleurs RGB par point [N, 3]
    """
    x_min, x_max, y_min, y_max = bounds
    
    tex_h, tex_w = texture.shape[:2]
    mesh_h, mesh_w = mesh_x.shape
    
    # Normaliser coords mesh [0, 1]
    norm_x = (mesh_x - x_min) / (x_max - x_min)
    norm_y = (mesh_y - y_min) / (y_max - y_min)
    
    # Clipper [0, 1]
    norm_x = np.clip(norm_x, 0, 1)
    norm_y = np.clip(norm_y, 0, 1)
    
    # Convertir indices texture
    tex_idx_x = (norm_x * (tex_w - 1)).astype(int)
    tex_idx_y = (norm_y * (tex_h - 1)).astype(int)
    
    # Extraire couleurs
    colors = texture[tex_idx_y, tex_idx_x]
    
    # Flatten
    colors_flat = colors.reshape(-1, 3)
    
    return colors_flat


# ============================================================================
# TEXTURE PROCÉDURALE FALLBACK
# ============================================================================

def generate_procedural_texture(lat: float, lon: float, 
                               width_m: float = 2000,
                               size: int = TEXTURE_SIZE) -> np.ndarray:
    """
    Génère texture procédurale fallback (si OpenMapTiles échec).
    
    Args:
        lat: Latitude centre
        lon: Longitude centre
        width_m: Largeur couverte (mètres)
        size: Taille texture (pixels)
    
    Returns:
        Texture RGB numpy [size, size, 3]
    """
    print("[MAPTILES] Génération texture procédurale fallback...")
    
    # Seed reproductible
    seed = int((lat * 1000 + lon * 1000) % 1000000)
    np.random.seed(seed)
    
    # Fond herbe
    texture = np.ones((size, size, 3)) * COLOR_GRASS
    
    # Zone urbaine centrale (25%)
    urban_size = int(size * 0.5)
    urban_start = (size - urban_size) // 2
    urban_end = urban_start + urban_size
    texture[urban_start:urban_end, urban_start:urban_end] = COLOR_URBAN
    
    # Routes grille 4x4
    road_thickness = max(2, size // 100)
    for i in range(4):
        # Routes horizontales
        y = int(size * (0.2 + i * 0.2))
        y_start = max(0, y - road_thickness // 2)
        y_end = min(size, y + road_thickness // 2)
        texture[y_start:y_end, :] = COLOR_ROAD
        
        # Routes verticales
        x = int(size * (0.2 + i * 0.2))
        x_start = max(0, x - road_thickness // 2)
        x_end = min(size, x + road_thickness // 2)
        texture[:, x_start:x_end] = COLOR_ROAD
    
    # Zones forêt aléatoires (5 patches)
    for _ in range(5):
        fx = np.random.randint(0, size - size // 8)
        fy = np.random.randint(0, size - size // 8)
        fw = np.random.randint(size // 10, size // 6)
        fh = np.random.randint(size // 10, size // 6)
        texture[fy:fy+fh, fx:fx+fw] = COLOR_FOREST
    
    # Zones eau aléatoires (2 patches)
    for _ in range(2):
        wx = np.random.randint(0, size - size // 10)
        wy = np.random.randint(0, size - size // 10)
        ww = np.random.randint(size // 12, size // 8)
        wh = np.random.randint(size // 12, size // 8)
        texture[wy:wy+wh, wx:wx+ww] = COLOR_WATER
    
    print("[MAPTILES] ✓ Texture procédurale générée")
    
    return texture


# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================

def create_maptiles_texture(lat: float, lon: float,
                           radius_m: float = 1000,
                           use_openmaptiles: bool = True,
                           colorblind_mode: bool = True) -> Optional[np.ndarray]:
    """
    Crée texture carte (OpenMapTiles ou procédurale).
    
    Args:
        lat: Latitude centre
        lon: Longitude centre
        radius_m: Rayon couverture (mètres)
        use_openmaptiles: Tenter OpenMapTiles (True) ou forcer procédural (False)
        colorblind_mode: Adapter pour daltoniens
    
    Returns:
        Texture RGB numpy [TEXTURE_SIZE, TEXTURE_SIZE, 3] ou None
    """
    print(f"\n[MAPTILES] Création texture carte (lat={lat:.4f}, lon={lon:.4f})")
    
    texture = None
    
    # Calculer bbox
    # Approximation: 1° lat ≈ 111 km
    delta_lat = (radius_m / 1000.0) / 111.0
    delta_lon = delta_lat / np.cos(np.radians(lat))
    
    bbox = (
        lat - delta_lat,  # lat_min
        lon - delta_lon,  # lon_min
        lat + delta_lat,  # lat_max
        lon + delta_lon   # lon_max
    )
    
    # Tenter OpenMapTiles
    if use_openmaptiles:
        texture = fetch_openmaptiles(bbox, zoom=DEFAULT_ZOOM)
    
    # Fallback procédural
    if texture is None:
        print("[MAPTILES] Fallback texture procédurale")
        texture = generate_procedural_texture(lat, lon, width_m=radius_m * 2)
    
    # Adaptation daltonisme
    if texture is not None and colorblind_mode:
        print("[MAPTILES] Adaptation daltonisme...")
        texture = enhance_for_colorblind(texture)
        print("[MAPTILES] ✓ Contrastes renforcés pour daltoniens")
    
    return texture


def is_maptiles_available() -> bool:
    """
    Vérifie si système MapTiles disponible.
    
    Returns:
        True si PIL disponible (minimum)
    """
    return PIL_AVAILABLE


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test MapTiles Renderer - PHASE 10A ===")
    print("="*80 + "\n")
    
    print(f"PIL disponible: {PIL_AVAILABLE}")
    print(f"requests disponible: {REQUESTS_AVAILABLE}")
    print(f"MapTiles disponible: {is_maptiles_available()}")
    
    # Test conversion coords
    print("\n[TEST] Conversion coordonnées...")
    lat, lon = 46.3833, 6.4667  # Lac Léman
    tile_x, tile_y = lat_lon_to_tile(lat, lon, 14)
    print(f"  GPS ({lat}, {lon}) → Tuile ({tile_x}, {tile_y})")
    
    lat2, lon2 = tile_to_lat_lon(tile_x, tile_y, 14)
    print(f"  Tuile ({tile_x}, {tile_y}) → GPS ({lat2:.4f}, {lon2:.4f})")
    
    # Test texture procédurale
    print("\n[TEST] Génération texture procédurale...")
    texture = generate_procedural_texture(46.3833, 6.4667)
    print(f"  Texture: {texture.shape}")
    print(f"  Min: {texture.min():.3f}, Max: {texture.max():.3f}")
    
    # Test cache
    print("\n[TEST] Système cache...")
    cache_path = get_tile_cache_path(8456, 5778, 14)
    print(f"  Cache path: {cache_path}")
    print(f"  Cache exists: {is_tile_cached(8456, 5778, 14)}")
    
    print("\n" + "="*80)
    print("=== Fin test MapTiles Renderer ===")
    print("="*80 + "\n")

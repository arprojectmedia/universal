"""
DroneLike Map Texture - PHASE 10
Texture carte réelle pour terrain 3D.

Ce module charge des textures de carte réelle (tuiles OSM ou procédurales)
et les plaque sur le terrain 3D pour afficher:
- Routes
- Zones urbaines
- Parcs/forêts
- Surfaces d'eau
- Relief réaliste

Sources:
- Tuiles OpenStreetMap (raster libre)
- Texture procédurale fallback si réseau indisponible

Daltonisme:
- Palette adaptée (contrastes forts)
- Évite rouge/vert proches
- Contours marqués routes/bâtiments
"""

import os
import numpy as np
from typing import Tuple, Optional
from io import BytesIO
import hashlib

# Import PIL pour manipulation images
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("[WORLDMAP] ⚠ PIL non disponible")

# Import requests pour téléchargement tuiles
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("[WORLDMAP] ⚠ requests non disponible - mode offline uniquement")


# ============================================================================
# CONFIGURATION
# ============================================================================

# Tuiles carte OpenStreetMap
OSM_TILE_SERVER = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
OSM_USER_AGENT = "DroneLike/1.0"

# Cache tuiles
CACHE_DIR = "cache_map_tiles"
CACHE_ENABLED = True

# Texture procédurale
TEXTURE_SIZE = 512  # Résolution texture procédurale

# Palette daltonisme-friendly
COLOR_WATER = [0.2, 0.4, 0.7]       # Bleu foncé
COLOR_FOREST = [0.3, 0.5, 0.2]      # Vert olive
COLOR_URBAN = [0.8, 0.8, 0.7]       # Beige clair
COLOR_ROAD = [0.2, 0.2, 0.2]        # Gris très foncé
COLOR_GRASS = [0.6, 0.7, 0.4]       # Vert-jaune


# ============================================================================
# TUILES CARTE OSM
# ============================================================================

def lat_lon_to_tile(lat: float, lon: float, zoom: int) -> Tuple[int, int]:
    """
    Convertit lat/lon en coordonnées tuile OSM.
    
    Args:
        lat: Latitude
        lon: Longitude
        zoom: Niveau zoom (0-19)
    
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
    Convertit coordonnées tuile OSM en lat/lon (coin NW).
    
    Args:
        tile_x: Coordonnée X tuile
        tile_y: Coordonnée Y tuile
        zoom: Niveau zoom
    
    Returns:
        (lat, lon) du coin Nord-Ouest
    """
    import math
    
    n = 2.0 ** zoom
    lon = tile_x / n * 360.0 - 180.0
    lat_rad = math.atan(math.sinh(math.pi * (1 - 2 * tile_y / n)))
    lat = math.degrees(lat_rad)
    
    return lat, lon


def download_tile(tile_x: int, tile_y: int, zoom: int) -> Optional[Image.Image]:
    """
    Télécharge une tuile OSM.
    
    Args:
        tile_x: Coordonnée X tuile
        tile_y: Coordonnée Y tuile
        zoom: Niveau zoom
    
    Returns:
        PIL.Image ou None si échec
    """
    if not REQUESTS_AVAILABLE or not PIL_AVAILABLE:
        return None
    
    # Cache path
    if CACHE_ENABLED:
        os.makedirs(CACHE_DIR, exist_ok=True)
        cache_path = os.path.join(CACHE_DIR, f"tile_{zoom}_{tile_x}_{tile_y}.png")
        
        if os.path.exists(cache_path):
            try:
                return Image.open(cache_path)
            except:
                pass
    
    # Télécharger tuile
    try:
        url = OSM_TILE_SERVER.format(z=zoom, x=tile_x, y=tile_y)
        headers = {'User-Agent': OSM_USER_AGENT}
        
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        
        img = Image.open(BytesIO(response.content))
        
        # Sauvegarder cache
        if CACHE_ENABLED:
            try:
                img.save(cache_path)
            except:
                pass
        
        return img
    
    except Exception as e:
        print(f"[WORLDMAP] ⚠ Erreur téléchargement tuile: {e}")
        return None


def fetch_map_texture(bbox: Tuple[float, float, float, float], 
                     zoom: int = 14) -> Optional[np.ndarray]:
    """
    Récupère texture carte depuis tuiles OSM.
    
    Args:
        bbox: (lat_min, lat_max, lon_min, lon_max)
        zoom: Niveau zoom (14 = bon détail urbain)
    
    Returns:
        np.ndarray [H, W, 3] RGB ou None si échec
    """
    if not PIL_AVAILABLE:
        print("[WORLDMAP] ⚠ PIL requis pour tuiles OSM")
        return None
    
    lat_min, lat_max, lon_min, lon_max = bbox
    
    print(f"[WORLDMAP] Chargement tuiles carte (zoom {zoom})...")
    
    # Calculer tuiles nécessaires
    tile_nw_x, tile_nw_y = lat_lon_to_tile(lat_max, lon_min, zoom)
    tile_se_x, tile_se_y = lat_lon_to_tile(lat_min, lon_max, zoom)
    
    # Limiter nombre de tuiles (max 4x4)
    tile_count_x = min(tile_se_x - tile_nw_x + 1, 4)
    tile_count_y = min(tile_se_y - tile_nw_y + 1, 4)
    
    print(f"[WORLDMAP] Tuiles nécessaires: {tile_count_x}x{tile_count_y}")
    
    # Télécharger et assembler tuiles
    tiles = []
    success_count = 0
    
    for ty in range(tile_nw_y, tile_nw_y + tile_count_y):
        row = []
        for tx in range(tile_nw_x, tile_nw_x + tile_count_x):
            tile_img = download_tile(tx, ty, zoom)
            
            if tile_img:
                row.append(tile_img)
                success_count += 1
            else:
                # Tuile vide grise
                row.append(Image.new('RGB', (256, 256), (200, 200, 200)))
        
        tiles.append(row)
    
    if success_count == 0:
        print("[WORLDMAP] ⚠ Aucune tuile téléchargée")
        return None
    
    print(f"[WORLDMAP] ✓ {success_count}/{tile_count_x * tile_count_y} tuiles chargées")
    
    # Assembler tuiles en une image
    tile_width = tiles[0][0].width
    tile_height = tiles[0][0].height
    
    full_width = tile_count_x * tile_width
    full_height = tile_count_y * tile_height
    
    full_image = Image.new('RGB', (full_width, full_height))
    
    for row_idx, row in enumerate(tiles):
        for col_idx, tile in enumerate(row):
            x = col_idx * tile_width
            y = row_idx * tile_height
            full_image.paste(tile, (x, y))
    
    # Convertir en numpy array
    texture_array = np.array(full_image, dtype=np.float32) / 255.0
    
    print(f"[WORLDMAP] ✓ Texture assemblée: {texture_array.shape}")
    
    return texture_array


# ============================================================================
# TEXTURE PROCÉDURALE FALLBACK
# ============================================================================

def generate_procedural_texture(center_lat: float, center_lon: float,
                                width_m: float = 2000.0,
                                size: int = TEXTURE_SIZE) -> np.ndarray:
    """
    Génère texture procédurale crédible (fallback si OSM échec).
    
    Simule:
    - Routes (lignes sombres)
    - Zones urbaines (clair)
    - Végétation/forêts (vert olive)
    - Eau (bleu)
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        width_m: Largeur zone (mètres)
        size: Résolution texture (pixels)
    
    Returns:
        np.ndarray [size, size, 3] RGB
    """
    print("[WORLDMAP] Génération texture procédurale...")
    
    # Initialiser texture (fond herbe)
    texture = np.ones((size, size, 3), dtype=np.float32)
    texture[:, :] = COLOR_GRASS
    
    # Seed basé sur coordonnées (reproductible)
    seed = int((center_lat * 1000 + center_lon * 1000) % 1000000)
    np.random.seed(seed)
    
    # Zone urbaine centrale (25% du centre)
    urban_size = size // 4
    urban_start = (size - urban_size) // 2
    urban_end = urban_start + urban_size
    texture[urban_start:urban_end, urban_start:urban_end] = COLOR_URBAN
    
    # Routes principales (grille)
    road_width = max(2, size // 100)
    
    # Routes horizontales
    for i in range(4):
        y = int(size * (0.2 + i * 0.2))
        y_start = max(0, y - road_width // 2)
        y_end = min(size, y + road_width // 2)
        texture[y_start:y_end, :] = COLOR_ROAD
    
    # Routes verticales
    for i in range(4):
        x = int(size * (0.2 + i * 0.2))
        x_start = max(0, x - road_width // 2)
        x_end = min(size, x + road_width // 2)
        texture[:, x_start:x_end] = COLOR_ROAD
    
    # Zones forêt (aléatoires)
    for _ in range(5):
        forest_x = np.random.randint(0, size)
        forest_y = np.random.randint(0, size)
        forest_size = np.random.randint(size // 8, size // 4)
        
        y_start = max(0, forest_y - forest_size // 2)
        y_end = min(size, forest_y + forest_size // 2)
        x_start = max(0, forest_x - forest_size // 2)
        x_end = min(size, forest_x + forest_size // 2)
        
        texture[y_start:y_end, x_start:x_end] = COLOR_FOREST
    
    # Zones eau (aléatoires)
    for _ in range(2):
        water_x = np.random.randint(0, size)
        water_y = np.random.randint(0, size)
        water_size = np.random.randint(size // 12, size // 6)
        
        y_start = max(0, water_y - water_size // 2)
        y_end = min(size, water_y + water_size // 2)
        x_start = max(0, water_x - water_size // 2)
        x_end = min(size, water_x + water_size // 2)
        
        texture[y_start:y_end, x_start:x_end] = COLOR_WATER
    
    print(f"[WORLDMAP] ✓ Texture procédurale générée: {size}x{size}")
    
    return texture


# ============================================================================
# APPLICATION TEXTURE SUR MESH
# ============================================================================

def apply_texture_to_colors(texture: np.ndarray, mesh_x: np.ndarray, mesh_y: np.ndarray,
                            x_min: float, x_max: float, y_min: float, y_max: float) -> np.ndarray:
    """
    Convertit texture image en couleurs pour mesh PyVista.
    
    Args:
        texture: Texture RGB [H, W, 3]
        mesh_x: Coordonnées X mesh [N, M]
        mesh_y: Coordonnées Y mesh [N, M]
        x_min, x_max: Limites X du mesh (mètres)
        y_min, y_max: Limites Y du mesh (mètres)
    
    Returns:
        np.ndarray couleurs RGB pour chaque point mesh [N*M, 3]
    """
    tex_h, tex_w = texture.shape[:2]
    mesh_shape = mesh_x.shape
    
    # Normaliser coordonnées mesh [0, 1]
    mesh_x_norm = (mesh_x - x_min) / (x_max - x_min)
    mesh_y_norm = (mesh_y - y_min) / (y_max - y_min)
    
    # Clamp [0, 1]
    mesh_x_norm = np.clip(mesh_x_norm, 0, 1)
    mesh_y_norm = np.clip(mesh_y_norm, 0, 1)
    
    # Convertir en indices texture
    tex_x = (mesh_x_norm * (tex_w - 1)).astype(int)
    tex_y = ((1 - mesh_y_norm) * (tex_h - 1)).astype(int)  # Flip Y
    
    # Extraire couleurs
    colors = texture[tex_y, tex_x]
    
    # Aplatir pour PyVista
    colors_flat = colors.reshape(-1, 3)
    
    return colors_flat


# ============================================================================
# ADAPTATION DALTONISME
# ============================================================================

def enhance_contrast_for_colorblind(texture: np.ndarray) -> np.ndarray:
    """
    Améliore contraste texture pour daltoniens.
    
    Évite rouge/vert proches, renforce contrastes.
    
    Args:
        texture: Texture RGB [H, W, 3]
    
    Returns:
        Texture améliorée [H, W, 3]
    """
    # Augmenter contraste global
    enhanced = texture.copy()
    
    # Renforcer différence routes (sombres) vs reste
    # Détecter pixels sombres (routes)
    is_dark = np.mean(enhanced, axis=2) < 0.4
    
    # Assombrir davantage routes
    enhanced[is_dark] *= 0.7
    
    # Éclaircir zones claires
    is_light = np.mean(enhanced, axis=2) > 0.6
    enhanced[is_light] = np.clip(enhanced[is_light] * 1.2, 0, 1)
    
    return enhanced


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def is_map_texture_available() -> bool:
    """
    Vérifie si texture carte disponible.
    
    Returns:
        True si PIL + requests disponibles
    """
    return PIL_AVAILABLE and REQUESTS_AVAILABLE


def create_map_texture(center_lat: float, center_lon: float,
                      radius_m: float = 1000.0,
                      use_osm: bool = True) -> Optional[np.ndarray]:
    """
    Crée texture carte (OSM ou procédurale).
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        radius_m: Rayon zone (mètres)
        use_osm: Tenter OSM d'abord
    
    Returns:
        np.ndarray [H, W, 3] RGB ou None
    """
    texture = None
    
    # Tentative 1: Tuiles OSM
    if use_osm and is_map_texture_available():
        # Calculer bbox
        lat_delta = radius_m / 111320
        lon_delta = radius_m / (111320 * np.cos(np.radians(center_lat)))
        
        bbox = (
            center_lat - lat_delta,
            center_lat + lat_delta,
            center_lon - lon_delta,
            center_lon + lon_delta
        )
        
        try:
            texture = fetch_map_texture(bbox, zoom=14)
        except Exception as e:
            print(f"[WORLDMAP] ⚠ Erreur tuiles OSM: {e}")
            texture = None
    
    # Fallback: Texture procédurale
    if texture is None:
        print("[WORLDMAP] Fallback: texture procédurale")
        texture = generate_procedural_texture(center_lat, center_lon, radius_m * 2)
    
    # Adapter daltonisme
    if texture is not None:
        texture = enhance_contrast_for_colorblind(texture)
    
    return texture


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test Map Texture - PHASE 10 ===")
    print("="*80 + "\n")
    
    print(f"PIL disponible: {PIL_AVAILABLE}")
    print(f"Requests disponible: {REQUESTS_AVAILABLE}")
    print(f"Texture carte disponible: {is_map_texture_available()}")
    
    # Test texture procédurale
    print("\n[TEST] Génération texture procédurale...")
    texture_proc = generate_procedural_texture(48.8566, 2.3522, size=256)
    print(f"[TEST] ✓ Texture: {texture_proc.shape}")
    
    # Test tuiles OSM (si disponible)
    if is_map_texture_available():
        print("\n[TEST] Tentative téléchargement tuiles OSM (Paris)...")
        try:
            bbox = (48.85, 48.86, 2.34, 2.35)
            texture_osm = fetch_map_texture(bbox, zoom=14)
            if texture_osm is not None:
                print(f"[TEST] ✓ Texture OSM: {texture_osm.shape}")
            else:
                print("[TEST] ⚠ Échec tuiles OSM")
        except Exception as e:
            print(f"[TEST] ⚠ Erreur test OSM: {e}")
    
    print("\n" + "="*80)
    print("=== Fin test Map Texture ===")
    print("="*80 + "\n")

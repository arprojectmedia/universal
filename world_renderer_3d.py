"""
DroneLike World Renderer 3D - PHASE 8
Rendu 3D monde réel en temps réel pour pilotage interactif.

Ce module affiche le drone virtuel dans un environnement 3D photoréaliste:
- Terrain 3D avec altitudes réelles (réutilisation drone_world_engine)
- Drone 3D visualisé (sphère ou modèle)
- Modes caméra: FPS Drone / Vue Libre
- Mise à jour temps réel (60 FPS cible)
- Trail trajectoire 3D
- Textures optionnelles

Architecture:
- World3DScene: Classe principale scène 3D
- DroneModel3D: Modèle 3D du drone
- CameraController: Gestion caméra FPS/Libre
- update_scene(): Mise à jour position drone/caméra
- render_frame(): Rendu frame actuelle

IMPORTANT: Compatible avec drone_live_preview.py existant.
"""

import os
import time
import numpy as np
from typing import Tuple, List, Optional
from dataclasses import dataclass, field

# Import PyVista pour rendu 3D (OBLIGATOIRE)
try:
    import pyvista as pv
    PYVISTA_AVAILABLE = True
except ImportError:
    PYVISTA_AVAILABLE = False
    raise ImportError("PyVista requis pour World3D. Installer avec: pip install pyvista")

# Import HDR Weather pour effets atmosphériques (OPTIONNEL)
try:
    from hdr_weather import (
        apply_weather_to_pyvista_render,
        get_weather_presets,
        HDRWeatherEngine
    )
    HDR_WEATHER_AVAILABLE = True
    print("[WORLD3D] ✓ HDR Weather disponible - effets atmosphériques activés")
except ImportError:
    HDR_WEATHER_AVAILABLE = False
    print("[WORLD3D] ⚠ HDR Weather non disponible - effets atmosphériques désactivés")

# Import SRTM pour altitudes réelles (OBLIGATOIRE)
try:
    import srtm
    SRTM_ELEVATION = srtm.get_data()
    SRTM_AVAILABLE = True
    print("[WORLD3D] ✓ SRTM initialisé - relief réel activé")
except ImportError:
    SRTM_AVAILABLE = False
    raise ImportError("SRTM requis pour World3D. Installer avec: pip install srtm.py")
except Exception as e:
    print(f"[WORLD3D] ⚠ Erreur init SRTM: {e}")
    SRTM_AVAILABLE = False
    SRTM_ELEVATION = None

# PHASE 10: Import Map Texture pour texture carte réelle
try:
    from map_texture import (
        create_map_texture,
        apply_texture_to_colors,
        is_map_texture_available
    )
    MAP_TEXTURE_AVAILABLE = True
    print("[WORLD3D] ✓ Map Texture disponible (PHASE 10)")
except ImportError:
    MAP_TEXTURE_AVAILABLE = False
    print("[WORLD3D] ⚠ Map Texture non disponible")

# PHASE 10A: Import MapTiles Renderer pour texture OpenMapTiles premium
try:
    from maptiles_renderer import (
        create_maptiles_texture,
        map_texture_to_mesh,
        is_maptiles_available
    )
    MAPTILES_AVAILABLE = True
    print("[WORLD3D] ✓ MapTiles Renderer disponible (PHASE 10A - Premium OpenMapTiles)")
except ImportError:
    MAPTILES_AVAILABLE = False
    print("[WORLD3D] ⚠ MapTiles Renderer non disponible")

# PHASE PREMIUM: Import Modèle 3D Drone Réaliste
try:
    from drone_model_3d import (
        DronePremiumModel,
        create_simple_drone_marker,
        PYVISTA_AVAILABLE as DRONE_MODEL_AVAILABLE
    )
    DRONE_PREMIUM_MODEL = True
    print("[WORLD3D] ✓ Modèle 3D Drone Premium chargé (animation hélices)")
except ImportError:
    DRONE_PREMIUM_MODEL = False
    print("[WORLD3D] ⚠ Modèle Drone Premium non disponible - fallback sphère")

# PHASE OSM: Import Bâtiments OSM réels
try:
    from world3d_buildings_osm import (
        fetch_buildings_osm,
        adjust_building_altitudes,
        is_osm_buildings_available,
        BUILDING_COLOR,
        BUILDING_OPACITY,
        BUILDING_EDGE_COLOR
    )
    OSM_BUILDINGS_AVAILABLE = True
    print("[WORLD3D] ✓ Module OSM Buildings chargé (bâtiments réels)")
except ImportError:
    OSM_BUILDINGS_AVAILABLE = False
    print("[WORLD3D] ⚠ Module OSM Buildings non disponible - fallback procédural")


# ============================================================================
# CONFIGURATION
# ============================================================================

# Paramètres terrain SRTM
TERRAIN_RADIUS_M = 2000  # Rayon terrain autour centre (mètres)
TERRAIN_GRID_SIZE = 100  # Grille 100x100 points
DEFAULT_ELEVATION_M = 500.0  # Altitude par défaut si SRTM manque

# Paramètres rendu 3D
RENDER_WIDTH = 1920
RENDER_HEIGHT = 1080
TARGET_FPS = 30  # FPS cible pour rendu temps réel

# Paramètres drone 3D
DRONE_SIZE = 2.0  # Taille modèle drone (mètres)
DRONE_COLOR = [1.0, 0.3, 0.0]  # Orange vif

# Paramètres caméra
CAMERA_FOV = 84  # Field of View (degrés)
CAMERA_DISTANCE_FPS = 5.0  # Distance caméra en mode FPS (mètres)
CAMERA_DISTANCE_FREE = 50.0  # Distance initiale caméra libre

# Trail trajectoire
TRAIL_MAX_POINTS = 200
TRAIL_COLOR = [0.0, 0.8, 1.0]  # Cyan
TRAIL_WIDTH = 2.0

# Paramètres bâtiments 3D (PHASE 9)
BUILDING_COLOR = [0.7, 0.7, 0.7]  # Gris béton
BUILDING_DEFAULT_HEIGHT = 15.0  # Hauteur par défaut (mètres)
BUILDING_MAX_COUNT = 500  # Limite nombre bâtiments affichés
BUILDING_SIMPLIFY_THRESHOLD = 10  # Simplifier footprints > N points


# ============================================================================
# GÉNÉRATION TERRAIN SRTM NATIF
# ============================================================================

def lat_lon_to_meters(lat: float, lon: float, center_lat: float, center_lon: float) -> Tuple[float, float]:
    """
    Convertit lat/lon en coordonnées métriques x/y relatives au centre.
    
    Args:
        lat, lon: Coordonnées à convertir
        center_lat, center_lon: Point central
    
    Returns:
        (x, y) en mètres
    """
    # Conversion approximative (suffisant pour distances courtes)
    R = 6371000  # Rayon Terre en mètres
    
    # Delta lat/lon en radians
    dlat = np.radians(lat - center_lat)
    dlon = np.radians(lon - center_lon)
    
    # Coordonnées métriques
    x = R * dlon * np.cos(np.radians(center_lat))
    y = R * dlat
    
    return x, y


def generate_terrain_mesh_srtm(center_lat: float, center_lon: float,
                                radius_m: float = TERRAIN_RADIUS_M,
                                grid_size: int = TERRAIN_GRID_SIZE) -> Optional[pv.StructuredGrid]:
    """
    Génère mesh terrain 3D avec altitudes SRTM réelles.
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        radius_m: Rayon terrain (mètres)
        grid_size: Nombre points grille (NxN)
    
    Returns:
        StructuredGrid PyVista avec altitudes SRTM
    """
    print(f"[WORLD3D][SRTM] Génération terrain {grid_size}x{grid_size} (rayon: {radius_m}m)")
    print(f"[WORLD3D][SRTM] Centre: Lat {center_lat:.6f}, Lon {center_lon:.6f}")
    
    try:
        # Créer grille lat/lon
        # Calcul approximatif: 1° latitude ≈ 111km, 1° longitude ≈ 111km * cos(lat)
        R = 6371000  # Rayon Terre (mètres)
        delta_lat = radius_m / R * 180 / np.pi
        delta_lon = radius_m / (R * np.cos(np.radians(center_lat))) * 180 / np.pi
        
        lats = np.linspace(center_lat - delta_lat, center_lat + delta_lat, grid_size)
        lons = np.linspace(center_lon - delta_lon, center_lon + delta_lon, grid_size)
        
        # Grilles 2D
        lat_grid, lon_grid = np.meshgrid(lats, lons, indexing='ij')
        
        # Échantillonner altitudes SRTM
        print(f"[WORLD3D][SRTM] Échantillonnage {grid_size * grid_size} altitudes...")
        elevation_grid = np.zeros((grid_size, grid_size))
        
        srtm_success = 0
        srtm_failed = 0
        
        for i in range(grid_size):
            for j in range(grid_size):
                try:
                    if SRTM_ELEVATION is not None:
                        elev = SRTM_ELEVATION.get_elevation(lat_grid[i, j], lon_grid[i, j])
                        if elev is not None:
                            elevation_grid[i, j] = float(elev)
                            srtm_success += 1
                        else:
                            elevation_grid[i, j] = DEFAULT_ELEVATION_M
                            srtm_failed += 1
                    else:
                        elevation_grid[i, j] = DEFAULT_ELEVATION_M
                        srtm_failed += 1
                except Exception:
                    elevation_grid[i, j] = DEFAULT_ELEVATION_M
                    srtm_failed += 1
        
        print(f"[WORLD3D][SRTM] ✓ Altitudes: {srtm_success} SRTM, {srtm_failed} par défaut")
        
        # Convertir lat/lon en coordonnées métriques x/y
        x_grid = np.zeros((grid_size, grid_size))
        y_grid = np.zeros((grid_size, grid_size))
        
        for i in range(grid_size):
            for j in range(grid_size):
                x_grid[i, j], y_grid[i, j] = lat_lon_to_meters(
                    lat_grid[i, j], lon_grid[i, j], center_lat, center_lon
                )
        
        # Créer StructuredGrid PyVista
        mesh = pv.StructuredGrid(x_grid, y_grid, elevation_grid)
        
        # Ajouter métadonnées
        mesh['Elevation'] = elevation_grid.ravel(order='F')
        mesh['Latitude'] = lat_grid.ravel(order='F')
        mesh['Longitude'] = lon_grid.ravel(order='F')
        
        print(f"[WORLD3D][SRTM] ✓ Mesh créé: {mesh.n_points} points, {mesh.n_cells} cellules")
        print(f"[WORLD3D][SRTM] Altitude min/max: {elevation_grid.min():.1f}m / {elevation_grid.max():.1f}m")
        
        return mesh
    
    except Exception as e:
        print(f"[WORLD3D][SRTM][ERR] Erreur génération mesh: {e}")
        import traceback
        traceback.print_exc()
        
        # NE PAS retourner None - créer mesh plat par défaut
        print(f"[WORLD3D][SRTM] Création mesh plat par défaut...")
        try:
            x_grid = np.linspace(-radius_m, radius_m, grid_size)
            y_grid = np.linspace(-radius_m, radius_m, grid_size)
            x_grid, y_grid = np.meshgrid(x_grid, y_grid)
            z_grid = np.full((grid_size, grid_size), DEFAULT_ELEVATION_M)
            
            mesh = pv.StructuredGrid(x_grid, y_grid, z_grid)
            mesh['Elevation'] = z_grid.ravel(order='F')
            
            print(f"[WORLD3D][SRTM] ✓ Mesh plat par défaut créé")
            return mesh
        except Exception as e2:
            print(f"[WORLD3D][SRTM][FATAL] Impossible créer mesh: {e2}")
            raise


# ============================================================================
# BÂTIMENTS 3D - PHASE 9
# ============================================================================

@dataclass
class Building3D:
    """
    Représente un bâtiment 3D dans la scène.
    
    Attributes:
        footprint: Polygone au sol (liste de coordonnées [x, y])
        height: Hauteur du bâtiment (mètres)
        altitude_base: Altitude terrain au pied du bâtiment
    """
    footprint: List[Tuple[float, float]]  # Polygone au sol (x, y)
    height: float = BUILDING_DEFAULT_HEIGHT
    altitude_base: float = 0.0
    
    def get_mesh(self):
        """
        Génère mesh PyVista (prisme extrudé).
        
        Returns:
            pv.PolyData ou None si erreur
        """
        if not PYVISTA_AVAILABLE or len(self.footprint) < 3:
            return None
        
        try:
            # Créer faces du prisme (bas + haut + côtés)
            n_points = len(self.footprint)
            
            # Points 3D (bas et haut)
            points_base = [[x, y, self.altitude_base] for x, y in self.footprint]
            points_top = [[x, y, self.altitude_base + self.height] for x, y in self.footprint]
            all_points = points_base + points_top
            
            # Faces
            faces = []
            
            # Face base (polygone bas)
            face_base = [n_points] + list(range(n_points))
            faces.extend(face_base)
            
            # Face top (polygone haut)
            face_top = [n_points] + list(range(n_points, 2 * n_points))
            faces.extend(face_top)
            
            # Faces côtés (rectangles)
            for i in range(n_points):
                next_i = (i + 1) % n_points
                # Quad: base[i], base[next], top[next], top[i]
                quad = [4, i, next_i, next_i + n_points, i + n_points]
                faces.extend(quad)
            
            # Créer PolyData
            mesh = pv.PolyData(all_points, faces)
            return mesh
        
        except Exception as e:
            print(f"[WORLD3D][BUILDING] ⚠ Erreur génération mesh: {e}")
            return None


# ============================================================================
# SOURCES DONNÉES BÂTIMENTS
# ============================================================================

def fetch_buildings_from_osm(center_lat: float, center_lon: float, 
                             radius_m: float = 500) -> List[Building3D]:
    """
    Récupère bâtiments depuis OpenStreetMap (PHASE 9 + OSM Premium).
    
    Utilise le nouveau module world3d_buildings_osm.py si disponible,
    sinon fallback sur génération procédurale.
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        radius_m: Rayon de recherche (mètres)
    
    Returns:
        Liste Building3D
    """
    print(f"[WORLD3D][OSM] Chargement bâtiments (rayon: {radius_m}m)...")
    
    # Tentative module OSM premium
    if OSM_BUILDINGS_AVAILABLE:
        try:
            print("[WORLD3D][OSM] Utilisation module OSM Premium...")
            osm_buildings = fetch_buildings_osm(center_lat, center_lon, radius_m)
            
            if osm_buildings:
                # Convertir OSMBuilding3D → Building3D (compatibilité)
                buildings = []
                for osm_b in osm_buildings:
                    building = Building3D(
                        footprint=osm_b.footprint,
                        height=osm_b.height,
                        altitude_base=osm_b.altitude_base
                    )
                    buildings.append(building)
                
                print(f"[WORLD3D][OSM] ✓ {len(buildings)} bâtiments OSM réels chargés")
                return buildings
            else:
                print("[WORLD3D][OSM] ⚠ Aucun bâtiment OSM trouvé - fallback procédural")
        
        except Exception as e:
            print(f"[WORLD3D][OSM] ⚠ Erreur module OSM: {e}")
            print("[WORLD3D][OSM] Fallback procédural...")
    else:
        print("[WORLD3D][OSM] Module OSM non disponible - fallback procédural")
    
    # Fallback: génération procédurale
    print("[WORLD3D] Fallback: génération procédurale")
    return generate_procedural_buildings(center_lat, center_lon, is_urban=True)


def generate_procedural_buildings(center_lat: float, center_lon: float,
                                  is_urban: bool = True) -> List[Building3D]:
    """
    Génère bâtiments procéduraux simplifiés (PHASE 9 fallback).
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        is_urban: Si True, génère zone urbaine dense
    
    Returns:
        Liste Building3D
    """
    print("[WORLD3D][PROCEDURAL] Génération bâtiments procéduraux...")
    
    if not is_urban:
        print("[WORLD3D][PROCEDURAL] Zone non urbaine - pas de bâtiments")
        return []
    
    buildings = []
    
    # Grille 10x10 blocs urbains
    grid_size = 10
    block_spacing = 50.0  # 50m entre blocs
    
    np.random.seed(42)  # Reproductible
    
    for i in range(-grid_size // 2, grid_size // 2):
        for j in range(-grid_size // 2, grid_size // 2):
            # Position centrale du bloc
            x_center = i * block_spacing
            y_center = j * block_spacing
            
            # Taille bloc (variable)
            width = np.random.uniform(15, 30)
            depth = np.random.uniform(15, 30)
            
            # Hauteur (variable)
            height = np.random.uniform(10, 40)
            
            # Footprint rectangulaire
            footprint = [
                (x_center - width/2, y_center - depth/2),
                (x_center + width/2, y_center - depth/2),
                (x_center + width/2, y_center + depth/2),
                (x_center - width/2, y_center + depth/2),
            ]
            
            building = Building3D(
                footprint=footprint,
                height=height,
                altitude_base=0.0
            )
            buildings.append(building)
    
    print(f"[WORLD3D][PROCEDURAL] ✓ {len(buildings)} bâtiments procéduraux générés")
    return buildings


# ============================================================================
# MODÈLE DRONE 3D
# ============================================================================

@dataclass
class DroneModel3D:
    """
    Modèle 3D du drone virtuel avec support Premium.
    
    Utilise DronePremiumModel si disponible (quadricoptère réaliste avec hélices animées),
    sinon fallback sur sphère simple.
    """
    position: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 100.0]))
    orientation: float = 0.0  # Yaw en degrés
    pitch: float = 0.0  # Pitch en degrés
    roll: float = 0.0   # Roll en degrés
    size: float = DRONE_SIZE
    color: List[float] = field(default_factory=lambda: DRONE_COLOR.copy())
    
    # Modèle premium
    premium_model: Optional[object] = None
    use_premium: bool = False
    
    def __post_init__(self):
        """Initialise modèle premium si disponible."""
        if DRONE_PREMIUM_MODEL:
            try:
                self.premium_model = DronePremiumModel(position=self.position.tolist())
                self.use_premium = True
                print("[WORLD3D][DRONE] ✓ Modèle Premium activé (quadricoptère réaliste)")
            except Exception as e:
                print(f"[WORLD3D][DRONE] ⚠ Erreur modèle Premium: {e}")
                self.use_premium = False
        else:
            print("[WORLD3D][DRONE] Mode basique (sphère)")
    
    def get_mesh(self, animated: bool = True):
        """
        Génère mesh PyVista du drone.
        
        Args:
            animated: Si True et modèle premium, anime rotation hélices
        
        Returns:
            PyVista mesh ou None
        """
        if not PYVISTA_AVAILABLE:
            return None
        
        # Modèle premium si disponible
        if self.use_premium and self.premium_model is not None:
            return self.premium_model.get_mesh(animated=animated)
        
        # Fallback: sphère simple
        drone_mesh = pv.Sphere(
            radius=self.size,
            center=self.position.tolist()
        )
        
        return drone_mesh
    
    def update_position(self, x: float, y: float, z: float, yaw: float = None,
                       pitch: float = 0.0, roll: float = 0.0):
        """
        Met à jour position et orientation du drone.
        
        Args:
            x: Position X (mètres)
            y: Position Y (mètres)
            z: Altitude (mètres)
            yaw: Orientation lacet (degrés, optionnel)
            pitch: Orientation tangage (degrés)
            roll: Orientation roulis (degrés)
        """
        self.position = np.array([x, y, z])
        if yaw is not None:
            self.orientation = yaw
        self.pitch = pitch
        self.roll = roll
        
        # Mettre à jour modèle premium
        if self.use_premium and self.premium_model is not None:
            self.premium_model.update_position(x, y, z, yaw or self.orientation, pitch, roll)


# ============================================================================
# CONTRÔLEUR CAMÉRA
# ============================================================================

@dataclass
class CameraController:
    """
    Gestion caméra FPS Drone / Vue Libre.
    """
    mode: str = "fps"  # "fps" ou "free"
    position: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 100.0]))
    focal_point: np.ndarray = field(default_factory=lambda: np.array([0.0, 10.0, 100.0]))
    up_vector: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 1.0]))
    
    def update_fps_camera(self, drone_position: np.ndarray, drone_yaw: float):
        """
        Met à jour caméra en mode FPS (attachée au drone).
        
        Args:
            drone_position: Position drone [x, y, z]
            drone_yaw: Orientation drone (degrés)
        """
        # Caméra légèrement derrière le drone
        yaw_rad = np.radians(drone_yaw)
        offset_x = -CAMERA_DISTANCE_FPS * np.sin(yaw_rad)
        offset_y = -CAMERA_DISTANCE_FPS * np.cos(yaw_rad)
        
        self.position = drone_position + np.array([offset_x, offset_y, 2.0])
        
        # Point focal devant le drone
        focal_x = drone_position[0] + 20 * np.sin(yaw_rad)
        focal_y = drone_position[1] + 20 * np.cos(yaw_rad)
        self.focal_point = np.array([focal_x, focal_y, drone_position[2]])
    
    def update_free_camera(self, position: np.ndarray, focal_point: np.ndarray):
        """
        Met à jour caméra en mode libre.
        
        Args:
            position: Position caméra [x, y, z]
            focal_point: Point focal [x, y, z]
        """
        self.position = position
        self.focal_point = focal_point
    
    def switch_mode(self, new_mode: str):
        """
        Bascule mode caméra.
        
        Args:
            new_mode: "fps" ou "free"
        """
        if new_mode in ["fps", "free"]:
            self.mode = new_mode
            print(f"[WORLD3D] Caméra mode: {new_mode.upper()}")


# ============================================================================
# SCÈNE 3D PRINCIPALE
# ============================================================================

class World3DScene:
    """
    Scène 3D complète avec terrain, drone et caméra.
    """
    
    def __init__(self, center_lat: float, center_lon: float, 
                 initial_altitude: float = 100.0,
                 hdr_weather: Optional[str] = None,
                 hdr_weather_intensity: float = 1.0):
        """
        Initialise scène 3D.
        
        Args:
            center_lat: Latitude centrale
            center_lon: Longitude centrale
            initial_altitude: Altitude initiale drone (mètres)
            hdr_weather: Preset météo HDR ("clear", "blue", "urban", "desert", "fog", "storm", None=désactivé)
            hdr_weather_intensity: Multiplicateur intensité météo (0.0-2.0, 1.0=normal)
        """
        print("[WORLD3D] Initialisation scène 3D monde réel...")
        print(f"[WORLD3D] Centre: Lat {center_lat:.6f}, Lon {center_lon:.6f}")
        print(f"[WORLD3D] Altitude initiale drone: {initial_altitude:.1f}m")
        
        self.center_lat = center_lat
        self.center_lon = center_lon
        self.available = True  # Toujours disponible (pas de fallback)
        
        # HDR Weather configuration
        self.hdr_weather = hdr_weather
        self.hdr_weather_intensity = hdr_weather_intensity
        self.weather_engine = None
        
        if hdr_weather and HDR_WEATHER_AVAILABLE:
            print(f"[WORLD3D] 🌫️ HDR Weather activé: {hdr_weather.upper()}")
            # Configuration sera faite après render pour récupérer position soleil
        elif hdr_weather and not HDR_WEATHER_AVAILABLE:
            print("[WORLD3D] ⚠ HDR Weather demandé mais module non disponible")
        
        # Vérifier dépendances CRITIQUES
        if not PYVISTA_AVAILABLE:
            raise ImportError("PyVista requis pour World3D. Installer: pip install pyvista")
        
        if not SRTM_AVAILABLE or SRTM_ELEVATION is None:
            raise ImportError("SRTM requis pour World3D. Installer: pip install srtm.py")
        
        print("[WORLD3D][DEBUG] ✓ PyVista disponible")
        print("[WORLD3D][DEBUG] ✓ SRTM disponible")
        
        # Génération terrain 3D avec SRTM
        print("[WORLD3D] Génération terrain 3D relief réel (SRTM)...")
        self.terrain_mesh = generate_terrain_mesh_srtm(
            center_lat, center_lon,
            radius_m=TERRAIN_RADIUS_M,
            grid_size=TERRAIN_GRID_SIZE
        )
        
        # Terrain SRTM toujours disponible (mesh plat par défaut si erreur)
        print(f"[WORLD3D] ✓ Terrain généré: {self.terrain_mesh.n_points} points")
        
        # Initialiser plotter PyVista avec qualité premium
        self.plotter = pv.Plotter(
            off_screen=True,  # Rendu off-screen pour export PNG
            window_size=[RENDER_WIDTH, RENDER_HEIGHT]
        )
        
        # PREMIUM: Activer antialiasing et smooth shading
        self.plotter.enable_anti_aliasing('ssaa')  # Super-Sampling Anti-Aliasing
        print("[WORLD3D][PREMIUM] ✓ Anti-aliasing SSAA activé")
        
        # PREMIUM: Configuration lighting réaliste
        self._setup_premium_lighting()
        
        # PHASE 10: Texture carte réelle (préparation avant add_mesh)
        self.map_texture = None
        self.map_texture_enabled = False
        self.terrain_actor = None
        
        # Charger texture OpenMapTiles AVANT d'ajouter terrain
        print("[WORLD3D] PHASE 10A: Chargement texture OpenMapTiles...")
        self._load_map_texture()
        
        # Ajouter terrain à la scène (AVEC texture si disponible)
        if self.map_texture is not None and self.map_texture_enabled:
            # Appliquer texture OpenMapTiles directement
            print("[WORLD3D] Application texture OpenMapTiles au terrain...")
            colors = self._compute_texture_colors()
            
            self.terrain_actor = self.plotter.add_mesh(
                self.terrain_mesh,
                scalars=colors,
                rgb=True,
                show_edges=False,
                lighting=True,
                smooth_shading=True,  # Premium: rendu lisse
                specular=0.3,         # Premium: reflets subtils
                specular_power=15     # Premium: reflets fins
            )
            print("[WORLD3D] ✓ Terrain avec texture OpenMapTiles ajouté")
        else:
            # Fallback temporaire: colormap altitude
            self.terrain_actor = self.plotter.add_mesh(
                self.terrain_mesh,
                scalars='Elevation',
                cmap='terrain',
                show_edges=False,
                lighting=True,
                smooth_shading=True  # Premium: rendu lisse
            )
            print("[WORLD3D] ✓ Terrain avec colormap altitude ajouté")
        
        # Initialiser drone
        self.drone = DroneModel3D(
            position=np.array([0.0, 0.0, initial_altitude])
        )
        
        # Ajouter drone à la scène
        self.drone_actor = self.plotter.add_mesh(
            self.drone.get_mesh(),
            color=self.drone.color,
            smooth_shading=True
        )
        
        # Initialiser caméra
        self.camera = CameraController(mode="fps")
        self.camera.update_fps_camera(self.drone.position, self.drone.orientation)
        
        # Trail trajectoire
        self.trail_points = []
        self.trail_actor = None
        
        # PHASE 9: Bâtiments 3D
        self.buildings = []
        self.building_actors = []
        self.buildings_enabled = True  # Affichage activé par défaut
        
        # Charger bâtiments 3D
        self._load_buildings()
        
        # Configuration plotter
        self.plotter.set_background('skyblue')
        self.plotter.enable_anti_aliasing()
        
        print("[WORLD3D] ✓ Scène 3D initialisée avec succès")
        print(f"[WORLD3D] - Terrain: {TERRAIN_GRID_SIZE}x{TERRAIN_GRID_SIZE} points")
        print(f"[WORLD3D] - Rayon: {TERRAIN_RADIUS_M}m")
        print(f"[WORLD3D] - Résolution: {RENDER_WIDTH}x{RENDER_HEIGHT}")
        print(f"[WORLD3D] - Bâtiments 3D: {len(self.buildings)} (PHASE 9)")
        print(f"[WORLD3D] - Texture carte: {'Disponible' if self.map_texture is not None else 'Indisponible'} (PHASE 10)")
    
    def _load_buildings(self):
        """
        Charge bâtiments 3D (PHASE 9).
        Essaie d'abord OSM, puis génération procédurale si échec.
        """
        if not self.available:
            return
        
        print("[WORLD3D] PHASE 9: Chargement bâtiments 3D...")
        
        # Tentative 1: Récupération depuis OSM
        self.buildings = fetch_buildings_from_osm(
            self.center_lat,
            self.center_lon,
            radius_m=500  # 500m autour du centre
        )
        
        # Fallback: Génération procédurale si OSM échec
        if not self.buildings:
            print("[WORLD3D] Fallback: génération procédurale")
            self.buildings = generate_procedural_buildings(
                self.center_lat,
                self.center_lon,
                is_urban=True  # Assume zone urbaine par défaut
            )
        
        # Ajuster altitudes bâtiments selon terrain SRTM
        if self.buildings and OSM_BUILDINGS_AVAILABLE:
            print("[WORLD3D] Ajustement altitudes bâtiments selon terrain...")
            try:
                # Utiliser fonction du module OSM
                osm_buildings_list = []
                for b in self.buildings:
                    # Créer OSMBuilding3D temporaire
                    from world3d_buildings_osm import OSMBuilding3D
                    osm_b = OSMBuilding3D(
                        osm_id=f"temp_{id(b)}",
                        footprint=b.footprint,
                        height=b.height,
                        altitude_base=b.altitude_base
                    )
                    osm_buildings_list.append(osm_b)
                
                # Ajuster altitudes
                adjusted = adjust_building_altitudes(osm_buildings_list, self.terrain_mesh)
                
                # Reporter altitudes ajustées
                for i, b in enumerate(self.buildings):
                    b.altitude_base = adjusted[i].altitude_base
                
                print("[WORLD3D] ✓ Altitudes bâtiments ajustées")
            except Exception as e:
                print(f"[WORLD3D] ⚠ Erreur ajustement altitudes: {e}")
        
        # Ajouter bâtiments à la scène
        if self.buildings and self.buildings_enabled:
            self._add_buildings_to_scene()
        
        print(f"[WORLD3D] {len(self.buildings)} bâtiments chargés (PHASE 9)")
    
    def _add_buildings_to_scene(self):
        """
        Ajoute les bâtiments 3D à la scène PyVista.
        """
        if not self.available or not self.buildings:
            return
        
        print(f"[WORLD3D] Ajout {len(self.buildings)} bâtiments à la scène...")
        
        # Couleurs selon disponibilité module OSM
        if OSM_BUILDINGS_AVAILABLE:
            building_color = BUILDING_COLOR  # #AAAAAA
            building_opacity = BUILDING_OPACITY
            building_edge = BUILDING_EDGE_COLOR
        else:
            # Fallback couleurs procédurales
            building_color = [0.6, 0.6, 0.6]
            building_opacity = 0.85
            building_edge = 'darkgray'
        
        for building in self.buildings:
            try:
                mesh = building.get_mesh()
                if mesh is not None:
                    actor = self.plotter.add_mesh(
                        mesh,
                        color=building_color,
                        opacity=building_opacity,
                        show_edges=True,
                        edge_color=building_edge,
                        lighting=True,
                        smooth_shading=True  # Premium: rendu lisse
                    )
                    self.building_actors.append(actor)
            except Exception as e:
                print(f"[WORLD3D][BUILDING] ⚠ Erreur ajout bâtiment: {e}")
                continue
        
        print(f"[WORLD3D] ✓ {len(self.building_actors)} bâtiments rendus")
    
    def _remove_buildings_from_scene(self):
        """
        Retire les bâtiments 3D de la scène.
        """
        if not self.available:
            return
        
        for actor in self.building_actors:
            try:
                self.plotter.remove_actor(actor)
            except:
                pass
        
        self.building_actors = []
        print("[WORLD3D] Bâtiments retirés de la scène")
    
    def _setup_premium_lighting(self):
        """
        Configure lighting réaliste pour rendu premium.
        
        Features:
        - Lumière directionnelle (soleil)
        - Lumière ambiante (ciel)
        - Ombres douces
        """
        if not self.available:
            return
        
        # Retirer lights par défaut
        self.plotter.remove_all_lights()
        
        # Lumière directionnelle principale (soleil 10h matin)
        # Position: Nord-Est, altitude 45°
        sun_light = pv.Light(
            position=(1000, 1000, 800),  # X=Est, Y=Nord, Z=Alt
            focal_point=(0, 0, 0),
            color='white',
            intensity=0.8,
            light_type='scene light'
        )
        self.plotter.add_light(sun_light)
        
        # Lumière ambiante (ciel diffus)
        ambient_light = pv.Light(
            position=(0, 0, 1000),
            focal_point=(0, 0, 0),
            color=[0.7, 0.8, 1.0],  # Bleu ciel léger
            intensity=0.4,
            light_type='scene light'
        )
        self.plotter.add_light(ambient_light)
        
        # Lumière de remplissage (contre-jour)
        fill_light = pv.Light(
            position=(-500, -500, 400),
            focal_point=(0, 0, 0),
            color='white',
            intensity=0.3,
            light_type='scene light'
        )
        self.plotter.add_light(fill_light)
        
        print("[WORLD3D][PREMIUM] ✓ Lighting réaliste configuré (3 lights)")
    
    def toggle_buildings(self):
        """
        Active/désactive affichage des bâtiments 3D (PHASE 9).
        """
        if not self.available:
            return
        
        self.buildings_enabled = not self.buildings_enabled
        
        if self.buildings_enabled:
            print("[WORLD3D] Mode Bâtiments 3D : activé")
            self._add_buildings_to_scene()
        else:
            print("[WORLD3D] Mode Bâtiments 3D : désactivé")
            self._remove_buildings_from_scene()
    
    def _load_map_texture(self):
        """
        Charge texture OpenMapTiles (PHASE 10A) - OBLIGATOIRE pour MODE PRESTIGE.
        """
        if MAPTILES_AVAILABLE:
            print("[WORLD3D] Chargement texture OpenMapTiles premium...")
            
            try:
                self.map_texture = create_maptiles_texture(
                    lat=self.center_lat,
                    lon=self.center_lon,
                    radius_m=TERRAIN_RADIUS_M,
                    use_openmaptiles=True,
                    colorblind_mode=True  # Contraste renforcé par défaut
                )
                
                if self.map_texture is not None:
                    print(f"[MAPTILES] ✓ Texture OpenMapTiles chargée: {self.map_texture.shape}")
                    print(f"[MAPTILES] ✓ Adaptation daltonisme activée")
                    self.map_texture_enabled = True
                    return
                else:
                    print("[MAPTILES] ⚠ Échec chargement OpenMapTiles")
            
            except Exception as e:
                print(f"[MAPTILES] ⚠ Erreur OpenMapTiles: {e}")
                import traceback
                traceback.print_exc()
        
        # Fallback: texture OSM classique
        if MAP_TEXTURE_AVAILABLE:
            print("[WORLD3D] Fallback texture OSM...")
            
            try:
                self.map_texture = create_map_texture(
                    center_lat=self.center_lat,
                    center_lon=self.center_lon,
                    radius_m=TERRAIN_RADIUS_M,
                    use_osm=True
                )
                
                if self.map_texture is not None:
                    print(f"[WORLDMAP] ✓ Texture OSM chargée: {self.map_texture.shape}")
                    self.map_texture_enabled = True
                    return
            
            except Exception as e:
                print(f"[WORLDMAP] ⚠ Erreur texture OSM: {e}")
        
        print("[WORLD3D] ⚠ Aucune texture disponible - colormap altitude utilisée")
        self.map_texture = None
        self.map_texture_enabled = False
    
    def _compute_texture_colors(self) -> np.ndarray:
        """
        Calcule couleurs RGB texture pour chaque point du mesh.
        
        Returns:
            Array (N, 3) couleurs RGB [0-255]
        """
        if self.map_texture is None:
            # Pas de texture - retourner None pour utiliser colormap
            return None
        
        points = self.terrain_mesh.points
        n_points = len(points)
        
        # Extraire lat/lon de chaque point
        if 'Latitude' in self.terrain_mesh.array_names and 'Longitude' in self.terrain_mesh.array_names:
            lats = self.terrain_mesh['Latitude']
            lons = self.terrain_mesh['Longitude']
        else:
            print("[WORLD3D] ⚠ Pas de lat/lon dans mesh - texture non appliquée")
            return None
        
        # Bounds lat/lon
        lat_min, lat_max = lats.min(), lats.max()
        lon_min, lon_max = lons.min(), lons.max()
        
        # Normaliser lat/lon en UV [0, 1]
        u = (lons - lon_min) / (lon_max - lon_min)
        v = (lats - lat_min) / (lat_max - lat_min)
        
        # Convertir UV en indices texture
        tex_h, tex_w = self.map_texture.shape[:2]
        tex_x = (u * (tex_w - 1)).astype(int)
        tex_y = (v * (tex_h - 1)).astype(int)
        
        # Clamp indices
        tex_x = np.clip(tex_x, 0, tex_w - 1)
        tex_y = np.clip(tex_y, 0, tex_h - 1)
        
        # Extraire couleurs RGB
        colors = self.map_texture[tex_y, tex_x]
        
        print(f"[WORLD3D] ✓ Couleurs texture calculées: {colors.shape}")
        
        return colors
    
    def toggle_map_texture(self):
        """
        Toggle texture OpenMapTiles ON/OFF (PHASE 10A).
        Recrée le terrain actor avec/sans texture.
        """
        if not self.available:
            return
        
        if self.map_texture is None:
            print("[WORLDMAP] ⚠ Texture OpenMapTiles non disponible")
            return
        
        # Toggle flag
        self.map_texture_enabled = not self.map_texture_enabled
        
        try:
            # Retirer ancien terrain actor
            if self.terrain_actor is not None:
                self.plotter.remove_actor(self.terrain_actor)
            
            # Recréer terrain actor avec/sans texture
            if self.map_texture_enabled:
                print("[MAPTILES] Texture OpenMapTiles : activée")
                colors = self._compute_texture_colors()
                
                if colors is not None:
                    self.terrain_actor = self.plotter.add_mesh(
                        self.terrain_mesh,
                        scalars=colors,
                        rgb=True,
                        show_edges=False,
                        lighting=True
                    )
                else:
                    # Fallback colormap
                    self.terrain_actor = self.plotter.add_mesh(
                        self.terrain_mesh,
                        scalars='Elevation',
                        cmap='terrain',
                        show_edges=False,
                        lighting=True
                    )
            else:
                print("[MAPTILES] Texture désactivée (terrain brut)")
                self.terrain_actor = self.plotter.add_mesh(
                    self.terrain_mesh,
                    scalars='Elevation',
                    cmap='terrain',
                    show_edges=False,
                    lighting=True
                )
        
        except Exception as e:
            print(f"[WORLDMAP] ⚠ Erreur toggle texture: {e}")
            import traceback
            traceback.print_exc()
    
    def update_drone_position(self, x: float, y: float, z: float, yaw: float = 0.0):
        """
        Met à jour position du drone dans la scène.
        
        Args:
            x: Position X locale (mètres)
            y: Position Y locale (mètres)
            z: Altitude (mètres)
            yaw: Orientation (degrés)
        """
        if not self.available:
            return
        
        # Mettre à jour modèle drone
        self.drone.update_position(x, y, z, yaw)
        
        # Mettre à jour mesh drone dans le plotter (avec animation hélices)
        self.plotter.remove_actor(self.drone_actor)
        
        # Récupérer mesh avec animation (hélices tournent)
        drone_mesh = self.drone.get_mesh(animated=True)
        
        # Ajouter mesh avec couleur appropriée
        if self.drone.use_premium:
            # Modèle premium: utilise ses propres couleurs
            self.drone_actor = self.plotter.add_mesh(
                drone_mesh,
                smooth_shading=True,
                lighting=True
            )
        else:
            # Fallback sphère: couleur fixe
            self.drone_actor = self.plotter.add_mesh(
                drone_mesh,
                color=self.drone.color,
                smooth_shading=True
            )
        
        # Ajouter point au trail
        self.trail_points.append([x, y, z])
        if len(self.trail_points) > TRAIL_MAX_POINTS:
            self.trail_points.pop(0)
        
        # Mettre à jour trail
        self._update_trail()
        
        # Mettre à jour caméra
        if self.camera.mode == "fps":
            self.camera.update_fps_camera(self.drone.position, self.drone.orientation)
            self._apply_camera()
    
    def _update_trail(self):
        """
        Met à jour affichage trail trajectoire.
        """
        if not self.available or len(self.trail_points) < 2:
            return
        
        # Supprimer ancien trail
        if self.trail_actor is not None:
            self.plotter.remove_actor(self.trail_actor)
        
        # Créer ligne trail
        trail_array = np.array(self.trail_points)
        trail_line = pv.lines_from_points(trail_array)
        
        # Ajouter nouveau trail
        self.trail_actor = self.plotter.add_mesh(
            trail_line,
            color=TRAIL_COLOR,
            line_width=TRAIL_WIDTH,
            opacity=0.7
        )
    
    def _apply_camera(self):
        """
        Applique paramètres caméra au plotter.
        """
        if not self.available:
            return
        
        self.plotter.camera.position = self.camera.position.tolist()
        self.plotter.camera.focal_point = self.camera.focal_point.tolist()
        self.plotter.camera.up = self.camera.up_vector.tolist()
    
    def update_free_camera(self, cam_x: float, cam_y: float, cam_z: float,
                          focal_x: float, focal_y: float, focal_z: float):
        """
        Met à jour caméra libre.
        
        Args:
            cam_x, cam_y, cam_z: Position caméra
            focal_x, focal_y, focal_z: Point focal
        """
        if not self.available:
            return
        
        self.camera.update_free_camera(
            np.array([cam_x, cam_y, cam_z]),
            np.array([focal_x, focal_y, focal_z])
        )
        self._apply_camera()
    
    def switch_camera_mode(self, mode: str):
        """
        Bascule mode caméra.
        
        Args:
            mode: "fps" ou "free"
        """
        if not self.available:
            return
        
        self.camera.switch_mode(mode)
        
        if mode == "fps":
            self.camera.update_fps_camera(self.drone.position, self.drone.orientation)
            self._apply_camera()
    
    def render_frame(self, output_path: str) -> bool:
        """
        Rend frame actuelle et exporte en PNG.
        
        Args:
            output_path: Chemin fichier PNG de sortie
        
        Returns:
            True si succès, False sinon
        """
        if not self.available:
            return False
        
        try:
            # Option 1: Rendu avec screenshot PyVista (méthode standard)
            if self.hdr_weather and HDR_WEATHER_AVAILABLE:
                # Rendu dans buffer au lieu de fichier direct
                rendered_img = self.plotter.screenshot(return_img=True)
                
                # Appliquer effets météo HDR
                weathered_img = apply_weather_to_pyvista_render(
                    rendered_img,
                    preset=self.hdr_weather,
                    fog_density=None,  # Utilise preset
                    haze_amount=None,  # Utilise preset
                    volumetric_strength=None,  # Utilise preset
                    sun_position=(0.7, 0.3)  # Position soleil par défaut
                )
                
                # Sauvegarder avec effets météo
                import cv2
                weathered_bgr = cv2.cvtColor(weathered_img, cv2.COLOR_RGB2BGR)
                cv2.imwrite(output_path, weathered_bgr)
                
            else:
                # Rendu classique sans météo
                self.plotter.show(
                    auto_close=False,
                    interactive=False,
                    screenshot=output_path
                )
            
            return True
        
        except Exception as e:
            print(f"[WORLD3D] ⚠ Erreur rendu: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def close(self):
        """
        Ferme proprement la scène 3D.
        """
        if self.available and self.plotter is not None:
            try:
                self.plotter.close()
                print("[WORLD3D] Scène 3D fermée proprement")
            except:
                pass


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def is_world3d_available() -> bool:
    """
    Vérifie si rendu 3D monde réel est disponible.
    
    Returns:
        True si disponible, False sinon
    """
    return PYVISTA_AVAILABLE and SRTM_AVAILABLE


def create_world3d_scene(center_lat: float, center_lon: float,
                         initial_altitude: float = 100.0,
                         hdr_weather: Optional[str] = None,
                         hdr_weather_intensity: float = 1.0) -> Optional[World3DScene]:
    """
    Crée et initialise scène 3D.
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        initial_altitude: Altitude initiale drone
        hdr_weather: Preset météo HDR ("clear", "blue", "urban", "desert", "fog", "storm", None=désactivé)
        hdr_weather_intensity: Multiplicateur intensité météo (0.0-2.0)
    
    Returns:
        World3DScene ou None si échec
    """
    try:
        scene = World3DScene(center_lat, center_lon, initial_altitude,
                            hdr_weather=hdr_weather,
                            hdr_weather_intensity=hdr_weather_intensity)
        if scene.available:
            return scene
        return None
    except Exception as e:
        print(f"[WORLD3D] ⚠ Erreur création scène: {e}")
        return None


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test World Renderer 3D - SRTM + OpenMapTiles ===")
    print("="*80 + "\n")
    
    # Vérifier disponibilité
    print(f"PyVista disponible: {PYVISTA_AVAILABLE}")
    print(f"SRTM disponible: {SRTM_AVAILABLE}")
    print(f"OpenMapTiles disponible: {MAPTILES_AVAILABLE}")
    print(f"Rendu 3D disponible: {is_world3d_available()}")
    
    if not is_world3d_available():
        print("\n[WARN] Rendu 3D non disponible")
        if not PYVISTA_AVAILABLE:
            print("  → pip install pyvista")
        if not SRTM_AVAILABLE:
            print("  → pip install srtm.py")
    else:
        print("\n[TEST] Création scène 3D test...")
        
        # Coordonnées test (Paris)
        scene = create_world3d_scene(
            center_lat=48.8566,
            center_lon=2.3522,
            initial_altitude=100.0
        )
        
        if scene:
            print("[TEST] ✓ Scène créée avec succès")
            
            # Test déplacement drone
            print("[TEST] Déplacement drone...")
            scene.update_drone_position(50, 50, 120, yaw=45)
            scene.update_drone_position(100, 100, 150, yaw=90)
            
            # Test rendu
            print("[TEST] Rendu frame test...")
            success = scene.render_frame("test_world3d.png")
            
            if success:
                print("[TEST] ✓ Frame rendue: test_world3d.png")
            else:
                print("[TEST] ⚠ Échec rendu frame")
            
            # Fermeture
            scene.close()
            print("[TEST] ✓ Scène fermée proprement")
        else:
            print("[TEST] ⚠ Échec création scène")
    
    print("\n" + "="*80)
    print("=== Fin test World Renderer 3D ===")
    print("="*80 + "\n")

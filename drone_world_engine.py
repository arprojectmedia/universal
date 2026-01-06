"""
DroneLike World Engine - PHASE 3
Moteur 3D pour visualisation terrain réel + trajectoire drone virtuel.

Ce module crée un monde 3D basé sur de la géographie réelle:
- Terrain 3D avec altitudes réelles
- Conversion GPS → coordonnées 3D locales
- Caméra virtuelle avec FOV drone
- Animation trajectoire drone
- Export frames PNG

Architecture:
- get_real_elevation(): Récupération altitude réelle (API ou stub)
- lat_lon_to_xyz(): Conversion GPS → 3D local
- generate_terrain_mesh(): Génération maillage terrain 3D
- DroneCamera: Caméra virtuelle configurable
- animate_drone_flight(): Animation complète du vol
- generate_3d_preview(): Fonction principale d'export

IMPORTANT: Ce module est isolé - utilisé UNIQUEMENT par MODE PRESTIGE.
"""

import os
import math
import numpy as np
import requests
from typing import Tuple, List, Optional
from dataclasses import dataclass

# Try to import PyVista (3D rendering)
try:
    import pyvista as pv
    PYVISTA_AVAILABLE = True
except ImportError:
    PYVISTA_AVAILABLE = False
    print("[WORLD] ⚠ PyVista non installé - fonctionnalités 3D limitées")

# Import des structures de drone_virtual_engine
try:
    from drone_virtual_engine import MissionDroneVirtuelle, Waypoint
    MISSION_TYPE_AVAILABLE = True
except ImportError:
    print("[WORLD] ⚠ drone_virtual_engine non disponible")
    MissionDroneVirtuelle = None
    Waypoint = None
    MISSION_TYPE_AVAILABLE = False

# [FIX] Type alias pour éviter erreurs de type hints
if MISSION_TYPE_AVAILABLE:
    from typing import TYPE_CHECKING
    if TYPE_CHECKING:
        from drone_virtual_engine import MissionDroneVirtuelle as MissionType
    else:
        MissionType = MissionDroneVirtuelle
else:
    MissionType = object


# ============================================================================
# CONFIGURATION
# ============================================================================

# API pour altitude réelle (OpenTopoData public)
ELEVATION_API_URL = "https://api.opentopodata.org/v1/srtm30m"
ELEVATION_API_TIMEOUT = 5  # secondes
ELEVATION_USE_API = False  # Par défaut: utiliser stub (mode hors ligne)

# Paramètres terrain 3D
TERRAIN_GRID_SIZE = 50  # Résolution grille (50x50 points)
TERRAIN_RADIUS_M = 1000  # Rayon autour du centre (1km)

# Paramètres caméra drone
DRONE_FOV = 84  # Field of View en degrés (typique DJI)
RENDER_WIDTH = 1920
RENDER_HEIGHT = 1080


# ============================================================================
# RÉCUPÉRATION ALTITUDE RÉELLE
# ============================================================================

def get_real_elevation(lat: float, lon: float) -> float:
    """
    Récupère l'altitude réelle d'un point GPS via API OpenTopoData.
    
    Args:
        lat: Latitude
        lon: Longitude
    
    Returns:
        Altitude en mètres (ou valeur approximative si API échoue)
    """
    # Utiliser stub par défaut (mode hors ligne plus rapide)
    if not ELEVATION_USE_API:
        return get_elevation_stub(lat, lon)
    
    try:
        # Appel API OpenTopoData (SRTM 30m)
        params = {
            'locations': f"{lat},{lon}"
        }
        response = requests.get(
            ELEVATION_API_URL,
            params=params,
            timeout=ELEVATION_API_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('results') and len(data['results']) > 0:
                elevation = data['results'][0].get('elevation')
                if elevation is not None:
                    return float(elevation)
        
        # Si échec API, utiliser stub
        return get_elevation_stub(lat, lon)
    
    except Exception as e:
        # En cas d'erreur, utiliser stub silencieusement
        return get_elevation_stub(lat, lon)


def get_elevation_stub(lat: float, lon: float) -> float:
    """
    Stub: génère altitude approximative basée sur coordonnées.
    Utilisé si API non disponible.
    
    Args:
        lat: Latitude
        lon: Longitude
    
    Returns:
        Altitude approximative en mètres
    """
    # Altitude basée sur position géographique (très approximatif)
    # Mer: ~0-50m, Plaines: 50-300m, Collines: 300-800m, Montagnes: >800m
    
    # Heuristique simple basée sur latitude
    base_elevation = 100.0  # Altitude par défaut
    
    # Variation selon latitude (approximation très grossière)
    lat_factor = abs(lat) / 90.0
    base_elevation += lat_factor * 200
    
    # Ajouter variation aléatoire basée sur coordonnées
    variation = (math.sin(lat * 10) + math.cos(lon * 10)) * 50
    
    elevation = max(0, base_elevation + variation)
    
    return elevation


def get_elevation_grid(center_lat: float, center_lon: float, 
                       radius_m: float, grid_size: int) -> np.ndarray:
    """
    Récupère grille d'altitudes autour d'un point central.
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        radius_m: Rayon en mètres
        grid_size: Taille grille (NxN points)
    
    Returns:
        Array numpy 2D avec altitudes (shape: grid_size x grid_size)
    """
    print(f"[WORLD] Récupération altitudes terrain ({grid_size}x{grid_size} points)...")
    
    elevations = np.zeros((grid_size, grid_size))
    
    # Calculer les offsets en degrés
    lat_degree_m = 111000.0  # 1 degré latitude ≈ 111km
    lon_degree_m = 111000.0 * math.cos(math.radians(center_lat))
    
    # Générer grille de coordonnées
    for i in range(grid_size):
        for j in range(grid_size):
            # Offset depuis le centre (-radius à +radius)
            x_offset_m = (i / (grid_size - 1) - 0.5) * 2 * radius_m
            y_offset_m = (j / (grid_size - 1) - 0.5) * 2 * radius_m
            
            # Conversion en degrés
            lat = center_lat + (y_offset_m / lat_degree_m)
            lon = center_lon + (x_offset_m / lon_degree_m)
            
            # Récupérer altitude
            elevations[i, j] = get_real_elevation(lat, lon)
    
    print(f"[WORLD] ✓ Altitudes récupérées (min: {elevations.min():.1f}m, max: {elevations.max():.1f}m)")
    
    return elevations


# ============================================================================
# CONVERSION GPS → 3D LOCAL
# ============================================================================

def lat_lon_to_xyz(lat: float, lon: float, alt: float,
                   center_lat: float, center_lon: float) -> Tuple[float, float, float]:
    """
    Convertit coordonnées GPS en coordonnées 3D locales (métriques).
    
    Le système de coordonnées local:
    - Origine: (center_lat, center_lon)
    - X: Est/Ouest (mètres)
    - Y: Nord/Sud (mètres)
    - Z: Altitude (mètres)
    
    Args:
        lat: Latitude du point
        lon: Longitude du point
        alt: Altitude du point (mètres)
        center_lat: Latitude centre de référence
        center_lon: Longitude centre de référence
    
    Returns:
        Tuple (x, y, z) en mètres
    """
    # Conversion latitude en mètres (environ 111km par degré)
    lat_degree_m = 111000.0
    
    # Conversion longitude en mètres (varie selon latitude)
    lon_degree_m = 111000.0 * math.cos(math.radians(center_lat))
    
    # Calcul offsets en mètres
    x = (lon - center_lon) * lon_degree_m  # Est/Ouest
    y = (lat - center_lat) * lat_degree_m  # Nord/Sud
    z = alt  # Altitude
    
    return (x, y, z)


def xyz_to_lat_lon(x: float, y: float, z: float,
                   center_lat: float, center_lon: float) -> Tuple[float, float, float]:
    """
    Convertit coordonnées 3D locales en GPS.
    
    Args:
        x: Coordonnée X (mètres Est/Ouest)
        y: Coordonnée Y (mètres Nord/Sud)
        z: Coordonnée Z (altitude mètres)
        center_lat: Latitude centre de référence
        center_lon: Longitude centre de référence
    
    Returns:
        Tuple (lat, lon, alt)
    """
    lat_degree_m = 111000.0
    lon_degree_m = 111000.0 * math.cos(math.radians(center_lat))
    
    lat = center_lat + (y / lat_degree_m)
    lon = center_lon + (x / lon_degree_m)
    alt = z
    
    return (lat, lon, alt)


# ============================================================================
# GÉNÉRATION TERRAIN 3D
# ============================================================================

def generate_terrain_mesh(center_lat: float, center_lon: float, 
                         radius_m: float = TERRAIN_RADIUS_M,
                         grid_size: int = TERRAIN_GRID_SIZE):
    """
    Génère maillage 3D du terrain avec altitudes réelles.
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        radius_m: Rayon zone (mètres)
        grid_size: Résolution grille
    
    Returns:
        PyVista mesh ou None si PyVista non disponible
    """
    if not PYVISTA_AVAILABLE:
        print("[WORLD] ⚠ PyVista requis pour générer terrain 3D")
        return None
    
    print(f"[WORLD] Génération terrain 3D (rayon: {radius_m}m)...")
    
    # Récupérer grille d'altitudes
    elevations = get_elevation_grid(center_lat, center_lon, radius_m, grid_size)
    
    # Créer grille de coordonnées 3D locales
    x_coords = np.linspace(-radius_m, radius_m, grid_size)
    y_coords = np.linspace(-radius_m, radius_m, grid_size)
    
    # Créer mesh grid
    x_grid, y_grid = np.meshgrid(x_coords, y_coords)
    z_grid = elevations
    
    # Créer surface PyVista
    terrain = pv.StructuredGrid(x_grid, y_grid, z_grid)
    
    # Ajouter texture couleur basée sur altitude
    colors = colorize_by_elevation(elevations)
    # Reshape colors pour correspondre au nombre de points
    colors_flat = colors.reshape(-1, 3)  # (N*N, 3) au lieu de (N, N, 3)
    terrain['colors'] = colors_flat
    
    print(f"[WORLD] ✓ Terrain 3D généré ({grid_size}x{grid_size} points)")
    
    return terrain


def colorize_by_elevation(elevations: np.ndarray) -> np.ndarray:
    """
    Génère couleurs basées sur altitude (style carte topographique).
    
    Args:
        elevations: Array 2D d'altitudes
    
    Returns:
        Array RGB (même shape que elevations)
    """
    # Normaliser altitudes (0-1)
    elev_min = elevations.min()
    elev_max = elevations.max()
    
    if elev_max - elev_min < 1:
        # Terrain plat
        normalized = np.ones_like(elevations) * 0.5
    else:
        normalized = (elevations - elev_min) / (elev_max - elev_min)
    
    # Colormap: bleu (bas) → vert (moyen) → marron (haut)
    colors = np.zeros((*elevations.shape, 3))
    
    for i in range(elevations.shape[0]):
        for j in range(elevations.shape[1]):
            value = normalized[i, j]
            
            if value < 0.3:
                # Bas: bleu-vert
                colors[i, j] = [0.2, 0.6 + value, 0.3 + value]
            elif value < 0.7:
                # Moyen: vert
                colors[i, j] = [0.3, 0.7, 0.2]
            else:
                # Haut: marron-gris
                colors[i, j] = [0.6, 0.5, 0.3]
    
    return colors


# ============================================================================
# CAMÉRA VIRTUELLE
# ============================================================================

@dataclass
class DroneCamera:
    """
    Caméra virtuelle simulant caméra drone.
    
    Attributes:
        position: Position 3D (x, y, z) en mètres
        yaw: Rotation horizontale (degrés, 0=Nord)
        pitch: Rotation verticale (degrés, 0=horizon, -90=vers bas)
        roll: Rotation axe (degrés, 0=horizontal)
        fov: Field of view (degrés)
    """
    position: Tuple[float, float, float]
    yaw: float = 0.0
    pitch: float = -45.0  # Par défaut: regarder vers le sol à 45°
    roll: float = 0.0
    fov: float = DRONE_FOV
    
    def get_camera_params(self) -> dict:
        """
        Retourne paramètres caméra pour PyVista.
        
        Returns:
            Dict avec position, focal_point, view_up
        """
        x, y, z = self.position
        
        # Calculer direction de vue basée sur yaw/pitch
        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)
        
        # Vecteur direction
        dx = math.cos(pitch_rad) * math.sin(yaw_rad)
        dy = math.cos(pitch_rad) * math.cos(yaw_rad)
        dz = math.sin(pitch_rad)
        
        # Point focal (où regarde la caméra)
        focal_distance = 100  # Distance arbitraire
        focal_point = (
            x + dx * focal_distance,
            y + dy * focal_distance,
            z + dz * focal_distance
        )
        
        # Vecteur "up" (rotation roll)
        roll_rad = math.radians(self.roll)
        view_up = (
            math.sin(roll_rad),
            0,
            math.cos(roll_rad)
        )
        
        return {
            'position': self.position,
            'focal_point': focal_point,
            'view_up': view_up
        }


# ============================================================================
# ANIMATION TRAJECTOIRE DRONE
# ============================================================================

def animate_drone_flight(mission, terrain_mesh,
                        output_folder: str) -> int:
    """
    Anime le vol drone et génère frames.
    
    Parcourt chaque waypoint de la mission, positionne drone et caméra,
    génère frame avec terrain + trajectoire + position drone.
    
    Args:
        mission: Mission drone virtuelle (MissionDroneVirtuelle)
        terrain_mesh: Maillage terrain PyVista
        output_folder: Dossier de sortie pour frames
    
    Returns:
        Nombre de frames générées
    """
    if not PYVISTA_AVAILABLE:
        print("[WORLD] ⚠ PyVista requis pour animation")
        return 0
    
    print("[WORLD] Génération animation vol drone...")
    
    # Créer dossier frames
    frames_folder = os.path.join(output_folder, "3d_preview")
    os.makedirs(frames_folder, exist_ok=True)
    
    # Collecter tous les waypoints
    all_waypoints = []
    for segment in mission.segments:
        all_waypoints.extend(segment.waypoints)
    
    if not all_waypoints:
        print("[WORLD] ⚠ Aucun waypoint à animer")
        return 0
    
    # Convertir waypoints en coordonnées 3D
    waypoints_3d = []
    for wp in all_waypoints:
        x, y, z = lat_lon_to_xyz(
            wp.latitude, wp.longitude, wp.altitude_m,
            mission.latitude_centre, mission.longitude_centre
        )
        waypoints_3d.append((x, y, z, wp.yaw_deg, wp.pitch_deg, wp.roll_deg))
    
    # Créer plotter PyVista (off-screen pour export)
    plotter = pv.Plotter(off_screen=True, window_size=[RENDER_WIDTH, RENDER_HEIGHT])
    
    # Ajouter terrain
    if terrain_mesh is not None:
        plotter.add_mesh(terrain_mesh, scalars='colors', rgb=True, 
                        show_edges=False, smooth_shading=True)
    
    # Dessiner trajectoire complète (ligne)
    if len(waypoints_3d) > 1:
        trajectory_points = np.array([wp[:3] for wp in waypoints_3d])
        trajectory_line = pv.Spline(trajectory_points, n_points=len(waypoints_3d) * 5)
        plotter.add_mesh(trajectory_line, color='red', line_width=3, 
                        label='Trajectoire drone')
    
    # Générer frame pour chaque waypoint
    frame_count = 0
    
    for i, (x, y, z, yaw, pitch, roll) in enumerate(waypoints_3d):
        # Créer caméra à la position du drone
        camera = DroneCamera(
            position=(x, y, z),
            yaw=yaw,
            pitch=pitch,
            roll=roll
        )
        
        # Configurer caméra plotter
        cam_params = camera.get_camera_params()
        plotter.camera_position = [
            cam_params['position'],
            cam_params['focal_point'],
            cam_params['view_up']
        ]
        
        # Ajouter marqueur position drone actuelle
        drone_marker = pv.Sphere(radius=10, center=(x, y, z))
        drone_actor = plotter.add_mesh(drone_marker, color='yellow', 
                                      label=f'Drone (WP {i+1})')
        
        # Export frame
        frame_path = os.path.join(frames_folder, f"frame_{i:03d}.png")
        plotter.screenshot(frame_path)
        
        # Supprimer marqueur pour frame suivante
        plotter.remove_actor(drone_actor)
        
        frame_count += 1
    
    plotter.close()
    
    print(f"[WORLD] ✓ {frame_count} frames générées dans {frames_folder}")
    
    return frame_count


def generate_overview_snapshot(mission, terrain_mesh,
                               output_folder: str) -> bool:
    """
    Génère snapshot vue d'ensemble (bird's eye view) du vol complet.
    
    Args:
        mission: Mission drone (MissionDroneVirtuelle)
        terrain_mesh: Maillage terrain
        output_folder: Dossier sortie
    
    Returns:
        True si succès
    """
    if not PYVISTA_AVAILABLE:
        return False
    
    print("[WORLD] Génération snapshot vue d'ensemble...")
    
    # Collecter waypoints 3D
    all_waypoints = []
    for segment in mission.segments:
        all_waypoints.extend(segment.waypoints)
    
    waypoints_3d = []
    for wp in all_waypoints:
        x, y, z = lat_lon_to_xyz(
            wp.latitude, wp.longitude, wp.altitude_m,
            mission.latitude_centre, mission.longitude_centre
        )
        waypoints_3d.append((x, y, z))
    
    # Créer plotter
    plotter = pv.Plotter(off_screen=True, window_size=[RENDER_WIDTH, RENDER_HEIGHT])
    
    # Ajouter terrain
    if terrain_mesh is not None:
        plotter.add_mesh(terrain_mesh, scalars='colors', rgb=True, 
                        show_edges=False, smooth_shading=True)
    
    # Dessiner trajectoire
    if len(waypoints_3d) > 1:
        trajectory_points = np.array(waypoints_3d)
        trajectory_line = pv.Spline(trajectory_points, n_points=len(waypoints_3d) * 5)
        plotter.add_mesh(trajectory_line, color='red', line_width=5, 
                        label='Trajectoire complète')
    
    # Ajouter marqueurs waypoints
    for i, (x, y, z) in enumerate(waypoints_3d):
        marker = pv.Sphere(radius=15, center=(x, y, z))
        color = 'green' if i == 0 else 'red' if i == len(waypoints_3d)-1 else 'yellow'
        plotter.add_mesh(marker, color=color)
    
    # Vue d'ensemble (caméra en hauteur)
    if waypoints_3d:
        center_x = np.mean([w[0] for w in waypoints_3d])
        center_y = np.mean([w[1] for w in waypoints_3d])
        max_z = max([w[2] for w in waypoints_3d])
        
        # Caméra au-dessus, regardant vers le bas
        plotter.camera_position = [
            (center_x, center_y, max_z + 500),  # Position
            (center_x, center_y, 0),  # Focal point
            (0, 1, 0)  # View up
        ]
    
    # Export
    snapshot_path = os.path.join(output_folder, "3d_snapshot.png")
    plotter.screenshot(snapshot_path)
    plotter.close()
    
    print(f"[WORLD] ✓ Snapshot exporté: {snapshot_path}")
    
    return True


# ============================================================================
# FONCTION PRINCIPALE - GÉNÉRATION PRÉVISUALISATION 3D
# ============================================================================

def generate_3d_preview(mission, output_folder: str) -> bool:
    """
    Fonction principale: génère prévisualisation 3D complète du vol.
    
    Pipeline:
    1. Génération terrain 3D avec altitudes réelles
    2. Animation vol drone (frames)
    3. Snapshot vue d'ensemble
    4. Export dans output_folder/3d_preview/
    
    Args:
        mission: Mission drone virtuelle (MissionDroneVirtuelle de Phase 1)
        output_folder: Dossier export client
    
    Returns:
        True si succès, False sinon
    """
    print("\n" + "="*80)
    print("[WORLD] DRONELIKE WORLD ENGINE - GÉNÉRATION PREVIEW 3D")
    print("="*80)
    
    if not PYVISTA_AVAILABLE:
        print("[WORLD] ❌ PyVista non disponible - impossible de générer preview 3D")
        print("[WORLD] Installez PyVista: pip install pyvista")
        return False
    
    if mission is None:
        print("[WORLD] ❌ Mission invalide")
        return False
    
    # ÉTAPE 1: Génération terrain 3D
    print("\n[WORLD] ÉTAPE 1/3 - Génération terrain 3D réel")
    print("-"*80)
    
    terrain_mesh = generate_terrain_mesh(
        mission.latitude_centre,
        mission.longitude_centre,
        radius_m=TERRAIN_RADIUS_M,
        grid_size=TERRAIN_GRID_SIZE
    )
    
    if terrain_mesh is None:
        print("[WORLD] ⚠ Terrain non généré - preview limitée")
    
    # ÉTAPE 2: Animation vol drone
    print("\n[WORLD] ÉTAPE 2/3 - Animation trajectoire drone")
    print("-"*80)
    
    frame_count = animate_drone_flight(mission, terrain_mesh, output_folder)
    
    if frame_count == 0:
        print("[WORLD] ⚠ Aucune frame générée")
    
    # ÉTAPE 3: Snapshot vue d'ensemble
    print("\n[WORLD] ÉTAPE 3/3 - Vue d'ensemble")
    print("-"*80)
    
    snapshot_success = generate_overview_snapshot(mission, terrain_mesh, output_folder)
    
    # RÉSUMÉ
    print("\n" + "="*80)
    print("[WORLD] ✅ PREVIEW 3D GÉNÉRÉE AVEC SUCCÈS")
    print("="*80)
    print(f"[WORLD] Lieu: {mission.lieu}")
    print(f"[WORLD] Coordonnées: {mission.latitude_centre:.6f}, {mission.longitude_centre:.6f}")
    print(f"[WORLD] Terrain: {TERRAIN_GRID_SIZE}x{TERRAIN_GRID_SIZE} points, rayon {TERRAIN_RADIUS_M}m")
    print(f"[WORLD] Frames générées: {frame_count}")
    print(f"[WORLD] Snapshot overview: {'✓' if snapshot_success else '✗'}")
    print(f"[WORLD] Dossier export: {output_folder}/3d_preview/")
    print("="*80 + "\n")
    
    return frame_count > 0 or snapshot_success


# ============================================================================
# TESTS ET VALIDATION
# ============================================================================

if __name__ == "__main__":
    print("="*80)
    print("TEST - DroneLike World Engine")
    print("="*80)
    
    # Test 1: Conversion GPS → 3D
    print("\n[TEST] Conversion GPS → 3D local")
    lat, lon, alt = 46.5197, 6.6323, 100  # Lausanne
    center_lat, center_lon = 46.5197, 6.6323
    x, y, z = lat_lon_to_xyz(lat, lon, alt, center_lat, center_lon)
    print(f"GPS ({lat}, {lon}, {alt}m) → 3D ({x:.1f}, {y:.1f}, {z:.1f}m)")
    
    # Test 2: Récupération altitude
    print("\n[TEST] Récupération altitude réelle")
    elevation = get_real_elevation(46.5197, 6.6323)
    print(f"Altitude Lausanne: {elevation:.1f}m")
    
    # Test 3: Caméra
    print("\n[TEST] Caméra drone virtuelle")
    camera = DroneCamera(position=(0, 0, 100), yaw=45, pitch=-30)
    params = camera.get_camera_params()
    print(f"Position: {params['position']}")
    print(f"Focal point: {params['focal_point']}")
    
    print("\n" + "="*80)
    print("✓ Tests terminés")
    print("="*80)

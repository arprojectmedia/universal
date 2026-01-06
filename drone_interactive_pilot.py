"""
DroneLike Interactive Pilot - PHASE 5 + 6 + 7
Mode pilotage interactif AVANCÉ du drone virtuel pour MODE PRESTIGE.

PHASE 5 (base):
- Contrôle clavier basique (z/s/q/d/a/e/j/l/i/k/x)
- Déplacements et orientation caméra
- Génération frames PNG

PHASE 6 (avancé):
- Mode FPS Drone (caméra attachée au drone)
- Mode Vue Libre (caméra détachée, contrôle indépendant)
- Vitesse variable (SHIFT accéléré, CTRL ralenti)
- Rotation fluide (R/F pour yaw drone)
- Déplacements caméra libre (flèches, PageUp/Down)
- Mini-carte GPS live (PNG avec position drone/caméra)
- Interpolation mouvement (lissage)
- Trajectoire cumulée (trail visuel)

PHASE 7 (preview live):
- Mini-interface prévisualisation en direct
- Fenêtre matplotlib mise à jour en temps réel
- Pas besoin d'ouvrir PNG manuellement
- Activation via flag ENABLE_DRONE_LIVE_PREVIEW

Architecture:
- DroneState: position/orientation drone
- CameraState: position/orientation caméra libre
- CameraMode: FPS (suit drone) / FREE (indépendante)
- Smoothing: interpolation simple pour fluidité
- Minimap: génération PNG avec markers
- LivePreview: fenêtre temps réel (optionnelle)

IMPORTANT: Module isolé - UNIQUEMENT pour MODE PRESTIGE.
"""

import os
import math
from typing import Tuple, List, Optional
from dataclasses import dataclass, field
from enum import Enum

# Import des structures existantes
try:
    from drone_virtual_engine import MissionDroneVirtuelle, Waypoint
    MISSION_TYPE_AVAILABLE = True
except ImportError:
    print("[INTERACTIF] ⚠ drone_virtual_engine non disponible")
    MissionDroneVirtuelle = None
    Waypoint = None
    MISSION_TYPE_AVAILABLE = False

try:
    from drone_world_engine import (
        generate_terrain_mesh,
        lat_lon_to_xyz,
        xyz_to_lat_lon,
        PYVISTA_AVAILABLE
    )
    WORLD_ENGINE_AVAILABLE = True
    
    if PYVISTA_AVAILABLE:
        import pyvista as pv
except ImportError:
    print("[INTERACTIF] ⚠ drone_world_engine non disponible")
    WORLD_ENGINE_AVAILABLE = False
    PYVISTA_AVAILABLE = False

# Import PIL pour minimap
try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# PHASE 7: Import module live preview
try:
    from drone_live_preview import (
        init_live_preview_window,
        update_live_preview,
        close_live_preview,
        is_live_preview_available,
        safe_update_live_preview
    )
    LIVE_PREVIEW_AVAILABLE = True
except ImportError:
    print("[INTERACTIF] ⚠ drone_live_preview non disponible")
    LIVE_PREVIEW_AVAILABLE = False

# PHASE 8: Import module World Renderer 3D
try:
    from world_renderer_3d import (
        World3DScene,
        create_world3d_scene,
        is_world3d_available
    )
    WORLD3D_AVAILABLE = True
    print("[INTERACTIF] ✓ World Renderer 3D chargé (PHASE 8)")
except ImportError:
    print("[INTERACTIF] ⚠ World Renderer 3D non disponible")
    WORLD3D_AVAILABLE = False


# ============================================================================
# CONFIGURATION
# ============================================================================

# Paramètres déplacement drone (en mètres)
MOVE_FORWARD_M = 20  # Avancer/reculer
MOVE_LATERAL_M = 15  # Gauche/droite
MOVE_VERTICAL_M = 5  # Monter/descendre

# PHASE 6: Multiplicateurs vitesse
SPEED_FAST = 2.0  # SHIFT: vitesse x2
SPEED_SLOW = 0.5  # CTRL: vitesse x0.5
SPEED_NORMAL = 1.0  # Normal

# Paramètres orientation caméra (en degrés)
YAW_ROTATION_DEG = 15  # Rotation horizontale
PITCH_ROTATION_DEG = 10  # Inclinaison verticale
ROLL_ROTATION_DEG = 5  # Inclinaison latérale (PHASE 6)

# PHASE 6: Rotation drone continue
YAW_DRONE_ROTATION_DEG = 15  # R/F: rotation yaw drone

# PHASE 6: Déplacement caméra libre
CAMERA_MOVE_M = 10  # Flèches: déplacement caméra libre
CAMERA_VERTICAL_M = 5  # PageUp/Down: altitude caméra

# Limites sécurité
MIN_ALTITUDE_M = 5  # Altitude minimale (sécurité)
MAX_ALTITUDE_M = 300  # Altitude maximale (limite réglementaire)

# Paramètres rendu
RENDER_WIDTH = 1920
RENDER_HEIGHT = 1080

# PHASE 6: Paramètres minimap
MINIMAP_WIDTH = 400
MINIMAP_HEIGHT = 400
MINIMAP_SCALE_M = 500  # Rayon visible (mètres)

# PHASE 6: Paramètres interpolation
SMOOTHING_FACTOR = 0.3  # Facteur lissage (0 = aucun, 1 = complet)

# PHASE 7: ACTIVATION LIVE PREVIEW
# True = Fenêtre matplotlib en temps réel
# False = Export PNG seulement (comportement original)
ENABLE_DRONE_LIVE_PREVIEW = True

# PHASE 6: Paramètres minimap
MINIMAP_WIDTH = 400
MINIMAP_HEIGHT = 400
MINIMAP_SCALE_M = 500  # Rayon visible (mètres)

# PHASE 6: Paramètres interpolation
SMOOTHING_FACTOR = 0.3  # Facteur lissage (0 = aucun, 1 = complet)


# ============================================================================
# ÉNUMÉRATION MODE CAMÉRA - PHASE 6
# ============================================================================

class CameraMode(Enum):
    """Mode caméra: FPS (suit drone) ou FREE (indépendante)."""
    FPS = "fps"  # Caméra attachée au drone
    FREE = "free"  # Caméra libre (détachée)


# ============================================================================
# ÉTAT DRONE INTERACTIF
# ============================================================================

@dataclass
class DroneState:
    """
    État courant du drone virtuel en mode pilotage interactif.
    """
    # Position GPS
    latitude: float
    longitude: float
    altitude_m: float
    
    # Orientation caméra (PHASE 5 + 6)
    yaw_deg: float  # Rotation horizontale (0-360°)
    pitch_deg: float  # Inclinaison verticale (-90° à +90°)
    roll_deg: float = 0.0  # Inclinaison latérale
    
    # Position locale 3D (calculée)
    x_m: float = 0.0
    y_m: float = 0.0
    z_m: float = 0.0
    
    # Référentiel central
    center_lat: float = 0.0
    center_lon: float = 0.0
    
    # PHASE 6: Vitesse actuelle
    current_speed_multiplier: float = SPEED_NORMAL
    
    # PHASE 6: Trajectoire (historique positions)
    trajectory: List[Tuple[float, float, float]] = field(default_factory=list)
    
    def update_local_coords(self):
        """Met à jour les coordonnées locales 3D depuis GPS."""
        if WORLD_ENGINE_AVAILABLE:
            self.x_m, self.y_m, self.z_m = lat_lon_to_xyz(
                self.latitude, self.longitude, self.altitude_m,
                self.center_lat, self.center_lon
            )
    
    def update_gps_coords(self):
        """Met à jour les coordonnées GPS depuis position locale."""
        if WORLD_ENGINE_AVAILABLE:
            self.latitude, self.longitude, self.altitude_m = xyz_to_lat_lon(
                self.x_m, self.y_m, self.z_m,
                self.center_lat, self.center_lon
            )
    
    def add_trajectory_point(self):
        """Ajoute position actuelle à la trajectoire (PHASE 6)."""
        self.trajectory.append((self.x_m, self.y_m, self.z_m))
        # Limite historique à 200 points (optimisation mémoire)
        if len(self.trajectory) > 200:
            self.trajectory.pop(0)


# ============================================================================
# ÉTAT CAMÉRA LIBRE - PHASE 6
# ============================================================================

@dataclass
class CameraState:
    """
    État caméra libre (détachée du drone) - PHASE 6.
    """
    # Position 3D locale
    x_m: float = 0.0
    y_m: float = 0.0
    z_m: float = 50.0  # Altitude par défaut
    
    # Orientation
    yaw_deg: float = 0.0  # Rotation horizontale
    pitch_deg: float = -30.0  # Inclinaison
    roll_deg: float = 0.0  # Inclinaison latérale
    
    # Vitesse déplacement
    speed_multiplier: float = SPEED_NORMAL
    
    def apply_smoothing(self, target_x: float, target_y: float, target_z: float):
        """
        Applique interpolation pour mouvement fluide (PHASE 6).
        
        Args:
            target_x, target_y, target_z: Position cible
        """
        self.x_m += (target_x - self.x_m) * SMOOTHING_FACTOR
        self.y_m += (target_y - self.y_m) * SMOOTHING_FACTOR
        self.z_m += (target_z - self.z_m) * SMOOTHING_FACTOR


# ============================================================================
# COMMANDES PILOTAGE - PHASE 5 + 6
# ============================================================================

def process_command(command: str, drone_state: DroneState, camera_state: CameraState, 
                   camera_mode: CameraMode) -> Tuple[bool, CameraMode]:
    """
    Traite une commande de pilotage et met à jour l'état du drone/caméra.
    
    PHASE 5 commands (drone):
        z/s: avancer/reculer
        q/d: latéral gauche/droite
        a/e: monter/descendre
        j/l: yaw gauche/droite
        i/k: pitch bas/haut
        x: quitter
    
    PHASE 6 commands (enrichi):
        shift+cmd: vitesse rapide (x2)
        ctrl+cmd: vitesse lente (x0.5)
        r/f: rotation yaw drone
        up/down/left/right: déplacement caméra libre
        pageup/pagedown: altitude caméra libre
        c: basculer FPS ↔ Vue Libre
    
    Args:
        command: Commande clavier
        drone_state: État courant du drone
        camera_state: État caméra libre
        camera_mode: Mode caméra actuel (FPS/FREE)
    
    Returns:
        Tuple[bool, CameraMode]: (continue_loop, nouveau_mode_camera)
    """
    command = command.strip().lower()
    
    # Commande quitter
    if command in ['x', 'quit', 'exit']:
        print("[INTERACTIF] Commande: quitter le mode pilotage")
        return False, camera_mode
    
    # PHASE 6: Basculer mode caméra
    if command == 'c':
        new_mode = CameraMode.FREE if camera_mode == CameraMode.FPS else CameraMode.FPS
        mode_name = "Vue Libre" if new_mode == CameraMode.FREE else "FPS Drone"
        print(f"[INTERACTIF] Basculement caméra → {mode_name}")
        if new_mode == CameraMode.FPS:
            print("[FPS] Mode FPS activé - Caméra suit le drone")
        else:
            print("[FREECAM] Mode caméra libre activé - Contrôle indépendant")
        return True, new_mode
    
    # PHASE 9: Toggle bâtiments 3D
    if command == 'b':
        print("[INTERACTIF] PHASE 9: Toggle affichage bâtiments 3D")
        # Note: gestion via world3d_scene.toggle_buildings() dans la boucle principale
        return True, camera_mode
    
    # PHASE 10: Toggle texture carte
    if command == 't':
        print("[INTERACTIF] PHASE 10: Toggle texture carte réelle")
        # Note: gestion via world3d_scene.toggle_map_texture() dans la boucle principale
        return True, camera_mode
    
    # PHASE 6: Détection modificateurs vitesse
    speed_multiplier = SPEED_NORMAL
    base_command = command
    
    if command.startswith('shift+'):
        speed_multiplier = SPEED_FAST
        base_command = command.replace('shift+', '')
        print("[INTERACTIF] Vitesse augmentée (x2)")
    elif command.startswith('ctrl+'):
        speed_multiplier = SPEED_SLOW
        base_command = command.replace('ctrl+', '')
        print("[INTERACTIF] Vitesse réduite (x0.5)")
    
    drone_state.current_speed_multiplier = speed_multiplier
    
    # Sauvegarde position avant modification
    old_lat, old_lon, old_alt = drone_state.latitude, drone_state.longitude, drone_state.altitude_m
    old_yaw, old_pitch = drone_state.yaw_deg, drone_state.pitch_deg
    
    # Calcul direction forward/backward basé sur yaw
    yaw_rad = math.radians(drone_state.yaw_deg)
    forward_x = math.sin(yaw_rad)
    forward_y = math.cos(yaw_rad)
    
    # ========================================================================
    # COMMANDES DRONE (PHASE 5 + 6)
    # ========================================================================
    
    if base_command == 'z':  # Avancer
        print("[INTERACTIF] Commande: avancer")
        distance = MOVE_FORWARD_M * speed_multiplier
        drone_state.x_m += forward_x * distance
        drone_state.y_m += forward_y * distance
        drone_state.update_gps_coords()
        drone_state.add_trajectory_point()
        
    elif base_command == 's':  # Reculer
        print("[INTERACTIF] Commande: reculer")
        distance = MOVE_FORWARD_M * speed_multiplier
        drone_state.x_m -= forward_x * distance
        drone_state.y_m -= forward_y * distance
        drone_state.update_gps_coords()
        drone_state.add_trajectory_point()
        
    elif base_command == 'q':  # Gauche (latéral)
        print("[INTERACTIF] Commande: déplacement latéral gauche")
        distance = MOVE_LATERAL_M * speed_multiplier
        drone_state.x_m -= forward_y * distance
        drone_state.y_m += forward_x * distance
        drone_state.update_gps_coords()
        drone_state.add_trajectory_point()
        
    elif base_command == 'd':  # Droite (latéral)
        print("[INTERACTIF] Commande: déplacement latéral droit")
        distance = MOVE_LATERAL_M * speed_multiplier
        drone_state.x_m += forward_y * distance
        drone_state.y_m -= forward_x * distance
        drone_state.update_gps_coords()
        drone_state.add_trajectory_point()
        
    elif base_command == 'a':  # Monter
        print("[INTERACTIF] Commande: monter")
        distance = MOVE_VERTICAL_M * speed_multiplier
        drone_state.altitude_m += distance
        if drone_state.altitude_m > MAX_ALTITUDE_M:
            drone_state.altitude_m = MAX_ALTITUDE_M
            print(f"[INTERACTIF] ⚠ Altitude max atteinte ({MAX_ALTITUDE_M}m)")
        drone_state.z_m = drone_state.altitude_m
        drone_state.add_trajectory_point()
        
    elif base_command == 'e':  # Descendre
        print("[INTERACTIF] Commande: descendre")
        distance = MOVE_VERTICAL_M * speed_multiplier
        drone_state.altitude_m -= distance
        if drone_state.altitude_m < MIN_ALTITUDE_M:
            drone_state.altitude_m = MIN_ALTITUDE_M
            print(f"[INTERACTIF] ⚠ Altitude min atteinte ({MIN_ALTITUDE_M}m)")
        drone_state.z_m = drone_state.altitude_m
        drone_state.add_trajectory_point()
        
    # PHASE 6: Rotation yaw drone (R/F)
    elif base_command == 'r':  # Rotation horaire
        print("[INTERACTIF] Commande: rotation drone sens horaire")
        drone_state.yaw_deg += YAW_DRONE_ROTATION_DEG
        if drone_state.yaw_deg >= 360:
            drone_state.yaw_deg -= 360
            
    elif base_command == 'f':  # Rotation anti-horaire
        print("[INTERACTIF] Commande: rotation drone sens anti-horaire")
        drone_state.yaw_deg -= YAW_DRONE_ROTATION_DEG
        if drone_state.yaw_deg < 0:
            drone_state.yaw_deg += 360
    
    # Orientation caméra drone (PHASE 5)
    elif base_command == 'j':  # Yaw gauche
        print("[INTERACTIF] Commande: rotation caméra gauche")
        drone_state.yaw_deg -= YAW_ROTATION_DEG
        if drone_state.yaw_deg < 0:
            drone_state.yaw_deg += 360
            
    elif base_command == 'l':  # Yaw droite
        print("[INTERACTIF] Commande: rotation caméra droite")
        drone_state.yaw_deg += YAW_ROTATION_DEG
        if drone_state.yaw_deg >= 360:
            drone_state.yaw_deg -= 360
            
    elif base_command == 'i':  # Pitch bas
        print("[INTERACTIF] Commande: incliner caméra vers le bas")
        drone_state.pitch_deg -= PITCH_ROTATION_DEG
        if drone_state.pitch_deg < -90:
            drone_state.pitch_deg = -90
            
    elif base_command == 'k':  # Pitch haut
        print("[INTERACTIF] Commande: incliner caméra vers le haut")
        drone_state.pitch_deg += PITCH_ROTATION_DEG
        if drone_state.pitch_deg > 90:
            drone_state.pitch_deg = 90
    
    # ========================================================================
    # COMMANDES CAMÉRA LIBRE (PHASE 6)
    # ========================================================================
    
    elif base_command in ['up', 'arrow_up', 'arrowup']:  # Flèche haut
        if camera_mode == CameraMode.FREE:
            print("[FREECAM] Commande: caméra avancer")
            cam_yaw_rad = math.radians(camera_state.yaw_deg)
            distance = CAMERA_MOVE_M * speed_multiplier
            target_x = camera_state.x_m + math.sin(cam_yaw_rad) * distance
            target_y = camera_state.y_m + math.cos(cam_yaw_rad) * distance
            camera_state.apply_smoothing(target_x, target_y, camera_state.z_m)
        else:
            print("[INTERACTIF] ⚠ Commande caméra libre ignorée (mode FPS actif)")
            
    elif base_command in ['down', 'arrow_down', 'arrowdown']:  # Flèche bas
        if camera_mode == CameraMode.FREE:
            print("[FREECAM] Commande: caméra reculer")
            cam_yaw_rad = math.radians(camera_state.yaw_deg)
            distance = CAMERA_MOVE_M * speed_multiplier
            target_x = camera_state.x_m - math.sin(cam_yaw_rad) * distance
            target_y = camera_state.y_m - math.cos(cam_yaw_rad) * distance
            camera_state.apply_smoothing(target_x, target_y, camera_state.z_m)
        else:
            print("[INTERACTIF] ⚠ Commande caméra libre ignorée (mode FPS actif)")
            
    elif base_command in ['left', 'arrow_left', 'arrowleft']:  # Flèche gauche
        if camera_mode == CameraMode.FREE:
            print("[FREECAM] Commande: caméra latéral gauche")
            cam_yaw_rad = math.radians(camera_state.yaw_deg)
            distance = CAMERA_MOVE_M * speed_multiplier
            target_x = camera_state.x_m - math.cos(cam_yaw_rad) * distance
            target_y = camera_state.y_m + math.sin(cam_yaw_rad) * distance
            camera_state.apply_smoothing(target_x, target_y, camera_state.z_m)
        else:
            print("[INTERACTIF] ⚠ Commande caméra libre ignorée (mode FPS actif)")
            
    elif base_command in ['right', 'arrow_right', 'arrowright']:  # Flèche droite
        if camera_mode == CameraMode.FREE:
            print("[FREECAM] Commande: caméra latéral droit")
            cam_yaw_rad = math.radians(camera_state.yaw_deg)
            distance = CAMERA_MOVE_M * speed_multiplier
            target_x = camera_state.x_m + math.cos(cam_yaw_rad) * distance
            target_y = camera_state.y_m - math.sin(cam_yaw_rad) * distance
            camera_state.apply_smoothing(target_x, target_y, camera_state.z_m)
        else:
            print("[INTERACTIF] ⚠ Commande caméra libre ignorée (mode FPS actif)")
            
    elif base_command in ['pageup', 'page_up']:  # PageUp
        if camera_mode == CameraMode.FREE:
            print("[FREECAM] Commande: caméra monter")
            distance = CAMERA_VERTICAL_M * speed_multiplier
            target_z = camera_state.z_m + distance
            if target_z > MAX_ALTITUDE_M:
                target_z = MAX_ALTITUDE_M
            camera_state.apply_smoothing(camera_state.x_m, camera_state.y_m, target_z)
        else:
            print("[INTERACTIF] ⚠ Commande caméra libre ignorée (mode FPS actif)")
            
    elif base_command in ['pagedown', 'page_down']:  # PageDown
        if camera_mode == CameraMode.FREE:
            print("[FREECAM] Commande: caméra descendre")
            distance = CAMERA_VERTICAL_M * speed_multiplier
            target_z = camera_state.z_m - distance
            if target_z < MIN_ALTITUDE_M:
                target_z = MIN_ALTITUDE_M
            camera_state.apply_smoothing(camera_state.x_m, camera_state.y_m, target_z)
        else:
            print("[INTERACTIF] ⚠ Commande caméra libre ignorée (mode FPS actif)")
    
    else:
        print(f"[INTERACTIF] ⚠ Commande inconnue: {command}")
        return True, camera_mode
    
    # Affichage changements drone
    if (old_lat != drone_state.latitude or old_lon != drone_state.longitude or 
        old_alt != drone_state.altitude_m):
        print(f"[INTERACTIF] Nouvelle position: lat={drone_state.latitude:.6f}, "
              f"lon={drone_state.longitude:.6f}, alt={drone_state.altitude_m:.1f}m")
    
    if old_yaw != drone_state.yaw_deg or old_pitch != drone_state.pitch_deg:
        print(f"[INTERACTIF] Nouvelle orientation: yaw={drone_state.yaw_deg:.1f}°, "
              f"pitch={drone_state.pitch_deg:.1f}°")
    
    return True, camera_mode


# ============================================================================
# GÉNÉRATION MINIMAP GPS - PHASE 6
# ============================================================================

def generate_minimap(drone_state: DroneState, camera_state: CameraState, 
                    camera_mode: CameraMode, output_path: str) -> bool:
    """
    Génère mini-carte GPS avec position drone et caméra (PHASE 6).
    
    Args:
        drone_state: État drone
        camera_state: État caméra libre
        camera_mode: Mode caméra (FPS/FREE)
        output_path: Chemin PNG output
    
    Returns:
        bool: Succès génération
    """
    if not PIL_AVAILABLE:
        return False
    
    try:
        # Création image
        img = Image.new('RGB', (MINIMAP_WIDTH, MINIMAP_HEIGHT), color='#1a1a1a')
        draw = ImageDraw.Draw(img)
        
        # Grille fond
        grid_spacing = MINIMAP_WIDTH // 10
        for i in range(0, MINIMAP_WIDTH, grid_spacing):
            draw.line([(i, 0), (i, MINIMAP_HEIGHT)], fill='#333333', width=1)
            draw.line([(0, i), (MINIMAP_WIDTH, i)], fill='#333333', width=1)
        
        # Centre de la carte
        center_x = MINIMAP_WIDTH // 2
        center_y = MINIMAP_HEIGHT // 2
        
        # Échelle: MINIMAP_SCALE_M mètres = rayon carte
        scale = (MINIMAP_WIDTH // 2) / MINIMAP_SCALE_M
        
        # Position drone sur carte
        drone_map_x = center_x + int(drone_state.x_m * scale)
        drone_map_y = center_y - int(drone_state.y_m * scale)  # Y inversé
        
        # Trajectoire drone (trail)
        if len(drone_state.trajectory) > 1:
            trail_points = []
            for x, y, _ in drone_state.trajectory[-50:]:  # Derniers 50 points
                map_x = center_x + int(x * scale)
                map_y = center_y - int(y * scale)
                trail_points.append((map_x, map_y))
            if len(trail_points) > 1:
                draw.line(trail_points, fill='#ff6b35', width=2)
        
        # Marker drone (cercle rouge + flèche orientation)
        drone_radius = 8
        draw.ellipse([drone_map_x - drone_radius, drone_map_y - drone_radius,
                     drone_map_x + drone_radius, drone_map_y + drone_radius],
                    fill='#ff0000', outline='#ffffff', width=2)
        
        # Flèche orientation drone
        yaw_rad = math.radians(drone_state.yaw_deg - 90)  # Ajustement angle
        arrow_len = 15
        arrow_x = drone_map_x + int(math.cos(yaw_rad) * arrow_len)
        arrow_y = drone_map_y + int(math.sin(yaw_rad) * arrow_len)
        draw.line([(drone_map_x, drone_map_y), (arrow_x, arrow_y)], 
                 fill='#ffffff', width=3)
        
        # Caméra libre (si mode FREE)
        if camera_mode == CameraMode.FREE:
            cam_map_x = center_x + int(camera_state.x_m * scale)
            cam_map_y = center_y - int(camera_state.y_m * scale)
            cam_radius = 6
            draw.ellipse([cam_map_x - cam_radius, cam_map_y - cam_radius,
                         cam_map_x + cam_radius, cam_map_y + cam_radius],
                        fill='#00aaff', outline='#ffffff', width=2)
            
            # Ligne drone → caméra
            draw.line([(drone_map_x, drone_map_y), (cam_map_x, cam_map_y)],
                     fill='#00aaff', width=1, dash=(5, 3))
        
        # Textes info
        try:
            font = ImageFont.truetype("arial.ttf", 12)
        except:
            font = ImageFont.load_default()
        
        # Mode caméra
        mode_text = "MODE: FPS DRONE" if camera_mode == CameraMode.FPS else "MODE: VUE LIBRE"
        draw.text((10, 10), mode_text, fill='#00ff00', font=font)
        
        # Coordonnées GPS
        gps_text = f"GPS: {drone_state.latitude:.5f}, {drone_state.longitude:.5f}"
        draw.text((10, 30), gps_text, fill='#ffffff', font=font)
        
        # Altitude
        alt_text = f"ALT: {drone_state.altitude_m:.1f}m"
        draw.text((10, 50), alt_text, fill='#ffaa00', font=font)
        
        # Vitesse
        speed_text = f"SPEED: x{drone_state.current_speed_multiplier:.1f}"
        draw.text((10, 70), speed_text, fill='#ff00ff', font=font)
        
        # Échelle
        scale_text = f"Échelle: {MINIMAP_SCALE_M}m"
        draw.text((10, MINIMAP_HEIGHT - 25), scale_text, fill='#888888', font=font)
        
        # Légende
        legend_y = MINIMAP_HEIGHT - 60
        draw.ellipse([10, legend_y, 18, legend_y + 8], fill='#ff0000')
        draw.text((25, legend_y - 2), "Drone", fill='#ffffff', font=font)
        
        if camera_mode == CameraMode.FREE:
            draw.ellipse([10, legend_y + 15, 18, legend_y + 23], fill='#00aaff')
            draw.text((25, legend_y + 13), "Caméra", fill='#ffffff', font=font)
        
        # Sauvegarde
        img.save(output_path)
        print(f"[MAP] Minimap mise à jour: {os.path.basename(output_path)}")
        return True
        
    except Exception as e:
        print(f"[MAP][ERR] Erreur génération minimap: {e}")
        return False


# ============================================================================
# GÉNÉRATION FRAME INTERACTIVE - PHASE 5 + 6
# ============================================================================

def generate_interactive_frame(drone_state: DroneState, camera_state: CameraState,
                               camera_mode: CameraMode, terrain_mesh,
                               output_path: str, frame_number: int,
                               world3d_scene=None) -> bool:
    """
    Génère une frame 3D représentant la position actuelle du drone/caméra.
    
    PHASE 6 améliorations:
    - Support mode FPS et Vue Libre
    - Affichage trajectoire drone (trail)
    - Markers drone + caméra
    - Meilleure visualisation orientation
    
    PHASE 8 améliorations:
    - Support World Renderer 3D (monde réel photoréaliste)
    - Fallback automatique vers rendu classique si World3D absent
    
    Args:
        drone_state: État courant du drone
        camera_state: État caméra libre
        camera_mode: Mode caméra (FPS/FREE)
        terrain_mesh: Mesh PyVista du terrain (peut être None si world3d_scene fourni)
        output_path: Chemin output frame PNG
        frame_number: Numéro frame pour logs
        world3d_scene: World3DScene optionnel (PHASE 8)
    
    Returns:
        bool: Succès génération
    """
    # PHASE 8: Utiliser World3D si disponible
    if world3d_scene is not None and world3d_scene.available:
        try:
            # Mise à jour position drone dans scène 3D
            world3d_scene.update_drone_position(
                drone_state.x_m,
                drone_state.y_m,
                drone_state.z_m,
                drone_state.yaw_deg
            )
            
            # Mise à jour caméra selon mode
            if camera_mode == CameraMode.FREE:
                # Mode Vue Libre: utiliser position caméra indépendante
                focal_x = drone_state.x_m
                focal_y = drone_state.y_m
                focal_z = drone_state.z_m
                
                world3d_scene.update_free_camera(
                    camera_state.x_m, camera_state.y_m, camera_state.z_m,
                    focal_x, focal_y, focal_z
                )
            # Sinon mode FPS: update_drone_position() gère automatiquement la caméra
            
            # Rendu frame
            success = world3d_scene.render_frame(output_path)
            
            if success:
                return True
            else:
                print(f"[WORLD3D] ⚠ Échec rendu frame {frame_number}, fallback mode classique")
                # Continue vers fallback
        
        except Exception as e:
            print(f"[WORLD3D] ⚠ Erreur rendu frame {frame_number}: {e}")
            # Continue vers fallback
    
    # FALLBACK: Rendu classique PyVista
    if not PYVISTA_AVAILABLE or terrain_mesh is None:
        print(f"[INTERACTIF] ⚠ Impossible de générer frame {frame_number} (PyVista requis)")
        return False
    
    try:
        # Création plotter off-screen
        plotter = pv.Plotter(off_screen=True, window_size=[RENDER_WIDTH, RENDER_HEIGHT])
        
        # Ajout terrain
        plotter.add_mesh(terrain_mesh, color='tan', show_edges=False, opacity=0.9)
        
        # Ajout marker drone (sphère rouge)
        drone_position = [drone_state.x_m, drone_state.y_m, drone_state.z_m]
        drone_sphere = pv.Sphere(radius=5, center=drone_position)
        plotter.add_mesh(drone_sphere, color='red', opacity=0.9)
        
        # PHASE 6: Trajectoire drone (polyline)
        if len(drone_state.trajectory) > 1:
            trail_points = drone_state.trajectory[-100:]  # Derniers 100 points
            if len(trail_points) > 1:
                trail_polyline = pv.lines_from_points(trail_points)
                plotter.add_mesh(trail_polyline, color='orange', line_width=3, opacity=0.6)
        
        # PHASE 6: Marker caméra libre (sphère bleue)
        if camera_mode == CameraMode.FREE:
            camera_position = [camera_state.x_m, camera_state.y_m, camera_state.z_m]
            camera_sphere = pv.Sphere(radius=3, center=camera_position)
            plotter.add_mesh(camera_sphere, color='blue', opacity=0.8)
        
        # Configuration caméra selon mode
        camera_distance = 100  # Distance caméra au point focal (mètres)
        
        if camera_mode == CameraMode.FPS:
            # Mode FPS: caméra suit drone
            yaw_rad = math.radians(drone_state.yaw_deg + 180)  # Vue arrière
            pitch_rad = math.radians(drone_state.pitch_deg)
            
            cam_x = drone_state.x_m + camera_distance * math.sin(yaw_rad) * math.cos(pitch_rad)
            cam_y = drone_state.y_m + camera_distance * math.cos(yaw_rad) * math.cos(pitch_rad)
            cam_z = drone_state.z_m + camera_distance * math.sin(pitch_rad)
            
            focal_point = drone_position
            
        else:  # CameraMode.FREE
            # Mode Vue Libre: caméra indépendante pointe vers drone
            focal_point = drone_position
            
            # Position caméra = position libre
            cam_x = camera_state.x_m
            cam_y = camera_state.y_m
            cam_z = camera_state.z_m
        
        plotter.camera_position = [
            (cam_x, cam_y, cam_z),  # Position caméra
            focal_point,  # Point focal
            (0, 0, 1)  # Vecteur up
        ]
        
        # Sauvegarde frame
        plotter.screenshot(output_path)
        plotter.close()
        
        mode_str = "FPS" if camera_mode == CameraMode.FPS else "FREE"
        print(f"[INTERACTIF] ✓ Frame {frame_number} créée ({mode_str}): {os.path.basename(output_path)}")
        return True
        
    except Exception as e:
        print(f"[INTERACTIF] ⚠ Erreur génération frame {frame_number}: {e}")
        return False


# ============================================================================
# FONCTION PRINCIPALE - MODE PILOTAGE INTERACTIF
# ============================================================================

def run_prestige_drone_interactif(mission, output_folder: str, 
                                 initial_camera_mode: str = "fps") -> bool:
    """
    Lance le mode pilotage interactif AVANCÉ du drone virtuel (PHASE 5 + 6).
    
    PHASE 5 - Contrôle basique:
    - z/s: avancer/reculer
    - q/d: gauche/droite (latéral)
    - a/e: monter/descendre
    - j/l: yaw gauche/droite
    - i/k: pitch bas/haut
    
    PHASE 6 - Contrôle avancé:
    - shift+cmd: vitesse rapide (x2)
    - ctrl+cmd: vitesse lente (x0.5)
    - r/f: rotation yaw drone
    - up/down/left/right: déplacement caméra libre
    - pageup/pagedown: altitude caméra libre
    - c: basculer FPS ↔ Vue Libre
    - x: quitter
    
    PHASE 6 - Exports:
    - Frames PNG (interactive/)
    - Minimap GPS live (minimap.png)
    - Trajectoire drone (trail visuel)
    
    Args:
        mission: MissionDroneVirtuelle (point de départ)
        output_folder: Dossier racine export
        initial_camera_mode: Mode caméra initial ("fps" ou "free")
    
    Returns:
        bool: Succès du mode interactif
    """
    try:
        print("\n" + "=" * 80)
        print("[INTERACTIF] MODE PILOTAGE DRONE VIRTUEL AVANCÉ (PHASE 6)")
        print("=" * 80)
        
        # Vérifications
        if not MISSION_TYPE_AVAILABLE:
            print("[INTERACTIF] ⚠ Mission drone non disponible")
            return False
        
        if not WORLD_ENGINE_AVAILABLE:
            print("[INTERACTIF] ⚠ World Engine requis pour mode interactif")
            return False
        
        if not PYVISTA_AVAILABLE:
            print("[INTERACTIF] ⚠ PyVista requis pour génération frames 3D")
            return False
        
        # Création dossier frames interactives
        interactive_folder = os.path.join(output_folder, "interactive")
        os.makedirs(interactive_folder, exist_ok=True)
        
        # PHASE 6: Initialisation mode caméra
        camera_mode = CameraMode.FPS if initial_camera_mode.lower() == "fps" else CameraMode.FREE
        mode_name = "FPS Drone" if camera_mode == CameraMode.FPS else "Vue Libre"
        print(f"[INTERACTIF] Mode caméra initial: {mode_name}")
        
        # Initialisation état drone depuis mission
        print("[INTERACTIF] Initialisation position drone...")
        
        # Position initiale: centre mission + altitude par défaut
        drone_state = DroneState(
            latitude=mission.latitude_centre,
            longitude=mission.longitude_centre,
            altitude_m=50.0,  # Altitude départ 50m
            yaw_deg=0.0,  # Nord
            pitch_deg=-30.0,  # Vue légèrement vers le bas
            center_lat=mission.latitude_centre,
            center_lon=mission.longitude_centre
        )
        
        drone_state.update_local_coords()
        drone_state.add_trajectory_point()  # Premier point trajectoire
        
        # PHASE 6: Initialisation caméra libre
        camera_state = CameraState(
            x_m=drone_state.x_m,
            y_m=drone_state.y_m,
            z_m=drone_state.z_m + 20.0,  # 20m au-dessus du drone
            yaw_deg=drone_state.yaw_deg,
            pitch_deg=drone_state.pitch_deg
        )
        
        print(f"[INTERACTIF] Position initiale:")
        print(f"  - Lat: {drone_state.latitude:.6f}")
        print(f"  - Lon: {drone_state.longitude:.6f}")
        print(f"  - Alt: {drone_state.altitude_m:.1f}m")
        print(f"  - Orientation: yaw={drone_state.yaw_deg:.1f}°, pitch={drone_state.pitch_deg:.1f}°")
        
        # Génération terrain 3D
        print("[INTERACTIF] Génération terrain 3D...")
        
        # PHASE 8: Tentative utilisation World Renderer 3D (rendu monde réel)
        world3d_scene = None
        use_world3d = False
        terrain_mesh = None
        
        if WORLD3D_AVAILABLE and is_world3d_available():
            print("[INTERACTIF] PHASE 8: Initialisation World Renderer 3D...")
            print(f"[WORLD3D] Position: Lat {mission.latitude_centre:.6f}, Lon {mission.longitude_centre:.6f}")
            print(f"[WORLD3D] Altitude initiale drone: {drone_state.altitude_m:.1f}m")
            try:
                world3d_scene = create_world3d_scene(
                    center_lat=mission.latitude_centre,
                    center_lon=mission.longitude_centre,
                    initial_altitude=drone_state.altitude_m,
                    hdr_weather="urban",  # Météo HDR activée par défaut en MODE PRESTIGE
                    hdr_weather_intensity=1.0
                )
                
                if world3d_scene and world3d_scene.available:
                    use_world3d = True
                    print("[WORLD3D] ✓ Rendu monde réel 3D activé avec succès")
                    print("[WORLD3D] - Terrain photoréaliste chargé")
                    print("[WORLD3D] - Drone 3D intégré dans l'environnement")
                    print("[WORLD3D] - Caméra FPS/Libre opérationnelle")
                    if world3d_scene.map_texture is not None:
                        print("[WORLD3D] - Texture OpenMapTiles MODE PRESTIGE activée")
                    terrain_mesh = None  # Pas besoin du mesh basique
                else:
                    print("[WORLD3D] ⚠ Échec initialisation - world3d_scene.available=False")
                    if world3d_scene:
                        print("[WORLD3D][DEBUG] Scène créée mais available=False (vérifier PyVista/WorldEngine)")
                    else:
                        print("[WORLD3D][DEBUG] create_world3d_scene() a retourné None")
                    use_world3d = False
            except Exception as e:
                print(f"[WORLD3D][ERR] Erreur initialisation: {e}")
                import traceback
                traceback.print_exc()
                # NE PAS fallback - retry obligatoire
                print("[WORLD3D][ERR] World3D requis pour MODE PRESTIGE - impossible continuer")
                return False
        else:
            if not WORLD3D_AVAILABLE:
                print("[WORLD3D][ERR] Module world_renderer_3d non importé - requis pour MODE PRESTIGE")
                return False
            elif not is_world3d_available():
                print("[WORLD3D][ERR] Dépendances World3D manquantes (PyVista/SRTM) - requis pour MODE PRESTIGE")
                print("[WORLD3D][INFO] Installer: pip install pyvista srtm.py")
                return False
        
        print("[INTERACTIF] ✓ Terrain 3D SRTM chargé")
        
        # PHASE 7: Initialisation live preview (optionnel)
        live_preview_active = False
        if ENABLE_DRONE_LIVE_PREVIEW and LIVE_PREVIEW_AVAILABLE:
            try:
                mode_name = "FPS Drone" if camera_mode == CameraMode.FPS else "Vue Libre"
                title = f"DroneLike Live Preview - {mode_name}"
                live_preview_active = init_live_preview_window(title)
                if not live_preview_active:
                    print("[UI][WARN] Live preview non initialisée, continuant sans preview")
            except Exception as e:
                print(f"[UI][WARN] Erreur initialisation live preview: {e}")
                live_preview_active = False
        
        # Génération frame initiale
        frame_counter = 0
        frame_path = os.path.join(interactive_folder, f"frame_interactive_{frame_counter:03d}.png")
        generate_interactive_frame(drone_state, camera_state, camera_mode, 
                                  None, frame_path, frame_counter,
                                  world3d_scene=world3d_scene)
        
        # PHASE 7: Mise à jour live preview initiale
        if live_preview_active:
            try:
                safe_update_live_preview(frame_path, frame_counter)
            except Exception as e:
                print(f"[UI][WARN] Erreur mise à jour preview initiale: {e}")
        
        # PHASE 6: Génération minimap initiale
        minimap_path = os.path.join(interactive_folder, "minimap.png")
        if PIL_AVAILABLE:
            generate_minimap(drone_state, camera_state, camera_mode, minimap_path)
        
        # Affichage commandes
        print("\n" + "=" * 80)
        print("COMMANDES DISPONIBLES:")
        print("=" * 80)
        print("  DÉPLACEMENTS DRONE:")
        print("    z - Avancer (20m)")
        print("    s - Reculer (20m)")
        print("    q - Latéral gauche (15m)")
        print("    d - Latéral droit (15m)")
        print("    a - Monter (5m)")
        print("    e - Descendre (5m)")
        print()
        print("  ORIENTATION DRONE:")
        print("    r - Rotation drone sens horaire (15°)")
        print("    f - Rotation drone sens anti-horaire (15°)")
        print("    j - Rotation caméra gauche (15°)")
        print("    l - Rotation caméra droite (15°)")
        print("    i - Incliner caméra vers le bas (10°)")
        print("    k - Incliner caméra vers le haut (10°)")
        print()
        print("  VITESSE:")
        print("    shift+<cmd> - Vitesse rapide (x2)")
        print("    ctrl+<cmd>  - Vitesse lente (x0.5)")
        print()
        print("  CAMÉRA LIBRE (mode Vue Libre uniquement):")
        print("    up/down/left/right - Déplacer caméra")
        print("    pageup/pagedown    - Altitude caméra")
        print()
        print("  MODE CAMÉRA:")
        print("    c - Basculer FPS ↔ Vue Libre")
        print()
        print("  PHASE 9 - BÂTIMENTS 3D:")
        print("    b - Toggle affichage bâtiments 3D")
        print("    o - Toggle bâtiments OSM réels (si disponible)")
        print()
        print("  PHASE 10 - TEXTURE CARTE:")
        print("    t - Toggle texture carte réelle / terrain brut")
        print()
        print("  CONTRÔLE:")
        print("    x - Quitter le mode interactif")
        print("=" * 80 + "\n")
        
        # Boucle interactive
        print(f"[INTERACTIF] En attente de commandes (mode {mode_name}, tapez 'x' pour quitter)...\n")
        
        while True:
            try:
                # Lecture commande
                command = input("Commande > ").strip()
                
                if not command:
                    continue
                
                # PHASE 9: Traiter toggle bâtiments avant process_command
                if command.strip().lower() == 'b':
                    world3d_scene.toggle_buildings()
                    continue
                
                # PHASE OSM: Toggle bâtiments OSM (touche 'o')
                if command.strip().lower() == 'o':
                    print("[OSM] Toggle bâtiments OSM réels...")
                    world3d_scene.toggle_buildings()  # Même fonction, affichage différent
                    continue
                
                # PHASE 10: Traiter toggle texture OpenMapTiles
                if command.strip().lower() == 't':
                    world3d_scene.toggle_map_texture()
                    continue
                
                # Traitement commande
                continue_loop, camera_mode = process_command(
                    command, drone_state, camera_state, camera_mode
                )
                
                if not continue_loop:
                    # Commande quitter
                    break
                
                # Génération nouvelle frame
                frame_counter += 1
                frame_path = os.path.join(interactive_folder, 
                                         f"frame_interactive_{frame_counter:03d}.png")
                # World3D OBLIGATOIRE - use_world3d toujours True à ce stade
                generate_interactive_frame(drone_state, camera_state, camera_mode,
                                          None, frame_path, frame_counter,
                                          world3d_scene=world3d_scene)
                
                # PHASE 7: Mise à jour live preview
                if live_preview_active:
                    try:
                        safe_update_live_preview(frame_path, frame_counter)
                    except Exception as e:
                        # Absorber erreur silencieusement (déjà loggé)
                        pass
                
                # PHASE 6: Mise à jour minimap
                if PIL_AVAILABLE:
                    generate_minimap(drone_state, camera_state, camera_mode, minimap_path)
                
                print()  # Ligne vide pour lisibilité
                
            except KeyboardInterrupt:
                print("\n[INTERACTIF] Interruption clavier détectée")
                break
            except EOFError:
                print("\n[INTERACTIF] Fin d'entrée détectée")
                break
            except Exception as e:
                print(f"[INTERACTIF][ERR] Erreur traitement commande: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        # PHASE 7: Fermeture propre live preview
        if live_preview_active:
            try:
                close_live_preview()
            except Exception as e:
                print(f"[UI][WARN] Erreur fermeture preview: {e}")
        
        # PHASE 8: Fermeture propre World3D scene
        if use_world3d and world3d_scene is not None:
            try:
                world3d_scene.close()
                print("[WORLD3D] Scène 3D fermée proprement")
            except Exception as e:
                print(f"[WORLD3D][WARN] Erreur fermeture scène: {e}")
        
        # Résumé final
        print("\n" + "=" * 80)
        print("[INTERACTIF] MODE PILOTAGE TERMINÉ")
        print("=" * 80)
        print(f"[INTERACTIF] Frames générées: {frame_counter + 1}")
        print(f"[INTERACTIF] Dossier: {interactive_folder}")
        print(f"[INTERACTIF] Minimap: minimap.png")
        print(f"[INTERACTIF] Trajectoire: {len(drone_state.trajectory)} points")
        print(f"[INTERACTIF] Position finale:")
        print(f"  - Lat: {drone_state.latitude:.6f}")
        print(f"  - Lon: {drone_state.longitude:.6f}")
        print(f"  - Alt: {drone_state.altitude_m:.1f}m")
        print(f"  - Mode caméra: {camera_mode.value.upper()}")
        if ENABLE_DRONE_LIVE_PREVIEW:
            print(f"[INTERACTIF] Live preview: {'Utilisée' if live_preview_active else 'Désactivée'}")
        print("=" * 80 + "\n")
        
        return True
        
    except Exception as e:
        print(f"[INTERACTIF][ERR] Erreur mode pilotage interactif: {e}")
        import traceback
        traceback.print_exc()
        
        # PHASE 7: Fermeture preview même en cas d'erreur
        try:
            if LIVE_PREVIEW_AVAILABLE:
                close_live_preview()
        except:
            pass
        
        # PHASE 8: Fermeture World3D même en cas d'erreur
        try:
            if use_world3d and world3d_scene is not None:
                world3d_scene.close()
        except:
            pass
        
        return False


# ============================================================================
# TESTS ET VALIDATION
# ============================================================================

if __name__ == "__main__":
    print("=== Test DroneLike Interactive Pilot - PHASE 5 + 6 ===")
    print("Module de pilotage interactif AVANCÉ pour MODE PRESTIGE")
    print("\nFonctionnalités PHASE 5:")
    print("- Contrôle clavier basique (z/s/q/d/a/e/j/l/i/k/x)")
    print("- Mise à jour position GPS + orientation caméra")
    print("- Génération frames 3D interactives")
    print("\nFonctionnalités PHASE 6:")
    print("- Mode FPS Drone (caméra suit drone)")
    print("- Mode Vue Libre (caméra détachée)")
    print("- Vitesse variable (shift/ctrl)")
    print("- Rotation fluide (r/f)")
    print("- Déplacements caméra libre (flèches, pageup/down)")
    print("- Mini-carte GPS live (minimap.png)")
    print("- Interpolation mouvement (smoothing)")
    print("- Trajectoire cumulée (trail visuel)")
    print("- ~20 commandes au total")
    print("\nPour tester, exécutez MODE PRESTIGE → Option pilotage interactif")


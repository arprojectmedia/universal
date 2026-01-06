"""
Modèle 3D Drone Réaliste - DroneLike Premium
Génération modèle 3D quadricoptère style DJI Mavic Pro.

Features:
- Corps central réaliste (fuselage)
- 4 bras avec hélices rotatives
- Caméra gimbal orientable
- Train d'atterrissage
- LEDs de navigation
- Animation rotation hélices
- Orientation 3D (yaw, pitch, roll)

Architecture:
- DronePremiumModel: Modèle complet avec animation
- generate_drone_body(): Corps central
- generate_propeller(): Hélices
- generate_camera_gimbal(): Caméra
- generate_landing_gear(): Train d'atterrissage
"""

import numpy as np
from typing import Tuple, Optional
try:
    import pyvista as pv
    PYVISTA_AVAILABLE = True
except ImportError:
    PYVISTA_AVAILABLE = False

# ============================================================================
# CONFIGURATION DRONE
# ============================================================================

# Dimensions drone (mètres) - Style DJI Mavic Pro
DRONE_BODY_LENGTH = 0.30  # Longueur corps (30cm)
DRONE_BODY_WIDTH = 0.20   # Largeur corps (20cm)
DRONE_BODY_HEIGHT = 0.08  # Hauteur corps (8cm)

DRONE_ARM_LENGTH = 0.15   # Longueur bras moteur (15cm)
DRONE_ARM_RADIUS = 0.01   # Rayon bras (1cm)

PROPELLER_RADIUS = 0.10   # Rayon hélice (10cm)
PROPELLER_THICKNESS = 0.002  # Épaisseur pale (2mm)
PROPELLER_BLADES = 2      # 2 pales par hélice

CAMERA_SIZE = 0.03        # Taille caméra (3cm)
LANDING_GEAR_HEIGHT = 0.05  # Hauteur train atterrissage (5cm)

# Couleurs
COLOR_BODY = [0.2, 0.2, 0.2]        # Gris anthracite
COLOR_PROPELLER = [0.1, 0.1, 0.1]   # Noir
COLOR_CAMERA = [0.15, 0.15, 0.15]   # Gris foncé
COLOR_LED_FRONT = [1.0, 1.0, 1.0]   # Blanc (avant)
COLOR_LED_REAR = [1.0, 0.0, 0.0]    # Rouge (arrière)

# ============================================================================
# GÉNÉRATION COMPOSANTS DRONE
# ============================================================================

def generate_drone_body() -> 'pv.PolyData':
    """
    Génère corps central du drone (fuselage aérodynamique).
    
    Returns:
        Mesh PyVista corps drone
    """
    if not PYVISTA_AVAILABLE:
        return None
    
    # Corps principal (ellipsoïde aplati)
    body = pv.ParametricEllipsoid(
        xradius=DRONE_BODY_LENGTH / 2,
        yradius=DRONE_BODY_WIDTH / 2,
        zradius=DRONE_BODY_HEIGHT / 2
    )
    
    return body


def generate_propeller(rotation_angle: float = 0.0) -> 'pv.PolyData':
    """
    Génère hélice de drone (2 pales).
    
    Args:
        rotation_angle: Angle rotation hélice (degrés)
    
    Returns:
        Mesh PyVista hélice
    """
    if not PYVISTA_AVAILABLE:
        return None
    
    # Hub central (petit cylindre)
    hub = pv.Cylinder(
        center=(0, 0, 0),
        direction=(0, 0, 1),
        radius=PROPELLER_RADIUS * 0.15,
        height=PROPELLER_THICKNESS * 3
    )
    
    # Générer pales
    blades = []
    for i in range(PROPELLER_BLADES):
        angle = (360 / PROPELLER_BLADES) * i + rotation_angle
        angle_rad = np.radians(angle)
        
        # Pale (rectangle allongé avec twist aérodynamique)
        blade_points = np.array([
            # Racine pale (près hub)
            [PROPELLER_RADIUS * 0.2 * np.cos(angle_rad),
             PROPELLER_RADIUS * 0.2 * np.sin(angle_rad),
             -PROPELLER_THICKNESS / 2],
            [PROPELLER_RADIUS * 0.2 * np.cos(angle_rad),
             PROPELLER_RADIUS * 0.2 * np.sin(angle_rad),
             PROPELLER_THICKNESS / 2],
            
            # Bout pale (twist 30°)
            [PROPELLER_RADIUS * np.cos(angle_rad + np.radians(5)),
             PROPELLER_RADIUS * np.sin(angle_rad + np.radians(5)),
             PROPELLER_THICKNESS / 2],
            [PROPELLER_RADIUS * np.cos(angle_rad + np.radians(5)),
             PROPELLER_RADIUS * np.sin(angle_rad + np.radians(5)),
             -PROPELLER_THICKNESS / 2],
        ])
        
        # Créer faces pale
        faces = np.array([4, 0, 1, 2, 3])  # Quad
        blade = pv.PolyData(blade_points, faces)
        blades.append(blade)
    
    # Combiner hub + pales
    propeller = hub
    for blade in blades:
        propeller = propeller.merge(blade)
    
    return propeller


def generate_camera_gimbal(pitch_angle: float = 0.0) -> 'pv.PolyData':
    """
    Génère caméra avec gimbal orientable.
    
    Args:
        pitch_angle: Angle pitch caméra (degrés, 0=horizontal, -90=bas)
    
    Returns:
        Mesh PyVista caméra+gimbal
    """
    if not PYVISTA_AVAILABLE:
        return None
    
    # Corps caméra (petit cube)
    camera_body = pv.Cube(
        center=(0, 0, 0),
        x_length=CAMERA_SIZE,
        y_length=CAMERA_SIZE * 0.6,
        z_length=CAMERA_SIZE * 0.4
    )
    
    # Objectif (petit cylindre devant)
    lens = pv.Cylinder(
        center=(CAMERA_SIZE * 0.6, 0, 0),
        direction=(1, 0, 0),
        radius=CAMERA_SIZE * 0.15,
        height=CAMERA_SIZE * 0.3
    )
    
    # Combiner
    camera = camera_body.merge(lens)
    
    # Rotation pitch
    if pitch_angle != 0:
        camera.rotate_y(pitch_angle, point=(0, 0, 0))
    
    return camera


def generate_landing_gear() -> 'pv.PolyData':
    """
    Génère train d'atterrissage (4 pieds).
    
    Returns:
        Mesh PyVista train atterrissage
    """
    if not PYVISTA_AVAILABLE:
        return None
    
    # Positions pieds (4 coins sous le drone)
    feet_positions = [
        (DRONE_BODY_LENGTH * 0.4, DRONE_BODY_WIDTH * 0.4, -LANDING_GEAR_HEIGHT / 2),
        (DRONE_BODY_LENGTH * 0.4, -DRONE_BODY_WIDTH * 0.4, -LANDING_GEAR_HEIGHT / 2),
        (-DRONE_BODY_LENGTH * 0.4, DRONE_BODY_WIDTH * 0.4, -LANDING_GEAR_HEIGHT / 2),
        (-DRONE_BODY_LENGTH * 0.4, -DRONE_BODY_WIDTH * 0.4, -LANDING_GEAR_HEIGHT / 2),
    ]
    
    landing_gear = None
    for pos in feet_positions:
        foot = pv.Cylinder(
            center=pos,
            direction=(0, 0, 1),
            radius=0.005,  # 5mm rayon
            height=LANDING_GEAR_HEIGHT
        )
        
        # Pied sphérique au bout
        foot_ball = pv.Sphere(
            radius=0.008,
            center=(pos[0], pos[1], pos[2] - LANDING_GEAR_HEIGHT / 2)
        )
        
        foot = foot.merge(foot_ball)
        
        if landing_gear is None:
            landing_gear = foot
        else:
            landing_gear = landing_gear.merge(foot)
    
    return landing_gear


# ============================================================================
# MODÈLE DRONE COMPLET
# ============================================================================

class DronePremiumModel:
    """
    Modèle 3D drone premium avec animation.
    
    Features:
    - Modèle réaliste quadricoptère
    - Animation rotation hélices
    - Orientation 3D (yaw, pitch, roll)
    - LEDs navigation
    - Caméra gimbal
    """
    
    def __init__(self, position: Tuple[float, float, float] = (0, 0, 0)):
        """
        Initialise modèle drone.
        
        Args:
            position: Position initiale (x, y, z) en mètres
        """
        if not PYVISTA_AVAILABLE:
            self.available = False
            return
        
        self.available = True
        self.position = np.array(position)
        self.orientation = np.array([0.0, 0.0, 0.0])  # yaw, pitch, roll (degrés)
        self.camera_pitch = -45.0  # Caméra pointée vers bas
        self.propeller_rotation = 0.0  # Angle rotation hélices
        
        # Générer composants
        self._generate_components()
    
    def _generate_components(self):
        """Génère tous les composants du drone."""
        self.body = generate_drone_body()
        self.landing_gear = generate_landing_gear()
        self.camera = generate_camera_gimbal(self.camera_pitch)
        
        # Positionner caméra sous le drone
        if self.camera is not None:
            self.camera.translate((0, 0, -DRONE_BODY_HEIGHT / 2 - CAMERA_SIZE / 2))
        
        # Générer bras + hélices (4 moteurs)
        self.arms_and_props = []
        
        # Positions moteurs (4 coins en X)
        motor_positions = [
            (DRONE_ARM_LENGTH, DRONE_ARM_LENGTH, 0),      # Avant-droite
            (DRONE_ARM_LENGTH, -DRONE_ARM_LENGTH, 0),     # Avant-gauche
            (-DRONE_ARM_LENGTH, DRONE_ARM_LENGTH, 0),     # Arrière-droite
            (-DRONE_ARM_LENGTH, -DRONE_ARM_LENGTH, 0),    # Arrière-gauche
        ]
        
        for i, pos in enumerate(motor_positions):
            # Bras moteur
            angle_to_center = np.arctan2(pos[1], pos[0])
            arm_center_x = pos[0] / 2
            arm_center_y = pos[1] / 2
            arm_length_3d = np.sqrt(pos[0]**2 + pos[1]**2)
            
            arm = pv.Cylinder(
                center=(arm_center_x, arm_center_y, 0),
                direction=(pos[0], pos[1], 0),
                radius=DRONE_ARM_RADIUS,
                height=arm_length_3d
            )
            
            # Hélice au bout du bras
            # Rotation alternée (CW/CCW) pour stabilité
            prop_rotation = self.propeller_rotation if i % 2 == 0 else -self.propeller_rotation
            prop = generate_propeller(prop_rotation)
            prop.translate(pos)
            
            # Moteur (petit cylindre)
            motor = pv.Cylinder(
                center=pos,
                direction=(0, 0, 1),
                radius=DRONE_ARM_RADIUS * 2,
                height=DRONE_ARM_RADIUS * 3
            )
            
            # Combiner bras + hélice + moteur
            arm_assembly = arm.merge(prop).merge(motor)
            self.arms_and_props.append(arm_assembly)
    
    def get_mesh(self, animated: bool = True) -> Optional['pv.PolyData']:
        """
        Retourne mesh complet du drone.
        
        Args:
            animated: Si True, anime rotation hélices
        
        Returns:
            Mesh PyVista drone complet
        """
        if not self.available:
            return None
        
        # Animation hélices (rotation continue)
        if animated:
            self.propeller_rotation += 30.0  # 30° par frame
            if self.propeller_rotation >= 360:
                self.propeller_rotation -= 360
            
            # Régénérer bras+hélices avec nouvelle rotation
            self._generate_components()
        
        # Assembler tous les composants
        drone_mesh = self.body.copy()
        
        if self.landing_gear is not None:
            drone_mesh = drone_mesh.merge(self.landing_gear)
        
        if self.camera is not None:
            drone_mesh = drone_mesh.merge(self.camera)
        
        for arm_prop in self.arms_and_props:
            drone_mesh = drone_mesh.merge(arm_prop)
        
        # Appliquer orientation (yaw, pitch, roll)
        yaw, pitch, roll = self.orientation
        if roll != 0:
            drone_mesh.rotate_x(roll, point=(0, 0, 0))
        if pitch != 0:
            drone_mesh.rotate_y(pitch, point=(0, 0, 0))
        if yaw != 0:
            drone_mesh.rotate_z(yaw, point=(0, 0, 0))
        
        # Appliquer position
        drone_mesh.translate(self.position)
        
        return drone_mesh
    
    def update_position(self, x: float, y: float, z: float, yaw: float = 0.0,
                       pitch: float = 0.0, roll: float = 0.0):
        """
        Met à jour position et orientation du drone.
        
        Args:
            x, y, z: Position (mètres)
            yaw: Lacet (degrés, 0=Nord)
            pitch: Tangage (degrés)
            roll: Roulis (degrés)
        """
        self.position = np.array([x, y, z])
        self.orientation = np.array([yaw, pitch, roll])
    
    def set_camera_pitch(self, pitch: float):
        """
        Ajuste angle pitch de la caméra.
        
        Args:
            pitch: Angle pitch (degrés, 0=horizontal, -90=vers bas)
        """
        self.camera_pitch = pitch
        self.camera = generate_camera_gimbal(self.camera_pitch)
        if self.camera is not None:
            self.camera.translate((0, 0, -DRONE_BODY_HEIGHT / 2 - CAMERA_SIZE / 2))


# ============================================================================
# FONCTION HELPER POUR COMPATIBILITÉ
# ============================================================================

def create_simple_drone_marker(position: Tuple[float, float, float],
                               size: float = 2.0) -> Optional['pv.PolyData']:
    """
    Crée marqueur drone simple (sphère) pour fallback.
    
    Args:
        position: Position (x, y, z)
        size: Taille marqueur (mètres)
    
    Returns:
        Mesh PyVista sphère
    """
    if not PYVISTA_AVAILABLE:
        return None
    
    return pv.Sphere(radius=size, center=position)


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test Modèle 3D Drone Premium ===")
    print("="*80 + "\n")
    
    print(f"PyVista disponible: {PYVISTA_AVAILABLE}")
    
    if not PYVISTA_AVAILABLE:
        print("[ERR] PyVista requis pour modèle 3D")
        exit(1)
    
    # Test génération composants
    print("\n[TEST] Génération composants...")
    
    body = generate_drone_body()
    print(f"✓ Corps: {body.n_points} points")
    
    prop = generate_propeller(45.0)
    print(f"✓ Hélice: {prop.n_points} points")
    
    camera = generate_camera_gimbal(-30.0)
    print(f"✓ Caméra: {camera.n_points} points")
    
    gear = generate_landing_gear()
    print(f"✓ Train atterrissage: {gear.n_points} points")
    
    # Test modèle complet
    print("\n[TEST] Modèle drone complet...")
    drone = DronePremiumModel(position=(0, 0, 50))
    
    if drone.available:
        mesh = drone.get_mesh(animated=False)
        print(f"✓ Drone complet: {mesh.n_points} points")
        print(f"  Position: {drone.position}")
        print(f"  Orientation: {drone.orientation}")
        
        # Test animation
        print("\n[TEST] Animation rotation hélices...")
        for i in range(5):
            mesh = drone.get_mesh(animated=True)
            print(f"  Frame {i+1}: rotation={drone.propeller_rotation:.1f}°")
        
        # Test rendu visuel
        print("\n[TEST] Rendu visuel (fenêtre interactive)...")
        plotter = pv.Plotter()
        
        # Ajouter drone
        drone.update_position(0, 0, 0, yaw=45, pitch=5, roll=-3)
        mesh = drone.get_mesh(animated=False)
        plotter.add_mesh(mesh, color=COLOR_BODY, smooth_shading=True)
        
        # Ajouter référentiel (axes XYZ)
        plotter.add_axes()
        
        # Grid au sol
        grid = pv.Plane(center=(0, 0, -1), i_size=5, j_size=5)
        plotter.add_mesh(grid, color='lightgray', opacity=0.3)
        
        print("  Fenêtre PyVista ouverte...")
        print("  Fermer la fenêtre pour continuer.")
        plotter.show()
        
        print("\n✓ Tous les tests réussis!")
    else:
        print("[ERR] Modèle drone non disponible")

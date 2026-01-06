"""
HDR WEATHER - Module Météo Atmosphérique
=========================================
Effets atmosphériques réalistes pour rendering drone:
- Brume exponentielle (distance-based)
- Haze avec 3 presets (urban/desert/blue)
- Diffusion lumière volumétrique
- Intégration PyVista

Compatible: OpenCV 4.x | NumPy | PyVista (optionnel)
"""

import numpy as np
import cv2
from typing import Tuple, Optional, Dict, Any, List

# ============================================================================
# CONFIGURATION GLOBALE
# ============================================================================

# Presets météo disponibles
WEATHER_PRESETS = {
    "clear": {
        "fog_density": 0.0,
        "fog_color": (200, 220, 240),    # Bleu clair ciel
        "haze_amount": 0.0,
        "haze_color": (220, 230, 245),
        "volumetric_strength": 0.0,
        "description": "Ciel dégagé, aucune brume"
    },
    "blue": {
        "fog_density": 0.15,
        "fog_color": (240, 220, 180),    # Bleu atmosphérique
        "haze_amount": 0.25,
        "haze_color": (245, 225, 190),
        "volumetric_strength": 0.2,
        "description": "Haze bleu atmosphérique (montagne, océan)"
    },
    "urban": {
        "fog_density": 0.25,
        "fog_color": (200, 210, 220),    # Gris urbain
        "haze_amount": 0.35,
        "haze_color": (210, 215, 225),
        "volumetric_strength": 0.3,
        "description": "Brume urbaine (pollution, humidité)"
    },
    "desert": {
        "fog_density": 0.20,
        "fog_color": (180, 200, 230),    # Jaune sable
        "haze_amount": 0.40,
        "haze_color": (190, 205, 235),
        "volumetric_strength": 0.35,
        "description": "Haze désert (poussière, chaleur)"
    },
    "fog": {
        "fog_density": 0.45,
        "fog_color": (200, 210, 220),    # Gris brume épaisse
        "haze_amount": 0.50,
        "haze_color": (205, 215, 225),
        "volumetric_strength": 0.4,
        "description": "Brouillard épais (matin, vallée)"
    },
    "storm": {
        "fog_density": 0.35,
        "fog_color": (150, 160, 170),    # Gris sombre orage
        "haze_amount": 0.45,
        "haze_color": (160, 170, 180),
        "volumetric_strength": 0.5,
        "description": "Conditions orageuses (nuages bas)"
    }
}


# ============================================================================
# CLASSE PRINCIPALE: HDRWeatherEngine
# ============================================================================

class HDRWeatherEngine:
    """
    Moteur météo atmosphérique HDR pour rendering drone.
    
    Effets implémentés:
    - Brume exponentielle distance-based
    - Haze atmosphérique (3 presets + custom)
    - Diffusion volumétrique (god rays simulation)
    - Gradient atmosphérique (ciel → horizon)
    """
    
    def __init__(
        self,
        preset: str = "urban",
        fog_density: Optional[float] = None,
        fog_color: Optional[Tuple[int, int, int]] = None,
        haze_amount: Optional[float] = None,
        haze_color: Optional[Tuple[int, int, int]] = None,
        volumetric_strength: Optional[float] = None,
        distance_max: float = 1000.0,
        altitude_gradient: bool = True,
        sun_position: Optional[Tuple[float, float]] = None
    ):
        """
        Initialise le moteur météo HDR.
        
        Args:
            preset: Preset météo ("clear", "blue", "urban", "desert", "fog", "storm")
            fog_density: Densité brume (0.0-1.0), override preset
            fog_color: Couleur brume BGR, override preset
            haze_amount: Quantité haze (0.0-1.0), override preset
            haze_color: Couleur haze BGR, override preset
            volumetric_strength: Force diffusion volumétrique (0.0-1.0)
            distance_max: Distance max brume (mètres)
            altitude_gradient: Activer gradient altitude (brume + dense en bas)
            sun_position: Position soleil (x_norm, y_norm) 0-1, pour volumetric rays
        """
        self.preset_name = preset
        
        # Charger preset ou utiliser paramètres custom
        if preset in WEATHER_PRESETS:
            preset_config = WEATHER_PRESETS[preset]
            self.fog_density = fog_density if fog_density is not None else preset_config["fog_density"]
            self.fog_color = fog_color if fog_color is not None else preset_config["fog_color"]
            self.haze_amount = haze_amount if haze_amount is not None else preset_config["haze_amount"]
            self.haze_color = haze_color if haze_color is not None else preset_config["haze_color"]
            self.volumetric_strength = volumetric_strength if volumetric_strength is not None else preset_config["volumetric_strength"]
        else:
            # Custom preset
            self.fog_density = fog_density if fog_density is not None else 0.2
            self.fog_color = fog_color if fog_color is not None else (200, 210, 220)
            self.haze_amount = haze_amount if haze_amount is not None else 0.3
            self.haze_color = haze_color if haze_color is not None else (210, 215, 225)
            self.volumetric_strength = volumetric_strength if volumetric_strength is not None else 0.25
        
        self.distance_max = distance_max
        self.altitude_gradient = altitude_gradient
        self.sun_position = sun_position if sun_position is not None else (0.7, 0.3)  # Défaut: haut-droite
        
        print(f"HDRWeatherEngine initialisé:")
        print(f"  Preset: {preset}")
        print(f"  Fog density: {self.fog_density:.2f}")
        print(f"  Haze amount: {self.haze_amount:.2f}")
        print(f"  Volumetric: {self.volumetric_strength:.2f}")
    
    
    def create_depth_map(
        self,
        frame: np.ndarray,
        mode: str = "synthetic"
    ) -> np.ndarray:
        """
        Crée une depth map pour calcul brume exponentielle.
        
        Args:
            frame: Frame BGR
            mode: "synthetic" (gradient simple) ou "estimated" (saliency-based)
        
        Returns:
            Depth map normalisée (0.0=proche, 1.0=loin)
        """
        h, w = frame.shape[:2]
        
        if mode == "synthetic":
            # Gradient vertical simple: haut=loin (1.0), bas=proche (0.0)
            depth_map = np.linspace(0.0, 1.0, h)
            depth_map = np.tile(depth_map[:, np.newaxis], (1, w))
            
            # Ajouter gradient radial subtil (centre=proche)
            center_y, center_x = h // 2, w // 2
            y_grid, x_grid = np.ogrid[:h, :w]
            
            radial_dist = np.sqrt(
                ((x_grid - center_x) / w) ** 2 + 
                ((y_grid - center_y) / h) ** 2
            )
            radial_dist = np.clip(radial_dist / 0.7, 0.0, 1.0)  # Normaliser
            
            # Combiner vertical + radial
            depth_map = depth_map * 0.7 + radial_dist * 0.3
            
        elif mode == "estimated":
            # Estimation depth via saliency (objets proches = salient)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Saliency map
            saliency = cv2.saliency.StaticSaliencySpectralResidual_create()
            success, saliency_map = saliency.computeSaliency(gray)
            
            if success:
                # Inverser: saillant=proche (0.0), non-saillant=loin (1.0)
                depth_map = 1.0 - saliency_map
            else:
                # Fallback gradient vertical
                depth_map = np.linspace(0.0, 1.0, h)
                depth_map = np.tile(depth_map[:, np.newaxis], (1, w))
        
        else:
            raise ValueError(f"Mode depth inconnu: {mode}")
        
        return depth_map.astype(np.float32)
    
    
    def apply_exponential_fog(
        self,
        frame: np.ndarray,
        depth_map: np.ndarray
    ) -> np.ndarray:
        """
        Applique brume exponentielle distance-based.
        
        Formule: fog_factor = 1 - exp(-density * distance)
        
        Args:
            frame: Frame BGR
            depth_map: Depth normalisée (0.0-1.0)
        
        Returns:
            Frame avec brume appliquée
        """
        if self.fog_density == 0.0:
            return frame
        
        h, w = frame.shape[:2]
        
        # Calculer facteur fog exponentiel
        # depth_map = 0.0 (proche) → fog_factor ≈ 0.0 (pas de brume)
        # depth_map = 1.0 (loin)   → fog_factor → 1.0 (brume totale)
        fog_factor = 1.0 - np.exp(-self.fog_density * depth_map * 5.0)  # *5 pour scale
        fog_factor = np.clip(fog_factor, 0.0, 1.0)
        
        # Appliquer gradient altitude si activé
        if self.altitude_gradient:
            # Brume plus dense en bas (sol), moins en haut (ciel)
            altitude_gradient = np.linspace(1.2, 0.6, h)  # 1.2 en bas, 0.6 en haut
            altitude_gradient = np.tile(altitude_gradient[:, np.newaxis], (1, w))
            fog_factor = fog_factor * altitude_gradient
            fog_factor = np.clip(fog_factor, 0.0, 1.0)
        
        # Convertir facteur en 3 canaux
        fog_factor_3ch = np.stack([fog_factor] * 3, axis=-1)
        
        # Créer couleur fog
        fog_image = np.ones_like(frame, dtype=np.float32)
        fog_image[:, :, 0] = self.fog_color[0]  # B
        fog_image[:, :, 1] = self.fog_color[1]  # G
        fog_image[:, :, 2] = self.fog_color[2]  # R
        
        # Blend frame + fog selon fog_factor
        frame_float = frame.astype(np.float32)
        result = frame_float * (1.0 - fog_factor_3ch) + fog_image * fog_factor_3ch
        
        return np.clip(result, 0, 255).astype(np.uint8)
    
    
    def apply_atmospheric_haze(
        self,
        frame: np.ndarray,
        depth_map: np.ndarray
    ) -> np.ndarray:
        """
        Applique haze atmosphérique (diffusion Rayleigh simplifiée).
        
        Args:
            frame: Frame BGR
            depth_map: Depth normalisée
        
        Returns:
            Frame avec haze appliqué
        """
        if self.haze_amount == 0.0:
            return frame
        
        h, w = frame.shape[:2]
        
        # Haze augmente avec distance (linéaire pour simplicité)
        haze_factor = depth_map * self.haze_amount
        haze_factor = np.clip(haze_factor, 0.0, 1.0)
        haze_factor_3ch = np.stack([haze_factor] * 3, axis=-1)
        
        # Créer couleur haze
        haze_image = np.ones_like(frame, dtype=np.float32)
        haze_image[:, :, 0] = self.haze_color[0]
        haze_image[:, :, 1] = self.haze_color[1]
        haze_image[:, :, 2] = self.haze_color[2]
        
        # Blend
        frame_float = frame.astype(np.float32)
        result = frame_float * (1.0 - haze_factor_3ch) + haze_image * haze_factor_3ch
        
        return np.clip(result, 0, 255).astype(np.uint8)
    
    
    def apply_volumetric_scattering(
        self,
        frame: np.ndarray,
        depth_map: np.ndarray
    ) -> np.ndarray:
        """
        Applique diffusion volumétrique (god rays simplifiés).
        
        Simule scattering de lumière dans brume/haze.
        
        Args:
            frame: Frame BGR
            depth_map: Depth normalisée
        
        Returns:
            Frame avec volumetric rays
        """
        if self.volumetric_strength == 0.0:
            return frame
        
        h, w = frame.shape[:2]
        
        # Position soleil normalisée
        sun_x = int(self.sun_position[0] * w)
        sun_y = int(self.sun_position[1] * h)
        
        # Créer masque radial depuis position soleil
        y_grid, x_grid = np.ogrid[:h, :w]
        
        # Distance depuis soleil
        dist_from_sun = np.sqrt(
            ((x_grid - sun_x) / w) ** 2 + 
            ((y_grid - sun_y) / h) ** 2
        )
        
        # Intensité volumétrique: forte près du soleil, décroit avec distance
        volumetric_intensity = np.exp(-dist_from_sun * 3.0)  # Decay exponentiel
        volumetric_intensity = volumetric_intensity * self.volumetric_strength
        
        # Moduler par depth: plus de scattering dans brume lointaine
        volumetric_intensity = volumetric_intensity * (depth_map * 0.5 + 0.5)
        
        # Créer glow chaud (jaune-orange pour lumière soleil)
        glow_color = np.array([200, 220, 255], dtype=np.float32)  # BGR: jaune chaud
        
        # Appliquer glow
        frame_float = frame.astype(np.float32)
        volumetric_3ch = np.stack([volumetric_intensity] * 3, axis=-1)
        
        result = frame_float + glow_color * volumetric_3ch
        
        return np.clip(result, 0, 255).astype(np.uint8)
    
    
    def process_frame(
        self,
        frame: np.ndarray,
        depth_mode: str = "synthetic"
    ) -> np.ndarray:
        """
        Traite un frame avec tous les effets météo.
        
        Pipeline:
        1. Créer depth map
        2. Appliquer brume exponentielle
        3. Appliquer haze atmosphérique
        4. Appliquer diffusion volumétrique
        
        Args:
            frame: Frame BGR
            depth_mode: Mode depth map ("synthetic" ou "estimated")
        
        Returns:
            Frame traité avec effets météo
        """
        # Créer depth map
        depth_map = self.create_depth_map(frame, mode=depth_mode)
        
        # Pipeline séquentiel
        result = frame.copy()
        
        # 1. Brume exponentielle
        result = self.apply_exponential_fog(result, depth_map)
        
        # 2. Haze atmosphérique
        result = self.apply_atmospheric_haze(result, depth_map)
        
        # 3. Diffusion volumétrique
        result = self.apply_volumetric_scattering(result, depth_map)
        
        return result


# ============================================================================
# API PUBLIQUE: apply_hdr_weather_to_frames
# ============================================================================

def apply_hdr_weather_to_frames(
    frames: List[np.ndarray],
    preset: str = "urban",
    fog_density: Optional[float] = None,
    haze_amount: Optional[float] = None,
    volumetric_strength: Optional[float] = None,
    depth_mode: str = "synthetic",
    verbose: bool = True
) -> List[np.ndarray]:
    """
    Applique effets météo HDR à une séquence de frames.
    
    Args:
        frames: Liste frames BGR
        preset: Preset météo ("clear", "blue", "urban", "desert", "fog", "storm")
        fog_density: Override densité brume (0.0-1.0)
        haze_amount: Override quantité haze (0.0-1.0)
        volumetric_strength: Override force volumétrique (0.0-1.0)
        depth_mode: Mode depth map ("synthetic" ou "estimated")
        verbose: Afficher progression
    
    Returns:
        Liste frames avec effets météo appliqués
    """
    if not frames:
        return []
    
    # Créer engine
    engine = HDRWeatherEngine(
        preset=preset,
        fog_density=fog_density,
        haze_amount=haze_amount,
        volumetric_strength=volumetric_strength
    )
    
    if verbose:
        print(f"\n=== HDR WEATHER: {preset.upper()} ===")
        if preset in WEATHER_PRESETS:
            print(f"Description: {WEATHER_PRESETS[preset]['description']}")
        print(f"Traitement {len(frames)} frames...")
    
    # Traiter frames
    result_frames = []
    for i, frame in enumerate(frames):
        processed = engine.process_frame(frame, depth_mode=depth_mode)
        result_frames.append(processed)
        
        if verbose and (i + 1) % 30 == 0:
            print(f"  Frame {i+1}/{len(frames)}")
    
    if verbose:
        print(f"✓ HDR Weather terminé ({len(result_frames)} frames)")
    
    return result_frames


# ============================================================================
# UTILITAIRES: get_weather_presets
# ============================================================================

def get_weather_presets(preset_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Récupère configuration d'un preset météo.
    
    Args:
        preset_name: Nom preset (None = tous les presets)
    
    Returns:
        Dict avec config preset(s)
    """
    if preset_name is None:
        return WEATHER_PRESETS
    
    if preset_name not in WEATHER_PRESETS:
        raise ValueError(f"Preset inconnu: {preset_name}. Disponibles: {list(WEATHER_PRESETS.keys())}")
    
    return WEATHER_PRESETS[preset_name]


def list_available_presets() -> List[str]:
    """
    Liste tous les presets météo disponibles.
    
    Returns:
        Liste noms presets
    """
    return list(WEATHER_PRESETS.keys())


# ============================================================================
# INTEGRATION PYVISTA
# ============================================================================

def apply_weather_to_pyvista_render(
    rendered_image: np.ndarray,
    preset: str = "urban",
    fog_density: Optional[float] = None,
    haze_amount: Optional[float] = None,
    volumetric_strength: Optional[float] = None,
    sun_position: Optional[Tuple[float, float]] = None
) -> np.ndarray:
    """
    Applique effets météo HDR à un render PyVista.
    
    Usage:
        plotter = pv.Plotter(off_screen=True)
        # ... setup scene ...
        rendered = plotter.screenshot(return_img=True)
        
        # Appliquer météo
        weathered = apply_weather_to_pyvista_render(
            rendered,
            preset="urban",
            fog_density=0.3
        )
    
    Args:
        rendered_image: Image numpy RGB ou RGBA de PyVista
        preset: Preset météo
        fog_density: Override densité brume
        haze_amount: Override haze
        volumetric_strength: Override volumétrique
        sun_position: Position soleil (x_norm, y_norm)
    
    Returns:
        Image avec effets météo appliqués
    """
    # Convertir RGBA → BGR si nécessaire
    if rendered_image.shape[2] == 4:
        # Enlever canal alpha
        rendered_bgr = cv2.cvtColor(rendered_image[:, :, :3], cv2.COLOR_RGB2BGR)
    elif rendered_image.shape[2] == 3:
        # Vérifier si RGB ou BGR
        # PyVista retourne RGB, donc convertir
        rendered_bgr = cv2.cvtColor(rendered_image, cv2.COLOR_RGB2BGR)
    else:
        raise ValueError(f"Format image invalide: {rendered_image.shape}")
    
    # Créer engine
    engine = HDRWeatherEngine(
        preset=preset,
        fog_density=fog_density,
        haze_amount=haze_amount,
        volumetric_strength=volumetric_strength,
        sun_position=sun_position
    )
    
    # Appliquer effets
    weathered_bgr = engine.process_frame(rendered_bgr, depth_mode="synthetic")
    
    # Reconvertir BGR → RGB pour PyVista
    weathered_rgb = cv2.cvtColor(weathered_bgr, cv2.COLOR_BGR2RGB)
    
    return weathered_rgb


# ============================================================================
# MAIN: Test rapide
# ============================================================================

if __name__ == "__main__":
    print("="*80)
    print("=== HDR WEATHER - Test Module ===")
    print("="*80)
    
    # Lister presets
    print("\nPresets disponibles:")
    for preset_name in list_available_presets():
        config = get_weather_presets(preset_name)
        print(f"  • {preset_name.upper()}: {config['description']}")
    
    # Créer frame test
    print("\nCréation frame test...")
    h, w = 720, 1280
    test_frame = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Gradient ciel (haut) → sol (bas)
    for y in range(h):
        intensity = int((1.0 - y / h) * 255)
        test_frame[y, :] = (intensity, intensity * 0.9, intensity * 0.8)
    
    # Ajouter bâtiments (silhouettes)
    cv2.rectangle(test_frame, (200, 500), (300, 720), (50, 60, 70), -1)
    cv2.rectangle(test_frame, (400, 450), (550, 720), (60, 70, 80), -1)
    cv2.rectangle(test_frame, (700, 520), (850, 720), (55, 65, 75), -1)
    
    print(f"✓ Frame test: {test_frame.shape}")
    
    # Tester preset URBAN
    print("\nTest preset URBAN...")
    engine = HDRWeatherEngine(preset="urban")
    result = engine.process_frame(test_frame)
    print(f"✓ Frame traité: {result.shape}")
    
    # Sauvegarder
    cv2.imwrite("test_hdr_weather_urban.jpg", result)
    print("✓ Sauvegardé: test_hdr_weather_urban.jpg")
    
    print("\n" + "="*80)
    print("Module HDR Weather opérationnel! 🌫️")
    print("="*80)

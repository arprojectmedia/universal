"""
CINEMA CAMERA RIG - Micro-Shakes Réalistes
===========================================
Simule micro-mouvements caméra cinéma professionnelle:
- Micro shakes organiques (1-2% amplitude)
- Courbes Perlin noise (natural camera operator)
- Compatible stabilisation Gyro PRO
- Breathing subtle (zoom micro-variations)
- Rolling shutter simulation (optionnel)

Usage:
    from cinema_rig import apply_cinema_rig_to_frames
    
    frames_rig = apply_cinema_rig_to_frames(
        frames,
        shake_intensity=0.015,  # 1.5% amplitude
        breathing_amount=0.005,  # 0.5% zoom variation
        quality="balanced"
    )

Compatible: OpenCV 4.x | NumPy
"""

import numpy as np
import cv2
from typing import List, Tuple, Optional, Dict, Any
import math

# ============================================================================
# CONFIGURATION GLOBALE
# ============================================================================

# Quality presets
QUALITY_PRESETS = {
    "fast": {
        "perlin_octaves": 2,
        "persistence": 0.5,
        "temporal_smoothing": 3,
        "subpixel_precision": False,
        "description": "Perlin 2 octaves, smoothing minimal"
    },
    "balanced": {
        "perlin_octaves": 3,
        "persistence": 0.6,
        "temporal_smoothing": 5,
        "subpixel_precision": True,
        "description": "Perlin 3 octaves, smoothing moyen (recommandé)"
    },
    "cinematic": {
        "perlin_octaves": 4,
        "persistence": 0.65,
        "temporal_smoothing": 7,
        "subpixel_precision": True,
        "description": "Perlin 4 octaves, smoothing élevé (ultra-naturel)"
    }
}


# ============================================================================
# PERLIN NOISE GENERATOR
# ============================================================================

class PerlinNoise:
    """
    Générateur Perlin noise 1D pour courbes organiques.
    
    Implémentation simplifiée pour motion curves naturelles.
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialise générateur Perlin.
        
        Args:
            seed: Seed random pour reproductibilité
        """
        if seed is not None:
            np.random.seed(seed)
        
        # Permutation table pour Perlin
        self.p = np.arange(256, dtype=int)
        np.random.shuffle(self.p)
        self.p = np.concatenate([self.p, self.p])  # Dupliquer pour wrap-around
    
    def fade(self, t):
        """Fade function: 6t^5 - 15t^4 + 10t^3 (supports scalars and arrays)"""
        return t * t * t * (t * (t * 6 - 15) + 10)
    
    def lerp(self, t, a, b):
        """Linear interpolation (supports scalars and arrays)"""
        return a + t * (b - a)
    
    def grad(self, hash_val: int, x: float) -> float:
        """
        Gradient function 1D avec plus de variation.
        Utilise hash pour choisir entre différents gradients.
        """
        # Utiliser bits du hash pour variation
        h = hash_val & 15  # 16 variations possibles
        # Gradients: -1, -0.5, 0.5, 1 multipliés par x
        grad_val = 1.0 + (h & 7) / 4.0  # Range [1.0, 2.75]
        if h & 8:
            grad_val = -grad_val
        return grad_val * x
    
    def noise(self, x: float) -> float:
        """
        Calcule Perlin noise 1D à position x.
        
        Args:
            x: Position (peut être float)
        
        Returns:
            Valeur noise [-1, 1]
        """
        # Trouver unit cube contenant point
        X = int(np.floor(x)) & 255
        
        # Position relative dans cube
        x_frac = x - np.floor(x)
        
        # Fade curve
        u = self.fade(x_frac)
        
        # Hash coordinates - utiliser des offsets différents pour éviter symétrie
        a = self.p[X]
        b = self.p[X + 1]
        
        # Blended results between two gradients
        grad_a = self.grad(a, x_frac)
        grad_b = self.grad(b, x_frac - 1.0)
        
        # Interpoler avec fade
        result = self.lerp(u, grad_a, grad_b)
        
        # Ajouter offset basé sur hash pour variation même à x entier
        if x_frac == 0.0:
            result += (a % 16 - 8) / 32.0  # Petit offset [-0.25, 0.25]
        
        return np.clip(result, -1.0, 1.0)
    
    def octave_noise(self, x: float, octaves: int = 4, 
                     persistence: float = 0.5) -> float:
        """
        Perlin noise multi-octave (fractal).
        
        Args:
            x: Position
            octaves: Nombre d'octaves (détails)
            persistence: Amplitude reduction per octave
        
        Returns:
            Valeur noise [-1, 1] combinée
        """
        total = 0.0
        frequency = 1.0
        amplitude = 1.0
        max_value = 0.0
        
        for _ in range(octaves):
            total += self.noise(x * frequency) * amplitude
            max_value += amplitude
            amplitude *= persistence
            frequency *= 2.0
        
        return total / max_value


# ============================================================================
# CLASSE PRINCIPALE: CinemaRigEngine
# ============================================================================

class CinemaRigEngine:
    """
    Moteur Cinema Camera Rig pour micro-shakes réalistes.
    
    Simule comportement caméra opérateur professionnel:
    - Micro-translations XY (Perlin noise)
    - Micro-rotation Z (roll subtil)
    - Breathing (zoom micro-variations)
    - Temporal smoothing (cohérence temporelle)
    """
    
    def __init__(
        self,
        shake_intensity: float = 0.015,
        breathing_amount: float = 0.005,
        roll_intensity: float = 0.002,
        perlin_octaves: int = 3,
        persistence: float = 0.6,
        temporal_smoothing: int = 5,
        subpixel_precision: bool = True,
        seed: Optional[int] = None
    ):
        """
        Initialise Cinema Rig engine.
        
        Args:
            shake_intensity: Amplitude micro-shakes (0.01-0.03 = 1-3%)
            breathing_amount: Amplitude breathing zoom (0.002-0.01)
            roll_intensity: Amplitude micro-rotation (0.001-0.005 radians)
            perlin_octaves: Nombre octaves Perlin (2-4)
            persistence: Persistence octaves (0.5-0.7)
            temporal_smoothing: Window smoothing temporel (frames)
            subpixel_precision: Utiliser interpolation sub-pixel
            seed: Seed pour reproductibilité
        """
        self.shake_intensity = shake_intensity
        self.breathing_amount = breathing_amount
        self.roll_intensity = roll_intensity
        self.perlin_octaves = perlin_octaves
        self.persistence = persistence
        self.temporal_smoothing = temporal_smoothing
        self.subpixel_precision = subpixel_precision
        
        # Générateur Perlin noise
        self.perlin = PerlinNoise(seed=seed)
        
        # Cache temporal smoothing
        self.motion_history_x = []
        self.motion_history_y = []
        self.motion_history_roll = []
        self.motion_history_breathing = []
        
        print(f"CinemaRigEngine initialisé:")
        print(f"  Shake intensity: {shake_intensity:.3f} ({shake_intensity*100:.1f}%)")
        print(f"  Breathing: {breathing_amount:.3f} ({breathing_amount*100:.2f}%)")
        print(f"  Roll: {roll_intensity:.4f} rad")
        print(f"  Perlin: {perlin_octaves} octaves, persistence={persistence}")
    
    
    def generate_motion_curve(
        self,
        num_frames: int,
        amplitude: float,
        frequency_scale: float = 0.1
    ) -> np.ndarray:
        """
        Génère courbe motion avec Perlin noise.
        
        Args:
            num_frames: Nombre frames
            amplitude: Amplitude mouvement
            frequency_scale: Échelle fréquence (0.05-0.2, plus bas = plus lent)
        
        Returns:
            Array motion values [num_frames]
        """
        motion_curve = np.zeros(num_frames, dtype=np.float32)
        
        for i in range(num_frames):
            # Position temporelle dans espace Perlin
            t = i * frequency_scale
            
            # Générer Perlin noise multi-octave
            noise_val = self.perlin.octave_noise(
                t,
                octaves=self.perlin_octaves,
                persistence=self.persistence
            )
            
            # Appliquer amplitude
            motion_curve[i] = noise_val * amplitude
        
        return motion_curve
    
    
    def apply_temporal_smoothing(
        self,
        motion_curve: np.ndarray,
        window: int
    ) -> np.ndarray:
        """
        Applique smoothing temporel (moving average).
        
        Args:
            motion_curve: Courbe motion brute
            window: Taille fenêtre smoothing
        
        Returns:
            Courbe smoothed
        """
        if window <= 1:
            return motion_curve
        
        # Convolution avec kernel uniforme
        kernel = np.ones(window) / window
        
        # Pad pour éviter edge effects
        padded = np.pad(motion_curve, (window//2, window//2), mode='edge')
        smoothed = np.convolve(padded, kernel, mode='valid')
        
        return smoothed.astype(np.float32)
    
    
    def apply_shake_to_frame(
        self,
        frame: np.ndarray,
        offset_x: float,
        offset_y: float,
        roll_angle: float,
        breathing_scale: float
    ) -> np.ndarray:
        """
        Applique shake à un frame (translation + rotation + breathing).
        
        Args:
            frame: Frame BGR
            offset_x: Translation X (pixels)
            offset_y: Translation Y (pixels)
            roll_angle: Rotation Z (radians)
            breathing_scale: Scale breathing (1.0 = neutre)
        
        Returns:
            Frame avec shake appliqué
        """
        h, w = frame.shape[:2]
        center = (w / 2, h / 2)
        
        # Matrice transformation combinée
        # 1. Breathing (scale)
        scale_matrix = cv2.getRotationMatrix2D(center, 0, breathing_scale)
        
        # 2. Rotation (roll)
        roll_deg = np.degrees(roll_angle)
        rotation_matrix = cv2.getRotationMatrix2D(center, roll_deg, 1.0)
        
        # 3. Translation
        translation_matrix = np.float32([
            [1, 0, offset_x],
            [0, 1, offset_y]
        ])
        
        # Combiner transformations (ordre: scale -> rotate -> translate)
        # Note: OpenCV combine matrices par multiplication
        combined_matrix = rotation_matrix.copy()
        combined_matrix[0, 2] += offset_x
        combined_matrix[1, 2] += offset_y
        
        # Appliquer breathing via scale
        combined_matrix[0, 0] *= breathing_scale
        combined_matrix[0, 1] *= breathing_scale
        combined_matrix[1, 0] *= breathing_scale
        combined_matrix[1, 1] *= breathing_scale
        
        # Warp avec interpolation
        if self.subpixel_precision:
            result = cv2.warpAffine(
                frame,
                combined_matrix,
                (w, h),
                flags=cv2.INTER_LANCZOS4,  # Haute qualité
                borderMode=cv2.BORDER_REFLECT_101
            )
        else:
            result = cv2.warpAffine(
                frame,
                combined_matrix,
                (w, h),
                flags=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REFLECT_101
            )
        
        return result
    
    
    def process_frames(
        self,
        frames: List[np.ndarray],
        verbose: bool = True
    ) -> List[np.ndarray]:
        """
        Applique Cinema Rig à séquence frames.
        
        Args:
            frames: Liste frames BGR
            verbose: Afficher progression
        
        Returns:
            Liste frames avec cinema rig appliqué
        """
        if not frames:
            return []
        
        num_frames = len(frames)
        h, w = frames[0].shape[:2]
        
        if verbose:
            print(f"\nCinema Rig: traitement {num_frames} frames ({w}x{h})...")
        
        # Générer courbes motion Perlin
        if verbose:
            print("  Génération courbes Perlin...")
        
        # Shake XY (fréquences différentes pour naturel)
        motion_x = self.generate_motion_curve(
            num_frames,
            amplitude=w * self.shake_intensity,
            frequency_scale=0.12  # Légèrement plus rapide
        )
        motion_y = self.generate_motion_curve(
            num_frames,
            amplitude=h * self.shake_intensity,
            frequency_scale=0.08  # Légèrement plus lent (différence naturelle)
        )
        
        # Roll micro-rotation
        motion_roll = self.generate_motion_curve(
            num_frames,
            amplitude=self.roll_intensity,
            frequency_scale=0.05  # Très lent (roll subtil)
        )
        
        # Breathing zoom
        motion_breathing = self.generate_motion_curve(
            num_frames,
            amplitude=self.breathing_amount,
            frequency_scale=0.06  # Lent (respiration)
        )
        
        # Appliquer temporal smoothing
        if self.temporal_smoothing > 1:
            if verbose:
                print(f"  Smoothing temporel (window={self.temporal_smoothing})...")
            
            motion_x = self.apply_temporal_smoothing(motion_x, self.temporal_smoothing)
            motion_y = self.apply_temporal_smoothing(motion_y, self.temporal_smoothing)
            motion_roll = self.apply_temporal_smoothing(motion_roll, self.temporal_smoothing)
            motion_breathing = self.apply_temporal_smoothing(motion_breathing, self.temporal_smoothing)
        
        # Appliquer shake à chaque frame
        if verbose:
            print("  Application micro-shakes...")
        
        result_frames = []
        
        # Optimisation: pré-calculer matrices de transformation
        transform_matrices = []
        for i in range(num_frames):
            breathing_scale = 1.0 + motion_breathing[i]
            
            # Centre rotation/scale
            center_x = w / 2.0
            center_y = h / 2.0
            
            # Matrice rotation + scale
            M_rot = cv2.getRotationMatrix2D(
                (center_x, center_y),
                motion_roll[i],
                breathing_scale
            )
            
            # Ajouter translation
            M_rot[0, 2] += motion_x[i]
            M_rot[1, 2] += motion_y[i]
            
            transform_matrices.append(M_rot)
        
        # Appliquer transformations (vectorisé si possible)
        interpolation = cv2.INTER_LANCZOS4 if self.subpixel_precision else cv2.INTER_LINEAR
        
        for i, frame in enumerate(frames):
            shaken_frame = cv2.warpAffine(
                frame,
                transform_matrices[i],
                (w, h),
                flags=interpolation,
                borderMode=cv2.BORDER_REFLECT_101
            )
            
            result_frames.append(shaken_frame)
            
            if verbose and (i + 1) % 30 == 0:
                print(f"    Frame {i+1}/{num_frames}")
        
        if verbose:
            print(f"  ✓ Cinema Rig terminé ({num_frames} frames)")
        
        return result_frames


# ============================================================================
# API PUBLIQUE: apply_cinema_rig_to_frames
# ============================================================================

def apply_cinema_rig_to_frames(
    frames: List[np.ndarray],
    shake_intensity: float = 0.015,
    breathing_amount: float = 0.005,
    roll_intensity: float = 0.002,
    quality: str = "balanced",
    seed: Optional[int] = None,
    verbose: bool = True
) -> List[np.ndarray]:
    """
    Applique Cinema Camera Rig à séquence frames.
    
    Args:
        frames: Liste frames BGR
        shake_intensity: Amplitude shakes (0.01-0.03 = 1-3%)
        breathing_amount: Amplitude breathing (0.002-0.01)
        roll_intensity: Amplitude roll (0.001-0.005 radians)
        quality: Preset qualité ("fast", "balanced", "cinematic")
        seed: Seed pour reproductibilité
        verbose: Afficher progression
    
    Returns:
        Liste frames avec cinema rig appliqué
    """
    if not frames:
        return []
    
    # Single frame: retourner inchangée (pas de shake sur 1 frame)
    if len(frames) == 1:
        if verbose:
            print("\n[Cinema Rig] ⚠ Single frame: skip (pas de motion)")
        return frames
    
    # Charger preset qualité
    if quality in QUALITY_PRESETS:
        preset = QUALITY_PRESETS[quality]
        perlin_octaves = preset["perlin_octaves"]
        persistence = preset["persistence"]
        temporal_smoothing = preset["temporal_smoothing"]
        subpixel_precision = preset["subpixel_precision"]
        
        if verbose:
            print(f"\n=== CINEMA RIG: {quality.upper()} ===")
            print(f"Description: {preset['description']}")
    else:
        # Valeurs par défaut
        perlin_octaves = 3
        persistence = 0.6
        temporal_smoothing = 5
        subpixel_precision = True
    
    # Créer engine
    engine = CinemaRigEngine(
        shake_intensity=shake_intensity,
        breathing_amount=breathing_amount,
        roll_intensity=roll_intensity,
        perlin_octaves=perlin_octaves,
        persistence=persistence,
        temporal_smoothing=temporal_smoothing,
        subpixel_precision=subpixel_precision,
        seed=seed
    )
    
    # Traiter frames
    return engine.process_frames(frames, verbose=verbose)


# ============================================================================
# UTILITAIRES: get_cinema_rig_presets
# ============================================================================

def get_cinema_rig_presets(preset_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Récupère configuration preset Cinema Rig.
    
    Args:
        preset_name: Nom preset (None = tous)
    
    Returns:
        Dict config preset(s)
    """
    if preset_name is None:
        return QUALITY_PRESETS
    
    if preset_name not in QUALITY_PRESETS:
        raise ValueError(f"Preset inconnu: {preset_name}. Disponibles: {list(QUALITY_PRESETS.keys())}")
    
    return QUALITY_PRESETS[preset_name]


def list_available_presets() -> List[str]:
    """Liste tous presets qualité disponibles."""
    return list(QUALITY_PRESETS.keys())


# ============================================================================
# UTILITAIRES: Analyse motion curves
# ============================================================================

def visualize_motion_curves(
    frames: List[np.ndarray],
    shake_intensity: float = 0.015,
    quality: str = "balanced",
    output_path: str = "cinema_rig_curves.png"
) -> None:
    """
    Visualise courbes motion Perlin générées.
    
    Args:
        frames: Liste frames (pour dimensions)
        shake_intensity: Amplitude shakes
        quality: Preset qualité
        output_path: Chemin sauvegarde graphique
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("⚠ Matplotlib requis pour visualisation: pip install matplotlib")
        return
    
    if not frames:
        return
    
    num_frames = len(frames)
    h, w = frames[0].shape[:2]
    
    # Créer engine
    preset = QUALITY_PRESETS.get(quality, QUALITY_PRESETS["balanced"])
    
    engine = CinemaRigEngine(
        shake_intensity=shake_intensity,
        perlin_octaves=preset["perlin_octaves"],
        persistence=preset["persistence"],
        temporal_smoothing=preset["temporal_smoothing"]
    )
    
    # Générer courbes
    motion_x = engine.generate_motion_curve(num_frames, w * shake_intensity, 0.12)
    motion_y = engine.generate_motion_curve(num_frames, h * shake_intensity, 0.08)
    motion_roll = engine.generate_motion_curve(num_frames, 0.002, 0.05)
    motion_breathing = engine.generate_motion_curve(num_frames, 0.005, 0.06)
    
    # Smoothing
    if engine.temporal_smoothing > 1:
        motion_x = engine.apply_temporal_smoothing(motion_x, engine.temporal_smoothing)
        motion_y = engine.apply_temporal_smoothing(motion_y, engine.temporal_smoothing)
        motion_roll = engine.apply_temporal_smoothing(motion_roll, engine.temporal_smoothing)
        motion_breathing = engine.apply_temporal_smoothing(motion_breathing, engine.temporal_smoothing)
    
    # Plot
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f'Cinema Rig Motion Curves - {quality.upper()}', fontsize=16)
    
    frame_numbers = np.arange(num_frames)
    
    # Translation X
    axes[0, 0].plot(frame_numbers, motion_x, 'b-', linewidth=1.5)
    axes[0, 0].set_title('Shake X (horizontal)')
    axes[0, 0].set_xlabel('Frame')
    axes[0, 0].set_ylabel('Offset (pixels)')
    axes[0, 0].grid(True, alpha=0.3)
    
    # Translation Y
    axes[0, 1].plot(frame_numbers, motion_y, 'g-', linewidth=1.5)
    axes[0, 1].set_title('Shake Y (vertical)')
    axes[0, 1].set_xlabel('Frame')
    axes[0, 1].set_ylabel('Offset (pixels)')
    axes[0, 1].grid(True, alpha=0.3)
    
    # Roll rotation
    axes[1, 0].plot(frame_numbers, np.degrees(motion_roll), 'r-', linewidth=1.5)
    axes[1, 0].set_title('Roll (rotation Z)')
    axes[1, 0].set_xlabel('Frame')
    axes[1, 0].set_ylabel('Angle (degrees)')
    axes[1, 0].grid(True, alpha=0.3)
    
    # Breathing
    axes[1, 1].plot(frame_numbers, motion_breathing * 100, 'm-', linewidth=1.5)
    axes[1, 1].set_title('Breathing (zoom variation)')
    axes[1, 1].set_xlabel('Frame')
    axes[1, 1].set_ylabel('Scale variation (%)')
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"✓ Courbes sauvegardées: {output_path}")
    plt.close()


# ============================================================================
# MAIN: Test rapide
# ============================================================================

if __name__ == "__main__":
    print("="*80)
    print("=== CINEMA RIG - Test Module ===")
    print("="*80)
    
    # Lister presets
    print("\nPresets disponibles:")
    for preset_name in list_available_presets():
        config = get_cinema_rig_presets(preset_name)
        print(f"  • {preset_name.upper()}: {config['description']}")
    
    # Créer frames test
    print("\nCréation frames test...")
    num_frames = 90  # 3 secondes @ 30fps
    h, w = 720, 1280
    
    frames = []
    for i in range(num_frames):
        frame = np.zeros((h, w, 3), dtype=np.uint8)
        
        # Gradient
        for y in range(h):
            intensity = int((y / h) * 200 + 50)
            frame[y, :] = (intensity, intensity * 0.9, intensity * 0.8)
        
        # Grid référence
        for x in range(0, w, 100):
            cv2.line(frame, (x, 0), (x, h), (255, 255, 255), 1)
        for y in range(0, h, 100):
            cv2.line(frame, (0, y), (w, y), (255, 255, 255), 1)
        
        # Numéro frame
        cv2.putText(frame, f"Frame {i}", (50, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        
        frames.append(frame)
    
    print(f"✓ {len(frames)} frames créés ({w}x{h})")
    
    # Test preset BALANCED
    print("\nTest preset BALANCED...")
    result_frames = apply_cinema_rig_to_frames(
        frames,
        shake_intensity=0.015,
        breathing_amount=0.005,
        quality="balanced",
        verbose=True
    )
    
    # Sauvegarder premier et dernier frame
    cv2.imwrite("test_cinema_rig_frame0.jpg", result_frames[0])
    cv2.imwrite("test_cinema_rig_frame89.jpg", result_frames[-1])
    print("✓ Frames test sauvegardés")
    
    # Visualiser courbes (si matplotlib disponible)
    try:
        visualize_motion_curves(frames, quality="balanced")
    except:
        print("⚠ Matplotlib non disponible - skip visualisation courbes")
    
    print("\n" + "="*80)
    print("Module Cinema Rig opérationnel! 🎬")
    print("="*80)

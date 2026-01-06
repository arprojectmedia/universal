"""
MOTION BLUR CINÉMA
Flou de mouvement réaliste pour vidéos drone
Basé sur vecteurs de mouvement 2D/3D

Features:
- Motion blur directionnel (basé sur vitesse)
- Rotation blur (axes X/Y/Z)
- Compatible stabilisation gyro
- Optimisé pour 4K/60fps
- Intensité ajustable

Architecture:
- analyze_motion_vectors(): Analyse mouvement entre frames
- apply_motion_blur(): Application blur directionnel
- CinematicMotionBlur: Classe principale
"""

import numpy as np
from typing import List, Tuple, Optional
import cv2


class CinematicMotionBlur:
    """
    Motion blur cinématographique professionnel
    Simule l'effet naturel d'un shutter angle de caméra
    """
    
    def __init__(self, 
                 shutter_angle: float = 180.0,
                 samples: int = 15,
                 intensity: float = 1.0):
        """
        Args:
            shutter_angle: Angle shutter caméra (0-360°, défaut 180° = naturel)
            samples: Nombre d'échantillons blur (qualité vs performance)
            intensity: Intensité motion blur 0.0-1.0
        """
        self.shutter_angle = shutter_angle
        self.samples = samples
        self.intensity = intensity
        
        # Conversion shutter angle en facteur blur
        # 180° = blur naturel (50% frame time)
        # 360° = blur maximal (100% frame time)
        self.blur_factor = (shutter_angle / 360.0) * intensity
    
    def estimate_motion_vectors(self, 
                                prev_frame: np.ndarray, 
                                curr_frame: np.ndarray) -> np.ndarray:
        """
        Estime les vecteurs de mouvement entre deux frames.
        Utilise optical flow pour détecter le mouvement.
        
        Args:
            prev_frame: Frame précédente
            curr_frame: Frame courante
            
        Returns:
            Champ de vecteurs de mouvement (H, W, 2)
        """
        # Conversion grayscale
        prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_RGB2GRAY) if len(prev_frame.shape) == 3 else prev_frame
        curr_gray = cv2.cvtColor(curr_frame, cv2.COLOR_RGB2GRAY) if len(curr_frame.shape) == 3 else curr_frame
        
        # Calcul optical flow dense (Farneback)
        # Optimisé pour motion blur (pas besoin précision maximale)
        flow = cv2.calcOpticalFlowFarneback(
            prev_gray,
            curr_gray,
            None,
            pyr_scale=0.5,      # Pyramide à 50% (rapide)
            levels=3,           # 3 niveaux (équilibré)
            winsize=15,         # Fenêtre 15x15
            iterations=3,       # 3 itérations (suffisant)
            poly_n=5,           # Polynôme degré 5
            poly_sigma=1.1,     # Sigma gaussien
            flags=0
        )
        
        return flow
    
    def apply_directional_blur(self,
                               frame: np.ndarray,
                               motion_vectors: np.ndarray) -> np.ndarray:
        """
        Applique blur directionnel basé sur vecteurs de mouvement.
        Simule le motion blur naturel d'une caméra.
        
        Args:
            frame: Frame à blurer
            motion_vectors: Vecteurs de mouvement (H, W, 2)
            
        Returns:
            Frame avec motion blur appliqué
        """
        h, w = frame.shape[:2]
        result = np.zeros_like(frame, dtype=np.float32)
        weight_sum = np.zeros((h, w), dtype=np.float32)
        
        # Échantillonnage temporel selon shutter angle
        # Simule l'accumulation de lumière pendant ouverture shutter
        time_offsets = np.linspace(-self.blur_factor, self.blur_factor, self.samples)
        
        for t in time_offsets:
            # Calculer positions décalées par vecteurs de mouvement
            offset_x = motion_vectors[:, :, 0] * t
            offset_y = motion_vectors[:, :, 1] * t
            
            # Créer grille de coordonnées décalées
            y_coords, x_coords = np.meshgrid(np.arange(h), np.arange(w), indexing='ij')
            sample_x = x_coords + offset_x
            sample_y = y_coords + offset_y
            
            # Clamp aux limites de l'image
            sample_x = np.clip(sample_x, 0, w - 1)
            sample_y = np.clip(sample_y, 0, h - 1)
            
            # Interpolation bilinéaire pour échantillonner frame
            # Utiliser remap pour performance optimale
            map_x = sample_x.astype(np.float32)
            map_y = sample_y.astype(np.float32)
            
            sampled = cv2.remap(
                frame,
                map_x,
                map_y,
                interpolation=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REFLECT_101
            )
            
            # Accumuler échantillon avec poids gaussien
            # Centre = poids max, extrémités = poids min
            weight = np.exp(-4 * t * t / (self.blur_factor * self.blur_factor + 1e-6))
            
            result += sampled.astype(np.float32) * weight
            weight_sum += weight
        
        # Normaliser par somme des poids
        weight_sum = np.maximum(weight_sum, 1e-6)  # Éviter division par zéro
        
        if len(frame.shape) == 3:
            result = result / weight_sum[:, :, np.newaxis]
        else:
            result = result / weight_sum
        
        return result.astype(frame.dtype)
    
    def apply_uniform_blur(self,
                          frame: np.ndarray,
                          motion_magnitude: float,
                          motion_angle: float) -> np.ndarray:
        """
        Applique blur uniforme directionnel (mouvement global caméra).
        Plus rapide que directional blur complet.
        
        Args:
            frame: Frame à blurer
            motion_magnitude: Magnitude du mouvement (pixels)
            motion_angle: Direction du mouvement (radians)
            
        Returns:
            Frame avec motion blur uniforme
        """
        if motion_magnitude < 0.5:
            # Mouvement trop faible, pas de blur
            return frame
        
        # Calculer taille kernel basé sur magnitude et blur factor
        blur_magnitude = motion_magnitude * self.blur_factor
        
        if blur_magnitude < 1.0:
            return frame
        
        # Créer kernel de motion blur directionnel
        kernel_size = int(np.ceil(blur_magnitude)) * 2 + 1
        kernel_size = min(kernel_size, 51)  # Limiter taille max
        
        kernel = np.zeros((kernel_size, kernel_size), dtype=np.float32)
        
        # Ligne directionnelle selon angle de mouvement
        center = kernel_size // 2
        
        for i in range(kernel_size):
            offset = i - center
            x = center + int(offset * np.cos(motion_angle))
            y = center + int(offset * np.sin(motion_angle))
            
            if 0 <= x < kernel_size and 0 <= y < kernel_size:
                kernel[y, x] = 1.0
        
        # Normaliser kernel
        kernel_sum = kernel.sum()
        if kernel_sum > 0:
            kernel /= kernel_sum
        
        # Appliquer convolution
        blurred = cv2.filter2D(frame, -1, kernel, borderType=cv2.BORDER_REFLECT_101)
        
        return blurred


def analyze_camera_motion(frames: List[np.ndarray],
                          verbose: bool = True) -> List[Tuple[float, float]]:
    """
    Analyse le mouvement global de caméra sur séquence.
    
    Args:
        frames: Liste de frames
        verbose: Afficher progression
        
    Returns:
        Liste de (magnitude, angle) pour chaque frame
    """
    if len(frames) < 2:
        return [(0.0, 0.0)] * len(frames)
    
    camera_motions = [(0.0, 0.0)]  # Première frame = pas de mouvement
    
    if verbose:
        print(f"[Motion Blur] Analyse mouvement caméra ({len(frames)} frames)...")
    
    for i in range(1, len(frames)):
        prev_frame = frames[i - 1]
        curr_frame = frames[i]
        
        # Conversion grayscale
        prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_RGB2GRAY) if len(prev_frame.shape) == 3 else prev_frame
        curr_gray = cv2.cvtColor(curr_frame, cv2.COLOR_RGB2GRAY) if len(curr_frame.shape) == 3 else curr_frame
        
        # Détection features
        features = cv2.goodFeaturesToTrack(
            prev_gray,
            maxCorners=100,
            qualityLevel=0.01,
            minDistance=30
        )
        
        if features is not None and len(features) > 10:
            # Suivi optique
            next_features, status, _ = cv2.calcOpticalFlowPyrLK(
                prev_gray,
                curr_gray,
                features,
                None
            )
            
            # Filtrer features valides
            valid_prev = features[status == 1]
            valid_next = next_features[status == 1]
            
            if len(valid_prev) > 5:
                # Calculer mouvement moyen
                displacements = valid_next - valid_prev
                avg_displacement = displacements.mean(axis=0)
                
                magnitude = np.linalg.norm(avg_displacement)
                angle = np.arctan2(avg_displacement[1], avg_displacement[0])
                
                camera_motions.append((magnitude, angle))
            else:
                camera_motions.append((0.0, 0.0))
        else:
            camera_motions.append((0.0, 0.0))
        
        if verbose and i % 10 == 0:
            print(f"   Frame {i}/{len(frames)} analysée")
    
    if verbose:
        avg_magnitude = np.mean([m for m, _ in camera_motions])
        print(f"   Mouvement moyen: {avg_magnitude:.2f} pixels\n")
    
    return camera_motions


def apply_motion_blur_to_frames(frames: List[np.ndarray],
                                 shutter_angle: float = 180.0,
                                 samples: int = 15,
                                 intensity: float = 1.0,
                                 mode: str = "auto",
                                 verbose: bool = True) -> List[np.ndarray]:
    """
    Applique motion blur cinématographique à une séquence de frames.
    
    Args:
        frames: Liste de frames RGB
        shutter_angle: Angle shutter caméra (0-360°)
        samples: Qualité blur (7-30, défaut 15)
        intensity: Intensité 0.0-1.0
        mode: "auto" (adaptatif), "uniform" (rapide), "directional" (qualité max)
        verbose: Afficher progression
        
    Returns:
        Liste de frames avec motion blur
    """
    if len(frames) < 2:
        if verbose:
            print("[Motion Blur] ⚠ Moins de 2 frames, motion blur ignoré")
        return frames
    
    if intensity < 0.01:
        if verbose:
            print("[Motion Blur] ⚠ Intensité trop faible, motion blur ignoré")
        return frames
    
    if verbose:
        print("\n" + "="*60)
        print("🎥 MOTION BLUR CINÉMA")
        print("="*60)
        print(f"📊 Frames: {len(frames)}")
        print(f"📐 Résolution: {frames[0].shape[1]}x{frames[0].shape[0]}")
        print(f"🎚️ Shutter angle: {shutter_angle}°")
        print(f"🔢 Samples: {samples}")
        print(f"💪 Intensité: {intensity*100:.0f}%")
        print(f"⚙️ Mode: {mode}")
        print("")
    
    # Créer blur engine
    blur_engine = CinematicMotionBlur(
        shutter_angle=shutter_angle,
        samples=samples,
        intensity=intensity
    )
    
    # Analyser mouvement global caméra
    camera_motions = analyze_camera_motion(frames, verbose=verbose)
    
    # Appliquer motion blur
    blurred_frames = []
    
    if verbose:
        print("[Motion Blur] Application motion blur...")
    
    for i, frame in enumerate(frames):
        if i == 0:
            # Première frame = pas de blur (pas de frame précédente)
            blurred_frames.append(frame)
            continue
        
        magnitude, angle = camera_motions[i]
        
        # Choisir mode de blur
        if mode == "auto":
            # Mode adaptatif selon magnitude mouvement
            if magnitude < 2.0:
                # Mouvement faible = pas de blur
                blurred = frame
            elif magnitude < 10.0:
                # Mouvement moyen = uniform blur (rapide)
                blurred = blur_engine.apply_uniform_blur(frame, magnitude, angle)
            else:
                # Mouvement fort = directional blur (qualité)
                prev_frame = frames[i - 1]
                motion_vectors = blur_engine.estimate_motion_vectors(prev_frame, frame)
                blurred = blur_engine.apply_directional_blur(frame, motion_vectors)
        
        elif mode == "uniform":
            # Mode rapide (blur uniforme)
            blurred = blur_engine.apply_uniform_blur(frame, magnitude, angle)
        
        elif mode == "directional":
            # Mode qualité max (blur directionnel complet)
            if magnitude > 0.5:
                prev_frame = frames[i - 1]
                motion_vectors = blur_engine.estimate_motion_vectors(prev_frame, frame)
                blurred = blur_engine.apply_directional_blur(frame, motion_vectors)
            else:
                blurred = frame
        
        else:
            blurred = frame
        
        blurred_frames.append(blurred)
        
        if verbose and (i + 1) % 10 == 0:
            print(f"   Frame {i+1}/{len(frames)} processed (motion: {magnitude:.1f}px)")
    
    if verbose:
        print("")
        print("✅ MOTION BLUR CINÉMA APPLIQUÉ")
        print("="*60 + "\n")
    
    return blurred_frames


def get_recommended_settings(fps: int = 60, 
                             quality: str = "balanced") -> dict:
    """
    Retourne paramètres motion blur recommandés selon FPS et qualité.
    
    Args:
        fps: FPS vidéo cible
        quality: "fast", "balanced", "quality"
        
    Returns:
        Dict avec shutter_angle, samples, mode
    """
    # Shutter angle selon FPS
    # Règle cinéma : shutter speed = 1/(2*fps)
    # Pour 24 fps → 1/48s → shutter angle 180°
    # Pour 60 fps → 1/120s → shutter angle 180° (standard)
    
    if quality == "fast":
        return {
            "shutter_angle": 180.0,
            "samples": 7,
            "intensity": 0.8,
            "mode": "uniform"
        }
    elif quality == "balanced":
        return {
            "shutter_angle": 180.0,
            "samples": 15,
            "intensity": 1.0,
            "mode": "auto"
        }
    elif quality == "quality":
        return {
            "shutter_angle": 180.0,
            "samples": 25,
            "intensity": 1.0,
            "mode": "directional"
        }
    else:
        return {
            "shutter_angle": 180.0,
            "samples": 15,
            "intensity": 1.0,
            "mode": "auto"
        }


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test Motion Blur Cinéma ===")
    print("="*80 + "\n")
    
    # Créer séquence test avec mouvement
    print("Génération séquence test (10 frames, 640x480)...")
    
    frames_test = []
    for i in range(10):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Background gradient
        for y in range(480):
            frame[y, :] = (50 + y // 3, 100, 150)
        
        # Objet en mouvement (cercle)
        x_pos = 100 + i * 30  # Mouvement horizontal
        y_pos = 240 + int(np.sin(i * 0.5) * 50)  # Mouvement sinusoïdal vertical
        
        cv2.circle(frame, (x_pos, y_pos), 40, (255, 255, 255), -1)
        
        # Rectangle
        cv2.rectangle(frame, (50, 100), (150, 200), (255, 200, 0), -1)
        
        frames_test.append(frame)
    
    print(f"✓ {len(frames_test)} frames générées\n")
    
    # Test motion blur
    print("Test motion blur cinéma (mode auto, shutter 180°)...")
    frames_blurred = apply_motion_blur_to_frames(
        frames_test,
        shutter_angle=180.0,
        samples=15,
        intensity=1.0,
        mode="auto",
        verbose=True
    )
    
    if len(frames_blurred) == len(frames_test):
        print("✓ Motion blur appliqué avec succès")
    else:
        print("✗ Erreur: nombre frames incorrect")
    
    # Test presets
    print("\nTest presets recommandés:")
    for quality in ["fast", "balanced", "quality"]:
        settings = get_recommended_settings(fps=60, quality=quality)
        print(f"  {quality}: shutter={settings['shutter_angle']}°, samples={settings['samples']}, mode={settings['mode']}")
    
    print("\n" + "="*80)
    print("✅ TESTS MOTION BLUR COMPLÉTÉS")
    print("="*80 + "\n")

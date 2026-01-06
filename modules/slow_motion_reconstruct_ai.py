"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║           SLOW MOTION RECONSTRUCT AI - UNIVERSAL PRO                       ║
║       Amélioration ralenti (lissage mouvement, réduction saccades)         ║
║                                                                            ║
║  • Interpolation optique légère (sans IA lourde)                          ║
║  • Lissage trajectoires mouvement                                         ║
║  • Modes : light, medium (pas de mode heavy/AI)                           ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import cv2
import numpy as np
from typing import List, Optional, Tuple

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

MODE_LIGHT = "light"
MODE_MEDIUM = "medium"

DEFAULT_MODE = MODE_LIGHT

# ═══════════════════════════════════════════════════════════════════════════
# OPTICAL FLOW (MOUVEMENT ENTRE FRAMES)
# ═══════════════════════════════════════════════════════════════════════════

def compute_optical_flow(frame1: np.ndarray, 
                         frame2: np.ndarray,
                         quality: str = "medium") -> np.ndarray:
    """
    Calcule optical flow entre 2 frames (vecteurs mouvement).
    
    Args:
        frame1: Frame BGR uint8 (t)
        frame2: Frame BGR uint8 (t+1)
        quality: "light" ou "medium"
        
    Returns:
        Flow field (H, W, 2) avec dx, dy pour chaque pixel
    """
    gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
    
    # Paramètres Farneback selon qualité
    if quality == "medium":
        pyr_scale = 0.5
        levels = 3
        winsize = 15
        iterations = 3
        poly_n = 5
    else:  # light
        pyr_scale = 0.5
        levels = 2
        winsize = 10
        iterations = 2
        poly_n = 5
    
    flow = cv2.calcOpticalFlowFarneback(
        gray1, gray2,
        None,
        pyr_scale=pyr_scale,
        levels=levels,
        winsize=winsize,
        iterations=iterations,
        poly_n=poly_n,
        poly_sigma=1.2,
        flags=0
    )
    
    return flow


# ═══════════════════════════════════════════════════════════════════════════
# INTERPOLATION FRAME (T + ALPHA)
# ═══════════════════════════════════════════════════════════════════════════

def interpolate_frame(frame1: np.ndarray,
                      frame2: np.ndarray,
                      flow: np.ndarray,
                      alpha: float = 0.5) -> np.ndarray:
    """
    Interpole un frame entre frame1 et frame2 en utilisant optical flow.
    
    Args:
        frame1: Frame BGR uint8 (t)
        frame2: Frame BGR uint8 (t+1)
        flow: Flow field de frame1 vers frame2
        alpha: Position temporelle (0.0 = frame1, 1.0 = frame2)
        
    Returns:
        Frame interpolé BGR uint8
    """
    h, w = frame1.shape[:2]
    
    # Créer grille coordonnées
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    
    # Appliquer flow avec facteur alpha
    x_new = x + flow[:, :, 0] * alpha
    y_new = y + flow[:, :, 1] * alpha
    
    # Remapper frame1 vers position intermédiaire
    interpolated = cv2.remap(
        frame1,
        x_new,
        y_new,
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE
    )
    
    # Blend avec frame2 inversé (pour stabilité)
    x_back = x - flow[:, :, 0] * (1 - alpha)
    y_back = y - flow[:, :, 1] * (1 - alpha)
    
    frame2_remapped = cv2.remap(
        frame2,
        x_back,
        y_back,
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE
    )
    
    # Blend 50/50 pour plus de stabilité
    result = cv2.addWeighted(interpolated, 0.5, frame2_remapped, 0.5, 0)
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# LISSAGE MOUVEMENT (BUFFER FRAMES)
# ═══════════════════════════════════════════════════════════════════════════

def smooth_motion_buffer(frames: List[np.ndarray],
                         strength: float = 0.5) -> List[np.ndarray]:
    """
    Lisse mouvement entre plusieurs frames (anti-saccades).
    
    Args:
        frames: Liste de frames BGR uint8 (minimum 3)
        strength: Force lissage (0.0-1.0)
        
    Returns:
        Liste frames lissés
    """
    if len(frames) < 3 or strength == 0:
        return frames
    
    smoothed = [frames[0].copy()]  # Premier frame inchangé
    
    for i in range(1, len(frames) - 1):
        prev_frame = frames[i - 1].astype(np.float32)
        curr_frame = frames[i].astype(np.float32)
        next_frame = frames[i + 1].astype(np.float32)
        
        # Moyenne pondérée temporelle
        weight_curr = 1.0 - strength
        weight_neighbors = strength / 2.0
        
        smoothed_frame = (
            prev_frame * weight_neighbors +
            curr_frame * weight_curr +
            next_frame * weight_neighbors
        )
        
        smoothed.append(np.clip(smoothed_frame, 0, 255).astype(np.uint8))
    
    smoothed.append(frames[-1].copy())  # Dernier frame inchangé
    
    return smoothed


# ═══════════════════════════════════════════════════════════════════════════
# TRAITEMENT COMPLET SLOW MOTION RECONSTRUCT
# ═══════════════════════════════════════════════════════════════════════════

def enhance_slow_motion(frames: List[np.ndarray],
                        mode: str = DEFAULT_MODE,
                        smooth_strength: float = 0.5,
                        interpolate: bool = False,
                        verbose: bool = False) -> List[np.ndarray]:
    """
    Améliore ralenti (lissage + optionnellement interpolation).
    
    Args:
        frames: Liste frames BGR uint8
        mode: "light" ou "medium"
        smooth_strength: Force lissage (0.0-1.0)
        interpolate: Si True, ajoute frames interpolés (double FPS)
        verbose: Logs
        
    Returns:
        Liste frames améliorés (même nombre ou doublé si interpolate=True)
    """
    if not frames or len(frames) < 2:
        return frames
    
    if verbose:
        print(f"[SLOWMOTION] Début traitement ({len(frames)} frames, mode={mode})")
    
    # ÉTAPE 1: Lissage mouvement
    result = smooth_motion_buffer(frames, strength=smooth_strength)
    if verbose:
        print(f"[SLOWMOTION] Lissage appliqué (strength={smooth_strength:.2f})")
    
    # ÉTAPE 2: Interpolation optionnelle (double FPS)
    if interpolate:
        interpolated = []
        quality = mode
        
        for i in range(len(result) - 1):
            interpolated.append(result[i])
            
            # Calculer flow
            flow = compute_optical_flow(result[i], result[i + 1], quality=quality)
            
            # Interpoler frame à t+0.5
            mid_frame = interpolate_frame(result[i], result[i + 1], flow, alpha=0.5)
            interpolated.append(mid_frame)
        
        interpolated.append(result[-1])  # Dernier frame
        result = interpolated
        
        if verbose:
            print(f"[SLOWMOTION] Interpolation ajoutée ({len(result)} frames)")
    
    if verbose:
        print("[SLOWMOTION] ✓ Traitement terminé")
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# API SIMPLIFIÉE (SINGLE FRAME)
# ═══════════════════════════════════════════════════════════════════════════

def apply_slow_motion_single(frame: np.ndarray,
                             prev_frame: Optional[np.ndarray] = None,
                             next_frame: Optional[np.ndarray] = None,
                             smooth_strength: float = 0.5,
                             verbose: bool = False) -> np.ndarray:
    """
    Applique lissage ralenti sur frame unique (si frames adjacents disponibles).
    
    Args:
        frame: Frame courant BGR uint8
        prev_frame: Frame précédent (optionnel)
        next_frame: Frame suivant (optionnel)
        smooth_strength: Force lissage (0.0-1.0)
        verbose: Logs
        
    Returns:
        Frame lissé
    """
    if prev_frame is None and next_frame is None:
        return frame  # Pas de lissage possible
    
    frames = []
    if prev_frame is not None:
        frames.append(prev_frame)
    frames.append(frame)
    if next_frame is not None:
        frames.append(next_frame)
    
    smoothed = smooth_motion_buffer(frames, strength=smooth_strength)
    
    # Retourner frame central
    if prev_frame is not None:
        return smoothed[1]
    else:
        return smoothed[0]


# ═══════════════════════════════════════════════════════════════════════════
# PRESETS
# ═══════════════════════════════════════════════════════════════════════════

PRESETS = {
    "light": {
        "mode": MODE_LIGHT,
        "smooth_strength": 0.3,
        "interpolate": False
    },
    "medium": {
        "mode": MODE_MEDIUM,
        "smooth_strength": 0.5,
        "interpolate": False
    },
    "medium_interp": {
        "mode": MODE_MEDIUM,
        "smooth_strength": 0.5,
        "interpolate": True
    }
}

def apply_preset(frames: List[np.ndarray], preset_name: str = "light", verbose: bool = False) -> List[np.ndarray]:
    """
    Applique un preset Slow Motion Reconstruct.
    
    Args:
        frames: Liste frames BGR
        preset_name: light, medium, medium_interp
        verbose: Logs
        
    Returns:
        Liste frames améliorés
    """
    if preset_name not in PRESETS:
        preset_name = "light"
    
    params = PRESETS[preset_name]
    return enhance_slow_motion(frames, verbose=verbose, **params)


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("TEST MODULE SLOW MOTION RECONSTRUCT AI")
    print("=" * 80)
    
    # Test avec séquence synthétique
    print("\n[Test] Séquence synthétique (3 frames)")
    
    # Frame 1: carré gauche
    frame1 = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(frame1, (50, 190), (150, 290), (255, 255, 255), -1)
    
    # Frame 2: carré centre
    frame2 = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(frame2, (270, 190), (370, 290), (255, 255, 255), -1)
    
    # Frame 3: carré droite
    frame3 = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(frame3, (490, 190), (590, 290), (255, 255, 255), -1)
    
    frames = [frame1, frame2, frame3]
    
    # Appliquer preset medium
    result = apply_preset(frames, "medium", verbose=True)
    
    print(f"\n✓ Test terminé ({len(result)} frames)")
    print("=" * 80)

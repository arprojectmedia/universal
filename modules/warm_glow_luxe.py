"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                  WARM GLOW LUXE - UNIVERSAL PRO                            ║
║            Effet glow chaleureux pour ambiances luxury                     ║
║                                                                            ║
║  • Glow sélectif sur hautes lumières (lustres, bougies)                  ║
║  • Température chaude ajustable                                           ║
║  • Compatible avec effets existants (golden_hour, night_mode)             ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import cv2
import numpy as np
from typing import Tuple

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

DEFAULT_INTENSITY = 0.6
DEFAULT_RADIUS = 50
DEFAULT_THRESHOLD = 180
DEFAULT_WARMTH = 0.7

# ═══════════════════════════════════════════════════════════════════════════
# DÉTECTION ZONES LUMINEUSES (HAUTES LUMIÈRES)
# ═══════════════════════════════════════════════════════════════════════════

def create_highlight_mask(frame: np.ndarray,
                         threshold: int = DEFAULT_THRESHOLD) -> np.ndarray:
    """
    Crée masque des hautes lumières (zones à éclairer).
    
    Args:
        frame: Image BGR uint8
        threshold: Seuil luminosité (0-255)
        
    Returns:
        Masque float32 (0.0-1.0)
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Masque zones claires
    mask = np.clip((gray.astype(np.float32) - threshold) / (255 - threshold), 0, 1)
    
    # Adoucir masque (glow progressif)
    mask = cv2.GaussianBlur(mask, (31, 31), 0)
    
    return mask


# ═══════════════════════════════════════════════════════════════════════════
# GÉNÉRATION GLOW CHAUD
# ═══════════════════════════════════════════════════════════════════════════

def generate_warm_glow(frame: np.ndarray,
                       mask: np.ndarray,
                       radius: int = DEFAULT_RADIUS,
                       warmth: float = DEFAULT_WARMTH) -> np.ndarray:
    """
    Génère effet glow chaud sur zones masquées.
    
    Args:
        frame: Image BGR uint8
        mask: Masque hautes lumières (0.0-1.0)
        radius: Rayon blur glow
        warmth: Intensité chaleur (0.0-1.0)
        
    Returns:
        Image avec glow
    """
    frame_float = frame.astype(np.float32) / 255.0
    
    # Extraire hautes lumières
    highlights = frame_float * mask[:, :, np.newaxis]
    
    # Blur pour créer glow
    kernel_size = max(3, (radius * 2) | 1)  # Impair
    glow = cv2.GaussianBlur(highlights, (kernel_size, kernel_size), radius / 3.0)
    
    # Appliquer teinte chaude (orange-doré)
    # Renforcer rouge et vert, réduire bleu
    warm_tint = np.array([
        1.0 - warmth * 0.3,  # Bleu réduit
        1.0 + warmth * 0.1,  # Vert légèrement augmenté
        1.0 + warmth * 0.4   # Rouge augmenté
    ], dtype=np.float32)
    
    glow_warm = glow * warm_tint
    
    # Additionner glow sur image
    result = frame_float + glow_warm
    
    return (np.clip(result, 0, 1) * 255).astype(np.uint8)


# ═══════════════════════════════════════════════════════════════════════════
# AJUSTEMENT SATURATION ZONES GLOW
# ═══════════════════════════════════════════════════════════════════════════

def boost_glow_saturation(frame: np.ndarray,
                          mask: np.ndarray,
                          boost: float = 1.2) -> np.ndarray:
    """
    Augmente saturation dans zones glow (ambiance plus riche).
    
    Args:
        frame: Image BGR uint8
        mask: Masque hautes lumières (0.0-1.0)
        boost: Facteur boost saturation (1.0-2.0)
        
    Returns:
        Image avec saturation boostée
    """
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = cv2.split(hsv)
    
    # Boost saturation selon masque
    s_boosted = s * (1 + (boost - 1) * mask)
    s_boosted = np.clip(s_boosted, 0, 255)
    
    # Reconstruire
    hsv_boosted = cv2.merge([h, s_boosted, v])
    result = cv2.cvtColor(hsv_boosted.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# TRAITEMENT COMPLET WARM GLOW LUXE
# ═══════════════════════════════════════════════════════════════════════════

def apply_warm_glow_luxe(frame: np.ndarray,
                         intensity: float = DEFAULT_INTENSITY,
                         radius: int = DEFAULT_RADIUS,
                         threshold: int = DEFAULT_THRESHOLD,
                         warmth: float = DEFAULT_WARMTH,
                         saturation_boost: float = 1.15,
                         verbose: bool = False) -> np.ndarray:
    """
    Applique Warm Glow Luxe complet.
    
    Args:
        frame: Image BGR uint8
        intensity: Intensité globale (0.0-1.0)
        radius: Rayon glow (10-100)
        threshold: Seuil hautes lumières (150-230)
        warmth: Intensité chaleur (0.0-1.0)
        saturation_boost: Boost saturation (1.0-2.0)
        verbose: Logs
        
    Returns:
        Image avec glow chaud
    """
    if frame is None or frame.size == 0:
        return frame
    
    if verbose:
        print(f"[WARMGLOW] Début traitement (intensity={intensity:.2f}, radius={radius})")
    
    # ÉTAPE 1: Créer masque hautes lumières
    mask = create_highlight_mask(frame, threshold=threshold)
    if verbose:
        coverage = np.mean(mask > 0.1) * 100
        print(f"[WARMGLOW] Masque créé ({coverage:.1f}% zones lumineuses)")
    
    # ÉTAPE 2: Générer glow chaud
    result = generate_warm_glow(frame, mask, radius=radius, warmth=warmth)
    if verbose:
        print(f"[WARMGLOW] Glow généré (warmth={warmth:.2f})")
    
    # ÉTAPE 3: Boost saturation zones glow
    if saturation_boost > 1.0:
        result = boost_glow_saturation(result, mask, boost=saturation_boost)
        if verbose:
            print(f"[WARMGLOW] Saturation boostée ({saturation_boost:.2f}x)")
    
    # ÉTAPE 4: Blend avec original selon intensité
    result = cv2.addWeighted(frame, 1 - intensity, result, intensity, 0)
    
    if verbose:
        print("[WARMGLOW] ✓ Traitement terminé")
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# PRESETS
# ═══════════════════════════════════════════════════════════════════════════

PRESETS = {
    "subtle": {
        "intensity": 0.4,
        "radius": 30,
        "threshold": 200,
        "warmth": 0.5,
        "saturation_boost": 1.1
    },
    "balanced": {
        "intensity": 0.6,
        "radius": 50,
        "threshold": 180,
        "warmth": 0.7,
        "saturation_boost": 1.15
    },
    "strong": {
        "intensity": 0.8,
        "radius": 70,
        "threshold": 160,
        "warmth": 0.9,
        "saturation_boost": 1.25
    },
    "palace": {
        "intensity": 0.75,
        "radius": 60,
        "threshold": 170,
        "warmth": 0.85,
        "saturation_boost": 1.2
    },
    "candle": {
        "intensity": 0.7,
        "radius": 80,
        "threshold": 150,
        "warmth": 1.0,
        "saturation_boost": 1.3
    }
}

def apply_preset(frame: np.ndarray, preset_name: str = "balanced", verbose: bool = False) -> np.ndarray:
    """
    Applique un preset Warm Glow Luxe.
    
    Args:
        frame: Image BGR
        preset_name: subtle, balanced, strong, palace, candle
        verbose: Logs
        
    Returns:
        Image avec glow
    """
    if preset_name not in PRESETS:
        preset_name = "balanced"
    
    params = PRESETS[preset_name]
    return apply_warm_glow_luxe(frame, verbose=verbose, **params)


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("TEST MODULE WARM GLOW LUXE")
    print("=" * 80)
    
    # Test avec image synthétique
    print("\n[Test] Image synthétique avec sources lumineuses")
    test_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    test_frame[:, :] = [60, 80, 100]  # Fond sombre
    
    # Ajouter sources lumineuses (lustres, bougies)
    # Lustre central
    cv2.circle(test_frame, (640, 200), 80, (255, 255, 255), -1)
    
    # Bougies (petites sources)
    cv2.circle(test_frame, (300, 400), 30, (240, 240, 240), -1)
    cv2.circle(test_frame, (980, 420), 25, (235, 235, 235), -1)
    
    # Lampes murales
    cv2.rectangle(test_frame, (100, 150), (150, 250), (220, 220, 220), -1)
    cv2.rectangle(test_frame, (1130, 150), (1180, 250), (220, 220, 220), -1)
    
    # Appliquer preset palace
    result = apply_preset(test_frame, "palace", verbose=True)
    
    print("\n✓ Test terminé")
    print("=" * 80)

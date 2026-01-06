"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║              CINEMATONE DEPTH PLUS - UNIVERSAL PRO                         ║
║          Colorimétrie cinéma avec profondeur & micro-contraste             ║
║                                                                            ║
║  • Grading cinéma (tons peau, teintes ombres/hautes lumières)            ║
║  • Micro-contraste texture (détails préservés)                            ║
║  • Modes : soft, medium, strong                                           ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import cv2
import numpy as np
from typing import Tuple, Optional

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

# Modes d'intensité
MODE_SOFT = "soft"
MODE_MEDIUM = "medium"
MODE_STRONG = "strong"

DEFAULT_MODE = MODE_MEDIUM

# ═══════════════════════════════════════════════════════════════════════════
# COLORIMÉTRIE CINÉMA (SIMPLIFIED LUT STYLE)
# ═══════════════════════════════════════════════════════════════════════════

def apply_cinema_grade(frame: np.ndarray, 
                       intensity: float = 0.7,
                       mode: str = DEFAULT_MODE) -> np.ndarray:
    """
    Applique colorimétrie cinéma (style Hollywood).
    
    Teintes :
    - Ombres : bleu-vert (teal)
    - Mid-tones : neutres, tons peau préservés
    - Hautes lumières : orange-jaune chaud
    
    Args:
        frame: Image BGR uint8
        intensity: Intensité de l'effet (0.0-1.0)
        mode: soft, medium, strong
        
    Returns:
        Image gradée
    """
    if frame is None or frame.size == 0:
        return frame
    
    frame_float = frame.astype(np.float32) / 255.0
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = cv2.split(hsv)
    
    # Paramètres selon mode
    if mode == MODE_SOFT:
        shadow_shift = 10   # Shift hue vers cyan/teal
        hl_shift = -5       # Shift hue vers orange
        sat_boost = 1.1
    elif mode == MODE_STRONG:
        shadow_shift = 25
        hl_shift = -15
        sat_boost = 1.3
    else:  # medium
        shadow_shift = 18
        hl_shift = -10
        sat_boost = 1.2
    
    # OMBRES : Shift vers cyan/teal (hue ~90-110)
    shadow_mask = np.clip((0.4 - v) / 0.4, 0, 1)
    h_shadows = (h + shadow_shift * shadow_mask) % 180
    
    # HAUTES LUMIÈRES : Shift vers orange (hue ~5-15)
    hl_mask = np.clip((v - 0.6) / 0.4, 0, 1)
    h_highlights = (h + hl_shift * hl_mask) % 180
    
    # Combiner
    h_graded = h + (h_shadows - h) * shadow_mask + (h_highlights - h) * hl_mask
    
    # Saturation boost mid-tones
    mid_mask = 1.0 - shadow_mask - hl_mask
    s_graded = s * (1 + (sat_boost - 1) * mid_mask)
    s_graded = np.clip(s_graded, 0, 255)
    
    # Reconstruire HSV
    hsv_graded = cv2.merge([h_graded, s_graded, v])
    result = cv2.cvtColor(hsv_graded.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    # Blend avec original
    result = cv2.addWeighted(frame, 1 - intensity, result, intensity, 0)
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# PROTECTION TONS PEAU
# ═══════════════════════════════════════════════════════════════════════════

def enhance_skin_tones(frame: np.ndarray, intensity: float = 0.5) -> np.ndarray:
    """
    Protège et améliore les tons peau (H:0-25, S:30-150, V:100-220).
    
    Args:
        frame: Image BGR uint8
        intensity: Intensité (0.0-1.0)
        
    Returns:
        Image avec tons peau améliorés
    """
    if intensity == 0:
        return frame
    
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    
    # Masque tons peau (plage hue orange)
    skin_mask = np.zeros_like(h, dtype=np.float32)
    
    # Hue: 0-25 (rouge-orange)
    hue_match = ((h >= 0) & (h <= 25)).astype(np.float32)
    
    # Saturation: 30-150
    sat_match = ((s >= 30) & (s <= 150)).astype(np.float32)
    
    # Value: 100-220
    val_match = ((v >= 100) & (v <= 220)).astype(np.float32)
    
    # Combiner conditions
    skin_mask = hue_match * sat_match * val_match
    
    # Adoucir masque
    skin_mask = cv2.GaussianBlur(skin_mask, (21, 21), 0)
    
    # Boost léger saturation tons peau
    s_enhanced = s.astype(np.float32) * (1 + 0.15 * skin_mask * intensity)
    s_enhanced = np.clip(s_enhanced, 0, 255).astype(np.uint8)
    
    # Légère réduction luminosité tons peau (look plus naturel)
    v_enhanced = v.astype(np.float32) * (1 - 0.05 * skin_mask * intensity)
    v_enhanced = np.clip(v_enhanced, 0, 255).astype(np.uint8)
    
    # Reconstruire
    hsv_enhanced = cv2.merge([h, s_enhanced, v_enhanced])
    result = cv2.cvtColor(hsv_enhanced, cv2.COLOR_HSV2BGR)
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# MICRO-CONTRASTE (DÉTAILS TEXTURE)
# ═══════════════════════════════════════════════════════════════════════════

def apply_micro_contrast(frame: np.ndarray,
                        intensity: float = 0.5,
                        radius: int = 3) -> np.ndarray:
    """
    Ajoute micro-contraste pour renforcer détails texture sans affecter contraste global.
    
    Args:
        frame: Image BGR uint8
        intensity: Intensité (0.0-1.0)
        radius: Rayon filtre (1-5, impair)
        
    Returns:
        Image avec micro-contraste
    """
    if intensity == 0:
        return frame
    
    # Travailler en LAB (meilleur pour luminosité)
    lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB).astype(np.float32)
    l, a, b = cv2.split(lab)
    
    # High-pass filter sur canal L (détails)
    radius = max(3, radius | 1)  # Forcer impair
    l_blurred = cv2.GaussianBlur(l, (radius, radius), 0)
    l_highpass = l - l_blurred
    
    # Ajouter détails avec intensité
    l_enhanced = l + l_highpass * intensity
    l_enhanced = np.clip(l_enhanced, 0, 255)
    
    # Reconstruire LAB
    lab_enhanced = cv2.merge([l_enhanced, a, b])
    result = cv2.cvtColor(lab_enhanced.astype(np.uint8), cv2.COLOR_LAB2BGR)
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# TRAITEMENT COMPLET CINEMATONE DEPTH PLUS
# ═══════════════════════════════════════════════════════════════════════════

def apply_cinematone_depth_plus(frame: np.ndarray,
                                mode: str = DEFAULT_MODE,
                                cinema_intensity: float = 0.7,
                                skin_protection: float = 0.5,
                                micro_contrast: float = 0.4,
                                verbose: bool = False) -> np.ndarray:
    """
    Applique le traitement complet CinemaTone Depth Plus.
    
    Args:
        frame: Image BGR uint8
        mode: soft, medium, strong
        cinema_intensity: Intensité grading cinéma (0.0-1.0)
        skin_protection: Protection tons peau (0.0-1.0)
        micro_contrast: Intensité micro-contraste (0.0-1.0)
        verbose: Logs
        
    Returns:
        Image traitée
    """
    if frame is None or frame.size == 0:
        return frame
    
    if verbose:
        print(f"[CINEMATONE] Début traitement (mode={mode})")
    
    # ÉTAPE 1: Colorimétrie cinéma
    result = apply_cinema_grade(frame, intensity=cinema_intensity, mode=mode)
    if verbose:
        print(f"[CINEMATONE] Grading cinéma appliqué (intensity={cinema_intensity:.2f})")
    
    # ÉTAPE 2: Protection/amélioration tons peau
    if skin_protection > 0:
        result = enhance_skin_tones(result, intensity=skin_protection)
        if verbose:
            print(f"[CINEMATONE] Tons peau protégés (intensity={skin_protection:.2f})")
    
    # ÉTAPE 3: Micro-contraste
    if micro_contrast > 0:
        result = apply_micro_contrast(result, intensity=micro_contrast, radius=3)
        if verbose:
            print(f"[CINEMATONE] Micro-contraste appliqué (intensity={micro_contrast:.2f})")
    
    if verbose:
        print("[CINEMATONE] ✓ Traitement terminé")
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# PRESETS
# ═══════════════════════════════════════════════════════════════════════════

PRESETS = {
    "soft": {
        "mode": MODE_SOFT,
        "cinema_intensity": 0.5,
        "skin_protection": 0.6,
        "micro_contrast": 0.3
    },
    "medium": {
        "mode": MODE_MEDIUM,
        "cinema_intensity": 0.7,
        "skin_protection": 0.5,
        "micro_contrast": 0.4
    },
    "strong": {
        "mode": MODE_STRONG,
        "cinema_intensity": 0.9,
        "skin_protection": 0.4,
        "micro_contrast": 0.5
    },
    "palace": {
        "mode": MODE_STRONG,
        "cinema_intensity": 0.85,
        "skin_protection": 0.55,
        "micro_contrast": 0.6
    }
}

def apply_preset(frame: np.ndarray, preset_name: str = "medium", verbose: bool = False) -> np.ndarray:
    """
    Applique un preset CinemaTone Depth Plus.
    
    Args:
        frame: Image BGR
        preset_name: soft, medium, strong, palace
        verbose: Logs
        
    Returns:
        Image traitée
    """
    if preset_name not in PRESETS:
        preset_name = "medium"
    
    params = PRESETS[preset_name]
    return apply_cinematone_depth_plus(frame, verbose=verbose, **params)


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("TEST MODULE CINEMATONE DEPTH PLUS")
    print("=" * 80)
    
    # Test avec image synthétique
    print("\n[Test] Image synthétique avec zones variées")
    test_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    
    # Fond gris
    test_frame[:, :] = [100, 110, 120]
    
    # Zone sombre (ombres)
    cv2.rectangle(test_frame, (50, 50), (400, 300), (30, 40, 50), -1)
    
    # Zone claire (hautes lumières)
    cv2.rectangle(test_frame, (800, 100), (1200, 400), (200, 210, 220), -1)
    
    # Zone tons peau simulée (orange)
    cv2.rectangle(test_frame, (450, 350), (650, 600), (100, 140, 180), -1)
    
    # Appliquer preset medium
    result = apply_preset(test_frame, "medium", verbose=True)
    
    print("\n✓ Test terminé")
    print("=" * 80)

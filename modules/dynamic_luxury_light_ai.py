"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                DYNAMIC LUXURY LIGHT AI - UNIVERSAL PRO                     ║
║           Analyse et équilibrage automatique éclairage luxury              ║
║                                                                            ║
║  • Gestion lustres, plafonniers, grandes fenêtres                         ║
║  • Équilibrage hautes lumières / ombres non destructif                    ║
║  • Paramètres : intensité, seuils, recovery, balance température          ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import cv2
import numpy as np
from typing import Tuple, Optional

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

DEFAULT_INTENSITY = 0.7
DEFAULT_HIGHLIGHT_THRESHOLD = 220  # Seuil hautes lumières
DEFAULT_SHADOW_THRESHOLD = 50      # Seuil ombres
DEFAULT_RECOVERY_STRENGTH = 0.5    # Force recovery hautes lumières
DEFAULT_TEMPERATURE_SHIFT = 0      # Shift température couleur (K)

# ═══════════════════════════════════════════════════════════════════════════
# DÉTECTION SOURCES LUMINEUSES LUXURY
# ═══════════════════════════════════════════════════════════════════════════

def detect_luxury_light_sources(frame: np.ndarray, 
                                threshold: int = 200,
                                min_area: int = 100) -> list:
    """
    Détecte les sources lumineuses luxury (lustres, plafonniers, fenêtres).
    
    Args:
        frame: Image BGR
        threshold: Seuil de luminosité
        min_area: Aire minimale source lumineuse
        
    Returns:
        Liste de tuples (x, y, w, h, intensity)
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Détection zones très lumineuses
    _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
    
    # Dilatation pour regrouper zones proches
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    
    # Détection contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    light_sources = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area >= min_area:
            x, y, w, h = cv2.boundingRect(contour)
            # Calculer intensité moyenne de la source
            roi = gray[y:y+h, x:x+w]
            intensity = np.mean(roi) / 255.0
            light_sources.append((x, y, w, h, intensity))
    
    return light_sources


# ═══════════════════════════════════════════════════════════════════════════
# ÉQUILIBRAGE HAUTES LUMIÈRES (NON DESTRUCTIF)
# ═══════════════════════════════════════════════════════════════════════════

def recover_highlights(frame: np.ndarray, 
                       threshold: int = 220,
                       strength: float = 0.5) -> np.ndarray:
    """
    Récupère détails dans les hautes lumières (lustres, fenêtres).
    
    Args:
        frame: Image BGR uint8
        threshold: Seuil hautes lumières
        strength: Force de recovery (0.0-1.0)
        
    Returns:
        Image avec hautes lumières récupérées
    """
    frame_float = frame.astype(np.float32) / 255.0
    
    # Masque hautes lumières
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    highlight_mask = np.clip((gray - threshold / 255.0) / (1.0 - threshold / 255.0), 0, 1)
    
    # Appliquer compression douce sur hautes lumières
    compressed = np.power(frame_float, 1.0 + strength * highlight_mask[:, :, np.newaxis])
    
    # Blend avec original selon masque
    result = frame_float * (1 - highlight_mask[:, :, np.newaxis] * strength) + \
             compressed * (highlight_mask[:, :, np.newaxis] * strength)
    
    return (np.clip(result, 0, 1) * 255).astype(np.uint8)


def lift_shadows(frame: np.ndarray,
                 threshold: int = 50,
                 strength: float = 0.3) -> np.ndarray:
    """
    Éclaircit les ombres sans perdre les noirs profonds.
    
    Args:
        frame: Image BGR uint8
        threshold: Seuil ombres
        strength: Force lift (0.0-1.0)
        
    Returns:
        Image avec ombres éclaircies
    """
    frame_float = frame.astype(np.float32) / 255.0
    
    # Masque ombres
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    shadow_mask = np.clip((threshold / 255.0 - gray) / (threshold / 255.0), 0, 1)
    
    # Lift gamma sur ombres
    lifted = np.power(frame_float, 1.0 - strength * shadow_mask[:, :, np.newaxis])
    
    # Blend
    result = frame_float * (1 - shadow_mask[:, :, np.newaxis] * strength) + \
             lifted * (shadow_mask[:, :, np.newaxis] * strength)
    
    return (np.clip(result, 0, 1) * 255).astype(np.uint8)


# ═══════════════════════════════════════════════════════════════════════════
# BALANCE TEMPÉRATURE COULEUR
# ═══════════════════════════════════════════════════════════════════════════

def adjust_color_temperature(frame: np.ndarray, 
                             temperature_shift: int = 0,
                             intensity: float = 0.5) -> np.ndarray:
    """
    Ajuste la température couleur (chaud ↔ froid).
    
    Args:
        frame: Image BGR uint8
        temperature_shift: Shift en Kelvin (-2000 à +2000)
                          Négatif = plus chaud, Positif = plus froid
        intensity: Intensité de l'effet (0.0-1.0)
        
    Returns:
        Image avec température ajustée
    """
    if temperature_shift == 0 or intensity == 0:
        return frame
    
    frame_float = frame.astype(np.float32)
    
    # Normaliser shift (-1 à +1)
    shift_norm = np.clip(temperature_shift / 2000.0, -1, 1) * intensity
    
    # Appliquer shift sur canaux B et R
    if shift_norm < 0:  # Plus chaud (renforcer rouge, réduire bleu)
        frame_float[:, :, 2] *= (1 + abs(shift_norm) * 0.3)  # Rouge +
        frame_float[:, :, 0] *= (1 - abs(shift_norm) * 0.3)  # Bleu -
    else:  # Plus froid (renforcer bleu, réduire rouge)
        frame_float[:, :, 0] *= (1 + shift_norm * 0.3)  # Bleu +
        frame_float[:, :, 2] *= (1 - shift_norm * 0.3)  # Rouge -
    
    return np.clip(frame_float, 0, 255).astype(np.uint8)


# ═══════════════════════════════════════════════════════════════════════════
# TRAITEMENT COMPLET LUXURY LIGHT
# ═══════════════════════════════════════════════════════════════════════════

def apply_luxury_light_ai(frame: np.ndarray,
                          intensity: float = DEFAULT_INTENSITY,
                          highlight_threshold: int = DEFAULT_HIGHLIGHT_THRESHOLD,
                          shadow_threshold: int = DEFAULT_SHADOW_THRESHOLD,
                          recovery_strength: float = DEFAULT_RECOVERY_STRENGTH,
                          temperature_shift: int = DEFAULT_TEMPERATURE_SHIFT,
                          verbose: bool = False) -> np.ndarray:
    """
    Applique le traitement complet Luxury Light AI.
    
    Args:
        frame: Image BGR uint8
        intensity: Intensité globale de l'effet (0.0-1.0)
        highlight_threshold: Seuil hautes lumières (0-255)
        shadow_threshold: Seuil ombres (0-255)
        recovery_strength: Force recovery hautes lumières (0.0-1.0)
        temperature_shift: Shift température en Kelvin (-2000 à +2000)
        verbose: Afficher logs
        
    Returns:
        Image traitée
    """
    if frame is None or frame.size == 0:
        return frame
    
    if verbose:
        print(f"[LUXURY_LIGHT] Début traitement (intensity={intensity:.2f})")
    
    # ÉTAPE 1: Détection sources lumineuses
    light_sources = detect_luxury_light_sources(frame, threshold=200, min_area=100)
    if verbose:
        print(f"[LUXURY_LIGHT] {len(light_sources)} sources lumineuses détectées")
    
    # ÉTAPE 2: Recovery hautes lumières
    result = recover_highlights(frame, 
                                threshold=highlight_threshold,
                                strength=recovery_strength * intensity)
    if verbose:
        print(f"[LUXURY_LIGHT] Recovery hautes lumières (threshold={highlight_threshold})")
    
    # ÉTAPE 3: Lift ombres
    result = lift_shadows(result,
                         threshold=shadow_threshold,
                         strength=0.3 * intensity)
    if verbose:
        print(f"[LUXURY_LIGHT] Lift ombres (threshold={shadow_threshold})")
    
    # ÉTAPE 4: Ajustement température couleur
    if temperature_shift != 0:
        result = adjust_color_temperature(result,
                                         temperature_shift=temperature_shift,
                                         intensity=intensity)
        if verbose:
            print(f"[LUXURY_LIGHT] Température ajustée ({temperature_shift:+d}K)")
    
    # ÉTAPE 5: Blend avec original selon intensité
    result = cv2.addWeighted(frame, 1 - intensity, result, intensity, 0)
    
    if verbose:
        print("[LUXURY_LIGHT] ✓ Traitement terminé")
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# PRESETS
# ═══════════════════════════════════════════════════════════════════════════

PRESETS = {
    "subtle": {
        "intensity": 0.5,
        "highlight_threshold": 230,
        "shadow_threshold": 40,
        "recovery_strength": 0.3,
        "temperature_shift": -200
    },
    "balanced": {
        "intensity": 0.7,
        "highlight_threshold": 220,
        "shadow_threshold": 50,
        "recovery_strength": 0.5,
        "temperature_shift": -300
    },
    "strong": {
        "intensity": 0.9,
        "highlight_threshold": 210,
        "shadow_threshold": 60,
        "recovery_strength": 0.7,
        "temperature_shift": -400
    },
    "palace": {
        "intensity": 0.85,
        "highlight_threshold": 215,
        "shadow_threshold": 55,
        "recovery_strength": 0.6,
        "temperature_shift": -500  # Plus chaud (lustre doré)
    }
}

def apply_preset(frame: np.ndarray, preset_name: str = "balanced", verbose: bool = False) -> np.ndarray:
    """
    Applique un preset Luxury Light AI.
    
    Args:
        frame: Image BGR
        preset_name: Nom du preset (subtle, balanced, strong, palace)
        verbose: Logs
        
    Returns:
        Image traitée
    """
    if preset_name not in PRESETS:
        preset_name = "balanced"
    
    params = PRESETS[preset_name]
    return apply_luxury_light_ai(frame, verbose=verbose, **params)


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("TEST MODULE DYNAMIC LUXURY LIGHT AI")
    print("=" * 80)
    
    # Test avec image synthétique
    print("\n[Test] Image synthétique avec zones lumineuses")
    test_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    test_frame[:, :] = [80, 100, 120]  # Fond gris
    
    # Ajouter zones lumineuses (lustres simulés)
    cv2.rectangle(test_frame, (200, 100), (300, 200), (255, 255, 255), -1)
    cv2.rectangle(test_frame, (900, 150), (1000, 250), (250, 250, 250), -1)
    
    # Ajouter zone sombre (coin)
    cv2.rectangle(test_frame, (0, 500), (200, 720), (20, 30, 40), -1)
    
    # Appliquer preset balanced
    result = apply_preset(test_frame, "balanced", verbose=True)
    
    print("\n✓ Test terminé")
    print("=" * 80)

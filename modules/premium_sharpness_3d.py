"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║              PREMIUM SHARPNESS 3D - UNIVERSAL PRO                          ║
║           Netteté haute qualité multi-échelles sélective                   ║
║                                                                            ║
║  • Unsharp mask avancé (radius, amount, threshold)                        ║
║  • Détection zones prioritaires (visages, textures)                       ║
║  • Mode global ou sélectif                                                ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import cv2
import numpy as np
from typing import Optional, Tuple

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

DEFAULT_RADIUS = 1.5
DEFAULT_AMOUNT = 1.2
DEFAULT_THRESHOLD = 0

# Modes
MODE_GLOBAL = "global"
MODE_SELECTIVE = "selective"

# ═══════════════════════════════════════════════════════════════════════════
# UNSHARP MASK HAUTE QUALITÉ
# ═══════════════════════════════════════════════════════════════════════════

def unsharp_mask(frame: np.ndarray,
                 radius: float = DEFAULT_RADIUS,
                 amount: float = DEFAULT_AMOUNT,
                 threshold: int = DEFAULT_THRESHOLD) -> np.ndarray:
    """
    Applique Unsharp Mask haute qualité.
    
    Args:
        frame: Image BGR uint8
        radius: Rayon blur (0.5-5.0)
        amount: Force netteté (0.5-3.0)
        threshold: Seuil différence mini pour appliquer netteté (0-255)
        
    Returns:
        Image nettoyée
    """
    if frame is None or frame.size == 0:
        return frame
    
    # Convertir en float
    frame_float = frame.astype(np.float32)
    
    # Calculer kernel size depuis radius
    ksize = int(2 * np.ceil(3 * radius) + 1)
    ksize = max(3, ksize | 1)  # Forcer impair
    
    # Blur gaussien
    blurred = cv2.GaussianBlur(frame_float, (ksize, ksize), radius)
    
    # Différence (détails)
    diff = frame_float - blurred
    
    # Appliquer threshold si spécifié
    if threshold > 0:
        mask = np.abs(diff) >= threshold
        diff = diff * mask
    
    # Ajouter détails amplifiés
    sharpened = frame_float + diff * amount
    
    return np.clip(sharpened, 0, 255).astype(np.uint8)


# ═══════════════════════════════════════════════════════════════════════════
# DÉTECTION ZONES PRIORITAIRES
# ═══════════════════════════════════════════════════════════════════════════

def detect_priority_zones(frame: np.ndarray) -> np.ndarray:
    """
    Détecte zones prioritaires pour netteté (visages, textures riches).
    
    Args:
        frame: Image BGR uint8
        
    Returns:
        Masque float32 (0.0-1.0), 1.0 = zone prioritaire
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    
    # Masque de base (tout à 0.5)
    priority_mask = np.ones((h, w), dtype=np.float32) * 0.5
    
    # DÉTECTION VISAGES (Haar Cascade)
    try:
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        # Marquer zones visages (priorité élevée)
        for (x, y, w_face, h_face) in faces:
            cv2.rectangle(priority_mask, (x, y), (x + w_face, y + h_face), 1.0, -1)
    except:
        pass  # Cascade non disponible
    
    # DÉTECTION ZONES TEXTURE (high gradient)
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    gradient_magnitude = np.sqrt(sobelx**2 + sobely**2)
    gradient_norm = gradient_magnitude / (np.max(gradient_magnitude) + 1e-6)
    
    # Zones texture = gradient élevé
    texture_mask = (gradient_norm > 0.3).astype(np.float32)
    
    # Combiner visages + textures
    priority_mask = np.maximum(priority_mask, texture_mask * 0.8)
    
    # Adoucir masque
    priority_mask = cv2.GaussianBlur(priority_mask, (31, 31), 0)
    
    return priority_mask


# ═══════════════════════════════════════════════════════════════════════════
# NETTETÉ SÉLECTIVE
# ═══════════════════════════════════════════════════════════════════════════

def selective_sharpen(frame: np.ndarray,
                      radius: float = DEFAULT_RADIUS,
                      amount: float = DEFAULT_AMOUNT,
                      threshold: int = DEFAULT_THRESHOLD) -> np.ndarray:
    """
    Applique netteté sélective (plus forte sur zones prioritaires).
    
    Args:
        frame: Image BGR uint8
        radius: Rayon blur
        amount: Force netteté max
        threshold: Seuil différence
        
    Returns:
        Image avec netteté sélective
    """
    # Détecter zones prioritaires
    priority_mask = detect_priority_zones(frame)
    
    # Netteté forte sur zones prioritaires
    sharp_high = unsharp_mask(frame, radius=radius, amount=amount, threshold=threshold)
    
    # Netteté légère partout
    sharp_low = unsharp_mask(frame, radius=radius, amount=amount * 0.5, threshold=threshold)
    
    # Blend selon masque priorité
    result = cv2.addWeighted(
        sharp_low, 1.0, 
        sharp_high, 0.0, 
        0
    )
    
    for c in range(3):
        result[:, :, c] = (
            sharp_low[:, :, c] * (1 - priority_mask) + 
            sharp_high[:, :, c] * priority_mask
        ).astype(np.uint8)
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# TRAITEMENT COMPLET PREMIUM SHARPNESS 3D
# ═══════════════════════════════════════════════════════════════════════════

def apply_premium_sharpness(frame: np.ndarray,
                            mode: str = MODE_GLOBAL,
                            radius: float = DEFAULT_RADIUS,
                            amount: float = DEFAULT_AMOUNT,
                            threshold: int = DEFAULT_THRESHOLD,
                            intensity: float = 1.0,
                            verbose: bool = False) -> np.ndarray:
    """
    Applique Premium Sharpness 3D.
    
    Args:
        frame: Image BGR uint8
        mode: "global" ou "selective"
        radius: Rayon blur (0.5-5.0)
        amount: Force netteté (0.5-3.0)
        threshold: Seuil (0-255)
        intensity: Intensité globale (0.0-1.0)
        verbose: Logs
        
    Returns:
        Image nette
    """
    if frame is None or frame.size == 0:
        return frame
    
    if verbose:
        print(f"[SHARPNESS] Début traitement (mode={mode}, radius={radius:.1f}, amount={amount:.1f})")
    
    # Appliquer netteté selon mode
    if mode == MODE_SELECTIVE:
        result = selective_sharpen(frame, radius=radius, amount=amount, threshold=threshold)
        if verbose:
            print("[SHARPNESS] Mode sélectif (zones prioritaires détectées)")
    else:  # global
        result = unsharp_mask(frame, radius=radius, amount=amount, threshold=threshold)
        if verbose:
            print("[SHARPNESS] Mode global")
    
    # Blend avec original selon intensité
    result = cv2.addWeighted(frame, 1 - intensity, result, intensity, 0)
    
    if verbose:
        print("[SHARPNESS] ✓ Traitement terminé")
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
# PRESETS
# ═══════════════════════════════════════════════════════════════════════════

PRESETS = {
    "subtle": {
        "mode": MODE_GLOBAL,
        "radius": 1.0,
        "amount": 0.8,
        "threshold": 5,
        "intensity": 0.7
    },
    "balanced": {
        "mode": MODE_SELECTIVE,
        "radius": 1.5,
        "amount": 1.2,
        "threshold": 3,
        "intensity": 0.85
    },
    "strong": {
        "mode": MODE_SELECTIVE,
        "radius": 2.0,
        "amount": 1.8,
        "threshold": 2,
        "intensity": 1.0
    },
    "palace": {
        "mode": MODE_SELECTIVE,
        "radius": 1.8,
        "amount": 1.5,
        "threshold": 2,
        "intensity": 0.9
    }
}

def apply_preset(frame: np.ndarray, preset_name: str = "balanced", verbose: bool = False) -> np.ndarray:
    """
    Applique un preset Premium Sharpness.
    
    Args:
        frame: Image BGR
        preset_name: subtle, balanced, strong, palace
        verbose: Logs
        
    Returns:
        Image nette
    """
    if preset_name not in PRESETS:
        preset_name = "balanced"
    
    params = PRESETS[preset_name]
    return apply_premium_sharpness(frame, verbose=verbose, **params)


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("TEST MODULE PREMIUM SHARPNESS 3D")
    print("=" * 80)
    
    # Test avec image synthétique
    print("\n[Test] Image synthétique avec texture")
    test_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    test_frame[:, :] = [120, 130, 140]
    
    # Ajouter texture (damier)
    for i in range(0, 720, 20):
        for j in range(0, 1280, 20):
            if (i // 20 + j // 20) % 2 == 0:
                test_frame[i:i+20, j:j+20] = [150, 160, 170]
    
    # Flouter légèrement (simuler image non nette)
    test_frame = cv2.GaussianBlur(test_frame, (5, 5), 1.0)
    
    # Appliquer preset balanced
    result = apply_preset(test_frame, "balanced", verbose=True)
    
    print("\n✓ Test terminé")
    print("=" * 80)

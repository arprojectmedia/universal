"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                   HOTEL ATMOSPHERE AI - UNIVERSAL PRO                      ║
║              Détection automatique d'atmosphère pour presets               ║
║                                                                            ║
║  • Analyse type de scène (spa, chambre, lobby, restaurant, etc.)          ║
║  • Retourne tag atmosphère pour charger presets adaptés                   ║
║  • Fallback neutre si détection incertaine                                ║
║  • Non bloquant pour le pipeline                                          ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import cv2
import numpy as np
from typing import Dict, Optional, Tuple

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

ATMOSPHERE_TAGS = {
    "spa": "hotel_spa",
    "room": "hotel_room",
    "lobby": "hotel_lobby",
    "restaurant": "hotel_restaurant",
    "bar": "hotel_bar",
    "pool": "hotel_pool",
    "exterior": "hotel_exterior",
    "night": "hotel_night",
    "neutral": "hotel_neutral"  # Fallback
}

# Seuils de confiance pour détection
CONFIDENCE_THRESHOLD = 0.6

# ═══════════════════════════════════════════════════════════════════════════
# ANALYSE ATMOSPHÈRE
# ═══════════════════════════════════════════════════════════════════════════

def analyze_atmosphere(frame: np.ndarray, verbose: bool = False) -> Tuple[str, float]:
    """
    Analyse le type d'atmosphère d'une frame.
    
    Args:
        frame: Image BGR (numpy array)
        verbose: Afficher logs détaillés
        
    Returns:
        (tag_atmosphere, confidence) - Ex: ("hotel_spa", 0.85)
    """
    if frame is None or frame.size == 0:
        return ATMOSPHERE_TAGS["neutral"], 0.0
    
    # Conversion RGB pour analyse
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    height, width = frame.shape[:2]
    
    # === ANALYSE 1: Luminosité globale ===
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    mean_brightness = np.mean(gray) / 255.0
    
    # === ANALYSE 2: Dominante couleur ===
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mean_hue = np.mean(hsv[:, :, 0])
    mean_sat = np.mean(hsv[:, :, 1]) / 255.0
    
    # === ANALYSE 3: Contraste ===
    contrast = np.std(gray) / 128.0
    
    # === ANALYSE 4: Zones lumineuses (fenêtres, lampes) ===
    bright_pixels = np.sum(gray > 200) / gray.size
    
    # === ANALYSE 5: Tons chauds vs froids ===
    warm_mask = (hsv[:, :, 0] < 30) | (hsv[:, :, 0] > 150)  # Rouge-orange-jaune
    cold_mask = (hsv[:, :, 0] >= 90) & (hsv[:, :, 0] <= 150)  # Bleu-cyan
    warm_ratio = np.sum(warm_mask) / gray.size
    cold_ratio = np.sum(cold_mask) / gray.size
    
    if verbose:
        print(f"[HOTEL_ATMOSPHERE] Brightness: {mean_brightness:.2f}")
        print(f"[HOTEL_ATMOSPHERE] Saturation: {mean_sat:.2f}")
        print(f"[HOTEL_ATMOSPHERE] Contrast: {contrast:.2f}")
        print(f"[HOTEL_ATMOSPHERE] Bright pixels: {bright_pixels:.3f}")
        print(f"[HOTEL_ATMOSPHERE] Warm ratio: {warm_ratio:.3f}, Cold ratio: {cold_ratio:.3f}")
    
    # === DÉTECTION RÈGLES ===
    
    # SPA: Luminosité faible-moyenne, tons froids (bleu), contraste faible
    spa_score = 0.0
    if 0.3 < mean_brightness < 0.6 and cold_ratio > 0.2 and contrast < 0.5:
        spa_score = 0.7 + (cold_ratio * 0.3)
    
    # CHAMBRE: Luminosité moyenne, tons chauds, contraste moyen
    room_score = 0.0
    if 0.4 < mean_brightness < 0.7 and warm_ratio > 0.3 and 0.3 < contrast < 0.7:
        room_score = 0.6 + (warm_ratio * 0.3)
    
    # LOBBY: Luminosité élevée, beaucoup de zones lumineuses, contraste élevé
    lobby_score = 0.0
    if mean_brightness > 0.6 and bright_pixels > 0.15 and contrast > 0.5:
        lobby_score = 0.7 + (bright_pixels * 2)
    
    # RESTAURANT: Luminosité moyenne-faible, tons chauds, contraste moyen
    restaurant_score = 0.0
    if 0.3 < mean_brightness < 0.6 and warm_ratio > 0.25 and 0.4 < contrast < 0.8:
        restaurant_score = 0.65 + (warm_ratio * 0.25)
    
    # BAR: Luminosité faible, contraste très élevé (spots lumineux)
    bar_score = 0.0
    if mean_brightness < 0.4 and contrast > 0.7 and bright_pixels > 0.05:
        bar_score = 0.7 + (contrast * 0.2)
    
    # PISCINE: Tons froids dominants, luminosité élevée
    pool_score = 0.0
    if cold_ratio > 0.35 and mean_brightness > 0.6:
        pool_score = 0.75 + (cold_ratio * 0.2)
    
    # EXTÉRIEUR: Luminosité très élevée, saturation élevée
    exterior_score = 0.0
    if mean_brightness > 0.7 and mean_sat > 0.3:
        exterior_score = 0.7 + (mean_brightness * 0.2)
    
    # NUIT: Luminosité très faible
    night_score = 0.0
    if mean_brightness < 0.25:
        night_score = 0.8
    
    # === SÉLECTION TAG AVEC MEILLEUR SCORE ===
    scores = {
        "spa": spa_score,
        "room": room_score,
        "lobby": lobby_score,
        "restaurant": restaurant_score,
        "bar": bar_score,
        "pool": pool_score,
        "exterior": exterior_score,
        "night": night_score
    }
    
    best_tag = max(scores, key=scores.get)
    best_score = scores[best_tag]
    
    # Fallback si confiance trop faible
    if best_score < CONFIDENCE_THRESHOLD:
        if verbose:
            print(f"[HOTEL_ATMOSPHERE] Confiance trop faible ({best_score:.2f} < {CONFIDENCE_THRESHOLD}), fallback neutral")
        return ATMOSPHERE_TAGS["neutral"], best_score
    
    if verbose:
        print(f"[HOTEL_ATMOSPHERE] Détecté: {best_tag} (confiance: {best_score:.2f})")
    
    return ATMOSPHERE_TAGS[best_tag], best_score


def get_preset_for_atmosphere(tag: str) -> Dict:
    """
    Retourne les paramètres de preset recommandés pour une atmosphère.
    
    Args:
        tag: Tag d'atmosphère (ex: "hotel_spa")
        
    Returns:
        Dictionnaire de paramètres
    """
    presets = {
        "hotel_spa": {
            "temperature": 7000,  # Tons froids (bleu)
            "glow_intensity": 0.2,
            "contrast": 0.9,
            "saturation": 0.95
        },
        "hotel_room": {
            "temperature": 3200,  # Tons chauds (jaune)
            "glow_intensity": 0.3,
            "contrast": 1.0,
            "saturation": 1.0
        },
        "hotel_lobby": {
            "temperature": 5500,  # Neutre-froid
            "glow_intensity": 0.15,
            "contrast": 1.1,
            "saturation": 1.05
        },
        "hotel_restaurant": {
            "temperature": 3000,  # Chaud (ambiance dîner)
            "glow_intensity": 0.35,
            "contrast": 1.05,
            "saturation": 1.1
        },
        "hotel_bar": {
            "temperature": 2800,  # Très chaud (ambiance tamisée)
            "glow_intensity": 0.4,
            "contrast": 1.2,
            "saturation": 1.15
        },
        "hotel_pool": {
            "temperature": 8000,  # Très froid (eau bleue)
            "glow_intensity": 0.1,
            "contrast": 1.1,
            "saturation": 1.2
        },
        "hotel_exterior": {
            "temperature": 6000,  # Lumière jour
            "glow_intensity": 0.0,
            "contrast": 1.15,
            "saturation": 1.1
        },
        "hotel_night": {
            "temperature": 2500,  # Très chaud (lumières artificielles)
            "glow_intensity": 0.45,
            "contrast": 1.3,
            "saturation": 0.9
        },
        "hotel_neutral": {
            "temperature": 5000,  # Neutre
            "glow_intensity": 0.2,
            "contrast": 1.0,
            "saturation": 1.0
        }
    }
    
    return presets.get(tag, presets["hotel_neutral"])


# ═══════════════════════════════════════════════════════════════════════════
# API SIMPLIFIÉE
# ═══════════════════════════════════════════════════════════════════════════

def detect_hotel_atmosphere(frame: np.ndarray, verbose: bool = False) -> Dict:
    """
    API principale : détecte atmosphère et retourne preset complet.
    
    Args:
        frame: Image BGR
        verbose: Logs détaillés
        
    Returns:
        {
            "tag": str,           # Ex: "hotel_spa"
            "confidence": float,  # 0.0-1.0
            "preset": dict        # Paramètres recommandés
        }
    """
    tag, confidence = analyze_atmosphere(frame, verbose)
    preset = get_preset_for_atmosphere(tag)
    
    return {
        "tag": tag,
        "confidence": confidence,
        "preset": preset
    }


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("TEST MODULE HOTEL ATMOSPHERE AI")
    print("=" * 80)
    
    # Test avec image synthétique
    print("\n[Test 1] Image synthétique SPA (tons bleus, faible luminosité)")
    test_spa = np.zeros((720, 1280, 3), dtype=np.uint8)
    test_spa[:, :] = [180, 120, 80]  # BGR bleu-gris
    
    result = detect_hotel_atmosphere(test_spa, verbose=True)
    print(f"\nRésultat: {result['tag']} (confiance: {result['confidence']:.2f})")
    print(f"Preset: {result['preset']}")
    
    print("\n" + "-" * 80)
    
    print("\n[Test 2] Image synthétique CHAMBRE (tons chauds, luminosité moyenne)")
    test_room = np.zeros((720, 1280, 3), dtype=np.uint8)
    test_room[:, :] = [100, 140, 180]  # BGR jaune-orange
    
    result2 = detect_hotel_atmosphere(test_room, verbose=True)
    print(f"\nRésultat: {result2['tag']} (confiance: {result2['confidence']:.2f})")
    print(f"Preset: {result2['preset']}")
    
    print("\n" + "=" * 80)
    print("✓ Tests terminés")

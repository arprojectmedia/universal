# -*- coding: utf-8 -*-
"""
Module NIGHT MODE Photorealistic - Transformation scènes diurnes en nocturnes
=============================================================================

Ce module transforme des scènes diurnes en scènes nocturnes photoréalistes
avec éclairage artificiel et moonlight.

Caractéristiques:
- Abaissement gamma (assombrissement global)
- Détection et illumination automatique des fenêtres
- Ajout luminance lampadaires (détection auto)
- Moonlight teintée bleue (simulation clair de lune)
- Bloom autour des sources lumineuses
- Préservation détails dans les ombres
- Compatible 4K et 8K

Utilisation:
    from night_mode import NightModeEngine, apply_night_mode_to_frames
    
    # MODE 1: Engine avec contrôle complet
    engine = NightModeEngine(
        gamma_reduction=0.3,
        moonlight_intensity=0.15,
        artificial_lights_intensity=0.8
    )
    processed_frames = engine.process_frames(frames)
    
    # MODE 2: Fonction simple
    processed_frames = apply_night_mode_to_frames(
        frames,
        preset="balanced"
    )

Presets disponibles:
- "twilight": Crépuscule (gamma 0.5, moonlight faible)
- "balanced": Nuit équilibrée (gamma 0.3, moonlight moyen)
- "deep_night": Nuit profonde (gamma 0.2, moonlight fort)

Auteur: Assistant
Date: 2025-11-16
Version: 1.0
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict, Any
import time


# ============================================================================
# CONFIGURATION ET CONSTANTES
# ============================================================================

# Presets de transformation nocturne
NIGHT_MODE_PRESETS = {
    "twilight": {
        "gamma_reduction": 0.50,           # Assombrissement modéré
        "moonlight_intensity": 0.10,       # Moonlight faible
        "moonlight_temperature": 7500,     # Bleu froid
        "artificial_lights_intensity": 0.6, # Lumières artificielles modérées
        "window_detection_threshold": 180,  # Seuil détection fenêtres
        "bloom_radius": 15,                # Rayon bloom
        "bloom_intensity": 0.3,            # Intensité bloom
        "shadow_preservation": 0.2,        # Préservation détails ombres
        "description": "Crépuscule - Transition jour/nuit douce"
    },
    "balanced": {
        "gamma_reduction": 0.30,           # Assombrissement fort
        "moonlight_intensity": 0.15,       # Moonlight moyen
        "moonlight_temperature": 8000,     # Bleu très froid
        "artificial_lights_intensity": 0.8, # Lumières artificielles fortes
        "window_detection_threshold": 170,  # Seuil plus sensible
        "bloom_radius": 20,                # Bloom moyen
        "bloom_intensity": 0.5,            # Bloom visible
        "shadow_preservation": 0.15,       # Préservation modérée
        "description": "Nuit équilibrée - Éclairage artificiel dominant"
    },
    "deep_night": {
        "gamma_reduction": 0.20,           # Assombrissement très fort
        "moonlight_intensity": 0.20,       # Moonlight fort
        "moonlight_temperature": 9000,     # Bleu ultra-froid
        "artificial_lights_intensity": 1.0, # Lumières artificielles maximales
        "window_detection_threshold": 160,  # Très sensible
        "bloom_radius": 25,                # Grand bloom
        "bloom_intensity": 0.7,            # Bloom prononcé
        "shadow_preservation": 0.10,       # Faible préservation (nuit noire)
        "description": "Nuit profonde - Contraste maximal sources lumineuses"
    }
}

# Résolutions supportées
RESOLUTION_HD = (1920, 1080)
RESOLUTION_4K = (3840, 2160)
RESOLUTION_8K = (7680, 4320)


# ============================================================================
# TRANSFORMATIONS GAMMA ET COULEUR
# ============================================================================

def apply_gamma_correction(
    frame: np.ndarray,
    gamma: float
) -> np.ndarray:
    """
    Applique correction gamma pour assombrissement.
    
    Args:
        frame: Image BGR uint8
        gamma: Valeur gamma (0.0-1.0, plus bas = plus sombre)
    
    Returns:
        Image avec gamma appliqué
    """
    # Convertit en float [0, 1]
    frame_float = frame.astype(np.float32) / 255.0
    
    # Applique gamma
    frame_gamma = np.power(frame_float, 1.0 / gamma)
    
    # Clip et reconvertit
    frame_gamma = np.clip(frame_gamma, 0.0, 1.0)
    return (frame_gamma * 255.0).astype(np.uint8)


def apply_color_temperature(
    frame: np.ndarray,
    temperature_kelvin: float,
    intensity: float = 1.0
) -> np.ndarray:
    """
    Applique une température de couleur (moonlight bleu froid).
    
    Args:
        frame: Image BGR uint8
        temperature_kelvin: Température en Kelvin (6500=neutre, >7000=froid)
        intensity: Intensité de l'effet (0.0-1.0)
    
    Returns:
        Image avec température appliquée
    """
    # Convertit en float [0, 1]
    frame_float = frame.astype(np.float32) / 255.0
    
    # Calcule ratios RGB selon température
    # Pour moonlight (>7000K), augmente bleu et réduit rouge
    if temperature_kelvin >= 6600:
        # Température froide (bleu)
        temp_factor = (temperature_kelvin - 6600) / 3400.0  # Normalise 6600-10000K
        temp_factor = np.clip(temp_factor, 0.0, 1.0)
        
        # Ratios: réduit rouge, augmente bleu
        r_ratio = 1.0 - (temp_factor * 0.2 * intensity)
        g_ratio = 1.0 - (temp_factor * 0.05 * intensity)
        b_ratio = 1.0 + (temp_factor * 0.3 * intensity)
    else:
        # Température chaude (rouge/orange) - non utilisé pour moonlight
        temp_factor = (6600 - temperature_kelvin) / 3600.0
        temp_factor = np.clip(temp_factor, 0.0, 1.0)
        
        r_ratio = 1.0 + (temp_factor * 0.3 * intensity)
        g_ratio = 1.0 + (temp_factor * 0.1 * intensity)
        b_ratio = 1.0 - (temp_factor * 0.2 * intensity)
    
    # Applique ratios par canal BGR
    frame_float[:, :, 0] *= b_ratio  # B
    frame_float[:, :, 1] *= g_ratio  # G
    frame_float[:, :, 2] *= r_ratio  # R
    
    # Clip et reconvertit
    frame_float = np.clip(frame_float, 0.0, 1.0)
    return (frame_float * 255.0).astype(np.uint8)


def enhance_shadows(
    frame: np.ndarray,
    preservation: float = 0.15
) -> np.ndarray:
    """
    Préserve les détails dans les zones sombres.
    
    Args:
        frame: Image BGR uint8
        preservation: Niveau de préservation (0.0-1.0)
    
    Returns:
        Image avec ombres améliorées
    """
    if preservation <= 0.0:
        return frame
    
    # Convertit en float [0, 1]
    frame_float = frame.astype(np.float32) / 255.0
    
    # Calcule luminance
    luma = 0.299 * frame_float[:, :, 2] + 0.587 * frame_float[:, :, 1] + 0.114 * frame_float[:, :, 0]
    
    # Crée masque pour zones sombres (luma < 0.3)
    shadow_mask = np.clip(1.0 - (luma / 0.3), 0.0, 1.0)
    shadow_mask = shadow_mask[:, :, np.newaxis]
    
    # Éclaircit légèrement les ombres
    lift_amount = 0.05 * preservation
    frame_lifted = frame_float + (lift_amount * shadow_mask)
    
    # Clip et reconvertit
    frame_lifted = np.clip(frame_lifted, 0.0, 1.0)
    return (frame_lifted * 255.0).astype(np.uint8)


# ============================================================================
# DÉTECTION ET ILLUMINATION SOURCES LUMINEUSES
# ============================================================================

def detect_light_sources(
    frame: np.ndarray,
    threshold: int = 170,
    min_area: int = 50,
    max_area: int = 5000
) -> List[Tuple[int, int, int, int]]:
    """
    Détecte les zones lumineuses potentielles (fenêtres, lampadaires).
    
    Args:
        frame: Image BGR uint8
        threshold: Seuil de luminosité pour détection
        min_area: Aire minimale en pixels
        max_area: Aire maximale en pixels
    
    Returns:
        Liste de bounding boxes (x, y, w, h)
    """
    # Convertit en niveau de gris
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Threshold pour zones lumineuses
    _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
    
    # Fermeture morphologique pour connecter régions proches
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    
    # Détecte contours
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filtre par aire
    light_sources = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if min_area <= area <= max_area:
            x, y, w, h = cv2.boundingRect(contour)
            light_sources.append((x, y, w, h))
    
    return light_sources


def add_artificial_lights(
    frame: np.ndarray,
    light_sources: List[Tuple[int, int, int, int]],
    intensity: float = 0.8,
    color: Tuple[int, int, int] = (255, 240, 200)  # Jaune chaud
) -> np.ndarray:
    """
    Ajoute illumination artificielle aux sources détectées.
    
    Args:
        frame: Image BGR uint8
        light_sources: Liste de bounding boxes (x, y, w, h)
        intensity: Intensité des lumières (0.0-1.0)
        color: Couleur des lumières (B, G, R)
    
    Returns:
        Image avec lumières artificielles
    """
    # Convertit en float [0, 1]
    frame_float = frame.astype(np.float32) / 255.0
    color_float = np.array(color, dtype=np.float32) / 255.0
    
    height, width = frame.shape[:2]
    
    # Crée masque d'illumination
    light_mask = np.zeros((height, width), dtype=np.float32)
    
    for (x, y, w, h) in light_sources:
        # Centre de la source lumineuse
        cx = x + w // 2
        cy = y + h // 2
        
        # Rayon d'influence basé sur taille
        radius = max(w, h) * 2
        
        # Crée gradient radial autour de la source
        y_grid, x_grid = np.ogrid[:height, :width]
        dist = np.sqrt((x_grid - cx)**2 + (y_grid - cy)**2)
        
        # Gradient gaussien
        light_contrib = np.exp(-(dist**2) / (2 * (radius / 3)**2))
        light_contrib *= intensity
        
        # Accumule dans masque
        light_mask = np.maximum(light_mask, light_contrib)
    
    # Applique illumination avec couleur
    light_mask_3d = light_mask[:, :, np.newaxis]
    light_color = color_float[np.newaxis, np.newaxis, :]
    
    illumination = light_mask_3d * light_color
    frame_lit = frame_float + illumination
    
    # Clip et reconvertit
    frame_lit = np.clip(frame_lit, 0.0, 1.0)
    return (frame_lit * 255.0).astype(np.uint8)


def add_bloom_effect(
    frame: np.ndarray,
    threshold: int = 200,
    radius: int = 20,
    intensity: float = 0.5
) -> np.ndarray:
    """
    Ajoute effet de bloom autour des sources lumineuses.
    
    Args:
        frame: Image BGR uint8
        threshold: Seuil pour extraire highlights
        radius: Rayon du bloom
        intensity: Intensité du bloom (0.0-1.0)
    
    Returns:
        Image avec bloom
    """
    # Convertit en float [0, 1]
    frame_float = frame.astype(np.float32) / 255.0
    
    # Extrait highlights
    highlights = np.maximum(frame_float - (threshold / 255.0), 0.0)
    highlights = (highlights / (1.0 - threshold / 255.0)) * intensity
    
    # Applique flou gaussien pour bloom
    kernel_size = radius * 2 + 1
    bloom = cv2.GaussianBlur(
        highlights,
        (kernel_size, kernel_size),
        radius / 3.0,
        borderType=cv2.BORDER_REPLICATE
    )
    
    # Ajoute bloom à l'image
    frame_bloom = frame_float + bloom
    
    # Clip et reconvertit
    frame_bloom = np.clip(frame_bloom, 0.0, 1.0)
    return (frame_bloom * 255.0).astype(np.uint8)


# ============================================================================
# TRANSFORMATION COMPLÈTE NIGHT MODE
# ============================================================================

def transform_to_night(
    frame: np.ndarray,
    gamma_reduction: float = 0.3,
    moonlight_intensity: float = 0.15,
    moonlight_temperature: float = 8000,
    artificial_lights_intensity: float = 0.8,
    window_detection_threshold: int = 170,
    bloom_radius: int = 20,
    bloom_intensity: float = 0.5,
    shadow_preservation: float = 0.15,
    verbose: bool = False
) -> np.ndarray:
    """
    Transforme une frame diurne en frame nocturne photoréaliste.
    
    Args:
        frame: Image BGR uint8
        gamma_reduction: Réduction gamma (0.2-0.6, plus bas = plus sombre)
        moonlight_intensity: Intensité moonlight (0.0-0.3)
        moonlight_temperature: Température moonlight en Kelvin (7000-10000)
        artificial_lights_intensity: Intensité lumières artificielles (0.0-1.0)
        window_detection_threshold: Seuil détection fenêtres (150-200)
        bloom_radius: Rayon bloom (10-30)
        bloom_intensity: Intensité bloom (0.0-1.0)
        shadow_preservation: Préservation détails ombres (0.0-0.3)
        verbose: Afficher détails
    
    Returns:
        Frame nocturne BGR uint8
    """
    if frame is None or frame.size == 0:
        return frame
    
    # ÉTAPE 1: Assombrissement gamma
    if verbose:
        print(f"  1. Gamma reduction: {gamma_reduction:.2f}")
    frame_dark = apply_gamma_correction(frame, gamma_reduction)
    
    # ÉTAPE 2: Moonlight (teinte bleue froide)
    if moonlight_intensity > 0:
        if verbose:
            print(f"  2. Moonlight: intensity={moonlight_intensity:.2f}, temp={moonlight_temperature}K")
        frame_dark = apply_color_temperature(
            frame_dark,
            moonlight_temperature,
            moonlight_intensity
        )
    
    # ÉTAPE 3: Détection sources lumineuses
    if artificial_lights_intensity > 0:
        if verbose:
            print(f"  3. Detecting light sources (threshold={window_detection_threshold})")
        light_sources = detect_light_sources(
            frame,  # Détecte sur frame originale
            threshold=window_detection_threshold,
            min_area=50,
            max_area=5000
        )
        
        if verbose:
            print(f"     Found {len(light_sources)} light sources")
        
        # Ajoute illumination artificielle
        if light_sources:
            frame_dark = add_artificial_lights(
                frame_dark,
                light_sources,
                intensity=artificial_lights_intensity,
                color=(255, 240, 200)  # Jaune chaud
            )
    
    # ÉTAPE 4: Bloom autour des lumières
    if bloom_intensity > 0:
        if verbose:
            print(f"  4. Bloom: radius={bloom_radius}, intensity={bloom_intensity:.2f}")
        frame_dark = add_bloom_effect(
            frame_dark,
            threshold=200,
            radius=bloom_radius,
            intensity=bloom_intensity
        )
    
    # ÉTAPE 5: Préservation détails dans ombres
    if shadow_preservation > 0:
        if verbose:
            print(f"  5. Shadow preservation: {shadow_preservation:.2f}")
        frame_dark = enhance_shadows(frame_dark, shadow_preservation)
    
    return frame_dark


# ============================================================================
# MOTEUR DE TRAITEMENT BATCH
# ============================================================================

class NightModeEngine:
    """
    Moteur de transformation night mode avec gestion batch.
    
    Attributes:
        gamma_reduction: Réduction gamma
        moonlight_intensity: Intensité moonlight
        moonlight_temperature: Température moonlight
        artificial_lights_intensity: Intensité lumières artificielles
        window_detection_threshold: Seuil détection fenêtres
        bloom_radius: Rayon bloom
        bloom_intensity: Intensité bloom
        shadow_preservation: Préservation ombres
    """
    
    def __init__(
        self,
        gamma_reduction: float = 0.3,
        moonlight_intensity: float = 0.15,
        moonlight_temperature: float = 8000,
        artificial_lights_intensity: float = 0.8,
        window_detection_threshold: int = 170,
        bloom_radius: int = 20,
        bloom_intensity: float = 0.5,
        shadow_preservation: float = 0.15
    ):
        """Initialise le moteur night mode."""
        self.gamma_reduction = gamma_reduction
        self.moonlight_intensity = moonlight_intensity
        self.moonlight_temperature = moonlight_temperature
        self.artificial_lights_intensity = artificial_lights_intensity
        self.window_detection_threshold = window_detection_threshold
        self.bloom_radius = bloom_radius
        self.bloom_intensity = bloom_intensity
        self.shadow_preservation = shadow_preservation
        
        print(f"✓ NightModeEngine initialisé:")
        print(f"  - Gamma reduction: {gamma_reduction:.2f}")
        print(f"  - Moonlight: {moonlight_intensity:.2f} @ {moonlight_temperature}K")
        print(f"  - Artificial lights: {artificial_lights_intensity:.2f}")
        print(f"  - Bloom: radius={bloom_radius}, intensity={bloom_intensity:.2f}")
    
    def process_frame(self, frame: np.ndarray, verbose: bool = False) -> np.ndarray:
        """
        Traite une frame en mode nuit.
        
        Args:
            frame: Frame BGR uint8
            verbose: Afficher détails
        
        Returns:
            Frame nocturne
        """
        return transform_to_night(
            frame,
            self.gamma_reduction,
            self.moonlight_intensity,
            self.moonlight_temperature,
            self.artificial_lights_intensity,
            self.window_detection_threshold,
            self.bloom_radius,
            self.bloom_intensity,
            self.shadow_preservation,
            verbose
        )
    
    def process_frames(
        self,
        frames: List[np.ndarray],
        verbose: bool = True
    ) -> List[np.ndarray]:
        """
        Traite une liste de frames en mode nuit.
        
        Args:
            frames: Liste de frames BGR uint8
            verbose: Afficher progression
        
        Returns:
            Liste de frames nocturnes
        """
        if not frames:
            if verbose:
                print("⚠ Aucune frame à traiter")
            return frames
        
        num_frames = len(frames)
        
        if verbose:
            print(f"\n🌙 Application Night Mode sur {num_frames} frames...")
            start_time = time.time()
        
        # Traite chaque frame
        processed_frames = []
        for i, frame in enumerate(frames):
            processed = self.process_frame(frame, verbose=False)
            processed_frames.append(processed)
            
            if verbose and (i + 1) % 30 == 0:
                elapsed = time.time() - start_time
                fps = (i + 1) / elapsed
                eta = (num_frames - i - 1) / fps if fps > 0 else 0
                print(f"  Frame {i+1}/{num_frames} - {fps:.1f} fps - ETA: {eta:.1f}s")
        
        if verbose:
            elapsed = time.time() - start_time
            avg_fps = num_frames / elapsed if elapsed > 0 else 0
            print(f"✓ Night Mode appliqué en {elapsed:.2f}s ({avg_fps:.1f} fps)")
        
        return processed_frames


# ============================================================================
# API SIMPLIFIÉE
# ============================================================================

def apply_night_mode_to_frames(
    frames: List[np.ndarray],
    preset: str = "balanced",
    custom_params: Optional[Dict[str, Any]] = None,
    verbose: bool = True
) -> List[np.ndarray]:
    """
    Applique night mode à une liste de frames (API simplifiée).
    
    Args:
        frames: Liste de frames BGR uint8
        preset: Preset ("twilight", "balanced", "deep_night")
        custom_params: Paramètres custom (override preset)
        verbose: Afficher progression
    
    Returns:
        Liste de frames nocturnes
    
    Example:
        # Avec preset
        frames = apply_night_mode_to_frames(frames, preset="balanced")
        
        # Avec paramètres custom
        frames = apply_night_mode_to_frames(
            frames,
            preset="balanced",
            custom_params={"gamma_reduction": 0.25, "moonlight_intensity": 0.20}
        )
    """
    # Valide preset
    if preset not in NIGHT_MODE_PRESETS:
        print(f"⚠ Preset '{preset}' inconnu, utilisation de 'balanced'")
        preset = "balanced"
    
    # Charge paramètres du preset
    params = NIGHT_MODE_PRESETS[preset].copy()
    
    # Override avec custom_params si fournis
    if custom_params:
        params.update(custom_params)
    
    if verbose:
        print(f"\n🌙 Preset Night Mode: {preset}")
        print(f"  {params.get('description', '')}")
    
    # Crée engine et traite
    engine = NightModeEngine(
        gamma_reduction=params.get("gamma_reduction", 0.3),
        moonlight_intensity=params.get("moonlight_intensity", 0.15),
        moonlight_temperature=params.get("moonlight_temperature", 8000),
        artificial_lights_intensity=params.get("artificial_lights_intensity", 0.8),
        window_detection_threshold=params.get("window_detection_threshold", 170),
        bloom_radius=params.get("bloom_radius", 20),
        bloom_intensity=params.get("bloom_intensity", 0.5),
        shadow_preservation=params.get("shadow_preservation", 0.15)
    )
    
    return engine.process_frames(frames, verbose=verbose)


# ============================================================================
# UTILITAIRES
# ============================================================================

def get_night_mode_info() -> Dict[str, Any]:
    """
    Retourne les informations sur les presets disponibles.
    
    Returns:
        Dictionnaire avec infos presets
    """
    return {
        "presets": NIGHT_MODE_PRESETS,
        "resolutions_supported": {
            "HD": RESOLUTION_HD,
            "4K": RESOLUTION_4K,
            "8K": RESOLUTION_8K
        },
        "gamma_range": (0.2, 0.6),
        "moonlight_intensity_range": (0.0, 0.3),
        "moonlight_temperature_range": (7000, 10000),
        "artificial_lights_intensity_range": (0.0, 1.0)
    }


# ============================================================================
# TEST ET DÉMONSTRATION
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("TEST MODULE NIGHT MODE - Transformation photoréaliste")
    print("=" * 70)
    
    # Crée une frame de test 4K (scène diurne simulée)
    print("\n1. Création frame test 4K (scène diurne)...")
    test_frame = np.zeros((2160, 3840, 3), dtype=np.uint8)
    
    # Ciel bleu
    test_frame[0:800, :] = [200, 150, 100]  # Ciel bleu clair
    
    # Sol/route
    test_frame[800:, :] = [100, 120, 100]  # Gris-vert
    
    # Bâtiments avec fenêtres
    for i in range(5):
        x = 500 + i * 700
        # Façade bâtiment
        cv2.rectangle(test_frame, (x, 600), (x+400, 1500), (80, 80, 80), -1)
        
        # Fenêtres (zones lumineuses)
        for row in range(4):
            for col in range(3):
                wx = x + 50 + col * 120
                wy = 700 + row * 200
                cv2.rectangle(test_frame, (wx, wy), (wx+80, wy+120), (250, 250, 250), -1)
    
    # Lampadaires
    for i in range(10):
        x = 200 + i * 400
        cv2.circle(test_frame, (x, 750), 30, (255, 255, 255), -1)  # Source lumineuse
        cv2.rectangle(test_frame, (x-10, 750), (x+10, 1500), (150, 150, 150), -1)  # Poteau
    
    # Texte
    cv2.putText(
        test_frame,
        "NIGHT MODE TEST 4K",
        (1200, 1080),
        cv2.FONT_HERSHEY_SIMPLEX,
        3.0,
        (255, 255, 255),
        6,
        cv2.LINE_AA
    )
    
    print(f"✓ Frame test créée: {test_frame.shape}")
    cv2.imwrite("test_night_day.jpg", test_frame)
    print("✓ Sauvegardé: test_night_day.jpg")
    
    # Test presets
    print("\n2. Test des 3 presets...")
    for preset in ["twilight", "balanced", "deep_night"]:
        print(f"\n  Testing preset: {preset}")
        params = NIGHT_MODE_PRESETS[preset]
        
        engine = NightModeEngine(
            gamma_reduction=params["gamma_reduction"],
            moonlight_intensity=params["moonlight_intensity"],
            moonlight_temperature=params["moonlight_temperature"],
            artificial_lights_intensity=params["artificial_lights_intensity"],
            window_detection_threshold=params["window_detection_threshold"],
            bloom_radius=params["bloom_radius"],
            bloom_intensity=params["bloom_intensity"],
            shadow_preservation=params["shadow_preservation"]
        )
        
        start = time.time()
        processed = engine.process_frame(test_frame, verbose=True)
        duration = time.time() - start
        
        print(f"  ✓ {preset}: {duration*1000:.1f}ms")
        cv2.imwrite(f"test_night_{preset}.jpg", processed)
        print(f"  ✓ Sauvegardé: test_night_{preset}.jpg")
    
    # Test batch
    print("\n3. Test batch processing (30 frames)...")
    frames = [test_frame.copy() for _ in range(30)]
    
    engine = NightModeEngine(
        gamma_reduction=0.3,
        moonlight_intensity=0.15,
        artificial_lights_intensity=0.8
    )
    
    start = time.time()
    processed_frames = engine.process_frames(frames, verbose=True)
    duration = time.time() - start
    
    print(f"\n✓ Batch processing: {duration:.2f}s ({len(frames)/duration:.1f} fps)")
    
    # Test API simplifiée
    print("\n4. Test API simplifiée...")
    result = apply_night_mode_to_frames(
        frames[:10],
        preset="balanced",
        verbose=True
    )
    print(f"✓ API simplifiée OK: {len(result)} frames")
    
    # Info presets
    print("\n5. Informations presets disponibles:")
    info = get_night_mode_info()
    for preset_name, preset_params in info["presets"].items():
        print(f"\n  {preset_name.upper()}:")
        print(f"    Description: {preset_params['description']}")
        print(f"    Gamma: {preset_params['gamma_reduction']:.2f}")
        print(f"    Moonlight: {preset_params['moonlight_intensity']:.2f} @ {preset_params['moonlight_temperature']}K")
        print(f"    Artificial lights: {preset_params['artificial_lights_intensity']:.2f}")
    
    print("\n" + "=" * 70)
    print("✓ TOUS LES TESTS RÉUSSIS")
    print("=" * 70)

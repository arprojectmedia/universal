# -*- coding: utf-8 -*-
"""
Module FILM GRAIN réaliste - Grain cinématographique Kodak Vision3
==================================================================

Ce module génère un grain de film dynamique et réaliste inspiré de Kodak Vision3,
avec paramètres ajustables pour différents styles cinématographiques.

Caractéristiques:
- Grain dynamique par frame (seed variable)
- Granularité paramétrable (fine/medium/heavy)
- Multi-channel pour couleurs (RGB indépendants)
- Compatible 4K et 8K
- Préservation luminance et saturation
- Patterns organiques non-répétitifs

Utilisation:
    from film_grain import FilmGrainEngine, apply_film_grain_to_frames
    
    # MODE 1: Engine avec contrôle complet
    engine = FilmGrainEngine(
        intensity=0.015,
        grain_size=1.2,
        color_variation=0.3
    )
    processed_frames = engine.process_frames(frames)
    
    # MODE 2: Fonction simple
    processed_frames = apply_film_grain_to_frames(
        frames,
        preset="medium"
    )

Presets disponibles:
- "fine": Grain subtil (Kodak Vision3 50D ISO 50)
- "medium": Grain équilibré (Kodak Vision3 250D ISO 200)
- "heavy": Grain prononcé (Kodak Vision3 500T ISO 500)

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

# Presets de grain basés sur Kodak Vision3
GRAIN_PRESETS = {
    "fine": {
        "intensity": 0.008,        # Grain très subtil (ISO 50)
        "grain_size": 0.8,         # Grains fins
        "color_variation": 0.15,   # Légère variation couleur
        "luma_preservation": 0.95, # Préserve luminance
        "description": "Kodak Vision3 50D (ISO 50) - Grain ultra-fin"
    },
    "medium": {
        "intensity": 0.015,        # Grain modéré (ISO 200)
        "grain_size": 1.2,         # Grains moyens
        "color_variation": 0.30,   # Variation couleur visible
        "luma_preservation": 0.90, # Bonne préservation
        "description": "Kodak Vision3 250D (ISO 200) - Grain équilibré"
    },
    "heavy": {
        "intensity": 0.030,        # Grain prononcé (ISO 500)
        "grain_size": 1.8,         # Grains larges
        "color_variation": 0.50,   # Forte variation couleur
        "luma_preservation": 0.85, # Préservation modérée
        "description": "Kodak Vision3 500T (ISO 500) - Grain prononcé"
    }
}

# Résolutions supportées
RESOLUTION_HD = (1920, 1080)
RESOLUTION_4K = (3840, 2160)
RESOLUTION_8K = (7680, 4320)


# ============================================================================
# GÉNÉRATION DE GRAIN ORGANIQUE
# ============================================================================

def generate_organic_grain(
    height: int,
    width: int,
    intensity: float = 0.015,
    grain_size: float = 1.2,
    seed: Optional[int] = None
) -> np.ndarray:
    """
    Génère un pattern de grain organique non-répétitif.
    
    Cette fonction crée un grain réaliste en utilisant du bruit gaussien
    filtré pour simuler la structure granulaire du film argentique.
    
    Args:
        height: Hauteur de l'image en pixels
        width: Largeur de l'image en pixels
        intensity: Intensité du grain (0.005-0.050 recommandé)
        grain_size: Taille des grains (0.5-3.0, 1.0=normal)
        seed: Seed pour reproductibilité (None=aléatoire)
    
    Returns:
        Grain pattern float32 dans [-intensity, +intensity]
    """
    if seed is not None:
        np.random.seed(seed)
    
    # Génère bruit gaussien de base
    grain = np.random.randn(height, width).astype(np.float32)
    
    # Ajuste l'intensité
    grain *= intensity
    
    # Si grain_size != 1.0, applique un flou pour simuler grains plus larges
    if grain_size != 1.0 and grain_size > 0.5:
        # Kernel size basé sur grain_size
        kernel_size = max(3, int(grain_size * 3))
        if kernel_size % 2 == 0:
            kernel_size += 1
        
        # Flou gaussien léger pour agglomérer les grains
        sigma = grain_size * 0.8
        grain = cv2.GaussianBlur(
            grain,
            (kernel_size, kernel_size),
            sigma,
            borderType=cv2.BORDER_REPLICATE
        )
        
        # Renormalise après flou
        grain = grain * (intensity / (np.std(grain) + 1e-8))
    
    return grain


def generate_color_grain(
    height: int,
    width: int,
    intensity: float = 0.015,
    grain_size: float = 1.2,
    color_variation: float = 0.3,
    seed: Optional[int] = None
) -> np.ndarray:
    """
    Génère un grain couleur RGB avec variations indépendantes par canal.
    
    Le film argentique a des grains différents pour chaque couche de couleur,
    ce qui crée des variations chromatiques subtiles.
    
    Args:
        height: Hauteur de l'image
        width: Largeur de l'image
        intensity: Intensité globale du grain
        grain_size: Taille des grains
        color_variation: Variation entre canaux RGB (0.0-1.0)
        seed: Seed pour reproductibilité
    
    Returns:
        Grain RGB float32 shape (height, width, 3)
    """
    if seed is not None:
        base_seed = seed
    else:
        base_seed = int(time.time() * 1000000) % (2**31)
    
    # Génère grain indépendant pour chaque canal RGB
    grain_b = generate_organic_grain(height, width, intensity, grain_size, base_seed)
    grain_g = generate_organic_grain(height, width, intensity, grain_size, base_seed + 1)
    grain_r = generate_organic_grain(height, width, intensity, grain_size, base_seed + 2)
    
    # Combine en image RGB
    grain_rgb = np.stack([grain_b, grain_g, grain_r], axis=2)
    
    # Applique variation couleur
    # Plus color_variation est élevé, plus les canaux sont indépendants
    # Plus color_variation est bas, plus les canaux sont corrélés (grain monochrome)
    if color_variation < 1.0:
        # Moyenne des canaux pour grain corrélé
        grain_mono = np.mean(grain_rgb, axis=2, keepdims=True)
        
        # Mélange entre grain mono et grain RGB
        grain_rgb = (
            grain_mono * (1.0 - color_variation) +
            grain_rgb * color_variation
        )
    
    return grain_rgb.astype(np.float32)


# ============================================================================
# APPLICATION DU GRAIN
# ============================================================================

def apply_grain_to_frame(
    frame: np.ndarray,
    intensity: float = 0.015,
    grain_size: float = 1.2,
    color_variation: float = 0.3,
    luma_preservation: float = 0.9,
    seed: Optional[int] = None
) -> np.ndarray:
    """
    Applique un grain de film réaliste à une frame.
    
    Args:
        frame: Image BGR uint8 (OpenCV format)
        intensity: Intensité du grain (0.005-0.050)
        grain_size: Taille des grains (0.5-3.0)
        color_variation: Variation couleur (0.0-1.0)
        luma_preservation: Préservation luminance (0.0-1.0)
        seed: Seed pour reproductibilité
    
    Returns:
        Frame BGR uint8 avec grain appliqué
    """
    if frame is None or frame.size == 0:
        return frame
    
    height, width = frame.shape[:2]
    
    # Convertit en float32 [0, 1]
    frame_float = frame.astype(np.float32) / 255.0
    
    # Génère grain couleur
    grain = generate_color_grain(
        height, width,
        intensity, grain_size,
        color_variation, seed
    )
    
    # Ajoute grain
    frame_with_grain = frame_float + grain
    
    # Préservation de la luminance (optionnel)
    if luma_preservation > 0.0:
        # Calcule luminance originale et nouvelle
        # Coefficients rec709: Y = 0.2126*R + 0.7152*G + 0.0722*B
        weights = np.array([0.0722, 0.7152, 0.2126], dtype=np.float32)
        
        luma_original = np.dot(frame_float, weights)
        luma_with_grain = np.dot(frame_with_grain, weights)
        
        # Correction pour préserver luminance
        luma_diff = luma_original - luma_with_grain
        correction = luma_diff[:, :, np.newaxis] * luma_preservation
        
        frame_with_grain += correction
    
    # Clip dans [0, 1] et convertit en uint8
    frame_with_grain = np.clip(frame_with_grain, 0.0, 1.0)
    result = (frame_with_grain * 255.0).astype(np.uint8)
    
    return result


# ============================================================================
# MOTEUR DE TRAITEMENT BATCH
# ============================================================================

class FilmGrainEngine:
    """
    Moteur de génération de grain de film avec gestion batch.
    
    Gère l'application de grain cinématographique sur séquences vidéo
    avec paramètres constants et seeds variables par frame.
    
    Attributes:
        intensity: Intensité du grain
        grain_size: Taille des grains
        color_variation: Variation couleur entre canaux
        luma_preservation: Préservation de la luminance
        seed_offset: Offset pour seeds (reproductibilité)
    """
    
    def __init__(
        self,
        intensity: float = 0.015,
        grain_size: float = 1.2,
        color_variation: float = 0.3,
        luma_preservation: float = 0.9,
        seed_offset: int = 0
    ):
        """
        Initialise le moteur de grain.
        
        Args:
            intensity: Intensité du grain (0.005-0.050 recommandé)
            grain_size: Taille des grains (0.5-3.0, 1.0=normal)
            color_variation: Variation couleur (0.0=mono, 1.0=full RGB)
            luma_preservation: Préservation luminance (0.0-1.0)
            seed_offset: Offset pour seeds (reproductibilité)
        """
        self.intensity = intensity
        self.grain_size = grain_size
        self.color_variation = color_variation
        self.luma_preservation = luma_preservation
        self.seed_offset = seed_offset
        
        print(f"✓ FilmGrainEngine initialisé:")
        print(f"  - Intensité: {intensity:.4f}")
        print(f"  - Taille grain: {grain_size:.1f}x")
        print(f"  - Variation couleur: {color_variation:.1%}")
        print(f"  - Préservation luma: {luma_preservation:.1%}")
    
    def process_frame(
        self,
        frame: np.ndarray,
        frame_index: int
    ) -> np.ndarray:
        """
        Traite une frame avec grain dynamique.
        
        Args:
            frame: Frame BGR uint8
            frame_index: Index de la frame (pour seed)
        
        Returns:
            Frame avec grain appliqué
        """
        # Seed unique par frame pour grain dynamique
        seed = self.seed_offset + frame_index
        
        return apply_grain_to_frame(
            frame,
            self.intensity,
            self.grain_size,
            self.color_variation,
            self.luma_preservation,
            seed
        )
    
    def process_frames(
        self,
        frames: List[np.ndarray],
        verbose: bool = True
    ) -> List[np.ndarray]:
        """
        Traite une liste de frames avec grain dynamique.
        
        Args:
            frames: Liste de frames BGR uint8
            verbose: Afficher progression
        
        Returns:
            Liste de frames avec grain appliqué
        """
        if not frames:
            if verbose:
                print("⚠ Aucune frame à traiter")
            return frames
        
        num_frames = len(frames)
        
        if verbose:
            print(f"\n🎬 Application Film Grain sur {num_frames} frames...")
            start_time = time.time()
        
        # Traite chaque frame
        processed_frames = []
        for i, frame in enumerate(frames):
            processed = self.process_frame(frame, i)
            processed_frames.append(processed)
            
            if verbose and (i + 1) % 30 == 0:
                elapsed = time.time() - start_time
                fps = (i + 1) / elapsed
                eta = (num_frames - i - 1) / fps if fps > 0 else 0
                print(f"  Frame {i+1}/{num_frames} - {fps:.1f} fps - ETA: {eta:.1f}s")
        
        if verbose:
            elapsed = time.time() - start_time
            avg_fps = num_frames / elapsed if elapsed > 0 else 0
            print(f"✓ Film Grain appliqué en {elapsed:.2f}s ({avg_fps:.1f} fps)")
        
        return processed_frames


# ============================================================================
# API SIMPLIFIÉE
# ============================================================================

def apply_film_grain_to_frames(
    frames: List[np.ndarray],
    preset: str = "medium",
    custom_params: Optional[Dict[str, Any]] = None,
    verbose: bool = True
) -> List[np.ndarray]:
    """
    Applique un grain de film à une liste de frames (API simplifiée).
    
    Args:
        frames: Liste de frames BGR uint8
        preset: Preset de grain ("fine", "medium", "heavy")
        custom_params: Paramètres custom (override preset)
        verbose: Afficher progression
    
    Returns:
        Liste de frames avec grain appliqué
    
    Example:
        # Avec preset
        frames = apply_film_grain_to_frames(frames, preset="medium")
        
        # Avec paramètres custom
        frames = apply_film_grain_to_frames(
            frames,
            preset="medium",
            custom_params={"intensity": 0.020, "grain_size": 1.5}
        )
    """
    # Valide preset
    if preset not in GRAIN_PRESETS:
        print(f"⚠ Preset '{preset}' inconnu, utilisation de 'medium'")
        preset = "medium"
    
    # Charge paramètres du preset
    params = GRAIN_PRESETS[preset].copy()
    
    # Override avec custom_params si fournis
    if custom_params:
        params.update(custom_params)
    
    if verbose:
        print(f"\n🎞 Preset Film Grain: {preset}")
        print(f"  {params.get('description', '')}")
    
    # Crée engine et traite
    engine = FilmGrainEngine(
        intensity=params.get("intensity", 0.015),
        grain_size=params.get("grain_size", 1.2),
        color_variation=params.get("color_variation", 0.3),
        luma_preservation=params.get("luma_preservation", 0.9)
    )
    
    return engine.process_frames(frames, verbose=verbose)


# ============================================================================
# UTILITAIRES ET VISUALISATION
# ============================================================================

def visualize_grain_comparison(
    frame: np.ndarray,
    presets: List[str] = None,
    output_path: str = "grain_comparison.jpg"
) -> np.ndarray:
    """
    Crée une image de comparaison avec différents presets de grain.
    
    Args:
        frame: Frame de référence BGR uint8
        presets: Liste de presets à comparer (None = tous)
        output_path: Chemin de sortie
    
    Returns:
        Image de comparaison
    """
    if presets is None:
        presets = ["fine", "medium", "heavy"]
    
    # Frame originale
    frames_to_compare = [("Original", frame)]
    
    # Applique chaque preset
    for preset in presets:
        engine = FilmGrainEngine(
            intensity=GRAIN_PRESETS[preset]["intensity"],
            grain_size=GRAIN_PRESETS[preset]["grain_size"],
            color_variation=GRAIN_PRESETS[preset]["color_variation"],
            luma_preservation=GRAIN_PRESETS[preset]["luma_preservation"]
        )
        processed = engine.process_frame(frame, 0)
        frames_to_compare.append((preset.upper(), processed))
    
    # Crée grille de comparaison
    height, width = frame.shape[:2]
    num_images = len(frames_to_compare)
    
    # Layout horizontal
    comparison = np.zeros((height, width * num_images, 3), dtype=np.uint8)
    
    for i, (label, img) in enumerate(frames_to_compare):
        x_offset = i * width
        comparison[:, x_offset:x_offset+width] = img
        
        # Ajoute label
        cv2.putText(
            comparison,
            label,
            (x_offset + 20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (255, 255, 255),
            3,
            cv2.LINE_AA
        )
    
    # Sauvegarde
    cv2.imwrite(output_path, comparison)
    print(f"✓ Comparaison sauvegardée: {output_path}")
    
    return comparison


def get_grain_info() -> Dict[str, Any]:
    """
    Retourne les informations sur les presets disponibles.
    
    Returns:
        Dictionnaire avec infos presets
    """
    return {
        "presets": GRAIN_PRESETS,
        "resolutions_supported": {
            "HD": RESOLUTION_HD,
            "4K": RESOLUTION_4K,
            "8K": RESOLUTION_8K
        },
        "intensity_range": (0.005, 0.050),
        "grain_size_range": (0.5, 3.0),
        "color_variation_range": (0.0, 1.0),
        "luma_preservation_range": (0.0, 1.0)
    }


# ============================================================================
# TEST ET DÉMONSTRATION
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("TEST MODULE FILM GRAIN - Kodak Vision3")
    print("=" * 70)
    
    # Crée une frame de test 4K
    print("\n1. Création frame test 4K...")
    test_frame = np.zeros((2160, 3840, 3), dtype=np.uint8)
    
    # Dégradé couleur
    for i in range(2160):
        ratio = i / 2160.0
        test_frame[i, :] = [
            int(50 + 150 * ratio),      # B
            int(100 + 100 * ratio),     # G
            int(150 + 50 * ratio)       # R
        ]
    
    # Texte
    cv2.putText(
        test_frame,
        "FILM GRAIN TEST 4K",
        (800, 1080),
        cv2.FONT_HERSHEY_SIMPLEX,
        4.0,
        (255, 255, 255),
        8,
        cv2.LINE_AA
    )
    
    print(f"✓ Frame test créée: {test_frame.shape}")
    
    # Test presets
    print("\n2. Test des 3 presets...")
    for preset in ["fine", "medium", "heavy"]:
        print(f"\n  Testing preset: {preset}")
        params = GRAIN_PRESETS[preset]
        
        engine = FilmGrainEngine(
            intensity=params["intensity"],
            grain_size=params["grain_size"],
            color_variation=params["color_variation"],
            luma_preservation=params["luma_preservation"]
        )
        
        start = time.time()
        processed = engine.process_frame(test_frame, 0)
        duration = time.time() - start
        
        print(f"  ✓ {preset}: {duration*1000:.1f}ms")
        cv2.imwrite(f"test_grain_{preset}.jpg", processed)
    
    # Test batch
    print("\n3. Test batch processing (30 frames)...")
    frames = [test_frame.copy() for _ in range(30)]
    
    engine = FilmGrainEngine(
        intensity=0.015,
        grain_size=1.2,
        color_variation=0.3
    )
    
    start = time.time()
    processed_frames = engine.process_frames(frames, verbose=True)
    duration = time.time() - start
    
    print(f"\n✓ Batch processing: {duration:.2f}s ({len(frames)/duration:.1f} fps)")
    
    # Test API simplifiée
    print("\n4. Test API simplifiée...")
    result = apply_film_grain_to_frames(
        frames[:10],
        preset="medium",
        verbose=True
    )
    print(f"✓ API simplifiée OK: {len(result)} frames")
    
    # Info presets
    print("\n5. Informations presets disponibles:")
    info = get_grain_info()
    for preset_name, preset_params in info["presets"].items():
        print(f"\n  {preset_name.upper()}:")
        print(f"    Description: {preset_params['description']}")
        print(f"    Intensité: {preset_params['intensity']:.4f}")
        print(f"    Taille grain: {preset_params['grain_size']:.1f}x")
        print(f"    Variation couleur: {preset_params['color_variation']:.1%}")
    
    print("\n" + "=" * 70)
    print("✓ TOUS LES TESTS RÉUSSIS")
    print("=" * 70)

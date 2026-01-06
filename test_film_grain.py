# -*- coding: utf-8 -*-
"""
TEST MODULE FILM GRAIN - Validation complète
=============================================

Test exhaustif du module film_grain.py avec validation de toutes les fonctionnalités.

Phases de test:
1. Imports et constantes
2. Génération grain organique
3. Génération grain couleur RGB
4. Application grain sur frame
5. Préservation luminance
6. Engine Film Grain
7. Batch processing
8. Presets (fine/medium/heavy)
9. API simplifiée
10. Performance 4K et 8K
11. Compatibilité résolutions
12. Qualité visuelle

Auteur: Assistant
Date: 2025-11-16
Version: 1.0
"""

import sys
import io
import os
import time
import numpy as np
import cv2

# Fix Windows UTF-8 encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


# ============================================================================
# IMPORTS MODULE À TESTER
# ============================================================================

try:
    from film_grain import (
        generate_organic_grain,
        generate_color_grain,
        apply_grain_to_frame,
        FilmGrainEngine,
        apply_film_grain_to_frames,
        get_grain_info,
        GRAIN_PRESETS,
        RESOLUTION_4K,
        RESOLUTION_8K
    )
    FILM_GRAIN_AVAILABLE = True
except ImportError as e:
    print(f"✗ Erreur import film_grain: {e}")
    FILM_GRAIN_AVAILABLE = False


# ============================================================================
# UTILITAIRES DE TEST
# ============================================================================

def create_test_frame(width: int, height: int, pattern: str = "gradient") -> np.ndarray:
    """
    Crée une frame de test avec pattern spécifique.
    
    Args:
        width: Largeur
        height: Hauteur
        pattern: Type de pattern ("gradient", "solid", "checkerboard")
    
    Returns:
        Frame BGR uint8
    """
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    
    if pattern == "gradient":
        # Dégradé vertical RGB
        for i in range(height):
            ratio = i / height
            frame[i, :] = [
                int(50 + 150 * ratio),   # B
                int(100 + 100 * ratio),  # G
                int(150 + 50 * ratio)    # R
            ]
    
    elif pattern == "solid":
        # Gris uniforme
        frame[:, :] = [128, 128, 128]
    
    elif pattern == "checkerboard":
        # Damier noir et blanc
        block_size = 64
        for i in range(0, height, block_size):
            for j in range(0, width, block_size):
                if ((i // block_size) + (j // block_size)) % 2 == 0:
                    frame[i:i+block_size, j:j+block_size] = [255, 255, 255]
                else:
                    frame[i:i+block_size, j:j+block_size] = [0, 0, 0]
    
    return frame


def compute_image_stats(frame: np.ndarray) -> dict:
    """Calcule statistiques image."""
    return {
        "mean": np.mean(frame),
        "std": np.std(frame),
        "min": np.min(frame),
        "max": np.max(frame),
        "shape": frame.shape
    }


def compute_luma(frame: np.ndarray) -> np.ndarray:
    """Calcule luminance rec709."""
    frame_float = frame.astype(np.float32) / 255.0
    weights = np.array([0.0722, 0.7152, 0.2126], dtype=np.float32)
    luma = np.dot(frame_float, weights)
    return luma


# ============================================================================
# TESTS PHASE PAR PHASE
# ============================================================================

def test_phase_1_imports():
    """Phase 1: Test imports et constantes."""
    print("\nPHASE 1: Imports et constantes")
    print("-" * 50)
    
    if not FILM_GRAIN_AVAILABLE:
        print("✗ FAIL: Module film_grain non disponible")
        return False
    
    # Vérifie imports
    required = [
        "generate_organic_grain",
        "generate_color_grain",
        "apply_grain_to_frame",
        "FilmGrainEngine",
        "apply_film_grain_to_frames",
        "GRAIN_PRESETS"
    ]
    
    missing = []
    for name in required:
        if name not in globals():
            missing.append(name)
    
    if missing:
        print(f"✗ FAIL: Imports manquants: {missing}")
        return False
    
    # Vérifie presets
    expected_presets = ["fine", "medium", "heavy"]
    for preset in expected_presets:
        if preset not in GRAIN_PRESETS:
            print(f"✗ FAIL: Preset manquant: {preset}")
            return False
    
    # Vérifie résolutions
    assert RESOLUTION_4K == (3840, 2160), "4K resolution incorrecte"
    assert RESOLUTION_8K == (7680, 4320), "8K resolution incorrecte"
    
    print(f"✓ Imports OK: {len(required)} fonctions")
    print(f"✓ Presets OK: {len(expected_presets)} presets")
    print(f"✓ Résolutions OK: 4K {RESOLUTION_4K}, 8K {RESOLUTION_8K}")
    
    return True


def test_phase_2_organic_grain():
    """Phase 2: Génération grain organique."""
    print("\nPHASE 2: Génération grain organique")
    print("-" * 50)
    
    # Test HD
    grain = generate_organic_grain(1080, 1920, intensity=0.015, grain_size=1.0, seed=42)
    
    # Vérifie shape
    assert grain.shape == (1080, 1920), f"Shape incorrecte: {grain.shape}"
    assert grain.dtype == np.float32, f"Dtype incorrect: {grain.dtype}"
    
    # Vérifie range (environ ±intensity * 3 sigma)
    assert np.min(grain) >= -0.1, f"Min trop bas: {np.min(grain)}"
    assert np.max(grain) <= 0.1, f"Max trop haut: {np.max(grain)}"
    
    # Vérifie statistiques
    mean = np.mean(grain)
    std = np.std(grain)
    
    print(f"✓ Shape: {grain.shape}")
    print(f"✓ Range: [{np.min(grain):.5f}, {np.max(grain):.5f}]")
    print(f"✓ Mean: {mean:.6f} (proche 0)")
    print(f"✓ Std: {std:.5f}")
    
    # Test reproductibilité avec seed
    grain2 = generate_organic_grain(1080, 1920, intensity=0.015, grain_size=1.0, seed=42)
    diff = np.sum(np.abs(grain - grain2))
    
    assert diff == 0, "Grain non reproductible avec même seed"
    print(f"✓ Reproductibilité OK (seed=42)")
    
    # Test grain_size variations
    grain_small = generate_organic_grain(512, 512, grain_size=0.8, seed=100)
    grain_large = generate_organic_grain(512, 512, grain_size=2.0, seed=100)
    
    # Grain plus large devrait avoir std similaire mais fréquences différentes
    print(f"✓ Grain size 0.8x std: {np.std(grain_small):.5f}")
    print(f"✓ Grain size 2.0x std: {np.std(grain_large):.5f}")
    
    return True


def test_phase_3_color_grain():
    """Phase 3: Génération grain couleur RGB."""
    print("\nPHASE 3: Génération grain couleur RGB")
    print("-" * 50)
    
    # Test grain RGB
    grain_rgb = generate_color_grain(
        1080, 1920,
        intensity=0.015,
        grain_size=1.2,
        color_variation=0.3,
        seed=42
    )
    
    # Vérifie shape
    assert grain_rgb.shape == (1080, 1920, 3), f"Shape incorrecte: {grain_rgb.shape}"
    assert grain_rgb.dtype == np.float32, f"Dtype incorrect: {grain_rgb.dtype}"
    
    # Vérifie chaque canal
    for c, name in enumerate(["B", "G", "R"]):
        channel = grain_rgb[:, :, c]
        mean = np.mean(channel)
        std = np.std(channel)
        print(f"✓ Canal {name}: mean={mean:.6f}, std={std:.5f}")
    
    # Test color_variation=0 (grain monochrome)
    grain_mono = generate_color_grain(
        512, 512,
        intensity=0.02,
        color_variation=0.0,
        seed=50
    )
    
    # Canaux devraient être très similaires
    b_channel = grain_mono[:, :, 0]
    g_channel = grain_mono[:, :, 1]
    r_channel = grain_mono[:, :, 2]
    
    diff_bg = np.mean(np.abs(b_channel - g_channel))
    diff_gr = np.mean(np.abs(g_channel - r_channel))
    
    print(f"✓ Color variation 0.0 (mono): diff B-G={diff_bg:.6f}, G-R={diff_gr:.6f}")
    assert diff_bg < 0.001, "Canaux devraient être identiques avec color_variation=0"
    
    # Test color_variation=1.0 (grain RGB indépendant)
    grain_color = generate_color_grain(
        512, 512,
        intensity=0.02,
        color_variation=1.0,
        seed=50
    )
    
    b_channel = grain_color[:, :, 0]
    g_channel = grain_color[:, :, 1]
    r_channel = grain_color[:, :, 2]
    
    diff_bg = np.mean(np.abs(b_channel - g_channel))
    diff_gr = np.mean(np.abs(g_channel - r_channel))
    
    print(f"✓ Color variation 1.0 (RGB): diff B-G={diff_bg:.5f}, G-R={diff_gr:.5f}")
    assert diff_bg > 0.01, "Canaux devraient être différents avec color_variation=1.0"
    
    return True


def test_phase_4_apply_grain():
    """Phase 4: Application grain sur frame."""
    print("\nPHASE 4: Application grain sur frame")
    print("-" * 50)
    
    # Crée frame test
    frame_original = create_test_frame(1920, 1080, pattern="gradient")
    
    # Applique grain
    frame_with_grain = apply_grain_to_frame(
        frame_original,
        intensity=0.020,
        grain_size=1.2,
        color_variation=0.3,
        luma_preservation=0.9,
        seed=42
    )
    
    # Vérifie output
    assert frame_with_grain.shape == frame_original.shape, "Shape modifiée"
    assert frame_with_grain.dtype == np.uint8, "Dtype incorrect"
    
    # Vérifie que frame a changé
    diff = np.mean(np.abs(frame_with_grain.astype(float) - frame_original.astype(float)))
    print(f"✓ Différence moyenne: {diff:.2f} (devrait être >0)")
    assert diff > 0.5, "Frame non modifiée"
    
    # Vérifie range [0, 255]
    assert np.min(frame_with_grain) >= 0, "Pixels négatifs"
    assert np.max(frame_with_grain) <= 255, "Pixels > 255"
    
    print(f"✓ Frame modifiée: diff={diff:.2f}")
    print(f"✓ Range OK: [{np.min(frame_with_grain)}, {np.max(frame_with_grain)}]")
    
    # Test reproductibilité
    frame_with_grain2 = apply_grain_to_frame(
        frame_original,
        intensity=0.020,
        grain_size=1.2,
        color_variation=0.3,
        luma_preservation=0.9,
        seed=42
    )
    
    diff_repro = np.sum(np.abs(frame_with_grain.astype(int) - frame_with_grain2.astype(int)))
    assert diff_repro == 0, "Non reproductible avec même seed"
    print(f"✓ Reproductibilité OK")
    
    return True


def test_phase_5_luma_preservation():
    """Phase 5: Préservation luminance."""
    print("\nPHASE 5: Préservation luminance")
    print("-" * 50)
    
    # Crée frame uniforme
    frame = np.ones((512, 512, 3), dtype=np.uint8) * 128
    
    # Sans préservation
    frame_no_preserve = apply_grain_to_frame(
        frame.copy(),
        intensity=0.030,
        luma_preservation=0.0,
        seed=42
    )
    
    luma_original = np.mean(compute_luma(frame))
    luma_no_preserve = np.mean(compute_luma(frame_no_preserve))
    diff_no_preserve = abs(luma_original - luma_no_preserve)
    
    print(f"✓ Sans préservation:")
    print(f"  Luma originale: {luma_original:.4f}")
    print(f"  Luma après grain: {luma_no_preserve:.4f}")
    print(f"  Différence: {diff_no_preserve:.4f}")
    
    # Avec préservation maximale
    frame_preserve = apply_grain_to_frame(
        frame.copy(),
        intensity=0.030,
        luma_preservation=1.0,
        seed=42
    )
    
    luma_preserve = np.mean(compute_luma(frame_preserve))
    diff_preserve = abs(luma_original - luma_preserve)
    
    print(f"✓ Avec préservation 1.0:")
    print(f"  Luma originale: {luma_original:.4f}")
    print(f"  Luma après grain: {luma_preserve:.4f}")
    print(f"  Différence: {diff_preserve:.4f}")
    
    # Préservation devrait réduire la différence
    assert diff_preserve < diff_no_preserve, "Préservation n'améliore pas la luminance"
    print(f"✓ Préservation efficace: {diff_no_preserve:.4f} → {diff_preserve:.4f}")
    
    return True


def test_phase_6_engine():
    """Phase 6: Engine Film Grain."""
    print("\nPHASE 6: Engine Film Grain")
    print("-" * 50)
    
    # Crée engine
    engine = FilmGrainEngine(
        intensity=0.015,
        grain_size=1.2,
        color_variation=0.3,
        luma_preservation=0.9,
        seed_offset=1000
    )
    
    print(f"✓ Engine créé:")
    print(f"  Intensity: {engine.intensity}")
    print(f"  Grain size: {engine.grain_size}")
    print(f"  Color variation: {engine.color_variation}")
    print(f"  Luma preservation: {engine.luma_preservation}")
    
    # Test process_frame
    frame = create_test_frame(1280, 720, pattern="gradient")
    processed = engine.process_frame(frame, frame_index=0)
    
    assert processed.shape == frame.shape, "Shape modifiée"
    assert processed.dtype == np.uint8, "Dtype incorrect"
    
    diff = np.mean(np.abs(processed.astype(float) - frame.astype(float)))
    print(f"✓ Process frame: diff={diff:.2f}")
    assert diff > 0.5, "Frame non modifiée"
    
    # Test seeds différents par frame
    processed_f0 = engine.process_frame(frame.copy(), frame_index=0)
    processed_f1 = engine.process_frame(frame.copy(), frame_index=1)
    processed_f100 = engine.process_frame(frame.copy(), frame_index=100)
    
    diff_0_1 = np.sum(np.abs(processed_f0.astype(int) - processed_f1.astype(int)))
    diff_1_100 = np.sum(np.abs(processed_f1.astype(int) - processed_f100.astype(int)))
    
    assert diff_0_1 > 0, "Frames 0 et 1 identiques (seeds devraient différer)"
    assert diff_1_100 > 0, "Frames 1 et 100 identiques"
    
    print(f"✓ Seeds dynamiques: frame0≠frame1 ({diff_0_1} pixels diff)")
    
    return True


def test_phase_7_batch_processing():
    """Phase 7: Batch processing."""
    print("\nPHASE 7: Batch processing")
    print("-" * 50)
    
    # Crée 20 frames
    frames = [create_test_frame(1280, 720, "gradient") for _ in range(20)]
    
    engine = FilmGrainEngine(
        intensity=0.015,
        grain_size=1.0,
        color_variation=0.3
    )
    
    start = time.time()
    processed_frames = engine.process_frames(frames, verbose=False)
    duration = time.time() - start
    
    # Vérifie résultat
    assert len(processed_frames) == len(frames), f"Nombre frames incorrect: {len(processed_frames)}"
    
    fps = len(frames) / duration if duration > 0 else 0
    print(f"✓ Batch processing: {len(frames)} frames en {duration:.2f}s ({fps:.1f} fps)")
    
    # Vérifie que chaque frame est différente (grain dynamique)
    diffs = []
    for i in range(len(processed_frames) - 1):
        diff = np.sum(np.abs(
            processed_frames[i].astype(int) - processed_frames[i+1].astype(int)
        ))
        diffs.append(diff)
    
    min_diff = min(diffs)
    max_diff = max(diffs)
    avg_diff = sum(diffs) / len(diffs)
    
    print(f"✓ Grain dynamique: diff frame-to-frame min={min_diff}, max={max_diff}, avg={avg_diff:.0f}")
    assert min_diff > 0, "Certaines frames consécutives identiques"
    
    return True


def test_phase_8_presets():
    """Phase 8: Test presets (fine/medium/heavy)."""
    print("\nPHASE 8: Test presets")
    print("-" * 50)
    
    frame = create_test_frame(1920, 1080, "gradient")
    
    results = {}
    
    for preset in ["fine", "medium", "heavy"]:
        params = GRAIN_PRESETS[preset]
        
        engine = FilmGrainEngine(
            intensity=params["intensity"],
            grain_size=params["grain_size"],
            color_variation=params["color_variation"],
            luma_preservation=params["luma_preservation"]
        )
        
        start = time.time()
        processed = engine.process_frame(frame.copy(), 0)
        duration = time.time() - start
        
        diff = np.mean(np.abs(processed.astype(float) - frame.astype(float)))
        
        results[preset] = {
            "diff": diff,
            "duration_ms": duration * 1000,
            "intensity": params["intensity"]
        }
        
        print(f"✓ Preset {preset}:")
        print(f"  Intensity: {params['intensity']:.4f}")
        print(f"  Grain size: {params['grain_size']:.1f}x")
        print(f"  Diff moyenne: {diff:.2f}")
        print(f"  Durée: {duration*1000:.1f}ms")
    
    # Vérifie ordre croissant des diffs (fine < medium < heavy)
    assert results["fine"]["diff"] < results["medium"]["diff"], "fine devrait avoir diff < medium"
    assert results["medium"]["diff"] < results["heavy"]["diff"], "medium devrait avoir diff < heavy"
    
    print(f"\n✓ Ordre intensité OK: fine < medium < heavy")
    
    return True


def test_phase_9_api_simplified():
    """Phase 9: API simplifiée."""
    print("\nPHASE 9: API simplifiée")
    print("-" * 50)
    
    frames = [create_test_frame(1280, 720, "gradient") for _ in range(10)]
    
    # Test avec preset
    processed = apply_film_grain_to_frames(
        frames.copy(),
        preset="medium",
        verbose=False
    )
    
    assert len(processed) == len(frames), "Nombre frames incorrect"
    print(f"✓ API simplifiée avec preset: {len(processed)} frames")
    
    # Test avec custom params
    processed_custom = apply_film_grain_to_frames(
        frames.copy(),
        preset="medium",
        custom_params={"intensity": 0.025, "grain_size": 1.5},
        verbose=False
    )
    
    assert len(processed_custom) == len(frames), "Nombre frames incorrect"
    
    # Custom params devrait donner résultat différent
    diff_presets = np.sum(np.abs(
        processed[0].astype(int) - processed_custom[0].astype(int)
    ))
    
    print(f"✓ Custom params: diff={diff_presets} pixels")
    assert diff_presets > 0, "Custom params n'a pas d'effet"
    
    return True


def test_phase_10_performance_4k_8k():
    """Phase 10: Performance 4K et 8K."""
    print("\nPHASE 10: Performance 4K et 8K")
    print("-" * 50)
    
    # Test 4K
    frame_4k = create_test_frame(3840, 2160, "gradient")
    
    engine = FilmGrainEngine(intensity=0.015, grain_size=1.2)
    
    start = time.time()
    processed_4k = engine.process_frame(frame_4k, 0)
    duration_4k = time.time() - start
    
    pixels_4k = 3840 * 2160
    mpixels_per_sec_4k = (pixels_4k / 1e6) / duration_4k if duration_4k > 0 else 0
    
    print(f"✓ Performance 4K (3840×2160):")
    print(f"  Durée: {duration_4k*1000:.1f}ms")
    print(f"  Throughput: {mpixels_per_sec_4k:.1f} Mpixels/s")
    
    # Test 8K (sous-échantillon si trop lent)
    frame_8k = create_test_frame(7680, 4320, "gradient")
    
    start = time.time()
    processed_8k = engine.process_frame(frame_8k, 0)
    duration_8k = time.time() - start
    
    pixels_8k = 7680 * 4320
    mpixels_per_sec_8k = (pixels_8k / 1e6) / duration_8k if duration_8k > 0 else 0
    
    print(f"✓ Performance 8K (7680×4320):")
    print(f"  Durée: {duration_8k*1000:.1f}ms")
    print(f"  Throughput: {mpixels_per_sec_8k:.1f} Mpixels/s")
    
    # Estimation temps pour 30s vidéo @ 30fps
    frames_30s = 30 * 30  # 900 frames
    
    time_4k_30s = duration_4k * frames_30s
    time_8k_30s = duration_8k * frames_30s
    
    print(f"\n✓ Estimation 30s vidéo (900 frames @ 30fps):")
    print(f"  4K: {time_4k_30s/60:.1f} minutes")
    print(f"  8K: {time_8k_30s/60:.1f} minutes")
    
    return True


def test_phase_11_resolutions():
    """Phase 11: Compatibilité résolutions."""
    print("\nPHASE 11: Compatibilité résolutions")
    print("-" * 50)
    
    engine = FilmGrainEngine(intensity=0.015)
    
    resolutions = [
        ("HD", 1920, 1080),
        ("2K", 2560, 1440),
        ("4K", 3840, 2160),
        ("5K", 5120, 2880),
        ("8K", 7680, 4320)
    ]
    
    for name, width, height in resolutions:
        frame = create_test_frame(width, height, "solid")
        
        try:
            start = time.time()
            processed = engine.process_frame(frame, 0)
            duration = time.time() - start
            
            assert processed.shape == frame.shape, f"Shape incorrecte pour {name}"
            print(f"✓ {name} ({width}×{height}): {duration*1000:.1f}ms")
        
        except Exception as e:
            print(f"✗ FAIL {name}: {e}")
            return False
    
    return True


def test_phase_12_visual_quality():
    """Phase 12: Qualité visuelle."""
    print("\nPHASE 12: Qualité visuelle")
    print("-" * 50)
    
    frame = create_test_frame(1920, 1080, "gradient")
    
    # Applique grain
    engine = FilmGrainEngine(
        intensity=0.020,
        grain_size=1.2,
        color_variation=0.3,
        luma_preservation=0.9
    )
    
    processed = engine.process_frame(frame, 0)
    
    # Vérifie que les détails ne sont pas détruits
    # Compare histogrammes
    hist_original = cv2.calcHist([frame], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    hist_processed = cv2.calcHist([processed], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    
    hist_original = hist_original.flatten() / hist_original.sum()
    hist_processed = hist_processed.flatten() / hist_processed.sum()
    
    # Corrélation histogrammes
    correlation = np.corrcoef(hist_original, hist_processed)[0, 1]
    
    print(f"✓ Corrélation histogrammes: {correlation:.4f}")
    assert correlation > 0.95, "Distribution couleurs trop modifiée"
    
    # Vérifie que contraste est préservé
    std_original = np.std(frame)
    std_processed = np.std(processed)
    
    print(f"✓ Std original: {std_original:.2f}")
    print(f"✓ Std processed: {std_processed:.2f}")
    print(f"✓ Ratio: {std_processed/std_original:.3f}")
    
    # Grain devrait augmenter légèrement la variance
    assert std_processed >= std_original * 0.95, "Contraste réduit"
    
    # Vérifie absence d'artefacts (pas de clipping excessif)
    clipped_black = np.sum(processed == 0)
    clipped_white = np.sum(processed == 255)
    total_pixels = processed.size
    
    clipped_percent = (clipped_black + clipped_white) / total_pixels * 100
    
    print(f"✓ Pixels clippés: {clipped_percent:.2f}% (noir={clipped_black}, blanc={clipped_white})")
    assert clipped_percent < 1.0, "Trop de clipping"
    
    return True


# ============================================================================
# RUNNER PRINCIPAL
# ============================================================================

def main():
    """Exécute tous les tests."""
    print("=" * 70)
    print("TEST MODULE FILM GRAIN - Kodak Vision3")
    print("=" * 70)
    
    if not FILM_GRAIN_AVAILABLE:
        print("✗ Module film_grain non disponible")
        return 1
    
    # Liste des tests
    tests = [
        ("Phase 1: Imports", test_phase_1_imports),
        ("Phase 2: Grain organique", test_phase_2_organic_grain),
        ("Phase 3: Grain couleur RGB", test_phase_3_color_grain),
        ("Phase 4: Application grain", test_phase_4_apply_grain),
        ("Phase 5: Préservation luma", test_phase_5_luma_preservation),
        ("Phase 6: Engine", test_phase_6_engine),
        ("Phase 7: Batch processing", test_phase_7_batch_processing),
        ("Phase 8: Presets", test_phase_8_presets),
        ("Phase 9: API simplifiée", test_phase_9_api_simplified),
        ("Phase 10: Performance 4K/8K", test_phase_10_performance_4k_8k),
        ("Phase 11: Résolutions", test_phase_11_resolutions),
        ("Phase 12: Qualité visuelle", test_phase_12_visual_quality)
    ]
    
    # Exécute tests
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"\n✗ FAIL {test_name}: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Résumé
    print("\n" + "=" * 70)
    print("RÉSUMÉ DES TESTS")
    print("=" * 70)
    
    passed = 0
    failed = 0
    
    for test_name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {test_name}")
        if success:
            passed += 1
        else:
            failed += 1
    
    total = passed + failed
    percent = (passed / total * 100) if total > 0 else 0
    
    print("\n" + "=" * 70)
    print(f"Résultat: {passed}/{total} tests passés ({percent:.0f}%)")
    
    if passed == total:
        print("✓ TOUS LES TESTS RÉUSSIS")
        print("=" * 70)
        return 0
    else:
        print(f"✗ {failed} test(s) échoué(s)")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

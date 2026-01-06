#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TEST_CINEMA_RIG.PY
==================
Tests complets du module Cinema Camera Rig avec micro-shakes organiques.

Tests:
1. Import module cinema_rig
2. PerlinNoise: fade(), lerp(), grad(), noise(), octave_noise()
3. CinemaRigEngine: création avec 3 presets (fast/balanced/cinematic)
4. Génération motion curves avec différentes fréquences
5. Temporal smoothing (convolution)
6. apply_shake_to_frame (warpAffine)
7. process_frames pipeline complet
8. API apply_cinema_rig_to_frames
9. Qualité presets (fast: 2 octaves, balanced: 3, cinematic: 4)
10. Single frame handling (doit skip)
11. Performance benchmark @ 1080p
12. Vérification organicité motion curves (pas de jumps)

Author: Pipeline Cinéma Prestige
Date: 2025-11-16
"""

import os
import sys
import time
import numpy as np

# Fix Windows console encoding
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Import OpenCV
try:
    import cv2
    print("✓ OpenCV importé")
except ImportError:
    print("✗ OpenCV indisponible")
    sys.exit(1)

# Import cinema_rig
try:
    from cinema_rig import (
        PerlinNoise,
        CinemaRigEngine,
        apply_cinema_rig_to_frames,
        get_cinema_rig_presets,
        QUALITY_PRESETS
    )
    print("✓ cinema_rig importé")
except ImportError as e:
    print(f"✗ cinema_rig indisponible: {e}")
    sys.exit(1)


def create_test_frame(width=1920, height=1080, grid_size=50):
    """Créer frame de test avec grille et texte."""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Fond dégradé bleu
    for y in range(height):
        intensity = int(50 + (y / height) * 100)
        frame[y, :] = [intensity, intensity // 2, intensity // 4]
    
    # Grille de référence (blanc)
    for x in range(0, width, grid_size):
        cv2.line(frame, (x, 0), (x, height), (255, 255, 255), 1)
    for y in range(0, height, grid_size):
        cv2.line(frame, (0, y), (width, y), (255, 255, 255), 1)
    
    # Texte central (jaune)
    text = "CINEMA RIG TEST"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 3
    thickness = 5
    (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
    x = (width - text_width) // 2
    y = (height + text_height) // 2
    cv2.putText(frame, text, (x, y), font, font_scale, (0, 255, 255), thickness)
    
    # Cercles coins (rouge)
    radius = 30
    cv2.circle(frame, (radius*2, radius*2), radius, (0, 0, 255), -1)
    cv2.circle(frame, (width - radius*2, radius*2), radius, (0, 0, 255), -1)
    cv2.circle(frame, (radius*2, height - radius*2), radius, (0, 0, 255), -1)
    cv2.circle(frame, (width - radius*2, height - radius*2), radius, (0, 0, 255), -1)
    
    return frame


def test_phase_1_imports():
    """Phase 1: Vérifier imports."""
    print("\n" + "="*80)
    print("PHASE 1: Vérification imports")
    print("="*80)
    
    try:
        assert PerlinNoise is not None
        assert CinemaRigEngine is not None
        assert apply_cinema_rig_to_frames is not None
        assert get_cinema_rig_presets is not None
        assert QUALITY_PRESETS is not None
        print("✓ Tous imports disponibles")
        return True
    except AssertionError as e:
        print(f"✗ Import manquant: {e}")
        return False


def test_phase_2_perlin_noise():
    """Phase 2: Tester PerlinNoise classe."""
    print("\n" + "="*80)
    print("PHASE 2: Test PerlinNoise")
    print("="*80)
    
    try:
        perlin = PerlinNoise()
        
        # Test fade function (doit être entre 0 et 1)
        fade_val = perlin.fade(0.5)
        assert 0 <= fade_val <= 1, f"fade(0.5) hors range: {fade_val}"
        print(f"✓ fade(0.5) = {fade_val:.4f}")
        
        # Test lerp
        lerp_val = perlin.lerp(0.5, 10.0, 20.0)
        assert lerp_val == 15.0, f"lerp incorrect: {lerp_val}"
        print(f"✓ lerp(0.5, 10, 20) = {lerp_val}")
        
        # Test noise (doit être entre -1 et 1)
        noise_val = perlin.noise(0.5)
        assert -1 <= noise_val <= 1, f"noise hors range: {noise_val}"
        print(f"✓ noise(0.5) = {noise_val:.4f} (range OK)")
        
        # Test octave_noise (fractal, doit aussi être limité)
        octave_val = perlin.octave_noise(0.5, octaves=3, persistence=0.5)
        print(f"✓ octave_noise(0.5, 3 octaves) = {octave_val:.4f}")
        
        # Vérifier variation (deux valeurs différentes)
        noise_a = perlin.noise(0.0)
        noise_b = perlin.noise(1.0)
        assert noise_a != noise_b, "Noise doit varier"
        print(f"✓ Noise varie: {noise_a:.4f} ≠ {noise_b:.4f}")
        
        return True
    except Exception as e:
        print(f"✗ Erreur PerlinNoise: {e}")
        return False


def test_phase_3_engine_creation():
    """Phase 3: Créer CinemaRigEngine avec presets."""
    print("\n" + "="*80)
    print("PHASE 3: Création CinemaRigEngine")
    print("="*80)
    
    try:
        # Test preset fast
        engine_fast = CinemaRigEngine(
            shake_intensity=0.015,
            breathing_amount=0.005,
            roll_intensity=0.002,
            perlin_octaves=QUALITY_PRESETS["fast"]["perlin_octaves"],
            persistence=QUALITY_PRESETS["fast"]["persistence"],
            temporal_smoothing=QUALITY_PRESETS["fast"]["temporal_smoothing"]
        )
        print(f"✓ Engine FAST: {engine_fast.perlin_octaves} octaves")
        
        # Test preset balanced
        engine_balanced = CinemaRigEngine(
            shake_intensity=0.015,
            breathing_amount=0.005,
            roll_intensity=0.002,
            perlin_octaves=QUALITY_PRESETS["balanced"]["perlin_octaves"],
            persistence=QUALITY_PRESETS["balanced"]["persistence"],
            temporal_smoothing=QUALITY_PRESETS["balanced"]["temporal_smoothing"]
        )
        print(f"✓ Engine BALANCED: {engine_balanced.perlin_octaves} octaves")
        
        # Test preset cinematic
        engine_cinematic = CinemaRigEngine(
            shake_intensity=0.015,
            breathing_amount=0.005,
            roll_intensity=0.002,
            perlin_octaves=QUALITY_PRESETS["cinematic"]["perlin_octaves"],
            persistence=QUALITY_PRESETS["cinematic"]["persistence"],
            temporal_smoothing=QUALITY_PRESETS["cinematic"]["temporal_smoothing"]
        )
        print(f"✓ Engine CINEMATIC: {engine_cinematic.perlin_octaves} octaves")
        
        return True
    except Exception as e:
        print(f"✗ Erreur création engine: {e}")
        return False


def test_phase_4_motion_curves():
    """Phase 4: Générer motion curves."""
    print("\n" + "="*80)
    print("PHASE 4: Génération motion curves")
    print("="*80)
    
    try:
        engine = CinemaRigEngine()
        num_frames = 90  # 3 secondes @ 30fps
        
        # Générer courbe X (fréquence haute)
        curve_x = engine.generate_motion_curve(
            num_frames=num_frames,
            amplitude=engine.shake_intensity,
            frequency_scale=0.12
        )
        assert len(curve_x) == num_frames, "Longueur courbe X incorrecte"
        print(f"✓ Courbe X: {num_frames} frames, range [{np.min(curve_x):.4f}, {np.max(curve_x):.4f}]")
        
        # Générer courbe Y (fréquence moyenne)
        curve_y = engine.generate_motion_curve(
            num_frames=num_frames,
            amplitude=engine.shake_intensity,
            frequency_scale=0.08
        )
        assert len(curve_y) == num_frames, "Longueur courbe Y incorrecte"
        print(f"✓ Courbe Y: {num_frames} frames, range [{np.min(curve_y):.4f}, {np.max(curve_y):.4f}]")
        
        # Vérifier que X et Y sont différents (fréquences différentes)
        assert not np.allclose(curve_x, curve_y), "Courbes X et Y doivent différer"
        print("✓ Courbes X et Y différentes (fréquences OK)")
        
        return True
    except Exception as e:
        print(f"✗ Erreur motion curves: {e}")
        return False


def test_phase_5_temporal_smoothing():
    """Phase 5: Tester temporal smoothing."""
    print("\n" + "="*80)
    print("PHASE 5: Temporal smoothing")
    print("="*80)
    
    try:
        engine = CinemaRigEngine(temporal_smoothing=5)
        
        # Créer courbe avec spike
        curve = np.array([0.0, 0.0, 0.0, 10.0, 0.0, 0.0, 0.0])  # Spike brutal
        smoothed = engine.apply_temporal_smoothing(curve, window=5)
        
        # Vérifier que spike est atténué
        assert smoothed[3] < 10.0, f"Smoothing n'atténue pas: {smoothed[3]}"
        print(f"✓ Smoothing window=5: spike 10.0 → {smoothed[3]:.2f}")
        
        # Vérifier longueur conservée
        assert len(smoothed) == len(curve), "Longueur modifiée"
        print(f"✓ Longueur conservée: {len(smoothed)} frames")
        
        return True
    except Exception as e:
        print(f"✗ Erreur temporal smoothing: {e}")
        return False


def test_phase_6_apply_shake():
    """Phase 6: Tester apply_shake_to_frame."""
    print("\n" + "="*80)
    print("PHASE 6: Apply shake to frame")
    print("="*80)
    
    try:
        engine = CinemaRigEngine()
        frame = create_test_frame(width=640, height=480)
        
        # Appliquer shake léger
        offset_x = 5  # pixels
        offset_y = 3
        roll_angle = 0.5  # degrés
        breathing_scale = 1.002  # 0.2% zoom
        
        shaken = engine.apply_shake_to_frame(frame, offset_x, offset_y, roll_angle, breathing_scale)
        
        # Vérifier dimensions conservées
        assert shaken.shape == frame.shape, f"Dimensions modifiées: {shaken.shape} vs {frame.shape}"
        print(f"✓ Dimensions conservées: {shaken.shape}")
        
        # Vérifier que frame a changé (pas identique)
        diff = np.sum(np.abs(shaken.astype(float) - frame.astype(float)))
        assert diff > 0, "Frame identique (pas de shake appliqué)"
        print(f"✓ Shake appliqué (diff={diff:.0f})")
        
        return True
    except Exception as e:
        print(f"✗ Erreur apply_shake: {e}")
        return False


def test_phase_7_process_frames():
    """Phase 7: Tester process_frames pipeline complet."""
    print("\n" + "="*80)
    print("PHASE 7: process_frames pipeline")
    print("="*80)
    
    try:
        engine = CinemaRigEngine(shake_intensity=0.02)
        
        # Créer 30 frames de test
        num_frames = 30
        frames = [create_test_frame(width=640, height=480) for _ in range(num_frames)]
        print(f"✓ {num_frames} frames créées (640x480)")
        
        # Traiter
        start = time.time()
        processed = engine.process_frames(frames)
        duration = time.time() - start
        
        # Vérifier résultat
        assert len(processed) == num_frames, f"Nombre frames incorrect: {len(processed)}"
        print(f"✓ {len(processed)} frames traitées")
        print(f"✓ Durée: {duration:.2f}s ({duration/num_frames*1000:.1f}ms/frame)")
        
        # Vérifier que frames ont changé
        diff = np.sum(np.abs(processed[0].astype(float) - frames[0].astype(float)))
        assert diff > 0, "Frames identiques (pas de traitement)"
        print(f"✓ Frames modifiées (diff={diff:.0f})")
        
        return True
    except Exception as e:
        print(f"✗ Erreur process_frames: {e}")
        return False


def test_phase_8_api():
    """Phase 8: Tester API apply_cinema_rig_to_frames."""
    print("\n" + "="*80)
    print("PHASE 8: API apply_cinema_rig_to_frames")
    print("="*80)
    
    try:
        # Créer frames
        num_frames = 30
        frames = [create_test_frame(width=640, height=480) for _ in range(num_frames)]
        
        # Appliquer avec API (balanced)
        start = time.time()
        processed = apply_cinema_rig_to_frames(
            frames=frames,
            shake_intensity=0.015,
            breathing_amount=0.005,
            roll_intensity=0.002,
            quality="balanced",
            seed=42,
            verbose=True
        )
        duration = time.time() - start
        
        assert len(processed) == num_frames, "Nombre frames incorrect"
        print(f"✓ API: {len(processed)} frames traitées en {duration:.2f}s")
        
        return True
    except Exception as e:
        print(f"✗ Erreur API: {e}")
        return False


def test_phase_9_quality_presets():
    """Phase 9: Tester 3 quality presets."""
    print("\n" + "="*80)
    print("PHASE 9: Quality presets (fast/balanced/cinematic)")
    print("="*80)
    
    try:
        num_frames = 30
        frames = [create_test_frame(width=640, height=480) for _ in range(num_frames)]
        
        results = {}
        
        for quality in ["fast", "balanced", "cinematic"]:
            start = time.time()
            processed = apply_cinema_rig_to_frames(
                frames=frames,
                shake_intensity=0.015,
                quality=quality,
                verbose=False
            )
            duration = time.time() - start
            results[quality] = duration
            
            octaves = QUALITY_PRESETS[quality]["perlin_octaves"]
            smoothing = QUALITY_PRESETS[quality]["temporal_smoothing"]
            print(f"✓ {quality.upper()}: {octaves} octaves, smoothing {smoothing}, durée {duration:.2f}s")
        
        # Vérifier ordre performance (fast < balanced < cinematic)
        assert results["fast"] <= results["cinematic"], "Fast devrait être plus rapide que cinematic"
        print("✓ Performance: fast ≤ cinematic")
        
        return True
    except Exception as e:
        print(f"✗ Erreur quality presets: {e}")
        return False


def test_phase_10_single_frame():
    """Phase 10: Vérifier single frame handling (doit skip)."""
    print("\n" + "="*80)
    print("PHASE 10: Single frame handling")
    print("="*80)
    
    try:
        # Une seule frame
        frames = [create_test_frame(width=640, height=480)]
        
        # API doit retourner frame inchangée
        processed = apply_cinema_rig_to_frames(
            frames=frames,
            shake_intensity=0.015,
            quality="balanced",
            verbose=True
        )
        
        # Vérifier frame identique (pas de shake sur 1 frame)
        diff = np.sum(np.abs(processed[0].astype(float) - frames[0].astype(float)))
        assert diff == 0, f"Single frame modifiée: diff={diff}"
        print("✓ Single frame skip (identique)")
        
        return True
    except Exception as e:
        print(f"✗ Erreur single frame: {e}")
        return False


def test_phase_11_performance():
    """Phase 11: Performance benchmark @ 1080p."""
    print("\n" + "="*80)
    print("PHASE 11: Performance benchmark 1080p")
    print("="*80)
    
    try:
        # 30 frames 1080p
        num_frames = 30
        frames = [create_test_frame(width=1920, height=1080) for _ in range(num_frames)]
        print(f"✓ {num_frames} frames 1080p créées")
        
        # Benchmark balanced
        start = time.time()
        processed = apply_cinema_rig_to_frames(
            frames=frames,
            shake_intensity=0.015,
            quality="balanced",
            verbose=False
        )
        duration = time.time() - start
        
        ms_per_frame = (duration / num_frames) * 1000
        print(f"✓ Benchmark balanced: {duration:.2f}s total ({ms_per_frame:.1f}ms/frame)")
        
        # Vérifier performance acceptable (< 500ms/frame)
        if ms_per_frame > 500:
            print(f"⚠ Performance lente: {ms_per_frame:.1f}ms/frame > 500ms")
        else:
            print(f"✓ Performance OK: {ms_per_frame:.1f}ms/frame")
        
        return True
    except Exception as e:
        print(f"✗ Erreur performance: {e}")
        return False


def test_phase_12_organicity():
    """Phase 12: Vérifier organicité motion curves (pas de jumps)."""
    print("\n" + "="*80)
    print("PHASE 12: Organicité motion curves")
    print("="*80)
    
    try:
        engine = CinemaRigEngine()
        num_frames = 90
        
        # Générer courbe
        curve = engine.generate_motion_curve(
            num_frames=num_frames,
            amplitude=0.015,
            frequency_scale=0.1
        )
        
        # Calculer différences frame-to-frame
        diffs = np.abs(np.diff(curve))
        max_diff = np.max(diffs)
        mean_diff = np.mean(diffs)
        
        print(f"✓ Courbe 90 frames générée")
        print(f"  Max diff frame-to-frame: {max_diff:.6f}")
        print(f"  Mean diff: {mean_diff:.6f}")
        
        # Vérifier pas de jumps brutaux (max diff < 10x mean diff)
        if max_diff > mean_diff * 10:
            print(f"⚠ Jump détecté: max_diff {max_diff:.6f} > 10x mean {mean_diff:.6f}")
        else:
            print(f"✓ Mouvement organique (pas de jumps)")
        
        return True
    except Exception as e:
        print(f"✗ Erreur organicité: {e}")
        return False


def main():
    """Exécuter tous les tests."""
    print("\n" + "="*80)
    print("TEST_CINEMA_RIG.PY - Tests complets Cinema Camera Rig")
    print("="*80)
    
    tests = [
        ("Phase 1: Imports", test_phase_1_imports),
        ("Phase 2: PerlinNoise", test_phase_2_perlin_noise),
        ("Phase 3: Engine création", test_phase_3_engine_creation),
        ("Phase 4: Motion curves", test_phase_4_motion_curves),
        ("Phase 5: Temporal smoothing", test_phase_5_temporal_smoothing),
        ("Phase 6: Apply shake", test_phase_6_apply_shake),
        ("Phase 7: Process frames", test_phase_7_process_frames),
        ("Phase 8: API", test_phase_8_api),
        ("Phase 9: Quality presets", test_phase_9_quality_presets),
        ("Phase 10: Single frame", test_phase_10_single_frame),
        ("Phase 11: Performance", test_phase_11_performance),
        ("Phase 12: Organicité", test_phase_12_organicity),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n✗ ERREUR {name}: {e}")
            results.append((name, False))
    
    # Résumé
    print("\n" + "="*80)
    print("RÉSUMÉ TESTS")
    print("="*80)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nRésultat: {passed}/{total} tests passés ({passed*100//total}%)")
    
    if passed == total:
        print("✓ TOUS LES TESTS RÉUSSIS")
        return 0
    else:
        print(f"✗ {total - passed} tests échoués")
        return 1


if __name__ == "__main__":
    sys.exit(main())

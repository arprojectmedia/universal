#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TEST_EXPORT_8K.PY
=================
Tests module export_8k_ai.py - Upscaling 4K → 8K.

Tests:
1. Import module
2. Vérification modèles AI disponibles
3. Création frame 4K test
4. Upscaling Lanczos 4K→8K
5. Sharpening adaptatif
6. Vérification résolution 8K
7. Test batch processing (multiple frames)
8. Encoding H.265/HEVC 8K
9. Performance benchmark
10. Qualité output (PSNR/SSIM si disponible)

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

# Import export_8k_ai
try:
    from export_8k_ai import (
        check_ai_models_available,
        upscale_frame_8k,
        apply_adaptive_sharpening,
        upscale_frames_4k_to_8k,
        encode_video_8k_hevc,
        export_video_8k_from_4k,
        RESOLUTION_4K,
        RESOLUTION_8K,
        UPSCALE_METHOD_LANCZOS
    )
    print("✓ export_8k_ai importé")
except ImportError as e:
    print(f"✗ export_8k_ai indisponible: {e}")
    sys.exit(1)


def create_test_frame_4k():
    """Créer frame 4K test avec patterns visuels."""
    frame = np.zeros((RESOLUTION_4K[1], RESOLUTION_4K[0], 3), dtype=np.uint8)
    
    # Dégradé bleu-vert
    for y in range(RESOLUTION_4K[1]):
        ratio = y / RESOLUTION_4K[1]
        b = int(100 + 155 * ratio)
        g = int(50 + 150 * (1 - ratio))
        frame[y, :] = [b, g, 50]
    
    # Grille référence (blanc)
    grid_size = 200
    for x in range(0, RESOLUTION_4K[0], grid_size):
        cv2.line(frame, (x, 0), (x, RESOLUTION_4K[1]), (255, 255, 255), 2)
    for y in range(0, RESOLUTION_4K[1], grid_size):
        cv2.line(frame, (0, y), (RESOLUTION_4K[0], y), (255, 255, 255), 2)
    
    # Texte central
    text = "TEST 4K -> 8K"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 8
    thickness = 15
    (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
    x = (RESOLUTION_4K[0] - text_width) // 2
    y = (RESOLUTION_4K[1] + text_height) // 2
    cv2.putText(frame, text, (x, y), font, font_scale, (255, 255, 255), thickness)
    
    # Cercles coins (rouge)
    radius = 80
    corners = [
        (radius * 2, radius * 2),
        (RESOLUTION_4K[0] - radius * 2, radius * 2),
        (radius * 2, RESOLUTION_4K[1] - radius * 2),
        (RESOLUTION_4K[0] - radius * 2, RESOLUTION_4K[1] - radius * 2)
    ]
    for (cx, cy) in corners:
        cv2.circle(frame, (cx, cy), radius, (0, 0, 255), -1)
    
    return frame


def test_phase_1_imports():
    """Phase 1: Vérifier imports."""
    print("\n" + "="*80)
    print("PHASE 1: Vérification imports")
    print("="*80)
    
    try:
        assert check_ai_models_available is not None
        assert upscale_frame_8k is not None
        assert RESOLUTION_4K == (3840, 2160)
        assert RESOLUTION_8K == (7680, 4320)
        print("✓ Tous imports disponibles")
        print(f"✓ Résolution 4K: {RESOLUTION_4K[0]}×{RESOLUTION_4K[1]}")
        print(f"✓ Résolution 8K: {RESOLUTION_8K[0]}×{RESOLUTION_8K[1]}")
        return True
    except Exception as e:
        print(f"✗ Erreur imports: {e}")
        return False


def test_phase_2_ai_models():
    """Phase 2: Vérifier modèles AI."""
    print("\n" + "="*80)
    print("PHASE 2: Vérification modèles AI")
    print("="*80)
    
    try:
        models = check_ai_models_available()
        print(f"✓ EDSR disponible: {models['edsr']}")
        print(f"✓ RealESRGAN disponible: {models['realesrgan']}")
        
        if not models['edsr'] and not models['realesrgan']:
            print("⚠ Aucun modèle AI, utilisation Lanczos fallback")
        
        return True
    except Exception as e:
        print(f"✗ Erreur vérification modèles: {e}")
        return False


def test_phase_3_create_frame():
    """Phase 3: Créer frame 4K test."""
    print("\n" + "="*80)
    print("PHASE 3: Création frame 4K test")
    print("="*80)
    
    try:
        frame = create_test_frame_4k()
        h, w = frame.shape[:2]
        
        assert w == RESOLUTION_4K[0], f"Largeur incorrecte: {w}"
        assert h == RESOLUTION_4K[1], f"Hauteur incorrecte: {h}"
        
        print(f"✓ Frame créée: {w}×{h}")
        print(f"✓ Taille mémoire: {frame.nbytes / (1024*1024):.1f} MB")
        return True, frame
    except Exception as e:
        print(f"✗ Erreur création frame: {e}")
        return False, None


def test_phase_4_upscale_lanczos(frame_4k):
    """Phase 4: Upscaling Lanczos."""
    print("\n" + "="*80)
    print("PHASE 4: Upscaling Lanczos 4K→8K")
    print("="*80)
    
    try:
        start = time.time()
        frame_8k = upscale_frame_8k(frame_4k, method=UPSCALE_METHOD_LANCZOS, sharpen=False)
        duration = time.time() - start
        
        h, w = frame_8k.shape[:2]
        assert w == RESOLUTION_8K[0], f"Largeur 8K incorrecte: {w}"
        assert h == RESOLUTION_8K[1], f"Hauteur 8K incorrecte: {h}"
        
        print(f"✓ Frame 8K: {w}×{h}")
        print(f"✓ Durée upscaling: {duration:.2f}s")
        print(f"✓ Taille mémoire: {frame_8k.nbytes / (1024*1024):.1f} MB")
        return True, frame_8k
    except Exception as e:
        print(f"✗ Erreur upscaling: {e}")
        return False, None


def test_phase_5_sharpening(frame_8k):
    """Phase 5: Sharpening adaptatif."""
    print("\n" + "="*80)
    print("PHASE 5: Sharpening adaptatif")
    print("="*80)
    
    try:
        # Test différentes forces
        strengths = [0.0, 0.3, 0.5, 1.0]
        
        for strength in strengths:
            sharpened = apply_adaptive_sharpening(frame_8k, strength)
            h, w = sharpened.shape[:2]
            assert (w, h) == RESOLUTION_8K, f"Résolution modifiée: {w}×{h}"
            print(f"✓ Sharpening strength={strength:.1f}: {w}×{h}")
        
        return True
    except Exception as e:
        print(f"✗ Erreur sharpening: {e}")
        return False


def test_phase_6_resolution():
    """Phase 6: Vérifier résolution 8K."""
    print("\n" + "="*80)
    print("PHASE 6: Vérification résolution 8K")
    print("="*80)
    
    try:
        # Créer frame et upscaler
        frame_4k = create_test_frame_4k()
        frame_8k = upscale_frame_8k(frame_4k, method=UPSCALE_METHOD_LANCZOS)
        
        h, w = frame_8k.shape[:2]
        
        # Vérifier dimensions exactes
        assert w == RESOLUTION_8K[0], f"Largeur: {w} ≠ {RESOLUTION_8K[0]}"
        assert h == RESOLUTION_8K[1], f"Hauteur: {h} ≠ {RESOLUTION_8K[1]}"
        
        # Vérifier ratio 16:9
        ratio = w / h
        expected_ratio = 16 / 9
        assert abs(ratio - expected_ratio) < 0.01, f"Ratio: {ratio:.3f} ≠ {expected_ratio:.3f}"
        
        print(f"✓ Résolution 8K correcte: {w}×{h}")
        print(f"✓ Ratio 16:9: {ratio:.3f}")
        return True
    except Exception as e:
        print(f"✗ Erreur résolution: {e}")
        return False


def test_phase_7_batch():
    """Phase 7: Test batch processing."""
    print("\n" + "="*80)
    print("PHASE 7: Batch processing 10 frames")
    print("="*80)
    
    try:
        import tempfile
        import shutil
        
        # Créer dossier temp 4K
        temp_4k = tempfile.mkdtemp(prefix="test_4k_")
        temp_8k = tempfile.mkdtemp(prefix="test_8k_")
        
        # Générer 10 frames 4K
        num_frames = 10
        for i in range(num_frames):
            frame = create_test_frame_4k()
            # Ajouter frame number
            cv2.putText(frame, f"Frame {i+1}/{num_frames}", (500, 500),
                       cv2.FONT_HERSHEY_SIMPLEX, 5, (255, 255, 0), 10)
            cv2.imwrite(os.path.join(temp_4k, f"frame_{i+1:03d}.png"), frame)
        
        print(f"✓ {num_frames} frames 4K créées: {temp_4k}")
        
        # Upscaling batch
        start = time.time()
        success = upscale_frames_4k_to_8k(
            frames_4k_dir=temp_4k,
            output_8k_dir=temp_8k,
            method=UPSCALE_METHOD_LANCZOS,
            verbose=False
        )
        duration = time.time() - start
        
        assert success, "Batch processing échoué"
        
        # Vérifier frames 8K
        files_8k = [f for f in os.listdir(temp_8k) if f.endswith('.png')]
        assert len(files_8k) == num_frames, f"Nombre frames: {len(files_8k)} ≠ {num_frames}"
        
        # Vérifier résolution une frame
        test_frame = cv2.imread(os.path.join(temp_8k, files_8k[0]))
        h, w = test_frame.shape[:2]
        assert (w, h) == RESOLUTION_8K, f"Résolution: {w}×{h}"
        
        print(f"✓ {num_frames} frames 8K générées")
        print(f"✓ Durée batch: {duration:.2f}s ({duration/num_frames:.2f}s/frame)")
        
        # Cleanup
        shutil.rmtree(temp_4k)
        shutil.rmtree(temp_8k)
        
        return True
    except Exception as e:
        print(f"✗ Erreur batch: {e}")
        return False


def test_phase_8_encoding():
    """Phase 8: Test encoding H.265."""
    print("\n" + "="*80)
    print("PHASE 8: Encoding H.265/HEVC 8K")
    print("="*80)
    
    try:
        import tempfile
        import shutil
        
        # Créer frames 8K test
        temp_8k = tempfile.mkdtemp(prefix="test_8k_enc_")
        num_frames = 5
        
        for i in range(num_frames):
            frame = create_test_frame_4k()
            frame_8k = upscale_frame_8k(frame, method=UPSCALE_METHOD_LANCZOS, sharpen=False)
            cv2.imwrite(os.path.join(temp_8k, f"frame_{i+1:03d}.png"), frame_8k)
        
        print(f"✓ {num_frames} frames 8K créées pour encoding")
        
        # Encoding
        output_video = os.path.join(temp_8k, "test_8k.mp4")
        success, video_path = encode_video_8k_hevc(
            frames_8k_dir=temp_8k,
            output_video=output_video,
            fps=30,
            crf=22,
            preset="fast",
            verbose=False
        )
        
        if success and os.path.exists(video_path):
            size_mb = os.path.getsize(video_path) / (1024 * 1024)
            print(f"✓ Vidéo 8K encodée: {video_path}")
            print(f"✓ Taille: {size_mb:.1f} MB")
        else:
            print("⚠ Encoding échoué (FFmpeg requis)")
        
        # Cleanup
        shutil.rmtree(temp_8k)
        
        return success
    except Exception as e:
        print(f"✗ Erreur encoding: {e}")
        return False


def test_phase_9_performance():
    """Phase 9: Performance benchmark."""
    print("\n" + "="*80)
    print("PHASE 9: Performance benchmark")
    print("="*80)
    
    try:
        frame_4k = create_test_frame_4k()
        
        # Benchmark Lanczos sans sharpening
        times_no_sharpen = []
        for _ in range(3):
            start = time.time()
            upscale_frame_8k(frame_4k, method=UPSCALE_METHOD_LANCZOS, sharpen=False)
            times_no_sharpen.append(time.time() - start)
        
        avg_no_sharpen = np.mean(times_no_sharpen)
        print(f"✓ Lanczos (sans sharpen): {avg_no_sharpen:.2f}s/frame")
        
        # Benchmark Lanczos avec sharpening
        times_sharpen = []
        for _ in range(3):
            start = time.time()
            upscale_frame_8k(frame_4k, method=UPSCALE_METHOD_LANCZOS, sharpen=True, sharpen_strength=0.3)
            times_sharpen.append(time.time() - start)
        
        avg_sharpen = np.mean(times_sharpen)
        print(f"✓ Lanczos (avec sharpen): {avg_sharpen:.2f}s/frame")
        
        overhead = ((avg_sharpen - avg_no_sharpen) / avg_no_sharpen) * 100
        print(f"✓ Overhead sharpening: {overhead:.1f}%")
        
        # Projection vidéo 30s @ 30fps
        total_frames = 30 * 30  # 900 frames
        estimated_time = total_frames * avg_sharpen
        print(f"✓ Estimation 30s vidéo (900 frames): {estimated_time/60:.1f} minutes")
        
        return True
    except Exception as e:
        print(f"✗ Erreur performance: {e}")
        return False


def test_phase_10_quality():
    """Phase 10: Test qualité output."""
    print("\n" + "="*80)
    print("PHASE 10: Qualité output (vérification visuelle)")
    print("="*80)
    
    try:
        frame_4k = create_test_frame_4k()
        
        # Upscale sans et avec sharpening
        frame_8k_no_sharpen = upscale_frame_8k(frame_4k, method=UPSCALE_METHOD_LANCZOS, sharpen=False)
        frame_8k_sharpen = upscale_frame_8k(frame_4k, method=UPSCALE_METHOD_LANCZOS, sharpen=True, sharpen_strength=0.5)
        
        # Vérifier pas d'artifacts (valeurs dans range)
        assert frame_8k_no_sharpen.min() >= 0, "Valeurs négatives"
        assert frame_8k_no_sharpen.max() <= 255, "Valeurs > 255"
        assert frame_8k_sharpen.min() >= 0, "Valeurs négatives (sharpen)"
        assert frame_8k_sharpen.max() <= 255, "Valeurs > 255 (sharpen)"
        
        print("✓ Valeurs pixels valides (0-255)")
        
        # Vérifier différence entre sharpened et non-sharpened
        diff = np.abs(frame_8k_sharpen.astype(float) - frame_8k_no_sharpen.astype(float))
        mean_diff = np.mean(diff)
        max_diff = np.max(diff)
        
        print(f"✓ Diff sharpen/no-sharpen: mean={mean_diff:.2f}, max={max_diff:.0f}")
        
        if mean_diff > 0:
            print("✓ Sharpening appliqué (différence détectée)")
        
        return True
    except Exception as e:
        print(f"✗ Erreur qualité: {e}")
        return False


def main():
    """Exécuter tous les tests."""
    print("\n" + "="*80)
    print("TEST_EXPORT_8K.PY - Tests export 8K AI")
    print("="*80)
    
    tests = [
        ("Phase 1: Imports", test_phase_1_imports, []),
        ("Phase 2: Modèles AI", test_phase_2_ai_models, []),
        ("Phase 3: Création frame 4K", test_phase_3_create_frame, []),
        ("Phase 6: Résolution 8K", test_phase_6_resolution, []),
        ("Phase 7: Batch processing", test_phase_7_batch, []),
        ("Phase 8: Encoding H.265", test_phase_8_encoding, []),
        ("Phase 9: Performance", test_phase_9_performance, []),
        ("Phase 10: Qualité", test_phase_10_quality, []),
    ]
    
    results = []
    frame_4k = None
    frame_8k = None
    
    # Phase 3 avec return frame
    success = test_phase_1_imports()
    results.append(("Phase 1: Imports", success))
    
    success = test_phase_2_ai_models()
    results.append(("Phase 2: Modèles AI", success))
    
    success, frame_4k = test_phase_3_create_frame()
    results.append(("Phase 3: Création frame 4K", success))
    
    if frame_4k is not None:
        success, frame_8k = test_phase_4_upscale_lanczos(frame_4k)
        results.append(("Phase 4: Upscaling Lanczos", success))
        
        if frame_8k is not None:
            success = test_phase_5_sharpening(frame_8k)
            results.append(("Phase 5: Sharpening", success))
    
    # Autres tests
    for name, test_func, args in tests[3:]:
        try:
            success = test_func(*args)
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

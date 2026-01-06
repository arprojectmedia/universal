#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TEST PHASE P7.3 - PROFILS PERFORMANCE (SAFE/BALANCED/TURBO)

Objectif: Valider le comportement des 3 profils de performance

Tests:
1. SAFE: 2 threads, preset faster, NO GPU
2. BALANCED: 4 threads, preset medium, NO GPU [DEFAULT]
3. TURBO: 8 threads, preset fast/medium, GPU si disponible
4. get_best_profile() case-insensitive (safe/SAFE/Safe)
5. get_best_profile() invalid name → BALANCED fallback

Résultat attendu: 5/5 tests PASS
"""

import sys

# Import performance_optimizer
try:
    from core.performance_optimizer import (
        get_hardware_info,
        get_best_profile,
        get_profile_safe,
        get_profile_balanced,
        get_profile_turbo
    )
except ImportError as e:
    print(f"✗ Import Error: {e}")
    sys.exit(1)


def test_1_safe_profile() -> bool:
    """
    Test 1: SAFE profile → 2 threads, faster preset, NO GPU
    
    Vérifie:
    - max_threads = 2
    - ffmpeg_preset = faster
    - use_gpu = False
    """
    print("\n" + "="*80)
    print("TEST 1: SAFE Profile - Minimal Resources")
    print("="*80)
    
    try:
        hw = get_hardware_info()
        profile = get_profile_safe(hw)
        
        checks = [
            ("name", profile.name, "SAFE"),
            ("max_threads", profile.max_threads, 2),
            ("ffmpeg_preset", profile.ffmpeg_preset, "faster"),
            ("use_gpu", profile.use_gpu, False),
        ]
        
        failures = []
        for param, actual, expected in checks:
            if actual == expected:
                print(f"  ✓ {param}: {actual}")
            else:
                print(f"  ✗ {param}: {actual} (attendu: {expected})")
                failures.append(param)
        
        if len(failures) == 0:
            print(f"✓ Test 1 PASS: SAFE profile correct")
            return True
        else:
            print(f"✗ Test 1 FAIL: Paramètres incorrects: {failures}")
            return False
    
    except Exception as e:
        print(f"✗ Test 1 FAIL: Exception {e}")
        return False


def test_2_balanced_profile() -> bool:
    """
    Test 2: BALANCED profile → 4 threads, medium preset, NO GPU
    
    Vérifie:
    - max_threads = 4 (ou min(4, cpu_cores))
    - ffmpeg_preset = medium
    - use_gpu = False
    """
    print("\n" + "="*80)
    print("TEST 2: BALANCED Profile - Default Legacy")
    print("="*80)
    
    try:
        hw = get_hardware_info()
        profile = get_profile_balanced(hw)
        
        # Threads: min(4, cpu_cores)
        expected_threads = min(4, hw.cpu_physical_cores) if hw.cpu_physical_cores > 0 else 4
        
        checks = [
            ("name", profile.name, "BALANCED"),
            ("max_threads", profile.max_threads, expected_threads),
            ("ffmpeg_preset", profile.ffmpeg_preset, "medium"),
            ("use_gpu", profile.use_gpu, False),
        ]
        
        failures = []
        for param, actual, expected in checks:
            if actual == expected:
                print(f"  ✓ {param}: {actual}")
            else:
                print(f"  ✗ {param}: {actual} (attendu: {expected})")
                failures.append(param)
        
        if len(failures) == 0:
            print(f"✓ Test 2 PASS: BALANCED profile correct (legacy behavior)")
            return True
        else:
            print(f"✗ Test 2 FAIL: Paramètres incorrects: {failures}")
            return False
    
    except Exception as e:
        print(f"✗ Test 2 FAIL: Exception {e}")
        return False


def test_3_turbo_profile() -> bool:
    """
    Test 3: TURBO profile → 8 threads, GPU si disponible
    
    Vérifie:
    - max_threads ≥ 4 (adapté au CPU)
    - use_gpu = hw.gpu_available
    - Si GPU: gpu_codec renseigné (hevc_nvenc, etc.)
    """
    print("\n" + "="*80)
    print("TEST 3: TURBO Profile - Maximum Performance")
    print("="*80)
    
    try:
        hw = get_hardware_info()
        profile = get_profile_turbo(hw)
        
        print(f"  - name: {profile.name}")
        print(f"  - max_threads: {profile.max_threads}")
        print(f"  - ffmpeg_preset: {profile.ffmpeg_preset}")
        print(f"  - use_gpu: {profile.use_gpu}")
        print(f"  - gpu_codec: {profile.gpu_codec}")
        print(f"  - notes: {profile.notes}")
        
        # Vérifications
        if profile.name != "TURBO":
            print(f"✗ Test 3 FAIL: name = {profile.name} (attendu: TURBO)")
            return False
        
        if profile.max_threads < 4:
            print(f"✗ Test 3 FAIL: threads = {profile.max_threads} (attendu: ≥4)")
            return False
        
        if profile.use_gpu != hw.gpu_available:
            print(f"✗ Test 3 FAIL: use_gpu = {profile.use_gpu} (attendu: {hw.gpu_available})")
            return False
        
        if profile.use_gpu and profile.gpu_codec is None:
            print(f"✗ Test 3 FAIL: GPU activé mais gpu_codec = None")
            return False
        
        print(f"✓ Test 3 PASS: TURBO profile correct")
        return True
    
    except Exception as e:
        print(f"✗ Test 3 FAIL: Exception {e}")
        import traceback
        traceback.print_exc()
        return False


def test_4_get_best_profile_case_insensitive() -> bool:
    """
    Test 4: get_best_profile() case-insensitive
    
    Vérifie:
    - "safe" → SAFE profile
    - "SAFE" → SAFE profile
    - "Safe" → SAFE profile
    - "balanced" → BALANCED profile
    - "turbo" → TURBO profile
    """
    print("\n" + "="*80)
    print("TEST 4: get_best_profile() - Case Insensitive")
    print("="*80)
    
    try:
        hw = get_hardware_info()
        
        tests_case = [
            ("safe", "SAFE"),
            ("SAFE", "SAFE"),
            ("Safe", "SAFE"),
            ("balanced", "BALANCED"),
            ("BALANCED", "BALANCED"),
            ("Balanced", "BALANCED"),
            ("turbo", "TURBO"),
            ("TURBO", "TURBO"),
            ("Turbo", "TURBO"),
        ]
        
        failures = []
        for input_name, expected_name in tests_case:
            profile = get_best_profile(hw, input_name)
            if profile.name == expected_name:
                print(f"  ✓ '{input_name}' → {profile.name}")
            else:
                print(f"  ✗ '{input_name}' → {profile.name} (attendu: {expected_name})")
                failures.append(input_name)
        
        if len(failures) == 0:
            print(f"✓ Test 4 PASS: Case-insensitive OK ({len(tests_case)} variations testées)")
            return True
        else:
            print(f"✗ Test 4 FAIL: Échecs: {failures}")
            return False
    
    except Exception as e:
        print(f"✗ Test 4 FAIL: Exception {e}")
        return False


def test_5_get_best_profile_invalid_fallback() -> bool:
    """
    Test 5: get_best_profile() invalid name → BALANCED fallback
    
    Vérifie:
    - "INVALID" → BALANCED
    - "ULTRA" → BALANCED
    - "" → BALANCED
    - None traité comme BALANCED
    """
    print("\n" + "="*80)
    print("TEST 5: get_best_profile() - Invalid Name Fallback")
    print("="*80)
    
    try:
        hw = get_hardware_info()
        
        invalid_names = ["INVALID", "ULTRA", "MEGA", "", "FAST", "SLOW"]
        
        failures = []
        for invalid_name in invalid_names:
            profile = get_best_profile(hw, invalid_name)
            if profile.name == "BALANCED":
                print(f"  ✓ '{invalid_name}' → BALANCED (fallback)")
            else:
                print(f"  ✗ '{invalid_name}' → {profile.name} (attendu: BALANCED)")
                failures.append(invalid_name)
        
        if len(failures) == 0:
            print(f"✓ Test 5 PASS: Invalid names fallback to BALANCED ({len(invalid_names)} testés)")
            return True
        else:
            print(f"✗ Test 5 FAIL: Échecs fallback: {failures}")
            return False
    
    except Exception as e:
        print(f"✗ Test 5 FAIL: Exception {e}")
        return False


def main():
    """Exécuter tous les tests de profils P7.3"""
    print("\n" + "="*80)
    print("PHASE P7.3 - TESTS PROFILS PERFORMANCE")
    print("="*80)
    print("Objectif: Valider SAFE / BALANCED / TURBO profiles")
    print("="*80 + "\n")
    
    tests = [
        ("Test 1: SAFE profile (2 threads, faster, no GPU)", test_1_safe_profile),
        ("Test 2: BALANCED profile (4 threads, medium, no GPU)", test_2_balanced_profile),
        ("Test 3: TURBO profile (8 threads, GPU if available)", test_3_turbo_profile),
        ("Test 4: get_best_profile() case-insensitive", test_4_get_best_profile_case_insensitive),
        ("Test 5: get_best_profile() invalid fallback", test_5_get_best_profile_invalid_fallback),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name}: EXCEPTION {e}")
            results.append((test_name, False))
    
    # Résumé
    print("\n" + "="*80)
    print("RÉSUMÉ TESTS P7.3 - PROFILS")
    print("="*80)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print("="*80)
    print(f"Résultat: {passed}/{total} tests PASS")
    
    if passed == total:
        print("="*80)
        print("✓✓✓ PROFILS PERFORMANCE: VALIDATION RÉUSSIE ✓✓✓")
        print("="*80)
        return 0
    else:
        print("="*80)
        print(f"✗✗✗ PROFILS PERFORMANCE: {total - passed} ÉCHEC(S) ✗✗✗")
        print("="*80)
        return 1


if __name__ == "__main__":
    sys.exit(main())

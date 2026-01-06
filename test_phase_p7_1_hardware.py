"""
TEST PHASE P7.1 - Hardware Detection
=====================================
Teste la détection hardware et les profils de performance.

ZÉRO breaking change: Tests nouveaux, aucun impact code existant.
"""

import sys
import os

# Vérifier dépendances
print("\n" + "="*70)
print("  PHASE P7.1 - TEST HARDWARE DETECTION")
print("="*70)
print("\n📦 Vérification dépendances...")

# Check psutil
try:
    import psutil
    print("  ✅ psutil disponible")
except ImportError:
    print("  ❌ psutil manquant - installation requise: pip install psutil")
    print("\n⚠️  Abandon test (dépendance manquante)")
    sys.exit(1)

# Check xxhash (optionnel)
try:
    import xxhash
    print("  ✅ xxhash disponible (optionnel)")
except ImportError:
    print("  ⚠️  xxhash manquant (optionnel) - fallback MD5 utilisé")

print("\n" + "="*70 + "\n")

# Import module performance optimizer
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

try:
    from core.performance_optimizer import (
        detect_hardware,
        get_recommended_profile,
        log_hardware_safe,
        HardwareInfo,
        PerformanceProfile,
        get_hardware_info
    )
    print("✅ Module performance_optimizer importé\n")
except ImportError as e:
    print(f"❌ Erreur import performance_optimizer: {e}")
    sys.exit(1)


# ============================================================================
# TESTS
# ============================================================================

def test_hardware_detection():
    """TEST 1: Détection hardware"""
    print("="*70)
    print("TEST 1: DÉTECTION HARDWARE")
    print("="*70)
    
    try:
        hw = detect_hardware()
        
        # Vérifications basiques
        assert hw.cpu_physical_cores > 0, "CPU cores détection failed"
        assert hw.ram_total_gb > 0, "RAM détection failed"
        assert hw.os_name != "", "OS détection failed"
        
        # Log résultats
        log_hardware_safe(hw, silent=False)
        
        print("✅ TEST 1 PASSED: Hardware détecté\n")
        return True, hw
        
    except Exception as e:
        print(f"❌ TEST 1 FAILED: {e}\n")
        return False, None


def test_performance_profile(hw: HardwareInfo):
    """TEST 2: Profil de performance"""
    print("="*70)
    print("TEST 2: PROFIL DE PERFORMANCE")
    print("="*70)
    
    try:
        profile = get_recommended_profile(hw)
        
        # Vérifications
        assert profile.name in ["TURBO", "BALANCED"], f"Invalid profile name: {profile.name}"
        assert profile.max_threads > 0, "Invalid threads count"
        assert profile.ffmpeg_preset in ["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"], \
            f"Invalid FFmpeg preset: {profile.ffmpeg_preset}"
        
        # Log résultats
        print(f"\n🎯 Profil recommandé: {profile.name}")
        print(f"  • Threads: {profile.max_threads}")
        print(f"  • FFmpeg preset: {profile.ffmpeg_preset}")
        print(f"  • GPU: {profile.use_gpu}")
        if profile.gpu_codec:
            print(f"  • GPU codec: {profile.gpu_codec}")
        print(f"  • Notes: {profile.notes}")
        
        print("\n✅ TEST 2 PASSED: Profil généré\n")
        return True, profile
        
    except Exception as e:
        print(f"❌ TEST 2 FAILED: {e}\n")
        return False, None


def test_hardware_cache():
    """TEST 3: Cache hardware"""
    print("="*70)
    print("TEST 3: CACHE HARDWARE")
    print("="*70)
    
    try:
        import time
        
        # Premier appel (détection complète)
        start = time.perf_counter()
        hw1 = get_hardware_info()
        time1 = (time.perf_counter() - start) * 1000
        
        # Second appel (depuis cache)
        start = time.perf_counter()
        hw2 = get_hardware_info()
        time2 = (time.perf_counter() - start) * 1000
        
        # Vérifications
        assert hw1 is hw2, "Cache not working - different objects"
        assert time2 < time1, "Cache not faster"
        
        print(f"\n⚡ Performance cache:")
        print(f"  • 1er appel (détection): {time1:.2f}ms")
        print(f"  • 2e appel (cache): {time2:.2f}ms")
        print(f"  • Gain: {time1/time2:.1f}x plus rapide")
        
        print("\n✅ TEST 3 PASSED: Cache fonctionne\n")
        return True
        
    except Exception as e:
        print(f"❌ TEST 3 FAILED: {e}\n")
        return False


def test_hardware_to_dict(hw: HardwareInfo):
    """TEST 4: Conversion dict (safe logs)"""
    print("="*70)
    print("TEST 4: CONVERSION DICT (SAFE LOGS)")
    print("="*70)
    
    try:
        hw_dict = hw.to_dict()
        
        # Vérifications structure
        assert "cpu" in hw_dict, "Missing 'cpu' key"
        assert "ram" in hw_dict, "Missing 'ram' key"
        assert "gpu" in hw_dict, "Missing 'gpu' key"
        assert "os" in hw_dict, "Missing 'os' key"
        assert "ffmpeg" in hw_dict, "Missing 'ffmpeg' key"
        
        # Vérifier pas de données sensibles (chemins absolus, usernames, etc.)
        import json
        hw_json = json.dumps(hw_dict, indent=2)
        
        # Patterns dangereux
        dangerous_patterns = [
            "C:\\Users\\",
            "/home/",
            "password",
            "token",
            "secret"
        ]
        
        for pattern in dangerous_patterns:
            assert pattern.lower() not in hw_json.lower(), f"Sensitive data found: {pattern}"
        
        print("\n📄 Hardware dict:")
        print(hw_json)
        
        print("\n✅ TEST 4 PASSED: Dict safe (no sensitive data)\n")
        return True
        
    except Exception as e:
        print(f"❌ TEST 4 FAILED: {e}\n")
        return False


def test_profile_to_dict(profile: PerformanceProfile):
    """TEST 5: Profil to dict"""
    print("="*70)
    print("TEST 5: PROFIL TO DICT")
    print("="*70)
    
    try:
        profile_dict = profile.to_dict()
        
        # Vérifications
        assert "name" in profile_dict, "Missing 'name' key"
        assert "max_threads" in profile_dict, "Missing 'max_threads' key"
        assert "ffmpeg_preset" in profile_dict, "Missing 'ffmpeg_preset' key"
        
        import json
        profile_json = json.dumps(profile_dict, indent=2)
        
        print("\n📄 Profile dict:")
        print(profile_json)
        
        print("\n✅ TEST 5 PASSED: Profile dict OK\n")
        return True
        
    except Exception as e:
        print(f"❌ TEST 5 FAILED: {e}\n")
        return False


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("\n🚀 Lancement tests Phase P7.1...\n")
    
    results = []
    
    # TEST 1: Hardware detection
    test1_pass, hw = test_hardware_detection()
    results.append(("Hardware Detection", test1_pass))
    
    if not test1_pass:
        print("⚠️  TEST 1 échoué - abandon tests suivants")
        sys.exit(1)
    
    # TEST 2: Performance profile
    test2_pass, profile = test_performance_profile(hw)
    results.append(("Performance Profile", test2_pass))
    
    if not test2_pass:
        print("⚠️  TEST 2 échoué - abandon tests suivants")
        sys.exit(1)
    
    # TEST 3: Hardware cache
    test3_pass = test_hardware_cache()
    results.append(("Hardware Cache", test3_pass))
    
    # TEST 4: Hardware to dict
    test4_pass = test_hardware_to_dict(hw)
    results.append(("Hardware to Dict (Safe)", test4_pass))
    
    # TEST 5: Profile to dict
    test5_pass = test_profile_to_dict(profile)
    results.append(("Profile to Dict", test5_pass))
    
    # Résumé
    print("\n" + "="*70)
    print("  RÉSUMÉ TESTS PHASE P7.1")
    print("="*70)
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"\nRésultats: {passed}/{total} tests réussis\n")
    
    for name, status in results:
        symbol = "✅" if status else "❌"
        print(f"  {symbol} {name}")
    
    print("\n" + "="*70)
    
    if passed == total:
        print("\n🎉 TOUS LES TESTS PHASE P7.1 RÉUSSIS!\n")
        sys.exit(0)
    else:
        print(f"\n⚠️  {total - passed} test(s) échoué(s)\n")
        sys.exit(1)

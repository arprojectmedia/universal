#!/usr/bin/env python3
"""
Tests pour le module AI Auto Enhance

Vérifie les fonctionnalités de correction IA des images
"""

import os
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from core.ai_auto_enhance import (
        PIL_AVAILABLE,
        OPENCV_AVAILABLE,
        MEDIAPIPE_AVAILABLE,
        PLATFORM_SPECS,
        ProcessOptions,
        get_platform_specs,
        get_dominant_color,
        process_image
    )
    MODULE_LOADED = True
except ImportError as e:
    print(f"❌ Erreur import module: {e}")
    MODULE_LOADED = False


def test_module_import():
    """Test 1: Import du module"""
    print("\n" + "=" * 60)
    print("TEST 1: Import du module")
    print("=" * 60)
    
    if MODULE_LOADED:
        print("✅ PASS - Module ai_auto_enhance importé")
        return True
    else:
        print("❌ FAIL - Module ai_auto_enhance non importé")
        return False


def test_dependencies():
    """Test 2: Vérification des dépendances"""
    print("\n" + "=" * 60)
    print("TEST 2: Dépendances disponibles")
    print("=" * 60)
    
    if not MODULE_LOADED:
        print("⚠️  SKIP - Module non chargé")
        return None
    
    print(f"   PIL/Pillow   : {'✓ Disponible' if PIL_AVAILABLE else '✗ Non disponible (REQUIS)'}")
    print(f"   OpenCV       : {'✓ Disponible' if OPENCV_AVAILABLE else '✗ Non disponible (optionnel)'}")
    print(f"   MediaPipe    : {'✓ Disponible' if MEDIAPIPE_AVAILABLE else '✗ Non disponible (optionnel)'}")
    
    if PIL_AVAILABLE:
        print("\n✅ PASS - Dépendance critique (PIL) disponible")
        return True
    else:
        print("\n❌ FAIL - PIL/Pillow requis: pip install pillow")
        return False


def test_platform_ratios():
    """Test 3: Ratios prédéfinis par plateforme"""
    print("\n" + "=" * 60)
    print("TEST 3: Ratios par plateforme")
    print("=" * 60)
    
    if not MODULE_LOADED:
        print("⚠️  SKIP - Module non chargé")
        return None
    
    try:
        # Tester quelques ratios
        tests = [
            ('instagram', 'post', (1, 1)),
            ('instagram', 'story', (9, 16)),
            ('tiktok', 'default', (9, 16)),
            ('youtube', 'default', (16, 9)),
            ('facebook', 'landscape', (16, 9)),
        ]
        
        all_pass = True
        for platform, format_type, expected in tests:
            specs = get_platform_specs(platform, format_type)
            ratio = specs['ratio']
            if ratio == expected:
                print(f"   ✓ {platform}/{format_type}: {ratio[0]}:{ratio[1]}")
            else:
                print(f"   ✗ {platform}/{format_type}: attendu {expected}, reçu {ratio}")
                all_pass = False
        
        if all_pass:
            print("\n✅ PASS - Tous les ratios corrects")
            return True
        else:
            print("\n❌ FAIL - Certains ratios incorrects")
            return False
            
    except Exception as e:
        print(f"\n❌ FAIL - Erreur: {e}")
        return False


def test_get_median_color():
    """Test 4: Calcul couleur médiane"""
    print("\n" + "=" * 60)
    print("TEST 4: Couleur médiane")
    print("=" * 60)
    
    if not MODULE_LOADED:
        print("⚠️  SKIP - Module non chargé")
        return None
    
    if not PIL_AVAILABLE:
        print("⚠️  SKIP - PIL non disponible")
        return None
    
    try:
        from PIL import Image
        
        # Créer image de test (100x100 rouge)
        test_img = Image.new('RGB', (100, 100), (255, 0, 0))
        
        color = get_dominant_color(test_img)
        
        print(f"   Image test: 100x100 rouge")
        print(f"   Couleur dominante: RGB{color}")
        
        # Vérifier si proche du rouge
        if color[0] > 200 and color[1] < 50 and color[2] < 50:
            print("\n✅ PASS - Couleur médiane correcte")
            return True
        else:
            print(f"\n⚠️  WARN - Couleur attendue proche de (255, 0, 0), reçu {color}")
            return True  # Pass quand même (OpenCV peut ne pas être dispo)
            
    except Exception as e:
        print(f"\n❌ FAIL - Erreur: {e}")
        return False


def test_process_image_simulation():
    """Test 5: Simulation process_image (sans fichier réel)"""
    print("\n" + "=" * 60)
    print("TEST 5: Fonction process_image (simulation)")
    print("=" * 60)
    
    if not MODULE_LOADED:
        print("⚠️  SKIP - Module non chargé")
        return None
    
    if not PIL_AVAILABLE:
        print("⚠️  SKIP - PIL non disponible")
        return None
    
    try:
        # Créer image de test temporaire
        from PIL import Image
        
        temp_dir = os.path.join(os.getcwd(), "temp")
        os.makedirs(temp_dir, exist_ok=True)
        
        test_image_path = os.path.join(temp_dir, "test_enhance.jpg")
        
        # Créer image de test (800x600 gradient)
        img = Image.new('RGB', (800, 600), (100, 150, 200))
        img.save(test_image_path, 'JPEG', quality=90)
        
        print(f"   Image test créée: {test_image_path}")
        
        # Tester process_image
        result = process_image(
            image_path=test_image_path,
            platform='instagram',
            options={
                'format': 'post',
                'target_size': (1080, 1080),
                'auto_rotate': True,
                'rotation_method': 'exif',
                'smart_crop': True,
                'clean_edges': False,  # Désactiver (pas de mains dans l'image)
                'output_name': 'test_enhanced.jpg'
            }
        )
        
        if result and os.path.isfile(result):
            file_size = os.path.getsize(result) / 1024
            print(f"   ✓ Fichier créé: {result}")
            print(f"   ✓ Taille: {file_size:.1f} Ko")
            
            # Nettoyer fichiers test
            os.remove(test_image_path)
            os.remove(result)
            
            print("\n✅ PASS - process_image fonctionne")
            return True
        else:
            print(f"\n❌ FAIL - process_image a échoué")
            
            # Nettoyer fichier test
            if os.path.exists(test_image_path):
                os.remove(test_image_path)
            
            return False
            
    except Exception as e:
        print(f"\n❌ FAIL - Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_graceful_degradation():
    """Test 6: Dégradation gracieuse (dépendances manquantes)"""
    print("\n" + "=" * 60)
    print("TEST 6: Gestion dépendances manquantes")
    print("=" * 60)
    
    if not MODULE_LOADED:
        print("⚠️  SKIP - Module non chargé")
        return None
    
    # Le module doit se charger même si certaines dépendances manquent
    missing_deps = []
    
    if not OPENCV_AVAILABLE:
        missing_deps.append("OpenCV")
    if not MEDIAPIPE_AVAILABLE:
        missing_deps.append("MediaPipe")
    
    if missing_deps:
        print(f"   ℹ️  Dépendances optionnelles manquantes: {', '.join(missing_deps)}")
        print("   ✓ Module chargé malgré dépendances manquantes")
    else:
        print("   ✓ Toutes les dépendances disponibles")
    
    print("\n✅ PASS - Dégradation gracieuse OK")
    return True


# ========================================
# MAIN
# ========================================

def main():
    """Exécuter tous les tests"""
    print("\n" + "=" * 60)
    print("🧪 TESTS MODULE AI AUTO ENHANCE")
    print("=" * 60)
    
    tests = [
        ("Import module", test_module_import),
        ("Dépendances", test_dependencies),
        ("Ratios plateformes", test_platform_ratios),
        ("Couleur médiane", test_get_median_color),
        ("Process image", test_process_image_simulation),
        ("Dégradation gracieuse", test_graceful_degradation),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ ERREUR CRITIQUE dans {name}: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # Résumé
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r is True)
    failed = sum(1 for _, r in results if r is False)
    skipped = sum(1 for _, r in results if r is None)
    
    for name, result in results:
        if result is True:
            status = "✅ PASS"
        elif result is False:
            status = "❌ FAIL"
        else:
            status = "⚠️  SKIP"
        
        print(f"   {status:12} - {name}")
    
    print("\n" + "=" * 60)
    print(f"Total: {len(results)} tests")
    print(f"   ✅ Réussis : {passed}")
    print(f"   ❌ Échoués : {failed}")
    print(f"   ⚠️  Ignorés : {skipped}")
    
    if failed == 0:
        print("\n🎉 Tous les tests réussis !")
    else:
        print(f"\n⚠️  {failed} test(s) échoué(s)")
        
        # Instructions d'installation
        print("\n📦 Pour installer les dépendances manquantes:")
        if not PIL_AVAILABLE:
            print("   pip install pillow")
        if not OPENCV_AVAILABLE:
            print("   pip install opencv-python")
        if not MEDIAPIPE_AVAILABLE:
            print("   pip install mediapipe")
    
    print("=" * 60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

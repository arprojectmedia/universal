"""
🎯 TEST COMPLET DU SYSTÈME PREMIUM
Test de qualité, rotation automatique et flou intelligent avec images réelles
"""

import sys
import os
from pathlib import Path

def test_premium_system():
    """Test complet du système premium avec images réelles"""
    
    print("\n" + "="*80)
    print("🎯 TEST SYSTÈME PREMIUM - QUALITÉ & ROTATION AUTOMATIQUE")
    print("="*80 + "\n")
    
    sys.path.insert(0, '.')
    
    try:
        from script import (
            analyze_image_quality_premium,
            detect_image_orientation_ai_premium,
            normalize_image
        )
        from PIL import Image
        import cv2
        
        print("[✓] Modules importés avec succès\n")
        
        # Chercher des images de test
        test_folders = [
            'Clients/Proxy',
            'Clients/Exports',
            'Prestige/data',
            'Prestige_sources',
            'temp'
        ]
        
        test_images = []
        for folder in test_folders:
            folder_path = Path(folder)
            if folder_path.exists():
                for ext in ['*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG']:
                    test_images.extend(folder_path.rglob(ext))
                if test_images:
                    break
        
        if not test_images:
            print("[INFO] Aucune image réelle trouvée, création d'images de test...\n")
            create_test_images()
            test_images = list(Path('temp').glob('*.jpg'))
        
        # Limiter aux 5 premières images
        test_images = test_images[:5]
        
        print(f"[INFO] {len(test_images)} image(s) à tester\n")
        print("-"*80 + "\n")
        
        # Tests sur chaque image
        results = {
            'total': len(test_images),
            'accepted': 0,
            'rejected': 0,
            'rotated': 0,
            'high_confidence': 0,
            'low_confidence': 0
        }
        
        for idx, img_path in enumerate(test_images, 1):
            print(f"\n📸 TEST #{idx}/{len(test_images)} : {img_path.name}")
            print("-"*80)
            
            try:
                # Charger image
                img = Image.open(img_path)
                print(f"[INFO] Résolution: {img.width}x{img.height} pixels")
                
                # TEST 1: ANALYSE DE QUALITÉ
                print("\n🔍 ANALYSE DE QUALITÉ:")
                quality = analyze_image_quality_premium(img)
                
                print(f"  Score global: {quality['score']:.1f}/100")
                print(f"  État: {'✓ ACCEPTÉE' if quality['is_acceptable'] else '✗ REJETÉE'}")
                
                print("\n  Métriques détaillées:")
                metrics = quality['metrics']
                print(f"    • Netteté (Laplacian): {metrics['sharpness']:.1f}")
                print(f"    • Luminosité: {metrics['brightness']:.1f}")
                print(f"    • Contraste: {metrics['contrast']:.1f}")
                print(f"    • Bruit: {metrics['noise']:.1f}")
                print(f"    • Résolution: {metrics['resolution']:,} pixels")
                print(f"    • Saturation: {metrics['saturation']:.1f}")
                
                if quality['issues']:
                    print(f"\n  ⚠ Problèmes détectés:")
                    for issue in quality['issues']:
                        print(f"    - {issue}")
                
                if quality['is_acceptable']:
                    results['accepted'] += 1
                else:
                    results['rejected'] += 1
                    print("\n  [REJET] Image rejetée → dossier rejets/")
                    continue
                
                # TEST 2: DÉTECTION DE ROTATION
                print("\n🔄 DÉTECTION D'ORIENTATION:")
                rotation = detect_image_orientation_ai_premium(img)
                
                print(f"  Rotation recommandée: {rotation['angle']}°")
                print(f"  Confiance: {rotation['confidence']:.2f}")
                print(f"  Méthodes utilisées: {rotation['method']}")
                
                if rotation['angle'] != 0:
                    if rotation['confidence'] >= 0.6:
                        print(f"  ✓ Rotation appliquée (confiance élevée)")
                        results['rotated'] += 1
                        results['high_confidence'] += 1
                    else:
                        print(f"  ⚠ Rotation suggérée mais confiance trop faible")
                        results['low_confidence'] += 1
                else:
                    print(f"  ✓ Orientation correcte (pas de rotation)")
                
                # TEST 3: NORMALISATION COMPLÈTE
                print("\n⚙️ NORMALISATION PREMIUM:")
                normalized = normalize_image(str(img_path), quality_threshold=40)
                
                if normalized is not None:
                    print(f"  ✓ Image normalisée avec succès")
                    print(f"  Dimensions finales: {normalized.width}x{normalized.height}")
                else:
                    print(f"  ✗ Image rejetée par normalize_image")
                
            except Exception as e:
                print(f"\n[ERREUR] {e}")
                import traceback
                traceback.print_exc()
        
        # RÉSUMÉ FINAL
        print("\n" + "="*80)
        print("📊 RÉSUMÉ DES TESTS")
        print("="*80)
        print(f"\nTotal images testées: {results['total']}")
        print(f"  ✓ Acceptées: {results['accepted']} ({results['accepted']/results['total']*100:.0f}%)")
        print(f"  ✗ Rejetées: {results['rejected']} ({results['rejected']/results['total']*100:.0f}%)")
        
        if results['accepted'] > 0:
            print(f"\nRotations appliquées: {results['rotated']} ({results['rotated']/results['accepted']*100:.0f}%)")
            print(f"  • Haute confiance (≥0.6): {results['high_confidence']}")
            print(f"  • Basse confiance (<0.6): {results['low_confidence']}")
        
        print("\n" + "="*80)
        print("✅ TESTS TERMINÉS")
        print("="*80 + "\n")
        
        return True
        
    except ImportError as e:
        print(f"[ERREUR] Impossible d'importer les modules: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"[ERREUR] {e}")
        import traceback
        traceback.print_exc()
        return False


def create_test_images():
    """Crée des images de test si aucune image réelle disponible"""
    print("[INFO] Création d'images de test synthétiques...\n")
    
    from PIL import Image, ImageDraw, ImageFont
    import random
    
    os.makedirs('temp', exist_ok=True)
    
    # Image 1: Portrait (bonne qualité)
    img1 = Image.new('RGB', (800, 1200), color=(220, 220, 220))
    draw = ImageDraw.Draw(img1)
    # Simuler un visage (cercle)
    draw.ellipse([300, 300, 500, 500], fill=(255, 220, 180))
    # Yeux
    draw.ellipse([350, 370, 370, 390], fill=(50, 50, 50))
    draw.ellipse([430, 370, 450, 390], fill=(50, 50, 50))
    img1.save('temp/test_portrait.jpg', quality=95)
    print("  ✓ test_portrait.jpg créée (800x1200)")
    
    # Image 2: Paysage avec horizon
    img2 = Image.new('RGB', (1200, 800), color=(135, 206, 235))  # Ciel bleu
    draw = ImageDraw.Draw(img2)
    # Horizon
    draw.rectangle([0, 400, 1200, 800], fill=(34, 139, 34))  # Herbe verte
    img2.save('temp/test_paysage.jpg', quality=95)
    print("  ✓ test_paysage.jpg créée (1200x800)")
    
    # Image 3: Image floue (basse qualité)
    img3 = Image.new('RGB', (400, 400), color=(100, 100, 100))
    img3.save('temp/test_flou.jpg', quality=20)
    print("  ✓ test_flou.jpg créée (400x400, qualité basse)")
    
    # Image 4: Image sombre
    img4 = Image.new('RGB', (600, 600), color=(20, 20, 20))
    img4.save('temp/test_sombre.jpg', quality=85)
    print("  ✓ test_sombre.jpg créée (600x600, sombre)")
    
    # Image 5: Bonne image standard
    img5 = Image.new('RGB', (1000, 1000))
    draw = ImageDraw.Draw(img5)
    # Gradient
    for y in range(1000):
        color = int(255 * (y / 1000))
        draw.line([(0, y), (1000, y)], fill=(color, 150, 255-color))
    img5.save('temp/test_standard.jpg', quality=90)
    print("  ✓ test_standard.jpg créée (1000x1000)")


if __name__ == "__main__":
    success = test_premium_system()
    sys.exit(0 if success else 1)

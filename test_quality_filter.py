"""
Test simple du module core/quality_filter.py

Teste la fonction auto_quality_filter() avec différents types d'images.
"""

from core.quality_filter import auto_quality_filter
from pathlib import Path
import cv2
import numpy as np

print("\n" + "="*70)
print("TEST MODULE QUALITY FILTER")
print("="*70 + "\n")

# Créer dossier de test
test_dir = Path("temp/quality_filter_test")
test_dir.mkdir(parents=True, exist_ok=True)

# Test 1: Image nette avec beaucoup de détails
print("📸 Création image test 1: Image nette (texturée)")
sharp_img = np.random.randint(0, 255, (500, 500, 3), dtype=np.uint8)
sharp_path = test_dir / "sharp_detailed.jpg"
cv2.imwrite(str(sharp_path), sharp_img)

# Test 2: Image floue (uniforme)
print("📸 Création image test 2: Image floue (uniforme)")
blurry_img = np.ones((500, 500, 3), dtype=np.uint8) * 150
blurry_path = test_dir / "blurry_uniform.jpg"
cv2.imwrite(str(blurry_path), blurry_img)

# Test 3: Image vide (entropie faible)
print("📸 Création image test 3: Image vide (blanc)")
empty_img = np.ones((500, 500, 3), dtype=np.uint8) * 255
empty_path = test_dir / "empty_white.jpg"
cv2.imwrite(str(empty_path), empty_img)

# Test 4: Image moyenne (limite)
print("📸 Création image test 4: Image limite")
medium_img = np.random.randint(100, 150, (500, 500, 3), dtype=np.uint8)
medium_path = test_dir / "medium_quality.jpg"
cv2.imwrite(str(medium_path), medium_img)

print("\n" + "="*70)
print("TESTS AUTO_QUALITY_FILTER")
print("="*70 + "\n")

# Tester chaque image
test_cases = [
    ("Image nette (texturée)", sharp_path),
    ("Image floue (uniforme)", blurry_path),
    ("Image vide (blanc)", empty_path),
    ("Image limite", medium_path),
]

results = {"acceptées": 0, "rejetées": 0}

for description, image_path in test_cases:
    print(f"\n{'='*70}")
    print(f"TEST: {description}")
    print(f"{'='*70}")
    
    if auto_quality_filter(str(image_path)):
        results["acceptées"] += 1
        print(f"✅ RÉSULTAT: ACCEPTÉE\n")
    else:
        results["rejetées"] += 1
        print(f"❌ RÉSULTAT: REJETÉE\n")

# Résumé
print("\n" + "="*70)
print("RÉSUMÉ DES TESTS")
print("="*70)
print(f"✅ Images acceptées: {results['acceptées']}")
print(f"❌ Images rejetées: {results['rejetées']}")
print(f"📁 Log CSV: exports/log_quality.csv")
print(f"🗑️  Dossier rejects: exports/rejects/")
print("="*70 + "\n")

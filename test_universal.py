"""
Test simple du module universal.py

Démontre le workflow Premium complet avec filtre qualité + enhancement IA.
"""

from universal_workflow import UniversalPremiumWorkflow, process_images_for_platform
from pathlib import Path
import cv2
import numpy as np

print("\n" + "="*70)
print("TEST UNIVERSAL.PY - Workflow Premium")
print("="*70 + "\n")

# Créer dossier de test
test_dir = Path("temp/test_universal")
test_dir.mkdir(parents=True, exist_ok=True)

# Créer images de test
print("📸 Création images de test...")

# Image 1: Nette (sera acceptée)
sharp_img = np.random.randint(0, 255, (1920, 1440, 3), dtype=np.uint8)
cv2.imwrite(str(test_dir / "restaurant_plat1.jpg"), sharp_img)

# Image 2: Nette (sera acceptée)
sharp_img2 = np.random.randint(50, 200, (1080, 1920, 3), dtype=np.uint8)
cv2.imwrite(str(test_dir / "restaurant_plat2.jpg"), sharp_img2)

# Image 3: Floue (sera rejetée)
blurry_img = np.ones((1920, 1440, 3), dtype=np.uint8) * 128
cv2.imwrite(str(test_dir / "photo_floue.jpg"), blurry_img)

print(f"✓ 3 images créées dans {test_dir}\n")

# Test 1: Workflow Instagram Post
print("="*70)
print("TEST 1: Workflow Instagram Post")
print("="*70 + "\n")

workflow = UniversalPremiumWorkflow(
    platform='instagram',
    format_type='post',
    validate_strict=True,
    auto_rotate=True,
    smart_crop=True,
    clean_edges=True,
    quality=95,
)

# Traiter dossier
results = workflow.process_directory(str(test_dir), show_summary=True)

print(f"\n📊 RÉSULTATS:")
print(f"   Total: {results['stats']['total']}")
print(f"   Acceptées: {results['stats']['accepted']}")
print(f"   Rejetées (qualité): {results['stats']['rejected_quality']}")
print(f"   Traitées: {results['stats']['processed']}")

# Test 2: Export rapport session
print("\n\n" + "="*70)
print("TEST 2: Export rapport session")
print("="*70 + "\n")

report_path = workflow.export_session_report()
print(f"✓ Rapport exporté: {report_path}")

# Afficher extrait du rapport
with open(report_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()
    for line in lines[:20]:  # Premières 20 lignes
        print(line, end='')

print("\n\n" + "="*70)
print("✅ Tests terminés")
print("="*70)
print(f"📁 Session log: exports/session_summary.csv")
print(f"📁 Output: exports/instagram/photos/")
print(f"📁 Rapport: {report_path}")
print("="*70 + "\n")

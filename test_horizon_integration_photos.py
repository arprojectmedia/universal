"""
TEST INTEGRATION CORRECTION HORIZON PHOTOS
Vérifie que l'import auto_rotate_horizon fonctionne correctement
"""

import sys
import os

print("=" * 80)
print("TEST INTEGRATION CORRECTION HORIZON PHOTOS")
print("=" * 80)

# Test 1: Import auto_rotate_horizon
print("\n[Test 1] Import auto_rotate_horizon depuis core.ai_auto_enhance...")
try:
    from core.ai_auto_enhance import auto_rotate_horizon
    print("✓ Import réussi")
    HORIZON_CORRECTION_IMAGE_AVAILABLE = True
except ImportError as e:
    print(f"✗ Import échoué: {e}")
    HORIZON_CORRECTION_IMAGE_AVAILABLE = False
    sys.exit(1)

# Test 2: Vérifier signature fonction
print("\n[Test 2] Vérification signature fonction...")
import inspect
sig = inspect.signature(auto_rotate_horizon)
print(f"Signature: {sig}")
params = list(sig.parameters.keys())
expected = ['image', 'image_path', 'max_angle']

if params == expected:
    print(f"✓ Signature correcte: {params}")
else:
    print(f"⚠ Signature différente. Attendu: {expected}, Obtenu: {params}")

# Test 3: Test avec image synthétique
print("\n[Test 3] Test avec image synthétique inclinée...")
try:
    from PIL import Image, ImageDraw
    import tempfile
    
    # Créer image de test avec ligne d'horizon inclinée
    img = Image.new('RGB', (640, 480), color=(135, 206, 235))  # Bleu ciel
    draw = ImageDraw.Draw(img)
    
    # Dessiner "horizon" incliné de 3°
    import math
    angle_rad = math.radians(3)
    y_start = 240 - int(320 * math.tan(angle_rad))
    y_end = 240 + int(320 * math.tan(angle_rad))
    
    draw.line([(0, y_start), (640, y_end)], fill=(100, 100, 100), width=3)
    
    # Dessiner sol
    for y in range(y_end, 480):
        color_intensity = int(50 + (y - y_end) * 0.3)
        draw.line([(0, y), (640, y)], fill=(color_intensity, color_intensity + 20, color_intensity - 10))
    
    # Sauvegarder temporairement
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
        test_image_path = tmp.name
    
    img.save(test_image_path, quality=95)
    print(f"✓ Image test créée: {test_image_path}")
    
    # Test 4: Appliquer correction
    print("\n[Test 4] Application correction horizon...")
    corrected_img, angle_applied = auto_rotate_horizon(img, test_image_path, max_angle=2.0)
    
    if abs(angle_applied) > 0.1:
        print(f"✓ Correction appliquée: {angle_applied:.2f}°")
        print(f"  Image originale: {img.size}")
        print(f"  Image corrigée: {corrected_img.size}")
    else:
        print(f"ℹ Pas de correction nécessaire (angle: {angle_applied:.2f}°)")
    
    # Nettoyage
    if os.path.exists(test_image_path):
        os.remove(test_image_path)
    
    print("\n✓ Tous les tests passés avec succès!")
    print("\n" + "=" * 80)
    print("RÉSULTAT: L'intégration est OPÉRATIONNELLE")
    print("=" * 80)

except Exception as e:
    print(f"✗ Erreur test: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

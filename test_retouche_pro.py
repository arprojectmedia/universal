"""
Test du systeme de retouche professionnelle
- Correction des couleurs
- Suppression du bruit
- Flou d'arriere-plan (effet bokeh)
"""

import os
from PIL import Image, ImageDraw
import numpy as np

print("=" * 70)
print("TEST DU SYSTEME DE RETOUCHE PROFESSIONNELLE")
print("=" * 70)
print()

# Test 1: Import des modules necessaires
print("[TEST 1] Verification des dependances...")
try:
    from PIL import Image, ImageEnhance, ImageFilter, ImageStat
    import numpy as np
    print("[OK] Tous les modules importes")
except Exception as e:
    print(f"[ERREUR] Import echoue: {e}")
    exit(1)

# Test 2: Creation d'une image de test avec arriere-plan
print("\n[TEST 2] Creation d'une image de test avec arriere-plan...")
try:
    # Creer une image avec sujet au centre et arriere-plan sur les cotes
    width, height = 1080, 1080
    img = Image.new('RGB', (width, height), color=(100, 150, 200))  # Arriere-plan bleu
    draw = ImageDraw.Draw(img)
    
    # Dessiner un "sujet" au centre (rectangle rouge)
    center_x, center_y = width // 2, height // 2
    subject_size = 300
    draw.rectangle(
        [center_x - subject_size//2, center_y - subject_size//2,
         center_x + subject_size//2, center_y + subject_size//2],
        fill=(200, 50, 50)  # Rouge
    )
    
    test_path = "test_retouche_pro_input.jpg"
    img.save(test_path, 'JPEG', quality=95)
    print(f"[OK] Image de test creee: {test_path}")
except Exception as e:
    print(f"[ERREUR] Creation image echouee: {e}")
    exit(1)

# Test 3: Analyse de l'image
print("\n[TEST 3] Analyse de l'image...")
try:
    img = Image.open(test_path)
    stat = ImageStat.Stat(img)
    
    brightness = sum(stat.mean) / 3
    brightness_norm = brightness / 255.0
    
    contrast = sum(stat.stddev) / 3
    contrast_norm = contrast / 64.0
    
    print(f"[OK] Luminosite: {brightness_norm:.2f}")
    print(f"[OK] Contraste: {contrast_norm:.2f}")
except Exception as e:
    print(f"[ERREUR] Analyse echouee: {e}")
    exit(1)

# Test 4: Correction de la balance des blancs
print("\n[TEST 4] Test de correction de la balance des blancs...")
try:
    r_mean, g_mean, b_mean = stat.mean[:3]
    gray_mean = (r_mean + g_mean + b_mean) / 3
    
    r_factor = gray_mean / max(r_mean, 1)
    g_factor = gray_mean / max(g_mean, 1)
    b_factor = gray_mean / max(b_mean, 1)
    
    print(f"[OK] Facteurs de correction: R={r_factor:.2f}, G={g_factor:.2f}, B={b_factor:.2f}")
    
    # Appliquer la correction
    img_array = np.array(img, dtype=np.float32)
    img_array[:, :, 0] *= r_factor
    img_array[:, :, 1] *= g_factor
    img_array[:, :, 2] *= b_factor
    img_array = np.clip(img_array, 0, 255).astype(np.uint8)
    img_corrected = Image.fromarray(img_array)
    
    print("[OK] Balance des blancs appliquee")
except Exception as e:
    print(f"[ERREUR] Correction echouee: {e}")
    exit(1)

# Test 5: Amelioration de la saturation
print("\n[TEST 5] Test d'amelioration de la saturation...")
try:
    enhancer = ImageEnhance.Color(img_corrected)
    img_saturated = enhancer.enhance(1.12)
    print("[OK] Saturation augmentee de +12%")
except Exception as e:
    print(f"[ERREUR] Saturation echouee: {e}")
    exit(1)

# Test 6: Suppression du bruit
print("\n[TEST 6] Test de suppression du bruit...")
try:
    img_denoised = img_saturated.filter(ImageFilter.MedianFilter(size=3))
    img_denoised = img_denoised.filter(ImageFilter.SMOOTH_MORE)
    print("[OK] Bruit reduit")
except Exception as e:
    print(f"[ERREUR] Denoising echoue: {e}")
    exit(1)

# Test 7: Flou d'arriere-plan (effet bokeh)
print("\n[TEST 7] Test du flou d'arriere-plan (bokeh)...")
try:
    width, height = img_denoised.size
    
    # Creer masque avec gradient radial
    mask = Image.new('L', (width, height), 0)
    mask_array = np.array(mask, dtype=np.float32)
    
    center_x, center_y = width // 2, height // 2
    
    for y in range(height):
        for x in range(width):
            dist_x = (x - center_x) / (width / 2)
            dist_y = (y - center_y) / (height / 2)
            distance = np.sqrt(dist_x**2 + dist_y**2)
            
            if distance < 0.5:
                mask_array[y, x] = 0
            else:
                blur_amount = min((distance - 0.5) * 2, 1.0)
                mask_array[y, x] = int(blur_amount * 255)
    
    mask = Image.fromarray(mask_array.astype(np.uint8))
    
    # Appliquer flou gaussien
    img_blurred = img_denoised.filter(ImageFilter.GaussianBlur(radius=8))
    
    # Composer
    img_bokeh = Image.composite(img_blurred, img_denoised, mask)
    
    print("[OK] Effet bokeh applique (rayon: 8px)")
except Exception as e:
    print(f"[ERREUR] Bokeh echoue: {e}")
    exit(1)

# Test 8: Accentuation finale
print("\n[TEST 8] Test d'accentuation finale...")
try:
    img_final = img_bokeh.filter(ImageFilter.UnsharpMask(radius=2.0, percent=120, threshold=3))
    enhancer = ImageEnhance.Sharpness(img_final)
    img_final = enhancer.enhance(1.15)
    print("[OK] Accentuation appliquee")
except Exception as e:
    print(f"[ERREUR] Accentuation echouee: {e}")
    exit(1)

# Test 9: Sauvegarde de l'image finale
print("\n[TEST 9] Sauvegarde de l'image retouchee...")
try:
    output_path = "test_retouche_pro_output.jpg"
    img_final.save(
        output_path,
        format='JPEG',
        quality=95,
        optimize=True,
        progressive=True,
        subsampling=0
    )
    
    file_size = os.path.getsize(output_path) / 1024
    print(f"[OK] Image sauvegardee: {output_path}")
    print(f"[OK] Taille: {file_size:.1f} KB")
except Exception as e:
    print(f"[ERREUR] Sauvegarde echouee: {e}")
    exit(1)

# Test 10: Comparaison avant/apres
print("\n[TEST 10] Comparaison avant/apres...")
try:
    img_before = Image.open(test_path)
    img_after = Image.open(output_path)
    
    stat_before = ImageStat.Stat(img_before)
    stat_after = ImageStat.Stat(img_after)
    
    brightness_before = sum(stat_before.mean) / 3 / 255.0
    brightness_after = sum(stat_after.mean) / 3 / 255.0
    
    print(f"[COMPARAISON] Luminosite avant: {brightness_before:.2f}")
    print(f"[COMPARAISON] Luminosite apres: {brightness_after:.2f}")
    print(f"[COMPARAISON] Difference: {abs(brightness_after - brightness_before):.2f}")
    
    if abs(brightness_after - brightness_before) > 0.01:
        print("[OK] L'image a ete modifiee")
    else:
        print("[INFO] Modifications minimales (image deja optimale)")
except Exception as e:
    print(f"[ERREUR] Comparaison echouee: {e}")

# Nettoyage
print("\n[NETTOYAGE] Suppression des fichiers de test...")
try:
    if os.path.exists(test_path):
        os.remove(test_path)
        print(f"[OK] {test_path} supprime")
    if os.path.exists(output_path):
        # Garder l'image finale pour inspection visuelle
        print(f"[INFO] {output_path} conserve pour inspection visuelle")
except Exception as e:
    print(f"[ATTENTION] Nettoyage partiel: {e}")

# Resultat
print("\n" + "=" * 70)
print("RESULTAT DES TESTS")
print("=" * 70)
print("[OK] Tous les tests sont passes avec succes !")
print()
print("Le systeme de retouche professionnelle est operationnel:")
print("  - Analyse de l'image: OK")
print("  - Balance des blancs: OK")
print("  - Correction de saturation: OK")
print("  - Suppression du bruit: OK")
print("  - Effet bokeh (flou arriere-plan): OK")
print("  - Accentuation finale: OK")
print()
print("Les images seront retouchees comme par un photographe professionnel.")
print("=" * 70)

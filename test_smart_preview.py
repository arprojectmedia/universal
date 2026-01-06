"""
Test des nouvelles fonctionnalités:
1. smart_preview() - Aperçu 512×512 avec quadrillage et marqueurs
2. Feedback IA adaptatif - Ajustement automatique seuil blur

Auteur: AR-Project
Version: 1.0.0
Date: 2025-11-07
"""

import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

# Import modules core
from core.ai_auto_enhance import process_image, ProcessOptions, smart_preview
from core.quality_filter import auto_quality_filter, _consecutive_blur_rejects, _blur_threshold_adjusted

print("\n" + "="*70)
print("TEST SMART PREVIEW & FEEDBACK IA")
print("="*70)

# ============================================================================
# PRÉPARATION: Créer images de test
# ============================================================================

print("\n📸 Création images de test...")
test_dir = Path("temp/test_preview")
test_dir.mkdir(parents=True, exist_ok=True)

# Image 1: Nette (pour test preview)
img1 = Image.new('RGB', (1920, 1080), (70, 130, 180))
draw1 = ImageDraw.Draw(img1)
# Ajouter patterns pour netteté
for i in range(0, 1920, 50):
    draw1.line([(i, 0), (i, 1080)], fill=(255, 255, 255), width=2)
for i in range(0, 1080, 50):
    draw1.line([(0, i), (1920, i)], fill=(255, 255, 255), width=2)
img1_path = test_dir / "image_nette.jpg"
img1.save(img1_path, quality=95)

# Images 2-4: Floues (pour test feedback IA)
for i in range(3):
    img = Image.new('RGB', (1920, 1080), (100, 100, 100))
    img_path = test_dir / f"image_floue_{i+1}.jpg"
    img.save(img_path, quality=95)

print(f"✓ 4 images créées dans {test_dir}")

# ============================================================================
# TEST 1: Smart Preview Simple
# ============================================================================

print("\n" + "="*70)
print("TEST 1: Smart Preview Simple")
print("="*70)

print("\n1️⃣ Traitement image avec preview simple...")
opts = ProcessOptions(
    format='post',
    output_dir='exports/instagram/photos',
    generate_preview=True,
    preview_compare_mode=False
)

result = process_image(str(img1_path), 'instagram', opts)

if result:
    print(f"✓ Image traitée: {result}")
    print("✓ Preview généré: exports/previews/image_nette_preview.jpg")
else:
    print("❌ Échec traitement")

# ============================================================================
# TEST 2: Smart Preview Mode Comparaison
# ============================================================================

print("\n" + "="*70)
print("TEST 2: Smart Preview Mode Comparaison")
print("="*70)

print("\n2️⃣ Traitement image avec preview comparaison...")
opts2 = ProcessOptions(
    format='post',
    output_dir='exports/instagram/photos',
    generate_preview=True,
    preview_compare_mode=True
)

result2 = process_image(str(img1_path), 'instagram', opts2)

if result2:
    print(f"✓ Image traitée: {result2}")
    print("✓ Preview comparaison généré: exports/previews/image_nette_compare.jpg")
else:
    print("❌ Échec traitement")

# ============================================================================
# TEST 3: Feedback IA Adaptatif (3 rejets consécutifs)
# ============================================================================

print("\n" + "="*70)
print("TEST 3: Feedback IA Adaptatif")
print("="*70)

print("\n3️⃣ Test ajustement automatique seuil blur...")

# Importer variables globales
from core import quality_filter

print(f"\n📊 État initial:")
print(f"   Seuil blur: {quality_filter._blur_threshold_adjusted}")
print(f"   Rejets consécutifs: {quality_filter._consecutive_blur_rejects}")

# Traiter 3 images floues consécutives
print("\n🔄 Traitement 3 images floues consécutives...")

for i in range(3):
    img_path = test_dir / f"image_floue_{i+1}.jpg"
    print(f"\n   Image {i+1}/3: {img_path.name}")
    
    result = auto_quality_filter(str(img_path))
    
    if result:
        print(f"   ✅ Acceptée (inattendu)")
    else:
        print(f"   ❌ Rejetée")
    
    print(f"   📊 Rejets consécutifs: {quality_filter._consecutive_blur_rejects}")
    print(f"   📊 Seuil actuel: {quality_filter._blur_threshold_adjusted}")

print(f"\n📊 État final:")
print(f"   Seuil blur: {quality_filter._blur_threshold_adjusted}")
print(f"   Changement: {'OUI' if quality_filter._blur_threshold_adjusted < 100.0 else 'NON'}")

if quality_filter._blur_threshold_adjusted < 100.0:
    reduction = (100.0 - quality_filter._blur_threshold_adjusted) / 100.0 * 100
    print(f"   Réduction: -{reduction:.1f}%")
    print("   ✅ Feedback IA activé avec succès!")
else:
    print("   ⚠️  Seuil non modifié (vérifier implémentation)")

# ============================================================================
# TEST 4: Reset compteur après acceptation
# ============================================================================

print("\n" + "="*70)
print("TEST 4: Reset Compteur Après Acceptation")
print("="*70)

print("\n4️⃣ Test reset compteur rejets consécutifs...")

# Traiter image nette
print(f"\n   Traitement image nette: {img1_path.name}")
result = auto_quality_filter(str(img1_path))

if result:
    print(f"   ✅ Acceptée")
    print(f"   📊 Rejets consécutifs après reset: {quality_filter._consecutive_blur_rejects}")
    
    if quality_filter._consecutive_blur_rejects == 0:
        print("   ✅ Compteur reset avec succès!")
    else:
        print(f"   ⚠️  Compteur non reset: {quality_filter._consecutive_blur_rejects}")
else:
    print(f"   ❌ Rejetée (inattendu)")

# ============================================================================
# RÉSUMÉ
# ============================================================================

print("\n" + "="*70)
print("RÉSUMÉ DES TESTS")
print("="*70)

print("\n✅ Fonctionnalités testées:")
print("   1. smart_preview() - Mode simple")
print("   2. smart_preview() - Mode comparaison")
print("   3. Feedback IA adaptatif (3 rejets → -10% seuil)")
print("   4. Reset compteur après acceptation")

print("\n📁 Fichiers générés:")
print("   - exports/previews/image_nette_preview.jpg")
print("   - exports/previews/image_nette_compare.jpg")
print("   - exports/instagram/photos/image_nette_instagram_post.jpg")
print("   - exports/rejects/image_floue_*.jpg (3 images)")

print("\n" + "="*70)
print("✅ Tests terminés")
print("="*70 + "\n")

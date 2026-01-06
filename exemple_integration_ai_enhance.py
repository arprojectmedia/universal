#!/usr/bin/env python3
"""
Exemple d'intégration AI Auto Enhance dans le workflow AR-Project

Démontre comment utiliser le module pour automatiser la correction
des images avant export vers les réseaux sociaux.
"""

import os
import sys
from pathlib import Path

# Ajouter le répertoire courant au path
sys.path.insert(0, str(Path(__file__).parent))

from core.ai_auto_enhance import process_image


# ========================================
# EXEMPLE 1: Export simple Instagram
# ========================================

def exemple_instagram_simple():
    """Exemple basique: une image → Instagram Post"""
    
    print("\n" + "=" * 60)
    print("EXEMPLE 1: Export Instagram Post (1:1)")
    print("=" * 60)
    
    # Simuler une image (vous remplaceriez par votre vraie photo)
    from PIL import Image
    
    # Créer image de test
    temp_dir = "temp/ai_enhance_examples"
    os.makedirs(temp_dir, exist_ok=True)
    
    test_img = Image.new('RGB', (1200, 900), (120, 180, 240))
    input_path = os.path.join(temp_dir, "photo_restaurant.jpg")
    test_img.save(input_path, 'JPEG', quality=90)
    
    print(f"📸 Image source: {input_path}")
    
    # Traiter pour Instagram
    result = process_image(
        image_path=input_path,
        platform='instagram',
        options={
            'format': 'post',
            'target_size': (1080, 1080),
            'auto_rotate': True,
            'smart_crop': True,
            'clean_edges': False,  # Désactivé pour l'exemple
            'output_name': 'instagram_post.jpg'
        }
    )
    
    if result:
        print(f"\n✅ Export réussi: {result}")
    else:
        print(f"\n❌ Échec export")


# ========================================
# EXEMPLE 2: Batch multi-réseaux
# ========================================

def exemple_batch_multi_reseaux():
    """Exemple avancé: une photo → plusieurs réseaux"""
    
    print("\n" + "=" * 60)
    print("EXEMPLE 2: Batch Multi-Réseaux")
    print("=" * 60)
    
    # Créer image de test
    from PIL import Image, ImageDraw, ImageFont
    
    temp_dir = "temp/ai_enhance_examples"
    os.makedirs(temp_dir, exist_ok=True)
    
    # Image test avec texte
    test_img = Image.new('RGB', (1600, 1200), (200, 150, 100))
    draw = ImageDraw.Draw(test_img)
    
    # Ajouter du texte
    try:
        font = ImageFont.truetype("arial.ttf", 80)
    except:
        font = ImageFont.load_default()
    
    draw.text((800, 600), "Restaurant", fill=(255, 255, 255), anchor="mm", font=font)
    
    input_path = os.path.join(temp_dir, "photo_plat.jpg")
    test_img.save(input_path, 'JPEG', quality=95)
    
    print(f"📸 Image source: {input_path} ({test_img.size[0]}x{test_img.size[1]})")
    
    # Configuration multi-réseaux
    configs = {
        'Instagram Post': {
            'platform': 'instagram',
            'format': 'post',
            'size': (1080, 1080),
        },
        'Instagram Story': {
            'platform': 'instagram',
            'format': 'story',
            'size': (1080, 1920),
        },
        'TikTok': {
            'platform': 'tiktok',
            'format': 'default',
            'size': (1080, 1920),
        },
        'YouTube': {
            'platform': 'youtube',
            'format': 'default',
            'size': (1920, 1080),
        },
        'Facebook Post': {
            'platform': 'facebook',
            'format': 'post',
            'size': (1080, 1080),
        },
    }
    
    print(f"\n📦 Traitement de {len(configs)} formats...")
    
    results = {}
    
    for name, config in configs.items():
        print(f"\n🔄 {name}...")
        
        result = process_image(
            image_path=input_path,
            platform=config['platform'],
            options={
                'format': config['format'],
                'target_size': config['size'],
                'output_dir': os.path.join(temp_dir, 'exports'),
                'output_name': f"{name.lower().replace(' ', '_')}.jpg",
                'auto_rotate': True,
                'smart_crop': True,
                'clean_edges': False,
                'quality': 90,
            }
        )
        
        if result:
            results[name] = result
            file_size = os.path.getsize(result) / 1024
            print(f"   ✅ {file_size:.1f} Ko")
        else:
            print(f"   ❌ Échec")
    
    # Résumé
    print("\n" + "=" * 60)
    print(f"📊 RÉSUMÉ: {len(results)}/{len(configs)} exports réussis")
    print("=" * 60)
    
    for name, path in results.items():
        print(f"   ✓ {name:20} → {os.path.basename(path)}")


# ========================================
# EXEMPLE 3: Pipeline client complet
# ========================================

def exemple_pipeline_client():
    """Exemple workflow: traitement complet pour un client"""
    
    print("\n" + "=" * 60)
    print("EXEMPLE 3: Pipeline Client Complet")
    print("=" * 60)
    
    from PIL import Image, ImageDraw, ImageFont
    
    # Simuler dossier client
    client_name = "Restaurant Vitalisoire"
    client_dir = f"temp/ai_enhance_examples/clients/{client_name}"
    photos_dir = os.path.join(client_dir, "photos")
    exports_dir = os.path.join(client_dir, "exports")
    
    os.makedirs(photos_dir, exist_ok=True)
    
    print(f"\n📁 Client: {client_name}")
    
    # Créer 3 photos de test
    photos = []
    for i in range(1, 4):
        img = Image.new('RGB', (1800, 1200), (50 + i*50, 100 + i*30, 150 + i*20))
        draw = ImageDraw.Draw(img)
        
        # Ajouter numéro
        try:
            font = ImageFont.truetype("arial.ttf", 120)
        except:
            font = ImageFont.load_default()
        
        draw.text((900, 600), f"Photo {i}", fill=(255, 255, 255), anchor="mm", font=font)
        
        photo_path = os.path.join(photos_dir, f"photo_{i}.jpg")
        img.save(photo_path, 'JPEG', quality=95)
        photos.append(photo_path)
    
    print(f"📸 {len(photos)} photos à traiter")
    
    # Réseaux demandés par le client
    networks = {
        'instagram': ['post', 'story'],
        'tiktok': ['default'],
    }
    
    sizes = {
        'instagram': {'post': (1080, 1080), 'story': (1080, 1920)},
        'tiktok': {'default': (1080, 1920)},
    }
    
    # Traiter chaque photo pour chaque réseau
    total_exports = 0
    
    for photo_path in photos:
        photo_name = Path(photo_path).stem
        print(f"\n🖼️  Traitement: {photo_name}")
        
        for platform, formats in networks.items():
            for format_type in formats:
                output_dir = os.path.join(exports_dir, platform, format_type)
                os.makedirs(output_dir, exist_ok=True)
                
                result = process_image(
                    image_path=photo_path,
                    platform=platform,
                    options={
                        'format': format_type,
                        'target_size': sizes[platform][format_type],
                        'output_dir': output_dir,
                        'output_name': f"{photo_name}.jpg",
                        'auto_rotate': True,
                        'smart_crop': True,
                        'clean_edges': False,
                        'quality': 92,
                    }
                )
                
                if result:
                    total_exports += 1
    
    # Résumé final
    print("\n" + "=" * 60)
    print(f"✅ PIPELINE TERMINÉ")
    print("=" * 60)
    print(f"   Photos traitées: {len(photos)}")
    print(f"   Exports créés: {total_exports}")
    print(f"   Dossier: {exports_dir}")
    print("=" * 60)
    
    # Afficher structure
    print("\n📂 Structure des exports:")
    for platform, formats in networks.items():
        print(f"   {platform}/")
        for format_type in formats:
            count = len(list(Path(exports_dir, platform, format_type).glob("*.jpg")))
            print(f"      {format_type}/ ({count} fichiers)")


# ========================================
# EXEMPLE 4: Workflow avec options avancées
# ========================================

def exemple_options_avancees():
    """Exemple avec toutes les options avancées"""
    
    print("\n" + "=" * 60)
    print("EXEMPLE 4: Options Avancées")
    print("=" * 60)
    
    from PIL import Image
    
    # Créer image de test
    temp_dir = "temp/ai_enhance_examples"
    os.makedirs(temp_dir, exist_ok=True)
    
    # Image paysage
    test_img = Image.new('RGB', (3000, 2000), (180, 140, 200))
    input_path = os.path.join(temp_dir, "photo_paysage.jpg")
    test_img.save(input_path, 'JPEG', quality=95)
    
    print(f"📸 Image source: {input_path}")
    print(f"   Dimensions: {test_img.size[0]}x{test_img.size[1]}")
    
    # Options complètes
    options = {
        # Format
        'format': 'reel',
        'output_dir': os.path.join(temp_dir, 'advanced'),
        'output_name': 'photo_optimisee.jpg',
        'target_size': (1080, 1920),
        
        # Rotation
        'auto_rotate': True,
        'rotation_method': 'exif',  # 'exif', 'horizon', ou 'both'
        
        # Recadrage
        'smart_crop': True,
        
        # Nettoyage IA
        'clean_edges': False,  # Désactivé (pas de MediaPipe)
        'edge_threshold': 25,
        
        # Qualité
        'quality': 95,
    }
    
    print(f"\n⚙️  Options:")
    print(f"   Format: {options['format']}")
    print(f"   Taille cible: {options['target_size']}")
    print(f"   Rotation: {options['rotation_method']}")
    print(f"   Recadrage intelligent: {options['smart_crop']}")
    print(f"   Nettoyage IA: {options['clean_edges']}")
    print(f"   Qualité JPEG: {options['quality']}")
    
    # Traiter
    print(f"\n🔄 Traitement...")
    result = process_image(
        image_path=input_path,
        platform='instagram',
        options=options
    )
    
    if result:
        file_size = os.path.getsize(result) / 1024
        print(f"\n✅ Export réussi:")
        print(f"   Fichier: {result}")
        print(f"   Taille: {file_size:.1f} Ko")


# ========================================
# EXEMPLE 5: Comparaison avec/sans options
# ========================================

def exemple_comparaison():
    """Comparaison traitement basique vs complet"""
    
    print("\n" + "=" * 60)
    print("EXEMPLE 5: Comparaison Basique vs Complet")
    print("=" * 60)
    
    from PIL import Image
    
    # Créer image de test
    temp_dir = "temp/ai_enhance_examples/comparison"
    os.makedirs(temp_dir, exist_ok=True)
    
    test_img = Image.new('RGB', (2000, 1500), (160, 200, 180))
    input_path = os.path.join(temp_dir, "original.jpg")
    test_img.save(input_path, 'JPEG', quality=95)
    
    print(f"\n📸 Image originale: {test_img.size[0]}x{test_img.size[1]}")
    
    # Test 1: Traitement minimal
    print(f"\n🔹 Test 1: Traitement minimal (resize uniquement)")
    result1 = process_image(
        image_path=input_path,
        platform='instagram',
        options={
            'format': 'post',
            'target_size': (1080, 1080),
            'auto_rotate': False,
            'smart_crop': False,
            'clean_edges': False,
            'output_dir': temp_dir,
            'output_name': 'minimal.jpg',
        }
    )
    
    if result1:
        size1 = os.path.getsize(result1) / 1024
        print(f"   ✅ {size1:.1f} Ko")
    
    # Test 2: Traitement complet
    print(f"\n🔸 Test 2: Traitement complet")
    result2 = process_image(
        image_path=input_path,
        platform='instagram',
        options={
            'format': 'post',
            'target_size': (1080, 1080),
            'auto_rotate': True,
            'rotation_method': 'exif',
            'smart_crop': True,
            'clean_edges': False,  # Pas de MediaPipe
            'quality': 95,
            'output_dir': temp_dir,
            'output_name': 'complet.jpg',
        }
    )
    
    if result2:
        size2 = os.path.getsize(result2) / 1024
        print(f"   ✅ {size2:.1f} Ko")
    
    # Comparaison
    if result1 and result2:
        print(f"\n📊 Comparaison:")
        print(f"   Minimal: {size1:.1f} Ko")
        print(f"   Complet: {size2:.1f} Ko")
        print(f"   Différence: {abs(size2 - size1):.1f} Ko")


# ========================================
# MAIN
# ========================================

def main():
    """Exécuter tous les exemples"""
    
    print("\n" + "=" * 60)
    print("🎨 EXEMPLES D'INTÉGRATION AI AUTO ENHANCE")
    print("=" * 60)
    
    try:
        # Exemple 1
        exemple_instagram_simple()
        
        # Exemple 2
        exemple_batch_multi_reseaux()
        
        # Exemple 3
        exemple_pipeline_client()
        
        # Exemple 4
        exemple_options_avancees()
        
        # Exemple 5
        exemple_comparaison()
        
        print("\n" + "=" * 60)
        print("✅ Tous les exemples exécutés avec succès !")
        print("=" * 60)
        print(f"\n📁 Fichiers créés dans: temp/ai_enhance_examples/")
        print(f"\n💡 Consultez README_AI_AUTO_ENHANCE.md pour plus d'infos")
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

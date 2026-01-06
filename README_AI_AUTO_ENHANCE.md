# AI Auto Enhance - Module de correction IA des images

## 📋 Vue d'ensemble

Le module `core/ai_auto_enhance.py` fournit des fonctionnalités avancées de correction automatique des images pour les réseaux sociaux, avec support IA pour le nettoyage des mains et objets partiels.

## ✨ Fonctionnalités

### 🔄 Rotation automatique
- **Méthode EXIF**: Rotation basée sur les métadonnées EXIF de l'appareil photo
- **Détection horizon**: Détection automatique de l'angle de l'horizon via analyse des contours (OpenCV + scikit-image)
- **Mode combiné**: Application des deux méthodes successivement

### ✂️ Recadrage intelligent
- **Ratios prédéfinis par plateforme**:
  - Instagram: Post (1:1), Story (9:16), Reel (9:16), Landscape (4:5)
  - TikTok: Default (9:16), Horizontal (16:9)
  - Facebook: Post (1:1), Landscape (16:9), Story (9:16)
  - YouTube: Default (16:9), Short (9:16)
  - Twitter: Default (16:9), Square (1:1)
- **Recadrage centré**: Préserve le sujet principal au centre de l'image

### 📐 Redimensionnement sans étirement
- **Letterbox intelligent**: Ajout de bandes avec couleur médiane de l'image
- **Préservation du ratio**: Pas d'étirement ni de déformation
- **Qualité optimale**: Utilisation de LANCZOS pour l'antialiasing

### 🧹 Nettoyage IA
- **Détection des mains**: Via MediaPipe Hands (jusqu'à 10 mains simultanées)
- **Détection des bords**: Identification des objets partiels sur les bords
- **Inpainting intelligent**: Suppression et remplissage automatique via OpenCV
- **Seuil configurable**: Distance minimale du bord (défaut: 20px)

## 🔧 Installation

### Dépendances requises
```bash
# Obligatoire
pip install pillow

# Optionnelles (fonctionnalités avancées)
pip install opencv-python
pip install mediapipe
pip install scikit-image
```

### Installation complète
```bash
pip install pillow opencv-python mediapipe scikit-image numpy
```

## 📖 Utilisation

### Exemple basique

```python
from core.ai_auto_enhance import process_image

# Instagram Post (carré 1:1)
result = process_image(
    image_path="photo.jpg",
    platform="instagram",
    options={
        'format': 'post',
        'target_size': (1080, 1080),
    }
)

print(f"Image corrigée: {result}")
```

### Exemple TikTok Reel (vertical 9:16)

```python
result = process_image(
    image_path="photo.jpg",
    platform="tiktok",
    options={
        'format': 'default',
        'target_size': (1080, 1920),
        'auto_rotate': True,
        'rotation_method': 'both',  # EXIF + horizon
        'smart_crop': True,
        'clean_edges': True,
        'edge_threshold': 30,
    }
)
```

### Exemple YouTube (16:9)

```python
result = process_image(
    image_path="photo.jpg",
    platform="youtube",
    options={
        'format': 'default',
        'target_size': (1920, 1080),
        'auto_rotate': True,
        'smart_crop': True,
        'clean_edges': False,  # Désactiver nettoyage IA
        'quality': 95,
    }
)
```

### Options complètes

```python
options = {
    # Format de sortie
    'format': 'post',              # 'post', 'story', 'reel', etc.
    'output_dir': './output',      # Dossier de sortie
    'output_name': 'enhanced.jpg', # Nom du fichier de sortie
    'target_size': (1080, 1080),   # (largeur, hauteur) ou None
    
    # Rotation
    'auto_rotate': True,           # Activer rotation auto
    'rotation_method': 'exif',     # 'exif', 'horizon', 'both'
    
    # Recadrage
    'smart_crop': True,            # Activer recadrage intelligent
    
    # Nettoyage IA
    'clean_edges': True,           # Activer nettoyage des bords
    'edge_threshold': 20,          # Distance minimale du bord (px)
    
    # Qualité
    'quality': 95,                 # Qualité JPEG (85-100)
}

result = process_image("photo.jpg", "instagram", options)
```

## 🎯 Intégration dans un workflow

### Exemple 1: Boucle multi-réseaux

```python
from core.ai_auto_enhance import process_image

client = "Restaurant Vitalisoire"
photo_path = "photos/vitalisoire_plat.jpg"

# Configuration par réseau
networks = {
    'instagram': ['post', 'story', 'reel'],
    'tiktok': ['default'],
    'facebook': ['post', 'landscape']
}

sizes = {
    'instagram': {'post': (1080, 1080), 'story': (1080, 1920), 'reel': (1080, 1920)},
    'tiktok': {'default': (1080, 1920)},
    'facebook': {'post': (1080, 1080), 'landscape': (1920, 1080)}
}

for platform, formats in networks.items():
    for format_type in formats:
        print(f"\n📱 {platform}/{format_type}")
        
        result = process_image(
            image_path=photo_path,
            platform=platform,
            options={
                'format': format_type,
                'target_size': sizes[platform][format_type],
                'output_dir': f'exports/{client}/{platform}',
                'output_name': f'{format_type}_enhanced.jpg',
                'auto_rotate': True,
                'smart_crop': True,
                'clean_edges': True,
            }
        )
        
        if result:
            print(f"✅ {result}")
```

### Exemple 2: Batch processing

```python
import os
from pathlib import Path
from core.ai_auto_enhance import process_image

# Traiter toutes les images d'un dossier
input_dir = "photos/restaurant"
output_dir = "exports/restaurant/instagram"

for photo in Path(input_dir).glob("*.jpg"):
    print(f"\n🖼️  Traitement: {photo.name}")
    
    result = process_image(
        image_path=str(photo),
        platform="instagram",
        options={
            'format': 'post',
            'target_size': (1080, 1080),
            'output_dir': output_dir,
            'output_name': f"{photo.stem}_insta.jpg",
        }
    )
    
    if result:
        print(f"✅ Sauvegardé: {result}")
```

### Exemple 3: Pipeline complet

```python
from core.ai_auto_enhance import process_image

def pipeline_export_client(client_name, photo_path, platforms_config):
    """Pipeline complet d'export multi-plateformes"""
    
    results = {}
    
    for platform, config in platforms_config.items():
        format_type = config.get('format', 'default')
        target_size = config.get('size')
        
        print(f"\n📸 Export {platform}/{format_type}")
        
        result = process_image(
            image_path=photo_path,
            platform=platform,
            options={
                'format': format_type,
                'target_size': target_size,
                'output_dir': f'C:/AR-Project/{client_name}/exports/{platform}',
                'output_name': f'{format_type}.jpg',
                'auto_rotate': True,
                'rotation_method': 'both',
                'smart_crop': True,
                'clean_edges': True,
                'edge_threshold': 25,
                'quality': 95,
            }
        )
        
        results[f"{platform}/{format_type}"] = result
    
    return results

# Utilisation
platforms = {
    'instagram': {'format': 'post', 'size': (1080, 1080)},
    'tiktok': {'format': 'default', 'size': (1080, 1920)},
    'youtube': {'format': 'default', 'size': (1920, 1080)},
}

results = pipeline_export_client(
    client_name="Restaurant Vitalisoire",
    photo_path="photos/plat_signature.jpg",
    platforms_config=platforms
)

# Afficher résultats
for platform, path in results.items():
    print(f"✅ {platform}: {path}")
```

## 📊 Logs et debugging

Le module génère des logs détaillés pour chaque étape :

```
============================================================
[PROCESS] Traitement IA: photo.jpg
[PROCESS] Plateforme: instagram/post
============================================================
[1/6] Chargement image...
      Taille originale: 4032x3024
[2/6] Rotation automatique (méthode: exif)...
[ROTATION] Rotation EXIF: 90°
[3/6] Recadrage intelligent...
[RATIO] instagram/post: 1:1
[CROP] Ratio actuel: 1.33, cible: 1.00
[CROP] Recadrage de 3024x3024 → 3024x3024
[4/6] Redimensionnement vers 1080x1080...
[RESIZE] Redimensionnement 3024x3024 → 1080x1080
[5/6] Nettoyage IA (seuil bord: 20px)...
[HANDS] 1 main(s) détectée(s)
[CLEAN] Main nettoyée sur bord droit (950, 100, 120, 180)
[CLEAN] 1 objet(s) nettoyé(s)
[6/6] Sauvegarde image corrigée...
============================================================
[PROCESS] ✅ Traitement terminé avec succès
[PROCESS] Fichier: output/photo_enhanced.jpg
[PROCESS] Dimensions: 4032x3024 → 1080x1080
[PROCESS] Taille fichier: 245.3 Ko
============================================================
```

## 🧪 Tests

### Exécution des tests

```bash
python test_ai_auto_enhance.py
```

### Tests inclus

1. **Import module**: Vérification du chargement
2. **Dépendances**: Vérification des packages installés
3. **Ratios plateformes**: Validation des ratios prédéfinis
4. **Couleur médiane**: Test du calcul de couleur pour letterbox
5. **Process image**: Test complet avec image de test
6. **Dégradation gracieuse**: Vérification du comportement avec dépendances manquantes

### Résultats attendus

```
🧪 TESTS MODULE AI AUTO ENHANCE
============================================================
✅ PASS - Import module
✅ PASS - Dépendances
✅ PASS - Ratios plateformes
✅ PASS - Couleur médiane
✅ PASS - Process image
✅ PASS - Dégradation gracieuse

Total: 6 tests
   ✅ Réussis : 6
   ❌ Échoués : 0
   ⚠️  Ignorés : 0

🎉 Tous les tests réussis !
```

## 🔍 Détails techniques

### Rotation EXIF

```python
def auto_rotate_exif(image):
    """
    Orientation EXIF:
    - 1: Normal (0°)
    - 3: Upside down (180°)
    - 6: Rotated 90° CW (270° pour correction)
    - 8: Rotated 90° CCW (90° pour correction)
    """
```

### Détection horizon

Utilise la transformée de Hough pour détecter les lignes horizontales dominantes :
- Détection de contours via Canny
- Transformée de Hough pour extraction des lignes
- Filtrage des lignes quasi-horizontales (±15°)
- Calcul de l'angle médian

### Recadrage intelligent

```python
# Calcul du ratio cible vs actuel
current_ratio = width / height
target_ratio = target_w / target_h

if current_ratio > target_ratio:
    # Image trop large → crop horizontal
    new_width = height * target_ratio
else:
    # Image trop haute → crop vertical
    new_height = width / target_ratio

# Centrage automatique
```

### Nettoyage IA

**Détection MediaPipe**:
- 21 landmarks par main détectée
- Bounding box calculée à partir des landmarks min/max
- Marge de 10% ajoutée autour de la main

**Inpainting OpenCV**:
- Méthode TELEA (Fast Marching Method)
- Rayon d'inpainting: 3 pixels
- Remplissage basé sur les pixels environnants

## ⚙️ Configuration avancée

### Personnalisation des ratios

```python
# Ajouter un ratio personnalisé
from core.ai_auto_enhance import PLATFORM_RATIOS

PLATFORM_RATIOS['custom_platform'] = {
    'custom_format': (21, 9),  # Ultra-wide
}
```

### Désactiver certaines fonctionnalités

```python
# Traitement minimal (rotation + resize uniquement)
result = process_image(
    image_path="photo.jpg",
    platform="instagram",
    options={
        'format': 'post',
        'target_size': (1080, 1080),
        'auto_rotate': True,
        'rotation_method': 'exif',
        'smart_crop': False,      # ❌ Désactivé
        'clean_edges': False,     # ❌ Désactivé
    }
)
```

### Ajuster la qualité JPEG

```python
# Haute qualité (fichiers plus lourds)
options = {'quality': 98}

# Qualité standard (compromis taille/qualité)
options = {'quality': 90}

# Qualité optimisée web (fichiers légers)
options = {'quality': 85}
```

## 🚨 Gestion des erreurs

Le module gère gracieusement les erreurs :

```python
# Fichier inexistant
result = process_image("inexistant.jpg", "instagram")
# Logs: [PROCESS] Fichier introuvable: inexistant.jpg
# Retour: None

# PIL non installé
result = process_image("photo.jpg", "instagram")
# Logs: [PROCESS] PIL/Pillow requis, installation: pip install pillow
# Retour: None

# Dépendances optionnelles manquantes
result = process_image("photo.jpg", "instagram", {'clean_edges': True})
# Logs: [CLEAN] OpenCV ou MediaPipe non disponible, nettoyage ignoré
# Retour: Image sans nettoyage (autres traitements appliqués)
```

## 📈 Performance

### Temps de traitement (estimation)

| Image source | Plateforme | Options | Temps estimé |
|-------------|-----------|---------|--------------|
| 4032x3024 (12MP) | Instagram Post | Rotation + Crop + Resize | ~0.5s |
| 4032x3024 (12MP) | Instagram Post | Rotation + Crop + Resize + Clean | ~2s |
| 6000x4000 (24MP) | TikTok Reel | Full (both rotation methods) | ~3-4s |
| 1920x1080 (2MP) | YouTube | Rotation + Resize | ~0.2s |

### Optimisations

- **Resize avant clean**: Réduire la taille avant le nettoyage IA pour accélérer
- **Désactiver horizon**: `rotation_method='exif'` si vitesse critique
- **Qualité adaptative**: Réduire `quality` pour fichiers plus légers

## 🛠️ Troubleshooting

### Problème: PIL non disponible
```bash
pip install pillow
```

### Problème: OpenCV non disponible
```bash
pip install opencv-python
```

### Problème: MediaPipe non disponible
```bash
pip install mediapipe
```

### Problème: scikit-image non disponible
```bash
pip install scikit-image
```

### Problème: Rotation incorrecte
- Vérifier les métadonnées EXIF de l'image source
- Utiliser `rotation_method='horizon'` pour forcer détection de l'horizon
- Ajuster manuellement si nécessaire

### Problème: Recadrage trop agressif
- Vérifier le ratio de l'image source
- Utiliser `smart_crop=False` pour désactiver
- Redimensionner l'image source avant traitement

### Problème: Nettoyage IA trop agressif
- Augmenter `edge_threshold` (ex: 30-50px)
- Désactiver avec `clean_edges=False`
- Vérifier que les mains sont bien sur les bords

## 📦 Dépendances complètes

```
pillow>=10.0.0          # Requis
opencv-python>=4.8.0    # Optionnel (détection horizon, nettoyage IA)
mediapipe>=0.10.0       # Optionnel (détection mains)
scikit-image>=0.21.0    # Optionnel (détection horizon avancée)
numpy>=1.24.0           # Requis par OpenCV/MediaPipe
```

## 📝 Notes

- **Format de sortie**: JPEG uniquement (conversion RGBA → RGB automatique)
- **Préservation EXIF**: Les métadonnées EXIF ne sont pas préservées dans l'image de sortie
- **Thread-safe**: Le module peut être utilisé dans des threads multiples
- **Performance**: L'utilisation de GPU (via OpenCV + CUDA) peut accélérer le traitement

## 🚀 Roadmap

- [ ] Support de formats de sortie supplémentaires (PNG, WebP)
- [ ] Préservation des métadonnées EXIF dans l'image de sortie
- [ ] Support GPU pour accélération (CUDA)
- [ ] Détection d'objets supplémentaires (visages, logos)
- [ ] Watermarking automatique
- [ ] Compression intelligente selon la plateforme cible

---

**Auteur**: AR-Project  
**Version**: 1.0.0  
**Date**: 2025-11-07

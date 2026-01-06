# UNIVERSAL Workflow Premium - Documentation

## 📋 Vue d'ensemble

`universal_workflow.py` intègre les modules `core/quality_filter.py` et `core/ai_auto_enhance.py` dans un workflow Premium complet pour le traitement automatisé d'images destinées aux réseaux sociaux.

## ✨ Workflow Premium

**Pour chaque image importée** :

1️⃣ **auto_quality_filter(image_path)**
   - Analyse netteté (variance Laplacien)
   - Analyse entropie (texture)
   - Si flou ou vide → **REJET** (déplacement vers `exports/rejects/`)
   
2️⃣ **process_image(image_path, platform, options)**
   - Rotation automatique (EXIF + horizon HoughLines)
   - Recadrage intelligent par plateforme
   - Redimensionnement sans distorsion (letterbox)
   - Nettoyage IA (MediaPipe + Telea)
   - Validation stricte (ratio ±0.5%, horizon ≤2°)
   
3️⃣ **Sauvegarde propre**
   - Output: `exports/[plateforme]/photos/`
   - Nommage: `{filename}_{platform}_{format}.jpg`
   
4️⃣ **Log complet**
   - CSV global: `exports/session_summary.csv`
   - Keep/Reject tracking
   - Scores blur + entropie
   - Corrections appliquées
   - Taille fichier + temps traitement

## 🚀 Fonctionnalités

### Compteurs de session
- **Total images** : Nombre d'images traitées
- **Acceptées** : Images passant le filtre qualité
- **Rejetées (qualité)** : Images floues/vides
- **Rejetées (enhancement)** : Erreurs lors du traitement IA
- **Traitées avec succès** : Images finales générées
- **Taux de réussite** : % d'images traitées / total

### Export CSV global
Fichier `exports/session_summary.csv` avec colonnes :
- `session_id` : ID unique de session (YYYYMMDD_HHMMSS)
- `timestamp` : Date/heure du traitement
- `filename` : Nom du fichier source
- `platform` : Plateforme cible (instagram, tiktok, etc.)
- `format` : Format spécifique (post, story, reel, etc.)
- `quality_status` : ACCEPTED / REJECTED / SKIPPED
- `blur_score` : Score de netteté (variance Laplacien)
- `entropy` : Score d'entropie (bits/pixel)
- `enhancement_status` : SUCCESS / ERROR_*
- `corrections_applied` : Liste corrections (rotation+crop+resize+clean_edges)
- `output_path` : Chemin fichier généré
- `file_size_kb` : Taille fichier (Ko)
- `processing_time_s` : Temps de traitement (secondes)

### Plateformes supportées
- **Instagram** : post (1:1), story (9:16), reel (9:16), landscape (4:5)
- **TikTok** : default (9:16), horizontal (16:9)
- **YouTube** : default (16:9), thumbnail (16:9 @ 1280x720), short (9:16)
- **Facebook** : post (1:1), landscape (16:9), story (9:16)
- **Twitter** : default (16:9), square (1:1)

## 🔧 Installation

```bash
# Dépendances requises
pip install pillow opencv-python numpy

# Dépendances optionnelles
pip install mediapipe
```

## 📖 Utilisation

### 1. Classe UniversalPremiumWorkflow

```python
from universal_workflow import UniversalPremiumWorkflow

# Initialiser workflow
workflow = UniversalPremiumWorkflow(
    platform='instagram',
    format_type='post',
    output_base_dir='exports',
    validate_strict=True,
    auto_rotate=True,
    smart_crop=True,
    clean_edges=True,
    quality=95,
)

# Traiter une image
result = workflow.process_single_image('photo.jpg')

# Traiter un batch
images = ['photo1.jpg', 'photo2.jpg', 'photo3.jpg']
results = workflow.process_batch(images)

# Traiter un dossier
results = workflow.process_directory('photos/restaurant')

# Afficher résumé
workflow.print_summary()

# Exporter rapport
workflow.export_session_report('rapport_session.txt')
```

### 2. Fonctions utilitaires

```python
from universal_workflow import process_images_for_platform, process_directory_for_platforms

# Traiter liste d'images pour une plateforme
results = process_images_for_platform(
    image_paths=['photo1.jpg', 'photo2.jpg'],
    platform='instagram',
    format_type='post',
    validate_strict=True
)

# Traiter un dossier pour plusieurs plateformes
results = process_directory_for_platforms(
    directory='photos/restaurant',
    platforms=[
        ('instagram', 'post'),
        ('instagram', 'story'),
        ('tiktok', 'default'),
        ('youtube', 'short'),
    ]
)
```

## 🎯 Exemples d'utilisation

### Exemple 1 : Instagram Post simple

```python
from universal_workflow import UniversalPremiumWorkflow

workflow = UniversalPremiumWorkflow(
    platform='instagram',
    format_type='post',
)

# Traiter dossier restaurant
results = workflow.process_directory('photos/restaurant_plats')

# Résumé automatique affiché :
# Total: 10 images
# Acceptées: 8
# Rejetées (qualité): 2
# Traitées: 8
# Taux de réussite: 80%
```

### Exemple 2 : Export multi-plateformes

```python
from universal_workflow import process_directory_for_platforms

results = process_directory_for_platforms(
    directory='photos/immobilier_appartement',
    platforms=[
        ('instagram', 'post'),      # Carré 1:1
        ('instagram', 'story'),     # Vertical 9:16
        ('facebook', 'landscape'),  # Horizontal 16:9
        ('youtube', 'thumbnail'),   # Miniature 16:9
    ]
)

# 4 versions de chaque photo générées
# exports/instagram/photos/appart_1_instagram_post.jpg
# exports/instagram/photos/appart_1_instagram_story.jpg
# exports/facebook/photos/appart_1_facebook_landscape.jpg
# exports/youtube/photos/appart_1_youtube_thumbnail.jpg
```

### Exemple 3 : Workflow avec gestion erreurs

```python
from universal_workflow import UniversalPremiumWorkflow
from pathlib import Path

workflow = UniversalPremiumWorkflow(
    platform='tiktok',
    format_type='default',
    validate_strict=True,
)

# Collecter images
photos_dir = Path('photos/batch')
images = list(photos_dir.glob('*.jpg'))

print(f"📂 {len(images)} images trouvées")

# Traiter batch
results = workflow.process_batch([str(p) for p in images])

# Statistiques
stats = results['stats']
print(f"\n✅ Traitées: {stats['processed']}")
print(f"❌ Rejetées qualité: {stats['rejected_quality']}")
print(f"❌ Rejetées enhancement: {stats['rejected_enhancement']}")

# Exporter rapport
report_path = workflow.export_session_report(
    f"rapport_{workflow.session_id}.txt"
)
print(f"\n📄 Rapport: {report_path}")
```

### Exemple 4 : Analyse CSV session

```python
import pandas as pd

# Charger CSV
df = pd.read_csv('exports/session_summary.csv')

# Statistiques globales
print(f"Total images traitées: {len(df)}")
print(f"Acceptées: {len(df[df['quality_status'] == 'ACCEPTED'])}")
print(f"Rejetées: {len(df[df['quality_status'] == 'REJECTED'])}")

# Statistiques par plateforme
stats_platform = df.groupby('platform').agg({
    'filename': 'count',
    'blur_score': 'mean',
    'entropy': 'mean',
    'processing_time_s': 'sum',
})

print("\nPar plateforme:")
print(stats_platform)

# Images rejetées
rejected = df[df['quality_status'] == 'REJECTED']
print(f"\nImages rejetées ({len(rejected)}):")
for idx, row in rejected.iterrows():
    print(f"  - {row['filename']}: blur={row['blur_score']:.1f}, entropy={row['entropy']:.1f}")
```

### Exemple 5 : Workflow personnalisé

```python
from universal_workflow import UniversalPremiumWorkflow

# Workflow haute qualité (strict)
workflow_strict = UniversalPremiumWorkflow(
    platform='instagram',
    format_type='post',
    validate_strict=True,     # Validation stricte
    auto_rotate=True,
    smart_crop=True,
    clean_edges=True,
    quality=98,               # Qualité JPEG maximale
)

# Workflow rapide (permissif)
workflow_fast = UniversalPremiumWorkflow(
    platform='tiktok',
    format_type='default',
    validate_strict=False,    # Pas de validation stricte
    auto_rotate=True,
    smart_crop=True,
    clean_edges=False,        # Pas de nettoyage IA
    quality=85,               # Qualité réduite
)

# Traiter selon besoin
results_strict = workflow_strict.process_directory('photos/premium')
results_fast = workflow_fast.process_directory('photos/batch')
```

## 📊 Structure des exports

```
exports/
├── session_summary.csv              # CSV global toutes sessions
├── log_quality.csv                  # Log filtre qualité
├── session_YYYYMMDD_HHMMSS_report.txt  # Rapports détaillés
├── rejects/                         # Images rejetées
│   ├── photo_floue.jpg
│   └── image_vide.jpg
├── instagram/
│   └── photos/
│       ├── plat_1_instagram_post.jpg
│       ├── plat_1_instagram_story.jpg
│       └── plat_2_instagram_post.jpg
├── tiktok/
│   └── photos/
│       ├── video_1_tiktok_default.jpg
│       └── video_2_tiktok_default.jpg
└── youtube/
    └── photos/
        ├── thumb_1_youtube_thumbnail.jpg
        └── short_1_youtube_short.jpg
```

## 📈 Métriques de qualité

### Seuils par défaut

**Netteté (Blur Score)** :
- >150 : Net ✅
- 100-150 : Limite ⚠️
- <100 : Flou ❌ (rejet)

**Entropie** :
- >6 : Riche en texture ✅
- 3-6 : Texture moyenne ✅
- <3 : Vide/Sans intérêt ❌ (rejet)

**Validation stricte** :
- Ratio : ±0.5% de tolérance
- Horizon : ≤2° après rotation
- Anisotropie : Avertissement si >1%

## 🔄 Intégration dans workflow existant

### Avec script personnalisé

```python
from universal_workflow import UniversalPremiumWorkflow
import json

# Charger config client
with open('config_client.json', 'r') as f:
    config = json.load(f)

# Initialiser workflow
workflow = UniversalPremiumWorkflow(
    platform=config['platform'],
    format_type=config['format'],
    validate_strict=config.get('strict', True),
    quality=config.get('quality', 95),
)

# Traiter photos client
results = workflow.process_directory(
    directory=config['photos_dir']
)

# Exporter rapport pour client
report_path = workflow.export_session_report(
    f"rapport_{config['client_name']}_{workflow.session_id}.txt"
)

# Envoyer email avec rapport (exemple)
# send_email(
#     to=config['client_email'],
#     subject=f"Rapport traitement photos {config['client_name']}",
#     attachments=[report_path]
# )
```

### Avec API REST (Flask exemple)

```python
from flask import Flask, request, jsonify
from universal_workflow import UniversalPremiumWorkflow
import os

app = Flask(__name__)

@app.route('/process', methods=['POST'])
def process_images():
    data = request.json
    
    workflow = UniversalPremiumWorkflow(
        platform=data.get('platform', 'instagram'),
        format_type=data.get('format', 'post'),
        validate_strict=data.get('strict', True),
    )
    
    results = workflow.process_batch(data['image_paths'])
    
    return jsonify({
        'session_id': workflow.session_id,
        'stats': results['stats'],
        'processed': results['processed_paths'],
        'rejected': results['rejected_paths'],
    })

if __name__ == '__main__':
    app.run(debug=True)
```

## 🚨 Gestion des erreurs

### Erreurs communes

**1. Modules manquants**
```
ImportError: cannot import name 'auto_quality_filter'
```
→ Vérifier que `core/quality_filter.py` existe
→ Installer: `pip install opencv-python pillow`

**2. Fichier inexistant**
```
FileNotFoundError: Image introuvable: photo.jpg
```
→ Vérifier chemin absolu ou relatif
→ Utiliser `Path(photo).absolute()`

**3. Validation échouée**
```
ValidationError: Ratio 1.3333 hors tolérance
```
→ Désactiver validation stricte: `validate_strict=False`
→ Ou ajuster image source

### Mode robuste

```python
from universal_workflow import UniversalPremiumWorkflow

workflow = UniversalPremiumWorkflow(
    platform='instagram',
    format_type='post',
    validate_strict=False,  # Désactiver validation stricte
)

try:
    results = workflow.process_directory('photos')
    
    # Vérifier erreurs
    if results['stats']['rejected_enhancement'] > 0:
        print(f"⚠️  {results['stats']['rejected_enhancement']} erreurs enhancement")
    
    # Continuer quand même
    print(f"✅ {results['stats']['processed']} images traitées")

except Exception as e:
    print(f"❌ Erreur fatale: {e}")
```

## 📝 Changelog

### Version 1.0.0 (2025-11-07)
- ✅ Intégration modules quality_filter + ai_auto_enhance
- ✅ Workflow Premium 4 étapes (filtre → enhance → save → log)
- ✅ CSV global session_summary.csv
- ✅ Compteurs keep/reject par session
- ✅ Support multi-plateformes (5 plateformes, 13 formats)
- ✅ Export rapports texte détaillés
- ✅ Batch processing optimisé
- ✅ Gestion gracieuse des erreurs

---

**Auteur** : AR-Project  
**Version** : 1.0.0 PREMIUM  
**Date** : 2025-11-07  
**License** : Propriétaire

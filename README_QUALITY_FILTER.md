# Quality Filter - Filtre qualité automatique d'images

## 📋 Vue d'ensemble

Le module `core/quality_filter.py` fournit un système de filtrage automatique de la qualité des images basé sur l'analyse de netteté (variance du Laplacien) et de texture (entropie).

## ✨ Fonctionnalités

### 🔍 Analyse de netteté (Blur Detection)
- **Variance du Laplacien OpenCV**: Détection automatique du flou
- **Seuils configurables**:
  - `>150` : Image nette ✅
  - `100-150` : Image limite ⚠️
  - `<100` : Image floue ❌

### 📊 Analyse de texture (Entropy)
- **Entropie de Shannon**: Mesure de la complexité/richesse de l'image
- **Seuils**:
  - `<3 bits/pixel` : Image vide ou sans intérêt ❌
  - `3-6 bits/pixel` : Texture moyenne ⚠️
  - `>6 bits/pixel` : Image complexe et texturée ✅

### 🗑️ Rejet automatique
- **Déplacement vers `exports/rejects/`**: Images de mauvaise qualité isolées
- **Gestion des collisions**: Renommage automatique si fichier existe
- **Préservation originaux**: Déplacement (pas de suppression)

### 📝 Logging détaillé
- **Fichier CSV**: `exports/log_quality.csv`
- **Champs enregistrés**:
  - `timestamp` : Date et heure de l'analyse
  - `filename` : Nom du fichier
  - `blur_score` : Score de netteté (variance Laplacien)
  - `entropy` : Score d'entropie (bits/pixel)
  - `status` : ACCEPTED ou REJECTED
  - `reason` : Raison détaillée du rejet ou "OK"

### 🚀 Création automatique
- **Dossiers**: Création auto de `exports/` et `exports/rejects/`
- **Fichier CSV**: Création auto avec headers si absent

## 🔧 Installation

### Dépendances requises
```bash
pip install opencv-python pillow numpy
```

### Installation complète
```bash
pip install -r requirements.txt
```

## 📖 Utilisation

### Import basique
```python
from core.quality_filter import auto_quality_filter

# Analyser une image
if auto_quality_filter('photo.jpg'):
    print("✅ Image acceptée")
else:
    print("❌ Image rejetée et déplacée vers exports/rejects/")
```

### Exemple complet
```python
from core.quality_filter import auto_quality_filter
from pathlib import Path

# Traiter un dossier de photos
photos_dir = Path("photos/restaurant")

for photo in photos_dir.glob("*.jpg"):
    try:
        if auto_quality_filter(str(photo)):
            print(f"✅ {photo.name}: Image OK")
            # Continuer le traitement (export, upload, etc.)
        else:
            print(f"❌ {photo.name}: Image rejetée")
            # Image déjà déplacée vers exports/rejects/
    
    except Exception as e:
        print(f"⚠️  {photo.name}: Erreur - {e}")
```

### Intégration workflow
```python
from core.quality_filter import auto_quality_filter
from core.ai_auto_enhance import process_image, ProcessOptions

def process_photo_workflow(photo_path: str, platform: str) -> bool:
    """
    Workflow complet: filtre qualité + enhancement + export.
    """
    # Étape 1: Filtre qualité
    if not auto_quality_filter(photo_path):
        print(f"❌ {photo_path}: Qualité insuffisante")
        return False
    
    # Étape 2: Enhancement IA
    opts = ProcessOptions(
        format='post',
        auto_rotate=True,
        smart_crop=True,
        validate_strict=True
    )
    
    try:
        result = process_image(photo_path, platform, opts)
        print(f"✅ {photo_path}: Traité → {result}")
        return True
    
    except Exception as e:
        print(f"❌ {photo_path}: Erreur traitement - {e}")
        return False

# Utilisation
process_photo_workflow('restaurant_plat.jpg', 'instagram')
```

## 📊 Critères de qualité

### Netteté (Blur Score)

| Score | Catégorie | Action |
|-------|-----------|--------|
| >150 | Net | ✅ Accepté |
| 100-150 | Limite | ✅ Accepté |
| <100 | Flou | ❌ Rejeté |

**Calcul**: Variance du Laplacien (OpenCV)
```python
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
laplacian = cv2.Laplacian(gray, cv2.CV_64F)
blur_score = laplacian.var()
```

### Entropie (Entropy)

| Score (bits/pixel) | Catégorie | Action |
|-------------------|-----------|--------|
| >6 | Riche en texture | ✅ Accepté |
| 3-6 | Texture moyenne | ✅ Accepté |
| <3 | Vide/Sans intérêt | ❌ Rejeté |

**Calcul**: Entropie de Shannon sur histogramme
```python
histogram = image.histogram()
probabilities = [h / total_pixels for h in histogram if h > 0]
entropy = -sum(p * math.log2(p) for p in probabilities)
```

## 🎯 Exemples de résultats

### Exemple 1: Image nette acceptée
```
[13:42:24] [INFO] [QUALITY] 🔍 Analyse qualité: photo_restaurant.jpg
[13:42:24] [INFO] [QUALITY]     📊 Netteté: 1523.45 (net)
[13:42:24] [INFO] [QUALITY]     📊 Entropie: 7.23 bits/pixel
[13:42:24] [INFO] [QUALITY]     ✅ Image acceptée
```

**Log CSV**:
```csv
2025-11-07 13:42:24,photo_restaurant.jpg,1523.45,7.23,ACCEPTED,OK
```

### Exemple 2: Image floue rejetée
```
[13:42:25] [INFO] [QUALITY] 🔍 Analyse qualité: photo_floue.jpg
[13:42:25] [INFO] [QUALITY]     📊 Netteté: 45.30 (flou)
[13:42:25] [INFO] [QUALITY]     📊 Entropie: 4.15 bits/pixel
[13:42:25] [INFO] [QUALITY]     ❌ Image rejetée: Flou (45.3 < 100.0)
[13:42:25] [INFO] [QUALITY] 🗑️  Rejeté: photo_floue.jpg → exports\rejects\photo_floue.jpg
[13:42:25] [INFO] [QUALITY]     Raison: Flou (45.3 < 100.0)
[13:42:25] [INFO] [QUALITY]     ✓ Déplacé vers: exports/rejects/photo_floue.jpg
```

**Log CSV**:
```csv
2025-11-07 13:42:25,photo_floue.jpg,45.30,4.15,REJECTED,Flou (45.3 < 100.0)
```

### Exemple 3: Image vide rejetée
```
[13:42:26] [INFO] [QUALITY] 🔍 Analyse qualité: fond_blanc.jpg
[13:42:26] [INFO] [QUALITY]     📊 Netteté: 0.00 (flou)
[13:42:26] [INFO] [QUALITY]     📊 Entropie: 0.05 bits/pixel
[13:42:26] [INFO] [QUALITY]     ❌ Image rejetée: Flou (0.0 < 100.0) ET Vide (0.1 < 3.0)
[13:42:26] [INFO] [QUALITY] 🗑️  Rejeté: fond_blanc.jpg → exports\rejects\fond_blanc.jpg
```

**Log CSV**:
```csv
2025-11-07 13:42:26,fond_blanc.jpg,0.00,0.05,REJECTED,Flou (0.0 < 100.0) ET Vide (0.1 < 3.0)
```

## 📁 Structure des fichiers

```
PyCharmMiscProject/
├── core/
│   └── quality_filter.py          # Module principal
├── exports/
│   ├── log_quality.csv            # Log CSV (créé auto)
│   └── rejects/                   # Images rejetées (créé auto)
│       ├── photo_floue.jpg
│       ├── fond_blanc.jpg
│       └── ...
├── test_quality_filter.py         # Tests du module
└── photos/                        # Dossier source (exemple)
    ├── photo1.jpg
    ├── photo2.jpg
    └── ...
```

## 🧪 Tests

### Exécution des tests
```bash
python test_quality_filter.py
```

### Résultats attendus
```
======================================================================
TEST MODULE QUALITY FILTER
======================================================================

📸 Création image test 1: Image nette (texturée)
📸 Création image test 2: Image floue (uniforme)
📸 Création image test 3: Image vide (blanc)
📸 Création image test 4: Image limite

======================================================================
TESTS AUTO_QUALITY_FILTER
======================================================================

✅ Images acceptées: 2
❌ Images rejetées: 2
📁 Log CSV: exports/log_quality.csv
🗑️  Dossier rejects: exports/rejects/
```

## ⚙️ Configuration

### Modifier les seuils

Éditer `core/quality_filter.py`:

```python
# Seuils de netteté
BLUR_THRESHOLD_SHARP = 150.0    # >150 = net
BLUR_THRESHOLD_LIMIT = 100.0    # 100-150 = limite, <100 = flou

# Seuil d'entropie
ENTROPY_THRESHOLD = 3.0         # <3 bits/pixel = vide/sans intérêt

# Dossiers
REJECT_DIR = "exports/rejects"
LOG_FILE = "exports/log_quality.csv"
```

### Seuils recommandés par usage

**Usage strict** (haute qualité):
```python
BLUR_THRESHOLD_SHARP = 200.0
BLUR_THRESHOLD_LIMIT = 150.0
ENTROPY_THRESHOLD = 4.0
```

**Usage permissif** (accepter plus d'images):
```python
BLUR_THRESHOLD_SHARP = 100.0
BLUR_THRESHOLD_LIMIT = 50.0
ENTROPY_THRESHOLD = 2.0
```

**Usage réseaux sociaux** (équilibré):
```python
BLUR_THRESHOLD_SHARP = 150.0    # Par défaut
BLUR_THRESHOLD_LIMIT = 100.0    # Par défaut
ENTROPY_THRESHOLD = 3.0         # Par défaut
```

## 🛠️ Fonctions disponibles

### auto_quality_filter(image_path: str) -> bool
Fonction principale de filtrage.

**Paramètres**:
- `image_path` (str): Chemin vers l'image à analyser

**Retour**:
- `True`: Image acceptée
- `False`: Image rejetée (déplacée vers exports/rejects/)

**Exceptions**:
- `FileNotFoundError`: Fichier inexistant
- `ImportError`: Dépendances manquantes (OpenCV/PIL)

### calculate_blur_score(image_path: str) -> Optional[float]
Calcule le score de netteté.

**Retour**: Score de netteté (variance Laplacien) ou None si erreur

### calculate_entropy(image_path: str) -> Optional[float]
Calcule l'entropie de l'image.

**Retour**: Entropie en bits/pixel ou None si erreur

### log_quality_result(filename, blur_score, entropy, status, reason) -> None
Enregistre le résultat dans le CSV.

### move_to_rejects(image_path: str, reason: str) -> bool
Déplace une image vers exports/rejects/.

**Retour**: True si succès, False sinon

## 📊 Analyse du log CSV

### Lecture avec Python
```python
import csv
from pathlib import Path

with open('exports/log_quality.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    
    for row in reader:
        print(f"{row['timestamp']} - {row['filename']}")
        print(f"  Netteté: {row['blur_score']}")
        print(f"  Entropie: {row['entropy']}")
        print(f"  Statut: {row['status']} - {row['reason']}\n")
```

### Statistiques
```python
import csv
import pandas as pd

# Charger CSV
df = pd.read_csv('exports/log_quality.csv')

# Statistiques globales
print(f"Total images: {len(df)}")
print(f"Acceptées: {len(df[df['status'] == 'ACCEPTED'])}")
print(f"Rejetées: {len(df[df['status'] == 'REJECTED'])}")

# Statistiques netteté
print(f"\nNetteté moyenne: {df['blur_score'].mean():.2f}")
print(f"Netteté min: {df['blur_score'].min():.2f}")
print(f"Netteté max: {df['blur_score'].max():.2f}")

# Statistiques entropie
print(f"\nEntropie moyenne: {df['entropy'].mean():.2f}")
print(f"Entropie min: {df['entropy'].min():.2f}")
print(f"Entropie max: {df['entropy'].max():.2f}")
```

## 🚨 Gestion des erreurs

### Fichier inexistant
```python
try:
    auto_quality_filter('photo_inexistante.jpg')
except FileNotFoundError as e:
    print(f"Erreur: {e}")
```

### Dépendances manquantes
```python
try:
    auto_quality_filter('photo.jpg')
except ImportError as e:
    print(f"Installer: {e}")
```

### Image corrompue
```python
# Le module gère gracieusement les images corrompues
result = auto_quality_filter('photo_corrompue.jpg')
# Retourne False et log l'erreur
```

## 🔄 Batch processing

### Traiter un dossier complet
```python
from pathlib import Path
from core.quality_filter import auto_quality_filter

photos_dir = Path("photos/batch")
accepted = []
rejected = []

for photo in photos_dir.glob("*.jpg"):
    try:
        if auto_quality_filter(str(photo)):
            accepted.append(photo.name)
        else:
            rejected.append(photo.name)
    except Exception as e:
        print(f"⚠️  Erreur {photo.name}: {e}")

print(f"\n✅ Acceptées: {len(accepted)}")
print(f"❌ Rejetées: {len(rejected)}")
```

### Batch avec multiprocessing
```python
from multiprocessing import Pool
from core.quality_filter import auto_quality_filter
from pathlib import Path

def process_photo(photo_path):
    """Traiter une photo."""
    try:
        return auto_quality_filter(str(photo_path))
    except:
        return False

photos = list(Path("photos/batch").glob("*.jpg"))

with Pool(processes=4) as pool:
    results = pool.map(process_photo, photos)

accepted = sum(results)
rejected = len(results) - accepted

print(f"✅ Acceptées: {accepted}")
print(f"❌ Rejetées: {rejected}")
```

## 📈 Performance

### Temps de traitement estimés

| Taille image | Temps moyen |
|-------------|-------------|
| 100×100 px | ~0.01s |
| 500×500 px | ~0.02s |
| 1920×1080 px | ~0.05s |
| 4032×3024 px | ~0.15s |
| 6000×4000 px | ~0.30s |

### Optimisation batch
- Utiliser multiprocessing pour traiter plusieurs images en parallèle
- Limiter la résolution d'analyse (redimensionner avant analyse)

---

**Auteur**: AR-Project  
**Version**: 1.0.0  
**Date**: 2025-11-07  
**License**: Propriétaire

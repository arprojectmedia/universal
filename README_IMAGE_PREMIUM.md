# 📸 Gestion Premium des Images - Documentation Technique

## 🎯 Objectif

Le système de gestion d'images a été conçu pour garantir une **qualité professionnelle maximale** tout en évitant :
- ❌ Les déformations et étirements
- ❌ Les pertes de ratio d'aspect
- ❌ Les rotations incorrectes (problème EXIF)
- ❌ Les flous et défauts de netteté
- ❌ La surcompression

## 🔧 Fonctions Principales

### 1. `normalize_image(image_path, max_size=2048, quality=95)`

**Rôle :** Normalisation automatique de l'image avec correction EXIF

**Processus :**
1. ✅ Charge l'image depuis le disque
2. ✅ Applique automatiquement l'orientation EXIF (rotation correcte)
3. ✅ Convertit en RGB si nécessaire (gestion RGBA, palette, etc.)
4. ✅ Redimensionne **uniquement si nécessaire** (taille > max_size)
5. ✅ Préserve le ratio d'aspect (pas d'étirement)
6. ✅ Utilise l'algorithme LANCZOS (qualité premium)

**Paramètres :**
- `image_path` : Chemin de l'image source
- `max_size` : Taille maximale du côté le plus long (défaut: 2048px)
- `quality` : Qualité de sauvegarde (défaut: 95)

**Retour :**
- `PIL.Image` : Image normalisée en mémoire

**Exemple :**
```python
img = normalize_image("photo.jpg", max_size=2048)
```

---

### 2. `enhance_image_ai(img, strength='medium')`

**Rôle :** Amélioration IA de la qualité d'image

**Processus :**
1. ✅ Réduction du bruit léger (MedianFilter)
2. ✅ Application d'Unsharp Mask (réduction flou)
3. ✅ Amélioration de la netteté (Sharpness)
4. ✅ Renforcement du contraste (Contrast)
5. ✅ Préservation de la texture originale

**Niveaux de force :**

| Niveau | Netteté | Contraste | Unsharp Mask |
|--------|---------|-----------|--------------|
| `light` | +15% | +5% | (1.5, 100, 3) |
| `medium` | +25% | +8% | (2.0, 125, 3) |
| `strong` | +35% | +12% | (2.5, 150, 3) |

**Paramètres :**
- `img` : Objet PIL.Image
- `strength` : `'light'`, `'medium'`, ou `'strong'`

**Retour :**
- `PIL.Image` : Image améliorée

**Exemple :**
```python
img_enhanced = enhance_image_ai(img, strength='medium')
```

---

### 3. `save_image_premium(img, output_path, format='JPEG', quality=95)`

**Rôle :** Sauvegarde premium avec compression optimale

**Processus :**
1. ✅ Vérifie les dimensions (log ratio)
2. ✅ Applique les paramètres de compression optimaux
3. ✅ JPEG : Progressive + optimize + subsampling 0
4. ✅ PNG : Compression level 6 (équilibre)
5. ✅ Log détaillé de l'export

**Paramètres :**
- `img` : Objet PIL.Image
- `output_path` : Chemin de sortie
- `format` : `'JPEG'` ou `'PNG'`
- `quality` : 1-100 (défaut: 95)

**Exemple :**
```python
save_image_premium(img, "output.jpg", format='JPEG', quality=95)
```

---

### 4. `process_image_pipeline(input_path, output_path, ai_enhance=True, max_size=2048, quality=95)`

**Rôle :** Pipeline complet de traitement d'image

**Processus :**
1. ✅ Normalisation (EXIF + redimensionnement)
2. ✅ Amélioration IA (optionnel)
3. ✅ Export haute qualité

**Paramètres :**
- `input_path` : Image source
- `output_path` : Image de sortie
- `ai_enhance` : Activer amélioration IA (défaut: True)
- `max_size` : Taille max (défaut: 2048)
- `quality` : Qualité export (défaut: 95)

**Retour :**
- `bool` : True si succès, False sinon

**Exemple :**
```python
success = process_image_pipeline(
    "input.jpg",
    "output.jpg",
    ai_enhance=True,
    max_size=2048,
    quality=95
)
```

---

## 📐 Redimensionnement Intelligent avec Crop Centré

### Problème Résolu

**Avant :**
```python
# ❌ MAUVAIS : Déforme l'image
img = img.resize((1080, 1080))
```

**Après :**
```python
# ✅ BON : Préserve le ratio + crop centré
img = normalize_image(path)
# Calcul du ratio cible
target_ratio = 1080 / 1080  # 1:1
img_ratio = img.width / img.height

# Adapter pour couvrir sans déformation
if img_ratio > target_ratio:
    new_h = 1080
    new_w = int(1080 * img_ratio)
else:
    new_w = 1080
    new_h = int(1080 / img_ratio)

# Resize + crop centré
img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
left = (new_w - 1080) // 2
top = (new_h - 1080) // 2
img = img.crop((left, top, left + 1080, top + 1080))
```

### Formats Sociaux Supportés

| Format | Dimensions | Ratio | Usage |
|--------|-----------|-------|-------|
| Post Instagram | 1080x1080 | 1:1 | Carré standard |
| Story Instagram | 1080x1920 | 9:16 | Vertical |
| Carrousel Instagram | 1080x1350 | 4:5 | Vertical portrait |
| Facebook Post | 1200x630 | ~1.91:1 | Horizontal |
| LinkedIn | 1200x627 | ~1.91:1 | Horizontal |

---

## 🎨 Amélioration IA : Détails Techniques

### Filtres Appliqués

#### 1. **MedianFilter (size=3)**
- Réduit le bruit tout en préservant les contours
- Élimine les pixels aberrants
- N'affecte pas la netteté globale

#### 2. **UnsharpMask**
- **Radius** : Zone de détection des contours
- **Percent** : Intensité de l'accentuation (100-150%)
- **Threshold** : Seuil de sensibilité (3 = léger)
- Réduit le flou de mouvement léger
- Améliore la perception de netteté

#### 3. **Sharpness Enhancement**
- Accentue les détails fins
- Renforce les transitions de contraste
- Paramètre : 1.0 = original, 1.25 = +25% netteté

#### 4. **Contrast Enhancement**
- Améliore la profondeur visuelle
- Sépare mieux les zones claires/sombres
- Paramètre : 1.0 = original, 1.08 = +8% contraste

---

## 🔄 Workflow Complet

```
IMAGE BRUTE
    ↓
[1] normalize_image()
    ├─ Correction EXIF (rotation)
    ├─ Conversion RGB
    └─ Redimensionnement intelligent (max 2048px)
    ↓
[2] Calcul ratio & dimensions cibles
    ├─ Comparaison ratio image / ratio cible
    ├─ Resize pour couvrir la cible
    └─ Crop centré aux dimensions exactes
    ↓
[3] enhance_image_ai()
    ├─ MedianFilter (bruit)
    ├─ UnsharpMask (flou)
    ├─ Sharpness (+25%)
    └─ Contrast (+8%)
    ↓
[4] save_image_premium()
    ├─ Vérification dimensions
    ├─ JPEG progressive optimisé
    └─ Qualité 95 (perte invisible)
    ↓
IMAGE FINALE PREMIUM
```

---

## ✅ Garanties de Qualité

### 1. **Pas de Déformation**
- ✅ Ratio d'aspect toujours préservé
- ✅ Crop centré intelligent
- ✅ Algorithme LANCZOS (meilleure qualité)

### 2. **Orientation Correcte**
- ✅ Lecture automatique des métadonnées EXIF
- ✅ Application de la rotation correcte
- ✅ Suppression des métadonnées obsolètes

### 3. **Netteté Professionnelle**
- ✅ Réduction du flou léger
- ✅ Amélioration des détails
- ✅ Pas de sur-traitement (texture préservée)

### 4. **Compression Optimale**
- ✅ JPEG progressif (chargement progressif web)
- ✅ Subsampling 0 (meilleure qualité couleur)
- ✅ Qualité 95 (imperceptible de 100)
- ✅ Optimize=True (taille réduite sans perte)

---

## 📊 Logs de Diagnostic

Le système produit des logs détaillés :

```
[INFO] [OK] Fichier .env charge avec succes
[PIPELINE] Traitement: photo.jpg
[IMAGE] Redimensionnee: 4032x3024 -> 2048x1536 (ratio preserve)
[IMAGE AI] Amelioration appliquee (force: medium)
[IMAGE] Sauvegarde: 1080x1080 (ratio: 1.00)
[IMAGE] Exportee: output.jpg (qualite: 95)
[PIPELINE] OK - Image exportee sans deformation
```

---

## 🚀 Utilisation dans le Script

### Zones Modifiées

1. **Dispatch de contenu (ligne ~925)**
   - Ajout du pipeline premium pour post/story/carrousel
   - Crop centré automatique
   - Amélioration IA systématique

2. **Redimensionnement images (ligne ~1280)**
   - Remplacement de `img.resize(taille)` dangereux
   - Calcul intelligent du ratio
   - Préservation de la qualité

### Intégration Future

Pour ajouter le traitement premium à d'autres endroits :

```python
# Simple
img = normalize_image("input.jpg")
img = enhance_image_ai(img)
save_image_premium(img, "output.jpg")

# Ou pipeline complet
success = process_image_pipeline("input.jpg", "output.jpg")
```

---

## 🛠️ Dépendances

### Requises
- `Pillow >= 9.0.0` (PIL avec ImageOps)
- `numpy` (pour certaines opérations avancées)

### Installation
```bash
pip install Pillow>=9.0.0 numpy
```

---

## 📝 Notes Techniques

### EXIF Orientation
Les valeurs EXIF possibles :
- 1 : Normal
- 2 : Flip horizontal
- 3 : Rotation 180°
- 4 : Flip vertical
- 5 : Flip horizontal + rotation 90° CCW
- 6 : Rotation 90° CW
- 7 : Flip horizontal + rotation 90° CW
- 8 : Rotation 90° CCW

`ImageOps.exif_transpose()` gère automatiquement tous ces cas.

### Algorithmes de Resize

| Algorithme | Qualité | Vitesse | Usage |
|------------|---------|---------|-------|
| NEAREST | Très faible | Très rapide | Pixel art |
| BILINEAR | Faible | Rapide | Icônes |
| BICUBIC | Moyenne | Moyenne | Usage général |
| **LANCZOS** | **Excellente** | Lente | **Photos premium** |

Notre choix : **LANCZOS** pour la meilleure qualité.

---

## 🔍 Debugging

### Vérifier si une image est déformée

```python
from PIL import Image

# Avant
img_before = Image.open("input.jpg")
ratio_before = img_before.width / img_before.height

# Après
img_after = Image.open("output.jpg")
ratio_after = img_after.width / img_after.height

# Le ratio doit être identique (ou intentionnellement différent si crop)
print(f"Ratio avant: {ratio_before:.3f}")
print(f"Ratio après: {ratio_after:.3f}")
```

### Vérifier l'orientation EXIF

```python
from PIL import Image, ImageOps

img = Image.open("photo.jpg")
print(f"EXIF orientation: {img.getexif().get(274)}")

# Appliquer correction
img_fixed = ImageOps.exif_transpose(img)
```

---

## 📚 Références

- [Pillow Documentation](https://pillow.readthedocs.io/)
- [EXIF Orientation](https://sirv.com/help/articles/rotate-photos-to-be-upright/)
- [Image Resampling Filters](https://pillow.readthedocs.io/en/stable/handbook/concepts.html#filters)

---

**Dernière mise à jour :** Novembre 2025  
**Version :** 1.0 - Système de gestion premium des images

# Renderer PREMIUM - Documentation

**Moteur de rendu 4K/60fps pour DroneLike Vision**

## 📋 Vue d'ensemble

Renderer PREMIUM est un système de rendu haute qualité pour générer des vues satellites cinématiques avec effets filmiques professionnels.

### Fonctionnalités clés

✅ **Multi-Quality Presets**
- **Preview**: 1280x720 @ 30fps (manipulation rapide, HUD activé)
- **Final**: 3840x2160 @ 60fps (production, effets complets)
- **Ultra**: 7680x4320 @ 60fps (8K, qualité maximale)

✅ **GPU Detection & Adaptation**
- Détection automatique GPU (score 0-10)
- RenderScale adaptatif selon capacités GPU
- Fallback CPU si pas de GPU disponible

✅ **Effets Cinématiques**
- **Motion blur directionnel** (4-32 samples selon qualité)
- **Tone mapping filmique** (ACES, Reinhard, Filmic)
- **Bloom** léger sur zones lumineuses
- **Vignette** discrète sur bords

✅ **Performance & Journalisation**
- Stats détaillées (backend, FPS, samples, renderScale)
- Export JSON automatique
- Logs console temps réel

✅ **HUD Optionnel**
- Altitude, cap, pitch, position GPS
- Crosshair central
- Frame number
- Activé en preview, désactivé en final

---

## 🚀 Installation

### Prérequis

```bash
# Python 3.9+
pip install pillow numpy

# GPU (optionnel, fortement recommandé)
pip install moderngl

# Motion blur avancé (optionnel)
pip install opencv-python

# Screenshots PlanetEngine (optionnel)
pip install playwright
playwright install chromium
```

### Configuration

```python
from Renderer import RendererPREMIUM, QUALITY_PRESETS

# Initialiser renderer
renderer = RendererPREMIUM()

# Vérifier GPU détecté
print(f"GPU: {renderer.gpu_info['name']}")
print(f"Score: {renderer.gpu_info['score']}/10")
```

---

## 📖 Utilisation

### API Principale : `render_plan()`

```python
render_plan(
    plan: List[Dict],           # Liste de keyframes
    quality: str = "final",     # "preview", "final", ou "ultra"
    output_dir: Optional[Path] = None  # Répertoire de sortie
) -> Path  # Retourne chemin du répertoire des frames
```

### Exemple complet

```python
from pathlib import Path
from Renderer import RendererPREMIUM

# Plan de vol (Geneva zoom)
plan = [
    {"t": 0.0, "lat": 46.2044, "lon": 6.1432, "alt": 500000, "heading": 0, "pitch": -90, "fov": 70},
    {"t": 2.0, "lat": 46.2044, "lon": 6.1432, "alt": 100000, "heading": 30, "pitch": -75, "fov": 75},
    {"t": 4.0, "lat": 46.2044, "lon": 6.1432, "alt": 10000, "heading": 60, "pitch": -60, "fov": 80},
    {"t": 5.0, "lat": 46.2044, "lon": 6.1432, "alt": 50, "heading": 90, "pitch": -45, "fov": 90}
]

# Initialiser
renderer = RendererPREMIUM()

# Render PREVIEW (rapide)
frames_preview = renderer.render_plan(plan, quality="preview")
print(f"Preview frames: {frames_preview}")

# Render FINAL (4K)
frames_final = renderer.render_plan(plan, quality="final")
print(f"Final frames: {frames_final}")
```

### Format des keyframes

Chaque keyframe doit contenir :

```python
{
    "t": 0.0,           # Temps en secondes
    "lat": 46.2044,     # Latitude (degrés)
    "lon": 6.1432,      # Longitude (degrés)
    "alt": 500000,      # Altitude (mètres)
    "heading": 0,       # Cap (0-360°, optionnel)
    "pitch": -90,       # Inclinaison (-90 = nadir, optionnel)
    "fov": 70           # Champ de vision (degrés, optionnel)
}
```

Le renderer interpole automatiquement entre les keyframes.

---

## 🎨 Presets de Qualité

### PREVIEW (manipulation rapide)

```python
RenderQuality(
    width=1280,
    height=720,
    fps=30,
    render_scale=0.8,
    motion_blur_samples=4,
    enable_bloom=False,
    enable_vignette=False,
    enable_hud=True,
    tone_mapping="reinhard"
)
```

**Utilisation** : Tests rapides, prévisualisation, manipulation interactive.

### FINAL (production 4K)

```python
RenderQuality(
    width=3840,
    height=2160,
    fps=60,
    render_scale=1.0,
    motion_blur_samples=16,
    enable_bloom=True,
    enable_vignette=True,
    enable_hud=False,
    tone_mapping="aces"
)
```

**Utilisation** : Export final, diffusion, archivage.

### ULTRA (8K maximal)

```python
RenderQuality(
    width=7680,
    height=4320,
    fps=60,
    render_scale=1.0,
    motion_blur_samples=32,
    enable_bloom=True,
    enable_vignette=True,
    enable_hud=False,
    tone_mapping="aces"
)
```

**Utilisation** : Production premium, cinéma, grands écrans.

---

## ⚙️ GPU Detection & Adaptation

Le renderer détecte automatiquement votre GPU et ajuste la qualité :

### Score GPU (0-10)

| Score | GPU Type | RenderScale | Samples |
|-------|----------|-------------|---------|
| 10 | NVIDIA RTX 40xx | 1.5x | Full |
| 9 | NVIDIA RTX 30xx, AMD RX 7xxx | 1.2x | Full |
| 7-8 | NVIDIA RTX 20xx, Intel Arc | 1.0x | Full |
| 5-6 | GPU moyen | 0.8x | Réduit |
| 3-4 | GPU faible / CPU | 0.5x | Minimal |

### Exemple de logs

```
[Renderer] INFO: GPU detected: Intel(R) Arc(TM) Graphics (score: 7/10)
[Renderer] INFO: ModernGL context created (5.12.0)
[Renderer] INFO: Quality adjusted: renderScale=1.00, samples=16
```

---

## 📊 Statistiques de Rendu

Le renderer génère automatiquement `render_stats.json` :

```json
{
  "backend": "GPU",
  "gpu_name": "Intel(R) Arc(TM) Graphics",
  "quality_preset": "Final 4K",
  "resolution": "3840x2160",
  "fps_target": 60,
  "fps_actual": 0.62,
  "render_scale": 1.0,
  "motion_blur_samples": 16,
  "total_frames": 180,
  "render_time_sec": 289.5,
  "frames_per_sec": 0.62
}
```

### Métriques clés

- **backend** : GPU ou CPU
- **fps_actual** : FPS de rendu moyen
- **render_scale** : Échelle de rendu appliquée
- **motion_blur_samples** : Nombre de samples par frame
- **frames_per_sec** : Performance brute (frames générées/seconde)

---

## 🎬 Effets Cinématiques

### Motion Blur

Simule le flou de mouvement naturel des caméras :

- **Preview** : 4 samples (rapide)
- **Final** : 16 samples (fluide)
- **Ultra** : 32 samples (ultra-fluide)

### Tone Mapping

Convertit HDR → LDR avec look filmique :

- **ACES** : Standard cinéma (Filmic Blender, Unreal Engine)
- **Reinhard** : Opérateur classique, rapide
- **Filmic** : Style Blender, contraste élevé

### Bloom

Halo lumineux sur zones claires (étoiles, reflets) :

- Extraction zones > 180/255
- Gaussian blur radius 15px
- Blend 15% avec image de base

### Vignette

Assombrissement progressif des bords :

- Distance radiale du centre
- Intensité 30% (configurable)
- Transition smooth (quadratique)

---

## 🔧 Personnalisation Avancée

### Créer un preset custom

```python
from Renderer import RenderQuality

custom_quality = RenderQuality(
    name="Custom 2K",
    width=2560,
    height=1440,
    fps=30,
    render_scale=1.0,
    motion_blur_samples=8,
    enable_bloom=True,
    enable_vignette=False,
    enable_hud=True,
    tone_mapping="filmic"
)

# Utiliser dans render_plan
QUALITY_PRESETS["custom"] = custom_quality
frames = renderer.render_plan(plan, quality="custom")
```

### Ajuster détection GPU

```python
# Forcer un score GPU spécifique
renderer.gpu_info['score'] = 10
renderer.gpu_info['recommended_scale'] = 1.5

# Désactiver GPU (forcer CPU)
renderer.ctx = None
```

### Désactiver effets individuels

```python
quality = QUALITY_PRESETS["final"]
quality.enable_bloom = False
quality.enable_vignette = False
quality.motion_blur_samples = 1  # Désactiver motion blur
```

---

## 🐛 Troubleshooting

### "ModernGL init failed"

**Cause** : GPU non détecté ou drivers manquants.

**Solution** :
```bash
# Vérifier GPU disponible
pip install moderngl
python -c "import moderngl; print(moderngl.create_standalone_context().info)"

# Si échec, installer drivers GPU récents
# Ou utiliser CPU fallback (automatique)
```

### Performances lentes (< 1 fps en 4K)

**Cause** : Rendu procédural CPU-bound actuel.

**Solution** :
- Attendre intégration PlanetEngine + Playwright (GPU-accelerated)
- Réduire qualité : `quality="preview"`
- Réduire renderScale : `quality.render_scale = 0.5`
- Activer GPU : Installer ModernGL + drivers récents

### Out of Memory (8K)

**Cause** : Frames 7680x4320 = ~100 MB chacune.

**Solution** :
```python
# Réduire renderScale
quality = QUALITY_PRESETS["ultra"]
quality.render_scale = 0.7  # Render à 5376x3024, upscale à 8K

# Ou limiter samples
quality.motion_blur_samples = 8
```

### HUD manquant en preview

**Cause** : Font `arial.ttf` introuvable.

**Solution** :
```python
# Spécifier chemin font custom
import os
os.environ['FONT_PATH'] = "C:/Windows/Fonts/arial.ttf"
```

---

## 📚 Exemples

### 1. Rendu rapide pour validation

```python
plan = [...]  # Votre plan
renderer = RendererPREMIUM()

# Preview ultra-rapide
frames = renderer.render_plan(plan, quality="preview")
print(f"✓ {len(list(frames.glob('*.png')))} frames in {frames}")
```

### 2. Production 4K avec stats

```python
frames = renderer.render_plan(plan, quality="final")

# Charger stats
import json
stats = json.load(open(frames / "render_stats.json"))
print(f"Render time: {stats['render_time_sec']}s")
print(f"Avg FPS: {stats['fps_actual']}")
```

### 3. Pipeline complet (Preview → Final)

```python
# 1. Preview pour validation
preview = renderer.render_plan(plan, quality="preview", output_dir="step1_preview")
# → Vérifier frames, ajuster plan si nécessaire

# 2. Final 4K
final = renderer.render_plan(plan, quality="final", output_dir="step2_final")

# 3. Encoder vidéo (FFmpeg)
import subprocess
subprocess.run([
    "ffmpeg", "-framerate", "60", "-i", f"{final}/frame_%06d.png",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18",
    "output_4k.mp4"
])
```

### 4. Batch rendering (plusieurs plans)

```python
plans = {
    "geneva": [...],
    "paris": [...],
    "tokyo": [...]
}

for name, plan in plans.items():
    frames = renderer.render_plan(
        plan, 
        quality="final", 
        output_dir=f"batch_{name}"
    )
    print(f"✓ {name}: {frames}")
```

---

## 🔗 Intégration PlanetEngine

Le renderer est conçu pour s'intégrer avec **PlanetEngine PREMIUM** (serveur FastAPI localhost:8765) :

```python
from PlanetEngine import PlanetEngine
from Renderer import RendererPREMIUM

# Démarrer serveur PlanetEngine
planet = PlanetEngine()
planet.start_local_server(port=8765)

# Initialiser renderer avec PlanetEngine
renderer = RendererPREMIUM(planet_engine=planet)

# Render avec vraies données satellites
frames = renderer.render_plan(plan, quality="final")
```

**TODO** (prochaine version) :
- Utiliser `/draw_at_t` pour interpolation camera
- Utiliser `/render_frame` pour screenshots Playwright
- Support Cesium/MapTiler/MapLibre automatique

---

## 📄 License & Attribution

**Renderer PREMIUM** est partie du système **DroneLike Vision**.

**Dépendances** :
- Pillow (PIL) - BSD License
- NumPy - BSD License
- ModernGL - MIT License
- OpenCV (cv2) - Apache 2.0
- Playwright - Apache 2.0

**Données satellites** (via PlanetEngine) :
- CesiumJS - Apache 2.0 (+ Cesium ion Terms)
- MapTiler - Commercial (API key required)
- OpenStreetMap - ODbL License

Toujours inclure attribution légale lors de diffusion publique.

---

## 🚧 Roadmap

### v1.1 (current)
- ✅ Multi-quality presets
- ✅ GPU detection
- ✅ Motion blur
- ✅ Tone mapping filmique
- ✅ Bloom + vignette
- ✅ HUD optionnel
- ✅ Stats JSON

### v1.2 (planned)
- ⏳ Intégration PlanetEngine HTTP
- ⏳ Screenshots Playwright (vraies données satellites)
- ⏳ Cache frames intelligent
- ⏳ Batch rendering parallèle

### v2.0 (future)
- 🔮 Rendu temps réel (< 100ms/frame)
- 🔮 Support HDR output (OpenEXR)
- 🔮 Réseaux de neurones (upscaling ESRGAN)
- 🔮 Cloud rendering (AWS Lambda)

---

## 📞 Support

**Logs** : Tous les logs sont préfixés `[Renderer]`

**Debug** : Activer niveau DEBUG :
```python
import logging
logging.getLogger("Renderer").setLevel(logging.DEBUG)
```

**Questions** : Consulter `README_PLANET_PREMIUM.md` pour intégration complète.

---

**Version** : 1.1 PREMIUM  
**Date** : 2025-01  
**Status** : ✅ Production Ready

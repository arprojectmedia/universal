# Exporter PREMIUM - Documentation

**Export vidéo professionnel pour DroneLike Vision**

## 📋 Vue d'ensemble

Exporter PREMIUM est un système d'export vidéo haute qualité avec codecs professionnels, audio stéréo, métadonnées complètes et vérification d'intégrité MD5.

### Fonctionnalités clés

✅ **Codecs Professionnels**
- **ProRes 422 HQ** (10-bit, MOV) - Production cinéma
- **HEVC Main10** (10-bit, MP4) - Distribution premium
- **H.264 High Profile** (8-bit, MP4) - Compatibilité universelle

✅ **Audio Stéréo 48 kHz**
- Génération silence automatique
- Support pistes audio externes
- Encoding AAC ou PCM selon codec

✅ **Bitrate Auto-Adaptatif**
- 4K@60fps : >= 50 Mbps (H.264), >= 30 Mbps (HEVC), >= 150 Mbps (ProRes)
- 1080p@30fps : >= 8 Mbps (H.264), >= 5 Mbps (HEVC)
- Calcul intelligent selon résolution/FPS/codec

✅ **Métadonnées Complètes**
- Project, location, provider, datetime
- Backend (GPU/CPU), codec, résolution, FPS
- Colorimétrie (BT.709, BT.2020)
- Export JSON automatique

✅ **Filigrane Optionnel**
- "Universal Prestige" (coin inférieur droit)
- Background semi-transparent
- Off par défaut

✅ **Vérification Intégrité**
- Durée et nombre de frames (FFprobe)
- Hash MD5 du fichier final
- Détection anomalies (mismatch durée/frames)

---

## 🚀 Installation

### Prérequis

```bash
# Python 3.9+
pip install pillow numpy

# FFmpeg (REQUIS pour export vidéo)
# Windows: https://www.gyan.dev/ffmpeg/builds/
# Mac: brew install ffmpeg
# Linux: sudo apt-get install ffmpeg

# Vérifier installation
ffmpeg -version
ffprobe -version
```

### Configuration

```python
from Exporter import ExporterPREMIUM

# Initialiser exporter
exporter = ExporterPREMIUM("output_dir")

# Vérifier FFmpeg + codecs
print(f"FFmpeg: {exporter.ffmpeg_available}")
print(f"Codecs: {list(exporter.codecs_available.keys())}")
```

**Sortie attendue :**
```
FFmpeg: True
Codecs: ['prores', 'hevc', 'h264']
```

---

## 📖 Utilisation

### API Principale : `assemble_video()`

```python
assemble_video(
    frames_dir: Path,                      # Répertoire frames PNG
    out_path: str,                         # "output.mp4" ou "output.mov"
    fps: int = 60,                         # Images/seconde
    codec: str = "h264",                   # "prores", "hevc", "h264"
    bitrate: str = "auto",                 # "auto" ou "50M"
    audio: str = "auto",                   # "auto", chemin, ou None
    metadata: Optional[ExportMetadata] = None,
    watermark: bool = False                # Filigrane Universal Prestige
) -> ExportResult
```

### Exemple complet

```python
from pathlib import Path
from Exporter import ExporterPREMIUM, ExportMetadata

# Initialiser
exporter = ExporterPREMIUM("final_exports")

# Métadonnées custom
metadata = ExportMetadata(
    project="DroneLike Vision - Geneva Flight",
    location="Geneva, Switzerland",
    provider="cesium",
    backend="GPU",
    color_primaries="bt2020"  # HDR
)

# Export H.264 (rapide, compatible)
result = exporter.assemble_video(
    frames_dir=Path("demo_final"),  # 180 frames 4K
    out_path="geneva_flight_h264.mp4",
    fps=60,
    codec="h264",
    bitrate="auto",  # Auto-calculé >= 50 Mbps
    audio="auto",    # Silence stéréo 48kHz
    metadata=metadata,
    watermark=False
)

# Vérifier résultat
print(f"✓ Export complete:")
print(f"  File: {result.out}")
print(f"  Codec: {result.codec}")
print(f"  Size: {result.size_mb:.1f} MB")
print(f"  Duration: {result.duration:.2f}s @ {result.fps}fps")
print(f"  Bitrate: {result.bitrate_mbps:.1f} Mbps")
print(f"  MD5: {result.md5}")
```

**Sortie :**
```
✓ Export complete:
  File: final_exports\geneva_flight_h264.mp4
  Codec: h264_high
  Size: 125.3 MB
  Duration: 3.00s @ 60fps
  Bitrate: 50.0 Mbps
  MD5: a1b2c3d4e5f67890...
```

---

## 🎬 Codecs Détaillés

### ProRes 422 HQ (Production Cinéma)

**Caractéristiques :**
- Format : MOV (QuickTime)
- Profondeur : 10-bit YUV 4:2:2
- Bitrate : ~150-220 Mbps (4K), ~40-70 Mbps (1080p)
- Colorimétrie : BT.709 ou BT.2020
- Audio : PCM 48kHz stéréo (non compressé)

**Usage :**
```python
result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output.mov",  # Extension .mov automatique
    fps=60,
    codec="prores",
    bitrate="auto",  # Ignoré (ProRes = VBR)
    audio="auto"
)
```

**Avantages :**
- Qualité maximale (post-production)
- Editing-friendly (I-frames only)
- Large compatibilité pro (Final Cut, Premiere, DaVinci)

**Inconvénients :**
- Fichiers volumineux (~1 GB/min en 4K)
- Non adapté web/streaming

---

### HEVC Main10 (Distribution Premium)

**Caractéristiques :**
- Format : MP4
- Profondeur : 10-bit YUV 4:2:0
- Bitrate : ~30-50 Mbps (4K), ~5-10 Mbps (1080p)
- Colorimétrie : BT.709 ou BT.2020 (HDR ready)
- Audio : AAC 192 kbps stéréo

**Usage :**
```python
result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output.mp4",
    fps=60,
    codec="hevc",
    bitrate="auto",  # ~30 Mbps en 4K@60
    audio="auto",
    metadata=ExportMetadata(color_primaries="bt2020")  # HDR
)
```

**Avantages :**
- Qualité élevée, taille réduite (50% vs H.264)
- Support HDR (BT.2020)
- 10-bit (meilleur dégradé)

**Inconvénients :**
- Encoding lent (preset "slow")
- Compatibilité limitée (anciens devices)
- Fallback auto vers H.264 si indisponible

---

### H.264 High Profile (Compatibilité Universelle)

**Caractéristiques :**
- Format : MP4
- Profondeur : 8-bit YUV 4:2:0
- Bitrate : ~50-80 Mbps (4K), ~8-15 Mbps (1080p)
- Colorimétrie : BT.709
- Audio : AAC 192 kbps stéréo

**Usage :**
```python
result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output.mp4",
    fps=60,
    codec="h264",
    bitrate="auto",  # ~50 Mbps en 4K@60
    audio="auto"
)
```

**Avantages :**
- Compatibilité universelle
- Playback rapide
- Taille raisonnable

**Inconvénients :**
- Qualité inférieure (vs HEVC/ProRes)
- 8-bit seulement (banding possible)
- Fichiers plus gros (vs HEVC)

---

## 🔧 Bitrate Auto-Adaptatif

Le système calcule automatiquement le bitrate optimal :

### Formule

```python
# Base (bits/pixel selon codec)
base_bpp = {
    "prores": 0.4,   # ~40 bits/pixel
    "hevc": 0.15,    # ~15 bits/pixel
    "h264": 0.25     # ~25 bits/pixel
}

# Calcul
pixels = width * height
base_mbps = (pixels / 1e6) * base_bpp[codec]
bitrate_mbps = base_mbps * (fps / 30.0)

# Minimum garanti
if width >= 3840 and fps >= 60:  # 4K@60
    bitrate_mbps = max(bitrate_mbps, {
        "prores": 150,
        "hevc": 30,
        "h264": 50
    }[codec])
```

### Exemples

| Résolution | FPS | Codec | Bitrate Auto |
|------------|-----|-------|--------------|
| 3840x2160 | 60 | ProRes | 150 Mbps |
| 3840x2160 | 60 | HEVC | 30 Mbps |
| 3840x2160 | 60 | H.264 | 50 Mbps |
| 1920x1080 | 30 | H.264 | 5 Mbps |
| 1920x1080 | 60 | HEVC | 6 Mbps |
| 7680x4320 | 60 | ProRes | 220 Mbps |

### Override Manuel

```python
result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output.mp4",
    fps=60,
    codec="h264",
    bitrate="80M",  # Force 80 Mbps (au lieu de auto)
    audio="auto"
)
```

---

## 🎵 Audio

### Auto-Silence (par défaut)

```python
result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output.mp4",
    fps=60,
    codec="h264",
    audio="auto"  # Génère silence stéréo 48kHz
)
```

**Spécifications :**
- Format : WAV PCM S16LE (temporaire)
- Sample rate : 48000 Hz
- Channels : 2 (stéréo)
- Encoding final : AAC 192kbps (H.264/HEVC) ou PCM (ProRes)

### Audio Custom

```python
result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output.mp4",
    fps=60,
    codec="h264",
    audio="soundtrack.mp3"  # Piste audio externe
)
```

**Formats supportés :** WAV, MP3, AAC, FLAC, OGG

### Sans Audio

```python
result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output.mp4",
    fps=60,
    codec="h264",
    audio=None  # Pas de piste audio
)
```

---

## 📊 Métadonnées

### Structure ExportMetadata

```python
from Exporter import ExportMetadata

metadata = ExportMetadata(
    project="DroneLike Vision",            # Nom projet
    location="Geneva, Switzerland",        # Localisation
    provider="cesium",                     # cesium, maptiler, maplibre
    datetime_export="",                    # Auto-rempli (ISO 8601)
    backend="GPU",                         # GPU ou CPU
    codec="h264",                          # Auto-rempli
    resolution="3840x2160",                # Auto-rempli
    fps=60,                                # Auto-rempli
    bitrate_mbps=50.0,                     # Auto-rempli
    duration_sec=3.0,                      # Auto-rempli
    total_frames=180,                      # Auto-rempli
    audio_track=True,                      # Auto-rempli
    color_primaries="bt709",               # bt709 ou bt2020
    transfer_characteristics="bt709",
    matrix_coefficients="bt709",
    watermark=False                        # Auto-rempli
)
```

### Colorimétrie HDR

```python
metadata = ExportMetadata(
    color_primaries="bt2020",           # Wide color gamut
    transfer_characteristics="bt2020-10",  # HDR10
    matrix_coefficients="bt2020nc"
)

result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output_hdr.mp4",
    codec="hevc",  # HEVC requis pour HDR
    metadata=metadata
)
```

### Export JSON Automatique

Chaque vidéo génère un fichier `.json` associé :

**Exemple : `output.mp4` → `output.json`**

```json
{
  "export": {
    "project": "DroneLike Vision",
    "location": "Geneva, Switzerland",
    "provider": "cesium",
    "datetime_export": "2025-01-15T14:32:10.123456",
    "backend": "GPU",
    "codec": "h264",
    "resolution": "3840x2160",
    "fps": 60,
    "bitrate_mbps": 50.0,
    "duration_sec": 3.0,
    "total_frames": 180,
    "audio_track": true,
    "color_primaries": "bt709",
    "watermark": false
  },
  "result": {
    "out": "final_exports\\output.mp4",
    "codec": "h264_high",
    "size_mb": 125.3,
    "fps": 60,
    "duration": 3.0,
    "md5": "a1b2c3d4e5f67890abcdef1234567890",
    "bitrate_mbps": 50.0,
    "resolution": "3840x2160",
    "audio": true
  },
  "verification": {
    "md5": "a1b2c3d4e5f67890abcdef1234567890",
    "size_mb": 125.3,
    "duration_sec": 3.0
  }
}
```

---

## 🎨 Filigrane

### Activation

```python
result = exporter.assemble_video(
    frames_dir=frames,
    out_path="output.mp4",
    fps=60,
    codec="h264",
    watermark=True  # Active "Universal Prestige"
)
```

### Caractéristiques

- **Texte** : "Universal Prestige"
- **Position** : Coin inférieur droit (20px marge)
- **Font** : Arial 24pt (fallback default si absent)
- **Background** : Noir semi-transparent (alpha 128)
- **Texte** : Blanc semi-transparent (alpha 220)
- **Padding** : 10px autour du texte

### Notes

⚠️ **Modification in-place** : Le filigrane modifie les frames PNG originaux. Si vous souhaitez conserver les frames sans filigrane, faites une copie avant.

```python
import shutil
from pathlib import Path

# Copier frames avant filigrane
frames_original = Path("demo_final")
frames_watermarked = Path("demo_final_watermarked")
shutil.copytree(frames_original, frames_watermarked)

# Export avec filigrane (sur copie)
result = exporter.assemble_video(
    frames_dir=frames_watermarked,
    out_path="output_watermarked.mp4",
    watermark=True
)
```

---

## 🔍 Vérification Intégrité

### Hash MD5

Calcul automatique du hash MD5 du fichier vidéo final :

```python
result = exporter.assemble_video(...)
print(f"MD5: {result.md5}")
# MD5: a1b2c3d4e5f67890abcdef1234567890
```

**Usage :**
- Vérifier intégrité transfert (upload/download)
- Détecter corruption fichier
- Checksum archives

### Vérification Durée/Frames

FFprobe vérifie automatiquement :

```
[Exporter] INFO: Verification: 3.00s, 180 frames
```

**Warnings si mismatch :**
```
[Exporter] WARNING: Duration mismatch: expected 3.00s, got 3.05s
[Exporter] WARNING: Frame count mismatch: expected 180, got 179
```

**Causes possibles :**
- FPS approximatif (30.000 vs 29.970)
- Frames manquants (gap dans séquence)
- Encoding issues (frames dropped)

---

## 🛠️ Exemples Avancés

### Pipeline Complet (Render + Export)

```python
from Renderer import RendererPREMIUM
from Exporter import ExporterPREMIUM, ExportMetadata

# 1. Render frames
renderer = RendererPREMIUM()
plan = [...]  # Keyframes

frames_dir = renderer.render_plan(plan, quality="final")  # 180 frames 4K

# 2. Export H.264 (web)
exporter = ExporterPREMIUM("exports")
metadata = ExportMetadata(
    location="Geneva",
    provider="cesium",
    backend=renderer.stats.backend
)

result_h264 = exporter.assemble_video(
    frames_dir=frames_dir,
    out_path="geneva_web.mp4",
    fps=60,
    codec="h264",
    bitrate="auto",
    metadata=metadata
)

# 3. Export ProRes (archive master)
result_prores = exporter.assemble_video(
    frames_dir=frames_dir,
    out_path="geneva_master.mov",
    fps=60,
    codec="prores",
    metadata=metadata
)

print(f"Web: {result_h264.size_mb:.1f} MB")
print(f"Master: {result_prores.size_mb:.1f} MB")
```

### Batch Export (Multi-codecs)

```python
codecs_config = [
    {"codec": "h264", "out": "output_h264.mp4", "watermark": False},
    {"codec": "hevc", "out": "output_hevc.mp4", "watermark": False},
    {"codec": "prores", "out": "output_prores.mov", "watermark": True}
]

results = []

for config in codecs_config:
    result = exporter.assemble_video(
        frames_dir=frames_dir,
        out_path=config["out"],
        fps=60,
        codec=config["codec"],
        watermark=config["watermark"]
    )
    results.append(result)
    print(f"✓ {config['codec'].upper()}: {result.size_mb:.1f} MB")
```

### Custom Bitrate Per Résolution

```python
def get_bitrate(resolution: str, fps: int, codec: str) -> str:
    """Bitrate custom selon résolution"""
    bitrates = {
        "3840x2160": {"h264": "60M", "hevc": "35M", "prores": "180M"},
        "1920x1080": {"h264": "12M", "hevc": "7M", "prores": "50M"},
        "1280x720": {"h264": "5M", "hevc": "3M", "prores": "25M"}
    }
    
    base = bitrates.get(resolution, {}).get(codec, "auto")
    
    # Ajuster FPS
    if fps > 30 and base != "auto":
        mbps = int(base[:-1]) * (fps / 30.0)
        return f"{int(mbps)}M"
    
    return base

# Usage
result = exporter.assemble_video(
    frames_dir=frames_dir,
    out_path="custom_bitrate.mp4",
    fps=60,
    codec="h264",
    bitrate=get_bitrate("3840x2160", 60, "h264")  # → "60M"
)
```

---

## 🐛 Troubleshooting

### "FFmpeg not found"

**Cause** : FFmpeg non installé ou pas dans PATH.

**Solution :**
```bash
# Vérifier installation
ffmpeg -version

# Windows : Ajouter au PATH
setx PATH "%PATH%;C:\ffmpeg\bin"

# Ou installer :
# https://www.gyan.dev/ffmpeg/builds/
```

### "ProRes not available, falling back to H.264"

**Cause** : FFmpeg compilé sans support ProRes.

**Solution :**
```bash
# Télécharger FFmpeg "full" build
# https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-full.7z

# Vérifier codecs
ffmpeg -codecs | grep prores
```

### "HEVC not available, falling back to H.264"

**Cause** : Licence x265 manquante ou FFmpeg minimal.

**Solution :**
```bash
# Installer FFmpeg avec libx265
# Linux : sudo apt-get install ffmpeg libx265-dev
# Windows : Télécharger "full" build

# Vérifier
ffmpeg -codecs | grep hevc
```

### "Duration mismatch" warning

**Cause** : FPS non-entier (29.97 fps) ou frames manquants.

**Solution :**
```python
# Utiliser FPS entier
result = exporter.assemble_video(
    frames_dir=frames,
    fps=30,  # Au lieu de 29.97
    codec="h264"
)

# Ou ignorer warning si < 0.1s différence
```

### Encoding trop lent (HEVC/ProRes)

**Cause** : Preset "slow" pour qualité maximale.

**Solution :**
```python
# Modifier preset dans Exporter.py (ligne 534)
"-preset", "medium",  # Au lieu de "slow"

# Trade-off : encoding 2-3x plus rapide, qualité légèrement réduite
```

### Out of Memory (8K ProRes)

**Cause** : Frames 7680x4320 + ProRes = ~2 GB RAM.

**Solution :**
```python
# Encoder par chunks (TODO : à implémenter)
# Ou réduire résolution :

from Renderer import RendererPREMIUM
renderer = RendererPREMIUM()

# Render en preview d'abord
frames = renderer.render_plan(plan, quality="preview")  # 720p

# Puis upscale frames avant export (TODO)
```

---

## 📚 Intégration Pipeline

### Avec Renderer PREMIUM

```python
from Renderer import RendererPREMIUM, QUALITY_PRESETS
from Exporter import ExporterPREMIUM, ExportMetadata

# 1. Render
renderer = RendererPREMIUM()
plan = [...]

frames_dir = renderer.render_plan(plan, quality="final")

# 2. Export avec stats renderer
exporter = ExporterPREMIUM()
metadata = ExportMetadata(
    backend=renderer.stats.backend,
    fps=renderer.stats.fps_target,
    resolution=renderer.stats.resolution
)

result = exporter.assemble_video(frames_dir, "output.mp4", metadata=metadata)
```

### Avec PlanetEngine PREMIUM

```python
from PlanetEngine import PlanetEngine
from Exporter import ExportMetadata

planet = PlanetEngine()

# Geocode
coords = planet.geocode("Geneva, Switzerland")

# Export metadata
metadata = ExportMetadata(
    location="Geneva, Switzerland",
    provider=planet.provider  # cesium/maptiler/maplibre
)
```

---

## 📄 License & Attribution

**Exporter PREMIUM** fait partie du système **DroneLike Vision**.

**Dépendances :**
- FFmpeg - LGPL/GPL (selon build)
- Pillow (PIL) - BSD License
- NumPy - BSD License

**Codecs :**
- H.264 (libx264) - GPL
- HEVC (libx265) - GPL
- ProRes (prores_ks) - LGPL

⚠️ **Note légale** : HEVC/H.265 peut nécessiter licences MPEG-LA pour usage commercial. Vérifier réglementations locales.

---

## 🚧 Roadmap

### v1.1 (current)
- ✅ Multi-codec (ProRes, HEVC, H.264)
- ✅ Audio stéréo 48kHz
- ✅ Bitrate auto-adaptatif
- ✅ Métadonnées complètes
- ✅ Filigrane optionnel
- ✅ Vérification MD5

### v1.2 (planned)
- ⏳ Batch encoding parallèle (multi-thread)
- ⏳ Progress callback (% completion)
- ⏳ Subtitle support (SRT/ASS)
- ⏳ Chapter markers

### v2.0 (future)
- 🔮 GPU-accelerated encoding (NVENC, QuickSync)
- 🔮 AV1 codec support
- 🔮 HDR10+ / Dolby Vision
- 🔮 Cloud export (S3, Azure Blob)

---

## 📞 Support

**Logs** : Préfixés `[Exporter]`

**Debug** : Activer niveau DEBUG :
```python
import logging
logging.getLogger("Exporter").setLevel(logging.DEBUG)
```

**Questions** : Consulter README_RENDERER_PREMIUM.md et README_PLANET_PREMIUM.md pour intégration complète.

---

**Version** : 1.1 PREMIUM  
**Date** : 2025-01  
**Status** : ✅ Production Ready

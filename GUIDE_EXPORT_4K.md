# 🎬 GUIDE EXPORT VIDÉO 4K PREMIUM

## ✨ FONCTIONNALITÉS

Le système DroneLike dispose maintenant d'un **export vidéo 4K UHD Premium** avec :

- ✅ **Résolution 3840x2160** (4K Ultra HD)
- ✅ **60 FPS** (fluidité maximale)
- ✅ **Codec H.264 High Profile** (compatibilité universelle)
- ✅ **Bitrate 55 Mbps** (qualité professionnelle)
- ✅ **Preset 'slow'** (compression optimale)
- ✅ **Upscaling intelligent** (si frames source < 4K)
- ✅ **Audio 320 kbps** (si disponible)
- ✅ **Export automatique** après mission drone

---

## 📋 PRÉREQUIS

### 1. Installer ffmpeg

**Windows** :
```powershell
# Télécharger depuis https://ffmpeg.org/download.html
# Ou via Chocolatey :
choco install ffmpeg
```

**Vérifier installation** :
```powershell
ffmpeg -version
```

### 2. Dépendances Python

Déjà installées avec le projet :
- PIL/Pillow (upscaling)
- subprocess (appel ffmpeg)

---

## 🚀 UTILISATION

### Mode Automatique (Recommandé)

L'export 4K se lance **automatiquement** après une mission MODE PRESTIGE :

```powershell
python script.py
→ Langue: fr
→ Option 2: MODE PRESTIGE - Drone virtuel interactif
→ Lieu: "Lac Léman"
→ ... (mission drone) ...
```

**Ordre d'exécution automatique** :
1. ✅ Génération frames 3D (1920x1080)
2. ✅ Export vidéo cinématique (1080p, 30 FPS)
3. ✅ **Export vidéo 4K Premium** (3840x2160, 60 FPS) ← NOUVEAU

**Fichiers générés** :
```
exports/prestige/
├── video_cinematique_ClientX_20251116_153045.mp4  # 1080p
└── video_4k_preview_20251116_153045.mp4           # 4K Premium
```

### Mode Manuel

Pour exporter n'importe quel dossier frames en 4K :

```python
from video_export_4k import export_video_4k

# Export simple
success, video_path = export_video_4k(
    frames_dir="mon_dossier/frames",
    output_path="ma_video_4k.mp4",
    fps=60
)

# Export avec audio
success, video_path = export_video_4k(
    frames_dir="mon_dossier/frames",
    output_path="ma_video_4k.mp4",
    fps=60,
    audio_file="musique.mp3"
)
```

### Depuis session PRESTIGE

```python
from video_export_4k import export_prestige_4k

# Export depuis dossier session
success = export_prestige_4k("exports/prestige/preview_20251116_153045")
```

---

## ⚙️ CONFIGURATION

Éditer `video_export_4k.py` pour personnaliser :

```python
# Résolution 4K UHD
VIDEO_4K_WIDTH = 3840
VIDEO_4K_HEIGHT = 2160
VIDEO_4K_FPS = 60

# Qualité encoding
VIDEO_4K_BITRATE = "55M"  # 55 Mbps
AUDIO_BITRATE = "320k"    # 320 kbps

# Preset ffmpeg
FFMPEG_PRESET = "slow"  # slow = meilleure qualité
# Alternatives: ultrafast, superfast, veryfast, faster, fast, 
#               medium, slow, slower, veryslow
```

### Presets ffmpeg

| Preset | Qualité | Vitesse | Usage |
|--------|---------|---------|-------|
| ultrafast | ⭐ | ⚡⚡⚡⚡⚡ | Tests rapides |
| fast | ⭐⭐⭐ | ⚡⚡⚡ | Preview |
| medium | ⭐⭐⭐⭐ | ⚡⚡ | Standard |
| **slow** | ⭐⭐⭐⭐⭐ | ⚡ | **Production** ✅ |
| veryslow | ⭐⭐⭐⭐⭐ | 🐌 | Archive |

---

## 📊 PERFORMANCES

### Temps d'export (estimation)

| Durée vidéo | Frames | Temps export (slow) |
|-------------|--------|---------------------|
| 10 secondes | 300 | ~30 secondes |
| 30 secondes | 900 | ~2 minutes |
| 1 minute | 1800 | ~4 minutes |
| 5 minutes | 9000 | ~20 minutes |

### Taille fichiers

| Durée | Bitrate 55M | Bitrate 25M |
|-------|-------------|-------------|
| 10s | ~70 MB | ~32 MB |
| 30s | ~210 MB | ~95 MB |
| 1min | ~420 MB | ~190 MB |
| 5min | ~2.1 GB | ~950 MB |

---

## 🔧 DÉPANNAGE

### Erreur "ffmpeg non trouvé"

**Solution** :
1. Installer ffmpeg (voir Prérequis)
2. Ajouter ffmpeg au PATH système
3. Redémarrer terminal

**Vérifier** :
```powershell
ffmpeg -version
```

### Export trop lent

**Solution** : Changer preset dans `video_export_4k.py` :
```python
FFMPEG_PRESET = "fast"  # Au lieu de "slow"
```

### Qualité insuffisante

**Solution** : Augmenter bitrate :
```python
VIDEO_4K_BITRATE = "80M"  # Au lieu de 55M
```

### Fichier trop lourd

**Solution** : Réduire bitrate :
```python
VIDEO_4K_BITRATE = "25M"  # Au lieu de 55M
```

---

## 📈 WORKFLOW COMPLET

```mermaid
graph TD
    A[Mission Drone MODE PRESTIGE] --> B[Génération Frames 1920x1080]
    B --> C[Export Cinématique 1080p 30FPS]
    C --> D[Upscaling Frames → 3840x2160]
    D --> E[Encoding ffmpeg H.264 60FPS]
    E --> F[Export 4K UHD Premium]
    F --> G[Vidéo 4K disponible dans exports/prestige/]
```

---

## ✅ VALIDATION

**Test module** :
```powershell
python video_export_4k.py
```

**Sortie attendue** :
```
================================================================================
=== Test Export Vidéo 4K Premium ===
================================================================================

ffmpeg disponible: True

[TEST] Création frames test...
✓ 5 frames test créées (1920x1080)

[TEST] Upscaling vers 4K...
[4K] ✓ 5 frames upscalées en 4K
✓ Upscaling réussi

[TEST] Export vidéo 4K...
[4K] ✓✓✓ EXPORT 4K RÉUSSI ✓✓✓
✓ Tous les tests réussis!
```

---

## 🎯 RÉSUMÉ

✅ **Export 4K** activé automatiquement après missions PRESTIGE  
✅ **Qualité professionnelle** (55 Mbps, H.264 High)  
✅ **Performance optimale** (preset slow, upscaling LANCZOS)  
✅ **Compatible** tous lecteurs (YouTube, TV 4K, etc.)  
✅ **Intégration transparente** (pas de manipulation manuelle)

**Fichier final** : `exports/prestige/video_4k_*.mp4`

---

## 📞 SUPPORT

En cas de problème :
1. Vérifier ffmpeg installé : `ffmpeg -version`
2. Consulter logs détaillés dans terminal
3. Tester module isolé : `python video_export_4k.py`
4. Vérifier espace disque disponible (>2GB pour 5min)

---

**Profitez de vos vidéos 4K Ultra HD Premium !** 🎬✨

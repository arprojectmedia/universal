# 🚀 DÉMARRAGE RAPIDE - Mode Prestige

**3 étapes pour votre première vidéo drone virtuelle en moins de 2 minutes !**

---

## Étape 1: Installation (1 minute)

```powershell
# Depuis le dossier universal/
pip install -r requirements.txt
```

**Note:** Si vous n'avez pas FFmpeg:
```powershell
choco install ffmpeg
```

---

## Étape 2: Configuration minimale (30 secondes)

```powershell
# Copiez le template
Copy-Item .env.example .env
```

C'est tout! Le mode OSM (gratuit, sans clé API) est activé par défaut.

---

## Étape 3: Première vidéo ! (30 secondes)

```powershell
python universal_prestige.py --city "Paris, France" --lang fr --client "Demo"
```

**Résultat:** `./out/Prestige_Demo_YYYYMMDD_HHMMSS.mp4` (~10 secondes)

---

## ✅ Checklist de vérification

Avant de lancer, vérifiez:

```powershell
# 1. Python 3.10+
python --version

# 2. FFmpeg installé
ffmpeg -version

# 3. Dépendances installées
pip list | Select-String -Pattern "moviepy|geopy|pillow|pyttsx3"

# 4. Module importable
python -c "from drone_live_vision import DronePipeline; print('OK')"
```

---

## 🎬 Exemples prêts à l'emploi

### Exemple 1: Monument iconique
```powershell
python universal_prestige.py --city "Tour Eiffel, Paris" --lang fr
```

### Exemple 2: Paysage naturel
```powershell
python universal_prestige.py --address "Lac Léman, Genève" --camera-profile orbit_45
```

### Exemple 3: Coordonnées GPS directes
```powershell
python universal_prestige.py --latlon 40.7128,-74.0060 --lang en --client "NYC"
```

### Exemple 4: Export multi-plateforme
```powershell
python universal_prestige.py --city "Mont Blanc" --export-variants
```
**Résultat:** 4 fichiers (original + YouTube + Instagram + TikTok)

---

## 🧪 Test rapide (sans générer de vidéo)

```powershell
python demo_prestige.py
```

Ce script teste tous les modules sans générer de vidéo:
- ✓ Géocodage OSM
- ✓ Validation coordonnées
- ✓ Profils caméra
- ✓ Génération audio
- ✓ TTS multilingue

---

## 📖 Documentation complète

- **Installation détaillée:** `INSTALL.md`
- **Guide utilisateur:** `README_PRESTIGE.md`
- **Configuration:** `config/prestige.json`

---

## 🆘 Problèmes courants

### "ModuleNotFoundError: No module named 'moviepy'"
```powershell
pip install moviepy
```

### "FFmpeg not found"
```powershell
choco install ffmpeg
# OU téléchargez: https://ffmpeg.org/download.html
```

### "Geocoding failed"
Vérifiez votre connexion internet. OSM/Nominatim nécessite internet.

### Vidéo sans son
Normal si `pyttsx3` n'est pas installé:
```powershell
pip install pyttsx3
```

---

## 🎯 Commande recommandée pour démarrer

```powershell
# Génération complète avec toutes les features
python universal_prestige.py `
  --city "Genève, Suisse" `
  --camera-profile orbit_45 `
  --lang fr `
  --client "MonPremierTest" `
  --export-variants
```

**Durée génération:** ~1-2 minutes  
**Résultat:** 4 fichiers vidéo prêts pour les réseaux sociaux

---

**C'est parti ! 🚁✨**

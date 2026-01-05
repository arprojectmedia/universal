# Installation et Test Rapide - UNIVERSAL Mode Prestige

## Installation

### 1. Créer un environnement virtuel (recommandé)

```powershell
# Depuis le dossier racine PyCharmMiscProject
cd universal
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Installer les dépendances

```powershell
pip install -r requirements.txt
```

**Note :** L'installation peut prendre 2-5 minutes (MoviePy, numpy, opencv, etc.)

### 3. Configurer l'environnement

```powershell
# Copier le template
Copy-Item .env.example .env

# Éditer .env avec votre éditeur préféré
notepad .env
```

**Minimum requis dans `.env` :**
```env
MAPS_PROVIDER=OSM
AR_PROJECT_WATERMARK=AR-Project – L'intelligence créative
```

**OpenAI API Key optionnel** (pour futures features IA) :
```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## Tests Rapides

### Test 1: Génération vidéo virtuelle (6-8 secondes)

```powershell
python universal_prestige.py --city "Lac Léman, Genève" --lang fr --client TestClient
```

**Résultat attendu :**
- Geocodage de "Lac Léman, Genève" via OSM
- Génération scène virtuelle (placeholder bleu ciel)
- Simulation caméra `orbit_45` (6-8 sec)
- Application watermark + titre
- Son d'intro futuriste (2 sec)
- Voix-off TTS: "Mode Prestige activé..."
- Export: `./out/Prestige_TestClient_YYYYMMDD_HHMMSS.mp4`

**Durée totale:** ~10 secondes de vidéo finale

---

### Test 2: Coordonnées GPS directes

```powershell
python universal_prestige.py --latlon 46.2044,6.1432 --camera-profile flyover_linear --lang en
```

**Résultat attendu :**
- Pas de géocodage (coords directes)
- Profil caméra `flyover_linear` (8-10 sec)
- Voix-off en anglais: "Prestige Mode activated..."

---

### Test 3: Mode silencieux (sans audio)

```powershell
python universal_prestige.py --address "Tour Eiffel, Paris" --no-intro-audio --mute-voice
```

**Résultat attendu :**
- Vidéo sans son d'intro ni voix-off
- Seulement visuels (scène + overlays)

---

### Test 4: Export 4K + variantes plateformes

```powershell
python universal_prestige.py --city "Mont Blanc, France" --export-4k --export-variants
```

**Résultat attendu :**
- Résolution 3840x2160 (4K)
- 4 fichiers exportés :
  - `Prestige_Universal_YYYYMMDD_HHMMSS.mp4` (original 4K)
  - `Prestige_Universal_YYYYMMDD_HHMMSS_yt.mp4` (YouTube 1920x1080)
  - `Prestige_Universal_YYYYMMDD_HHMMSS_ig.mp4` (Instagram 1080x1920)
  - `Prestige_Universal_YYYYMMDD_HHMMSS_tt.mp4` (TikTok 1080x1920)

**⚠️ Attention :** Export 4K lent (2-5 minutes selon CPU)

---

## Vérifications

### Vérifier FFmpeg

```powershell
ffmpeg -version
```

Si erreur, installez FFmpeg :
```powershell
# Avec Chocolatey
choco install ffmpeg

# Ou téléchargez: https://ffmpeg.org/download.html
```

### Vérifier TTS (pyttsx3)

```powershell
python -c "import pyttsx3; engine = pyttsx3.init(); engine.say('Test'); engine.runAndWait()"
```

Si erreur sur Windows : TTS intégré SAPI5 devrait fonctionner par défaut.

### Vérifier géocodage OSM

```powershell
python -c "from drone_live_vision.geo_utils import to_latlon; print(to_latlon('Paris, France'))"
```

**Résultat attendu :**
```
{'lat': 48.8566, 'lon': 2.3522, 'display_name': 'Paris, ...'}
```

---

## Commande de smoke test complète

```powershell
# Test ultra-rapide (génération complète en <30 secondes)
python universal_prestige.py `
  --latlon 46.2044,6.1432 `
  --camera-profile orbit_45 `
  --lang fr `
  --client "SmokeTest" `
  --output ./out/smoke_test.mp4
```

**Succès si :**
1. Pas d'erreur Python
2. Fichier `./out/smoke_test.mp4` créé
3. Vidéo lisible (~8-10 secondes)
4. Watermark visible en bas à droite
5. Titre affiché en haut pendant 3 secondes

---

## Troubleshooting Installation

### Erreur: `ModuleNotFoundError: No module named 'moviepy'`

```powershell
# Réinstallez les dépendances
pip install --upgrade -r requirements.txt
```

### Erreur: `ImportError: DLL load failed` (Windows)

Installez Visual C++ Redistributable :
https://aka.ms/vs/17/release/vc_redist.x64.exe

### Erreur: `geopy.exc.GeocoderTimedOut`

Ralentissez les requêtes OSM ou utilisez Google Maps :
```env
MAPS_PROVIDER=GOOGLE
GOOGLE_MAPS_API_KEY=your_key_here
```

### Erreur: Pas de son dans la vidéo finale

Vérifiez que `pyttsx3` est installé :
```powershell
pip install pyttsx3
```

Si le problème persiste, utilisez `--mute-voice` pour continuer sans TTS.

---

## Structure attendue après installation

```
universal/
├── .venv/                      # Environnement virtuel
├── .env                        # Votre configuration
├── universal_prestige.py       # ✓ Script principal
├── config/
│   ├── prestige.json           # ✓ Config par défaut
│   └── clients/
│       └── sample_client.json  # ✓ Template client
├── drone_live_vision/          # ✓ Module Python
│   ├── *.py                    # ✓ 6 fichiers
├── assets/
│   ├── sfx/
│   │   └── prestige_intro.wav  # Auto-généré au 1er lancement
│   └── luts/
│       └── cinematic.cube      # ✓ Placeholder
├── out/                        # Créé automatiquement
│   └── *.mp4                   # Vos vidéos exportées
└── temp/                       # Créé automatiquement (fichiers TTS temporaires)
```

---

## Prochaines étapes

1. ✅ Installation terminée
2. ✅ Tests rapides validés
3. 📖 Lire `README_PRESTIGE.md` pour usage avancé
4. 🎨 Personnaliser `config/prestige.json` selon vos besoins
5. 🎬 Créer vos premiers projets clients avec `--client YourClient`

**Bon vol avec DroneLive Vision ! 🚁**

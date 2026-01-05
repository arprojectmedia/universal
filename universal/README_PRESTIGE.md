# UNIVERSAL - Mode Prestige · DroneLive Vision Virtuelle

**Système de génération vidéo drone virtuelle avec intelligence géographique**

Le Mode Prestige transforme n'importe quelle adresse ou coordonnées GPS en une vidéo drone cinématographique professionnelle, avec mouvements de caméra réalistes, voix-off multilingue, et export multi-plateforme.

---

## 🚀 Fonctionnalités

- **Géocodage intelligent** : OSM/Nominatim gratuit (sans clé API) + fallback Google Maps
- **4 profils caméra** : `orbit_45`, `flyover_linear`, `reveal_pullback`, `dolly_in_slow`
- **Voix-off TTS** : Synthèse vocale locale (pyttsx3) en FR/EN/ES/DE
- **Overlays dynamiques** : Watermark AR-Project, titres, callouts
- **Export multi-plateforme** : YouTube (16:9), Instagram/TikTok (9:16)
- **4K support** : Rendu jusqu'à 3840x2160@30fps
- **Pipeline modulaire** : Ingest → Geocode → Scene → Camera → Overlays → Voiceover → Render → Export

---

## 📦 Installation

### 1. Prérequis

- Python 3.10+
- Windows, macOS ou Linux
- FFmpeg installé (pour MoviePy)

### 2. Dépendances

```powershell
cd universal
pip install -r requirements.txt
```

**Contenu de `requirements.txt` :**
```
requests
python-dotenv
moviepy>=2.0.0
numpy
opencv-python
pillow
rich
pydantic
pyttsx3
geopy
```

### 3. Configuration

Copiez `.env.example` vers `.env` et configurez :

```bash
cp .env.example .env
```

**Fichier `.env` :**
```env
# OpenAI API Key (optionnel pour futures features IA)
OPENAI_API_KEY=your_openai_key_here

# Geocoding Provider (OSM gratuit, GOOGLE payant)
MAPS_PROVIDER=OSM

# Google Maps API Key (optionnel, fallback si OSM échoue)
GOOGLE_MAPS_API_KEY=your_google_key_here

# Watermark personnalisé
AR_PROJECT_WATERMARK=AR-Project – L'intelligence créative
```

---

## 🎬 Utilisation

### Commandes de base

#### 1. Génération depuis une ville
```powershell
python universal_prestige.py --city "Lac Léman, Genève" --lang fr --client MyClient
```

#### 2. Génération depuis une adresse
```powershell
python universal_prestige.py --address "Tour Eiffel, Paris" --lang fr
```

#### 3. Génération depuis coordonnées GPS
```powershell
python universal_prestige.py --latlon 46.2044,6.1432 --camera-profile orbit_45
```

#### 4. Traitement d'une vidéo drone existante
```powershell
python universal_prestige.py --input-video my_footage.mp4 --client "AR-Project"
```

### Options avancées

| Option | Description | Exemple |
|--------|-------------|---------|
| `--lang` | Langue voix-off (fr, en, es, de) | `--lang en` |
| `--client` | Nom du client | `--client "MyCompany"` |
| `--camera-profile` | Profil caméra | `--camera-profile flyover_linear` |
| `--altitude` | Altitude caméra (mètres) | `--altitude 120` |
| `--no-intro-audio` | Désactive son d'intro | `--no-intro-audio` |
| `--mute-voice` | Désactive voix-off | `--mute-voice` |
| `--export-4k` | Export en 4K (3840x2160) | `--export-4k` |
| `--export-variants` | Export IG/TikTok/YT | `--export-variants` |
| `--output` | Chemin de sortie personnalisé | `--output ./custom/path.mp4` |

### Exemples complets

```powershell
# Vidéo 4K avec variantes plateformes
python universal_prestige.py --city "Mont Blanc, France" --export-4k --export-variants

# Vol rapide en anglais
python universal_prestige.py --latlon 40.7128,-74.0060 --camera-profile flyover_linear --lang en

# Mode silencieux (sans audio)
python universal_prestige.py --address "Big Ben, London" --no-intro-audio --mute-voice

# Altitude personnalisée
python universal_prestige.py --city "Dubaï, UAE" --altitude 200 --camera-profile orbit_45
```

---

## 📁 Structure du projet

```
universal/
├── universal_prestige.py          # Point d'entrée CLI
├── requirements.txt                # Dépendances Python
├── .env.example                    # Template variables d'environnement
├── README_PRESTIGE.md              # Cette documentation
│
├── config/
│   ├── prestige.json               # Configuration par défaut
│   └── clients/
│       └── sample_client.json      # Template configuration client
│
├── drone_live_vision/              # Module principal
│   ├── __init__.py
│   ├── pipeline.py                 # Pipeline orchestrateur
│   ├── geo_utils.py                # Géocodage OSM/Google
│   ├── camera_profiles.py          # Profils caméra + easing
│   ├── overlays.py                 # Watermark, titres, callouts
│   ├── audio_voice.py              # Son d'intro + TTS
│   └── exporters.py                # Export MP4 multi-plateforme
│
├── assets/
│   ├── sfx/
│   │   └── prestige_intro.wav      # Son d'intro (généré auto)
│   └── luts/
│       └── cinematic.cube          # LUT placeholder
│
└── out/                            # Dossier de sortie vidéos
    └── Prestige_Client_20250101_120000.mp4
```

---

## 🎥 Profils caméra

### `orbit_45` (6-8 sec)
Rotation orbitale à 45° d'inclinaison. Idéal pour monuments, bâtiments, lacs.

### `flyover_linear` (8-10 sec)
Survol linéaire haute vitesse. Parfait pour paysages urbains, routes, côtes.

### `reveal_pullback` (5-7 sec)
Recul révélateur (pull-back). Effet dramatique pour sites iconiques.

### `dolly_in_slow` (10-12 sec)
Approche lente (dolly-in). Idéal pour immersion progressive.

---

## 🌍 Géocodage

### OSM/Nominatim (Gratuit)
- **Pas de clé API requise**
- Limite: 1 requête/seconde
- Précision: ville, adresse, POI

### Google Maps (Fallback)
- Nécessite `GOOGLE_MAPS_API_KEY` dans `.env`
- Meilleure précision pour adresses complexes
- Coût: ~$5 par 1000 requêtes

**Configuration dans `.env` :**
```env
MAPS_PROVIDER=OSM          # OSM par défaut
GOOGLE_MAPS_API_KEY=xxx    # Optionnel (fallback)
```

---

## 🎨 Personnalisation

### Créer une configuration client

1. Créez `config/clients/myclient.json` :

```json
{
  "name": "MyClient",
  "watermark": "MyClient – Powered by AI",
  "camera_defaults": {
    "profile": "orbit_45",
    "altitude": 100
  },
  "branding": {
    "color_primary": "#FF5733",
    "logo_path": "assets/logos/myclient.png"
  }
}
```

2. Utilisez :
```powershell
python universal_prestige.py --city "Paris" --client myclient
```

### Modifier les paramètres par défaut

Éditez `config/prestige.json` :

```json
{
  "render": {
    "resolution": {"width": 1920, "height": 1080},
    "fps": 30,
    "bitrate": "12M",
    "codec": "libx264"
  },
  "audio": {
    "intro_sfx": true,
    "voiceover": true
  },
  "camera": {
    "default_profile": "orbit_45",
    "default_altitude": 80
  },
  "export": {
    "platforms": ["youtube", "instagram", "tiktok"]
  }
}
```

---

## 🔧 Troubleshooting

### Erreur: `pyttsx3` TTS échoue
**Solution :** Installez les dépendances système :
- **Windows:** Intégré (SAPI5)
- **macOS:** Intégré (NSSpeechSynthesizer)
- **Linux:** `sudo apt install espeak`

### Erreur: `MoviePy` - FFmpeg introuvable
**Solution :** Installez FFmpeg :
```powershell
# Windows (via Chocolatey)
choco install ffmpeg

# macOS
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

### Géocodage échoue
**Solution :**
1. Vérifiez la connexion internet
2. Essayez Google Maps en configurant `GOOGLE_MAPS_API_KEY`
3. Utilisez `--latlon` directement si l'adresse est problématique

### Export 4K lent
**Solution :**
- Utilisez un GPU avec support H.264 hardware encoding
- Réduisez le bitrate : modifiez `prestige.json` → `"bitrate": "8M"`

---

## 📊 Formats d'export

### YouTube (1920x1080, 16:9)
```powershell
python universal_prestige.py --city "Paris" --export-variants
# → Prestige_Client_20250101_yt.mp4
```

### Instagram/TikTok (1080x1920, 9:16)
```powershell
python universal_prestige.py --city "Paris" --export-variants
# → Prestige_Client_20250101_ig.mp4
# → Prestige_Client_20250101_tt.mp4
```

### Recadrage automatique
Le système crop intelligemment selon l'aspect ratio cible :
- **Horizontal → Vertical :** Crop vertical centré
- **Vertical → Horizontal :** Crop horizontal centré

---

## 🚀 Roadmap

- [ ] Intégration satellite imagery (Google Earth, Mapbox)
- [ ] Modèles 3D réels (via OSM Buildings)
- [ ] IA génératrice de scènes (Stable Diffusion, DALL-E)
- [ ] Voix-off cloud TTS (Google, Azure, ElevenLabs)
- [ ] LUTs cinématiques (color grading)
- [ ] Tracking objets (suivi automatique de POI)
- [ ] Timeline interactif (UI web)

---

## 📝 License

Propriétaire UNIVERSAL / AR-Project.  
© 2025 AR-Project – L'intelligence créative.

---

## 🤝 Support

Pour toute question ou assistance :
- Email: support@ar-project.com
- Documentation: [https://ar-project.com/docs/prestige](https://ar-project.com/docs/prestige)

---

**Généré avec ❤️ par l'équipe UNIVERSAL**

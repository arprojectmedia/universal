# STRUCTURE COMPLÈTE - Module Prestige

```
universal/                                    📁 Racine du module
│
├── 📄 START_HERE.md                          ⭐ COMMENCEZ ICI (guide rapide)
├── 📖 README_PRESTIGE.md                     Guide utilisateur complet
├── 📖 QUICKSTART.md                          Démarrage en 3 étapes
├── 📖 INSTALL.md                             Installation détaillée
├── 📖 DELIVERY_SUMMARY.md                    Récapitulatif livrable
├── 📖 CHANGELOG.md                           Historique des versions
│
├── 🐍 universal_prestige.py                  Point d'entrée CLI principal
├── 🐍 demo_prestige.py                       Script de test/démo
├── 🐍 test_structure.py                      Validation structure
├── 🐍 __init__.py                            Package metadata
│
├── ⚙️ requirements.txt                       10 dépendances Python
├── ⚙️ .env.example                           Template variables env
├── 🛠️ setup_prestige.ps1                      Installation automatique (PowerShell)
│
├── 📁 config/                                Configuration
│   ├── prestige.json                         Config par défaut (render, audio, camera)
│   └── clients/
│       └── sample_client.json                Template configuration client
│
├── 📁 drone_live_vision/                     🚁 MODULE PRINCIPAL
│   ├── __init__.py                           Package init
│   ├── pipeline.py                           ⚙️ Orchestrateur (ingest → export)
│   ├── geo_utils.py                          🌍 Géocodage OSM/Google
│   ├── camera_profiles.py                   📹 4 profils caméra + easing
│   ├── overlays.py                           🎨 Watermark, titres, callouts
│   ├── audio_voice.py                        🔊 TTS + son d'intro
│   └── exporters.py                          📤 Export MP4 multi-plateforme
│
├── 📁 assets/                                Ressources
│   ├── sfx/                                  Sons
│   │   └── (prestige_intro.wav)              Généré au 1er lancement
│   └── luts/                                 Color grading
│       └── cinematic.cube                    LUT placeholder
│
└── 📁 out/                                   📹 Vidéos exportées (créé auto)
    └── Prestige_Client_YYYYMMDD_HHMMSS.mp4   Format: Prestige_{client}_{timestamp}.mp4
```

---

## 📊 STATISTIQUES

| Catégorie | Quantité | Taille |
|-----------|----------|--------|
| **Fichiers Python** | 10 | ~50 KB |
| **Documentation Markdown** | 7 | ~35 KB |
| **Configuration JSON/ENV** | 3 | ~1 KB |
| **Scripts utilitaires** | 2 | ~4 KB |
| **TOTAL** | **22 fichiers** | **~90 KB** |

---

## 🔄 PIPELINE (Flux de Données)

```
                    ENTRÉE
                      │
        ┌─────────────┼─────────────┐
        │             │             │
    --city        --address      --latlon      --input-video
        │             │             │                │
        └─────────────┴─────────────┘                │
                      │                              │
                 [GEOCODE] ← OSM/Google              │
                      │                              │
                    (lat, lon)                       │
                      │                              │
                      └──────────────────────────────┘
                                    │
                              [BUILD_SCENE]
                                    │
                            (VideoClip/Image)
                                    │
                            [SIMULATE_CAMERA]
                                    │
                        (Profil: orbit/flyover/reveal/dolly)
                                    │
                            [APPLY_OVERLAYS]
                                    │
                        (Watermark + Titres + Callouts)
                                    │
                              [VOICEOVER]
                                    │
                            (TTS FR/EN/ES/DE)
                                    │
                                [RENDER]
                                    │
                        (Intro Audio + Mixage)
                                    │
                                [EXPORT]
                                    │
                ┌───────────────────┼───────────────────┐
                │                   │                   │
            Original         --export-variants    --export-4k
         (1920x1080)              │              (3840x2160)
                               ┌──┴──┐
                               │     │     │
                          YouTube Instagram TikTok
                         (1920x1080)(1080x1920)(1080x1920)
                               │     │     │
                               └──┬──┘
                                  │
                                SORTIE
                                  │
                    ./out/Prestige_Client_*.mp4
```

---

## 🎯 MODULES & RESPONSABILITÉS

### `universal_prestige.py` (CLI)
- ✅ Argparse (15+ arguments)
- ✅ Validation entrées
- ✅ Chargement config
- ✅ Orchestration pipeline
- ✅ Gestion erreurs

### `pipeline.py` (Orchestrateur)
- ✅ DronePipeline class
- ✅ 8 méthodes chaînables
- ✅ Gestion ressources
- ✅ Logging détaillé

### `geo_utils.py` (Géolocalisation)
- ✅ OSM/Nominatim (gratuit)
- ✅ Google Maps (fallback)
- ✅ Validation GPS
- ✅ Bounding box

### `camera_profiles.py` (Caméra)
- ✅ 4 profils (orbit, flyover, reveal, dolly)
- ✅ 4 easing functions
- ✅ Path 3D (x, y, z, pitch, yaw, roll)
- ✅ FPS adaptatif

### `overlays.py` (Visuels)
- ✅ Watermark (4 positions, opacité)
- ✅ Titres (titre + sous-titre, fade)
- ✅ Callouts (annotations avec flèche)

### `audio_voice.py` (Audio)
- ✅ Son intro synthétique (WAV)
- ✅ TTS local pyttsx3
- ✅ 4 langues (FR/EN/ES/DE)
- ✅ Interface TTS cloud

### `exporters.py` (Export)
- ✅ MP4 H.264
- ✅ 3 plateformes (YouTube, IG, TikTok)
- ✅ Recadrage intelligent
- ✅ 4K support

---

## 🧪 COMMANDES DE TEST

```powershell
# 1. Validation structure
py -3 test_structure.py

# 2. Démo modules (sans vidéo)
py -3 demo_prestige.py

# 3. Première vidéo (coords directes)
py -3 universal_prestige.py --latlon 46.2044,6.1432 --lang fr

# 4. Géocodage OSM (ville)
py -3 universal_prestige.py --city "Paris, France" --client "Demo"

# 5. Adresse complète
py -3 universal_prestige.py --address "Tour Eiffel, Paris" --camera-profile orbit_45

# 6. Export multi-plateforme
py -3 universal_prestige.py --city "Genève" --export-variants

# 7. Export 4K
py -3 universal_prestige.py --latlon 45.5017,73.5673 --export-4k

# 8. Mode silencieux
py -3 universal_prestige.py --city "Lyon" --no-intro-audio --mute-voice

# 9. Tous les profils caméra
py -3 universal_prestige.py --city "Nice" --camera-profile flyover_linear
py -3 universal_prestige.py --city "Nice" --camera-profile reveal_pullback
py -3 universal_prestige.py --city "Nice" --camera-profile dolly_in_slow
```

---

## 📦 DÉPENDANCES (requirements.txt)

```
requests          # HTTP client (OSM geocoding)
python-dotenv     # Gestion .env
moviepy>=2.0.0    # Rendu vidéo (FFmpeg wrapper)
numpy             # Calculs matriciels
opencv-python     # Traitement image
pillow            # Manipulation images (PNG, JPEG)
rich              # Console UI colorée
pydantic          # Validation config
pyttsx3           # TTS local (synthèse vocale)
geopy             # Géocodage OSM/Google
```

**Installation:**
```powershell
pip install -r requirements.txt
```

---

## 🔧 CONFIGURATION

### `.env` (Variables Environnement)
```env
OPENAI_API_KEY=sk-xxx              # Optionnel (futures features IA)
MAPS_PROVIDER=OSM                  # OSM (gratuit) ou GOOGLE (payant)
GOOGLE_MAPS_API_KEY=AIza-xxx       # Optionnel (fallback OSM)
AR_PROJECT_WATERMARK=Votre Marque  # Texte watermark
```

### `config/prestige.json` (Paramètres par défaut)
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

### `config/clients/{client}.json` (Config client)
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

---

## 🚀 ROADMAP

### ✅ v1.0.0 (ACTUEL)
- Pipeline complet fonctionnel
- Géocodage OSM/Google
- 4 profils caméra
- Export multi-plateforme
- TTS multilingue
- CLI interface

### 📋 v1.1.0 (Prévu)
- Satellite imagery (Google Earth, Mapbox)
- OSM Buildings (modèles 3D)
- LUT processing (color grading)
- Tracking POI automatique
- Geotag GPS dans MP4

### 📋 v1.2.0 (Future)
- IA génération scènes (Stable Diffusion)
- TTS cloud premium (ElevenLabs)
- Transitions personnalisées
- Timeline interactif web

### 📋 v2.0.0 (Vision)
- Moteur 3D réel (Blender API)
- Physique drone réaliste
- Conditions météo (nuages, pluie)
- Multi-caméra (plusieurs angles)
- Export VR 360°

---

**📍 VOUS ÊTES ICI → Prêt à lancer votre première vidéo !**

**Consultez:** `START_HERE.md` pour commencer maintenant.

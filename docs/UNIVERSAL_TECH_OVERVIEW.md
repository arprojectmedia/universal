# UNIVERSAL - Documentation Technique

## Vue d'ensemble

**UNIVERSAL** est une plateforme logicielle d'automatisation de contenu vidéo professionnel, conçue pour les entreprises souhaitant produire des contenus visuels de qualité cinématographique avec un minimum d'intervention manuelle.

### Informations générales

- **Nom du logiciel** : UNIVERSAL
- **Version** : 2.0 (2025)
- **Langage principal** : Python 3.x
- **Architecture** : Pipeline modulaire avec système de plugins
- **Plateforme** : Multiplateforme (Windows, macOS, Linux)

---

## Architecture du pipeline

UNIVERSAL repose sur une architecture modulaire en pipeline où chaque module peut être activé/désactivé selon le mode de prestation choisi.

### Pipeline principal (script.py)

```
┌─────────────────────────────────────────────────────────────┐
│                    UNIVERSAL PIPELINE                        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ├── Configuration client (setup)
                              │   ├── Informations client (nom, ville, langue)
                              │   ├── Choix mode : SUPÉRIEUR / PRESTIGE
                              │   ├── Seuil IA (MODE SUPÉRIEUR uniquement)
                              │   └── Adresse (MODE PRESTIGE pour drone virtuel)
                              │
                              ├── Traitement images
                              │   ├── Analyse qualité (score netteté/luminosité)
                              │   ├── Détection orientation (IA)
                              │   ├── Normalisation (redimensionnement, rotation)
                              │   ├── Enhancement IA (amélioration automatique)
                              │   └── Recadrage format réseaux sociaux
                              │
                              ├── Traitement vidéos
                              │   ├── Analyse qualité vidéo (résolution, durée)
                              │   ├── Analyse IA segments (luminosité, mouvement)
                              │   ├── Extraction meilleurs segments
                              │   └── Application effets (filtre, stabilisation)
                              │
                              ├── MODE SUPÉRIEUR (stories Instagram/TikTok)
                              │   ├── Musique IA adaptée au business
                              │   ├── Génération hooks IA (accroches)
                              │   ├── Génération hashtags IA
                              │   ├── Injection slogan client
                              │   └── Export format stories (9:16)
                              │
                              └── MODE PRESTIGE (drone virtuel 4K/8K)
                                  ├── Planification vol drone virtuel
                                  ├── Génération missions (JSON/texte)
                                  ├── Rendu 3D preview (DroneLike World Engine)
                                  ├── Génération vidéo IA (Vision AI)
                                  ├── Musique cinématique adaptée
                                  ├── Color grading cinéma (LUT)
                                  ├── Effets cinéma (DOF, motion blur, film grain)
                                  └── Export 4K/8K (H.265, ProRes)
```

### Modules principaux

#### 1. **Système multilingue (i18n_manager.py)**

- **Fonction** : Support de 4 langues (FR, EN, ZH, RU) pour l'interface utilisateur
- **Caractéristiques** :
  - Thread-safe singleton
  - Fallback automatique (FR par défaut)
  - Interpolation de variables
  - Persistance via .env (UNIVERSAL_LANG)
- **API** : `t(key, **kwargs)`, `set_language(lang)`, `get_language()`

#### 2. **IA Texte (text_ai.py + text_ai_integrator.py)**

- **Fonction** : Génération automatique de contenu textuel optimisé pour réseaux sociaux
- **Caractéristiques** :
  - Génération hooks (accroches) adaptées au business
  - Génération hashtags ciblés (évite les tags interdits par secteur)
  - Génération slogans personnalisés
  - Support MODE SUPÉRIEUR (stories) et MODE PRESTIGE (vidéos drone)
  - Intégration OpenAI GPT-4 avec fallback
- **API** : 
  - `generate_hooks(business_name, business_type, count=5)`
  - `generate_hashtags(business_type, theme, count=15)`
  - `generate_slogan(business_name, business_type)`
  - `inject_text_to_story(video_path, hook, hashtags)`
  - `inject_text_to_prestige(video_path, caption)`

#### 3. **IA Musique (music_ai.py)**

- **Fonction** : Sélection et application musicale adaptée au type d'établissement
- **Caractéristiques** :
  - Détection automatique du style d'établissement (palace, spa, gym, fast_food, etc.)
  - Bibliothèque de tags musicaux (elegant, zen, energetic, commercial, etc.)
  - Listes "avoid" spécifiques (palace évite rap, gym évite zen)
  - Support MODE SUPÉRIEUR (stories) et MODE PRESTIGE (vidéos drone)
  - Volume adaptatif selon contexte (0.65 stories, 0.55 vidéos longues)
  - Fade in/out automatique
  - Génération placeholder si bibliothèque manquante
- **API** :
  - `auto_apply_music_to_story(video_path, client_name, volume=0.65)`
  - `apply_music_to_prestige_video(video_path, client_name, mood="cinematic", volume=0.55)`
  - `detect_style_from_client(client_name, category)`
  - `select_music_tags(style)`

**Business supportés** :
- Palace/Hotel/Luxe : élégant, piano, jazz lounge
- Spa/Wellness : zen, ambient, relaxing
- Restaurant gastronomique : refined, elegant
- Fast-food/Commercial : upbeat, commercial, pop
- Salle de sport/Gym : energetic, workout, rock motivational
- Tattoo/Streetwear/Garage : rock, alternative, urban
- Coiffure/Boutique : modern soft, indie, trendy

#### 4. **Profils Client (client_profiles.py)**

- **Fonction** : Gestion des préférences clients persistantes
- **Caractéristiques** :
  - Stockage JSON (config/client_profiles.json)
  - Slogan personnalisé
  - Hooks favoris (merge avec génération IA)
  - Hashtags favoris (merge avec génération IA)
  - Préférences musicales (styles préférés/interdits, intensité)
  - Support multilingue (preferred_language: fr/en/zh/ru)
  - Modes hooks/hashtags : auto (100% IA), mix (IA + favoris), manual_only (favoris uniquement)
- **API** :
  - `load_client_profile(client_id)`
  - `save_client_profile(client_id, profile)`
  - `merge_hooks_with_profile(client_id, ai_hooks, max_hooks=3)`
  - `merge_hashtags_with_profile(client_id, ai_hashtags, max_tags=10)`
  - `inject_slogan_into_caption(caption, client_id)`

**Structure profil** :
```json
{
  "client_id": "palace_ritz_paris",
  "business_type": "palace",
  "slogan": "L'Excellence à la Française",
  "favorite_hooks": ["Le luxe intemporel", "Paris vue d'en haut"],
  "favorite_hashtags": ["#PalaceRitz", "#LuxeParis"],
  "hooks_mode": "mix",
  "hashtags_mode": "mix",
  "preferred_language": "fr",
  "music_preferences": {
    "preferred_styles": ["elegant", "piano", "jazz"],
    "forbidden_styles": ["rap", "techno"],
    "intensity": "soft"
  }
}
```

#### 5. **Secure AI Fortress (secure_ai_fortress.py)**

- **Fonction** : Sécurité et chiffrement des données sensibles
- **Caractéristiques** :
  - Chiffrement AES-256 pour données sensibles
  - Token client unique (SHA256)
  - Coffre-fort IA chiffré (AI Vault) pour slogans/hooks/configs
  - Mode strict (désactive logs personnels)
  - Protection clés API (masquage)
  - Intégration avec Privacy Manager
- **API** :
  - `encrypt_data_aes256(data)`
  - `decrypt_data_aes256(encrypted_data)`
  - `get_or_create_client_token()`
  - `save_to_vault(key, value, metadata={})`
  - `load_from_vault(key, default=None)`
  - `enable_strict_mode()`, `disable_strict_mode()`

#### 6. **Privacy Manager (privacy_manager.py)**

- **Fonction** : Gestion de la confidentialité et anonymisation
- **Caractéristiques** :
  - Anonymisation client_id (SHA256)
  - SafeLogger avec filtrage automatique (emails, phone, tokens)
  - Sanitize_dict (masque champs sensibles)
  - Journal d'audit des accès
  - Nettoyage logs OpenAI
  - Intégration mode strict
- **API** :
  - `anonymize_client_id(client_id)`
  - `sanitize_dict(data, fields=["email", "phone", "api_key"])`
  - `SafeLogger(module_name)` (remplace logging standard)
  - `clean_text(text)` (supprime données sensibles d'un texte)

#### 7. **Fortress-Privacy Bridge (fortress_privacy_bridge.py)**

- **Fonction** : Pont d'intégration entre Fortress et Privacy Manager
- **Caractéristiques** :
  - Synchronise strict_mode entre les deux systèmes
  - Combine anonymisation + chiffrement
  - Logs sécurisés (anonymise puis chiffre)
  - Préférences client chiffrées
  - Presets IA chiffrés
- **API** :
  - `get_bridge()` (singleton)
  - `encrypt_and_anonymize(client_id, encrypt=True)`
  - `secure_log_with_encryption(message, level="INFO")`
  - `secure_save_client_data(client_id, data)`
  - `secure_load_client_data(client_id)`

#### 8. **Performance Guard (performance_guard.py)**

- **Fonction** : Protection et optimisation automatique des pipelines
- **Caractéristiques** :
  - Analyse risques (RAM, résolution vidéo, durée)
  - Désactivation automatique modules risqués
  - Recommandations adaptatives
  - Rapport détaillé
- **API** :
  - `run_performance_guard(silent=False)`
  - `is_module_enabled(module_name)`
  - `cleanup_protection()`

#### 9. **Prestige Auto-Enable (prestige_auto_enable.py)**

- **Fonction** : Activation automatique des modules premium selon le mode
- **Caractéristiques** :
  - MODE PRESTIGE : active tous les modules premium (cinéma, 3D, world engine, vision AI, HDR, DOF, etc.)
  - MODE SUPÉRIEUR : désactive modules premium (pipeline allégé pour stories)
  - Protection contre crashes (désactive modules manquants)
  - Rapport activation/désactivation
- **API** :
  - `activate_prestige_mode(silent=False)`
  - `activate_superieur_mode(silent=False)`
  - `is_prestige_mode_active()`

#### 10. **Installation automatique (install_universal.py)**

- **Fonction** : Installation et vérification des dépendances
- **Caractéristiques** :
  - Vérifie Python >= 3.8
  - Détecte gestionnaire de paquets (pip/pip3)
  - Installe requirements.txt
  - Vérifie FFmpeg (obligatoire pour vidéos)
  - Validation imports (Pillow, OpenCV, MoviePy, etc.)
  - Tests post-installation
  - Rapport final avec recommandations

---

## Mode SUPÉRIEUR

### Objectif
Production automatisée de **stories Instagram/TikTok** (format 9:16) avec :
- Musique adaptée au business
- Hooks IA (accroches)
- Hashtags ciblés
- Slogan client

### Pipeline MODE SUPÉRIEUR

```python
# 1. Setup client
client_id = "fitness_club_premium"
client_name = "Fitness Park Premium"

# 2. Génération hooks IA
from text_ai import generate_hooks
ai_hooks = generate_hooks(client_name, business_type="salle_sport", count=5)

# 3. Merge hooks avec profil client (favoris)
from client_profiles import merge_hooks_with_profile
final_hooks = merge_hooks_with_profile(client_id, ai_hooks, max_hooks=3)

# 4. Génération hashtags IA
from text_ai import generate_hashtags
ai_tags = generate_hashtags(business_type="salle_sport", theme="fitness", count=20)

# 5. Merge hashtags avec profil client
from client_profiles import merge_hashtags_with_profile
final_tags = merge_hashtags_with_profile(client_id, ai_tags, max_tags=10)

# 6. Caption avec slogan
from client_profiles import inject_slogan_into_caption
caption = f"{final_hooks[0]}\n\n{' '.join(final_tags)}"
final_caption = inject_slogan_into_caption(caption, client_id)

# 7. Musique adaptée
from music_ai import auto_apply_music_to_story
success, output = auto_apply_music_to_story(
    video_path="story.mp4",
    client_name=client_name,
    volume=0.65,
    client_id=client_id
)

# 8. Injection texte dans vidéo
from text_ai_integrator import inject_text_to_story
final_video = inject_text_to_story(output, final_hooks[0], final_tags)

# 9. Export
# → story.mp4 prêt pour publication Instagram/TikTok
```

### Modules activés MODE SUPÉRIEUR
- ✅ IA Texte (hooks/hashtags/slogan)
- ✅ IA Musique (stories)
- ✅ Profils Client
- ✅ Secure AI Fortress
- ✅ Privacy Manager
- ✅ i18n Manager
- ❌ Modules premium désactivés (DroneLike 3D, World Engine, Vision AI, HDR, DOF, etc.)

---

## Mode PRESTIGE

### Objectif
Production de **vidéos drone virtuelles 4K/8K** de niveau cinématographique avec :
- Planification de vol drone virtuel
- Rendu 3D photoréaliste
- Effets cinéma (DOF, motion blur, film grain, HDR)
- Color grading professionnel (LUT)
- Musique cinématique adaptée
- Export haute résolution (4K/8K, H.265/ProRes)

### Pipeline MODE PRESTIGE

```python
# 1. Setup client PRESTIGE
client_id = "palace_ritz_demo"
adresse = "Place Vendôme, Paris, France"

# 2. Planification vol drone virtuel
from drone_virtual_engine import generer_mission_drone_virtuelle
mission = generer_mission_drone_virtuelle(
    adresse=adresse,
    duree=30,  # secondes
    type_mission="orbite",
    altitude_min=50,
    altitude_max=150
)

# 3. Export mission
from drone_virtual_engine import exporter_mission_json, exporter_mission_texte
exporter_mission_json(mission, "mission_ritz.json")
exporter_mission_texte(mission, "mission_ritz.txt")

# 4. Rendu 3D preview (World Engine)
from drone_world_engine import generate_3d_preview
preview_path = generate_3d_preview(
    lat=mission.lat,
    lon=mission.lon,
    altitude=mission.altitude_max,
    output_path="preview_ritz.png"
)

# 5. Génération vidéo IA (Vision AI)
from drone_vision_ai import generer_video_drone_ai
video_path = generer_video_drone_ai(
    mission=mission,
    output_path="drone_ritz_raw.mp4",
    resolution="4K"
)

# 6. Caption avec slogan
from client_profiles import inject_slogan_into_caption
caption = "Le Palace Ritz Paris vu du ciel."
final_caption = inject_slogan_into_caption(caption, client_id)

# 7. Musique cinématique
from music_ai import apply_music_to_prestige_video
success, output = apply_music_to_prestige_video(
    video_path=video_path,
    client_name="Palace Ritz Paris",
    mood="cinematic",
    volume=0.55,
    client_id=client_id
)

# 8. Effets cinéma (optionnel)
from cinematic_engine import CinematicEngine
engine = CinematicEngine()
engine.apply_lut(output, "lut_cinema.cube")
engine.apply_depth_of_field(output, strength=0.5)
engine.apply_motion_blur(output, strength=0.3)
engine.apply_film_grain(output, intensity=0.2)

# 9. Export 4K/8K
from video_export_4k import export_prestige_4k
final_path = export_prestige_4k(
    video_path=output,
    caption=final_caption,
    resolution="4K",
    codec="h265"
)

# → drone_ritz_4k.mp4 prêt pour diffusion cinéma
```

### Modules activés MODE PRESTIGE
- ✅ Tous les modules MODE SUPÉRIEUR
- ✅ DroneLike 3D Engine (drone_virtual_engine.py)
- ✅ DroneLike World Engine (drone_world_engine.py)
- ✅ DroneLike Vision AI (drone_vision_ai.py)
- ✅ Cinematic Engine (cinematic_engine.py)
- ✅ Cinema Rig (cinema_rig.py)
- ✅ Depth of Field (depth_of_field.py)
- ✅ Motion Blur (motion_blur.py)
- ✅ Film Grain (film_grain.py)
- ✅ HDR Weather (hdr_weather.py)
- ✅ Golden Hour (golden_hour.py)
- ✅ LUT Cinema (lut_cinema.py)
- ✅ MapTiles Renderer (maptiles_renderer.py)
- ✅ Video Export 4K/8K (export_8k_ai.py)

---

## Système multiclient

### Objectif
Gérer plusieurs clients simultanément avec isolation complète des données.

### Architecture

```
data_clients_secure/
├── client_a_palace_paris/
│   ├── exports/           # Vidéos/images exportées
│   ├── logs/              # Logs client (anonymisés si strict_mode)
│   └── preferences.json   # Préférences chiffrées (Fortress)
├── client_b_fitness_club/
│   ├── exports/
│   ├── logs/
│   └── preferences.json
└── shared/
    └── vault_encrypted.json  # Coffre-fort chiffré global (Fortress)
```

### API

```python
from privacy_config import get_client_root, get_client_exports_dir, get_client_logs_dir

# Obtenir dossiers client
client_root = get_client_root("palace_ritz")
exports_dir = get_client_exports_dir("palace_ritz")
logs_dir = get_client_logs_dir("palace_ritz")

# Sauvegarder données chiffrées
from fortress_privacy_bridge import secure_save_client_data, secure_load_client_data
data = {"preference": "elegant", "color": "gold"}
secure_save_client_data("palace_ritz", data)

# Charger données
loaded_data = secure_load_client_data("palace_ritz")
```

### Isolation

- **Dossiers séparés** : Chaque client a son dossier isolé
- **Chiffrement** : Toutes les données sensibles chiffrées (AES-256)
- **Anonymisation** : client_id anonymisé dans logs (SHA256)
- **Token unique** : Chaque client a un token unique (SHA256)
- **Vault chiffré** : Slogans/hooks/configs stockés chiffrés
- **Mode strict** : Désactive logs personnels si activé

---

## Points forts d'UNIVERSAL

### 1. Automatisation complète
- **Génération de contenu** : Hooks, hashtags, slogans générés automatiquement par IA
- **Sélection musicale** : Musique adaptée automatiquement au type de business
- **Traitement images/vidéos** : Analyse qualité, enhancement, recadrage automatiques
- **Export optimisé** : Formats réseaux sociaux (9:16, 1:1, 16:9) automatiques

### 2. Qualité cinématographique (MODE PRESTIGE)
- **Rendu 3D photoréaliste** : DroneLike World Engine avec mapTiles satellite
- **Effets cinéma** : DOF, motion blur, film grain, HDR
- **Color grading professionnel** : LUTs cinéma
- **Export haute résolution** : 4K/8K (H.265, ProRes)

### 3. Temps réel (MODE SUPÉRIEUR)
- **Pipeline allégé** : Désactivation automatique modules premium
- **Performance Guard** : Protection contre crashes
- **Stories rapides** : De la vidéo brute à la story publiable en minutes

### 4. Sécurité et confidentialité
- **Chiffrement AES-256** : Toutes données sensibles
- **Mode strict** : Désactive logs personnels
- **Anonymisation automatique** : client_id, emails, phones masqués
- **Coffre-fort IA chiffré** : Slogans, hooks, configs sécurisés
- **Bridge Fortress-Privacy** : Intégration complète sécurité

### 5. Multilingue
- **4 langues supportées** : FR, EN, ZH, RU
- **Interface traduite** : Tous prompts/messages système
- **Modules sécurité traduits** : Fortress, Privacy, Bridge
- **Fallback automatique** : FR si langue non supportée

### 6. Personnalisation client
- **Profils persistants** : Slogan, hooks favoris, hashtags favoris
- **Préférences musicales** : Styles préférés/interdits, intensité
- **Modes flexibles** : auto (100% IA), mix (IA + favoris), manual_only
- **Multilingue** : preferred_language par client

---

## Dépendances principales

### Core Processing
- **Pillow** (>=10.0.0) : Manipulation d'images (PIL)
- **opencv-python** (>=4.8.0) : Computer vision (cv2)
- **numpy** (>=1.24.0) : Calculs numériques
- **moviepy** (>=1.0.3) : Édition vidéo
- **FFmpeg** (système) : Encodage vidéo (obligatoire)

### IA & ML
- **mediapipe** (>=0.10.0) : Détection main, pose
- **openai** (>=1.0.0) : API GPT-4 (génération texte)

### Traduction & Langues
- **deep-translator** (>=1.11.0) : Google Translator
- **langdetect** (>=1.0.9) : Détection de langue

### Géolocalisation
- **geopy** (>=2.4.0) : Services de géocodage (MODE PRESTIGE)

### Audio
- **pydub** (>=0.25.1) : Manipulation audio
- **scipy** (>=1.11.0) : Traitement signal (spectrogrammes)

### Visualisation
- **matplotlib** (>=3.8.0) : Graphiques & visualisation 3D

### 3D Rendering (MODE PRESTIGE)
- **pyvista** (>=0.43.0) : Visualisation & rendu mesh 3D
- **vtk** (>=9.2.0) : Visualization Toolkit (dépendance PyVista)

### Configuration
- **python-dotenv** (>=1.0.0) : Support fichiers .env

---

## Structure dossiers

```
UNIVERSAL/
├── script.py                       # Pipeline principal
├── i18n_manager.py                 # Système multilingue
├── text_ai.py                      # IA génération texte
├── text_ai_integrator.py           # Intégration texte vidéo
├── music_ai.py                     # IA sélection musique
├── client_profiles.py              # Gestion profils clients
├── secure_ai_fortress.py           # Sécurité & chiffrement
├── privacy_manager.py              # Confidentialité & anonymisation
├── fortress_privacy_bridge.py      # Pont Fortress-Privacy
├── performance_guard.py            # Protection & optimisation
├── prestige_auto_enable.py         # Activation automatique modules
├── install_universal.py            # Installation automatique
├── drone_virtual_engine.py         # DroneLike 3D Engine (PRESTIGE)
├── drone_world_engine.py           # DroneLike World Engine (PRESTIGE)
├── drone_vision_ai.py              # DroneLike Vision AI (PRESTIGE)
├── cinematic_engine.py             # Effets cinéma (PRESTIGE)
├── cinema_rig.py                   # Cinema Camera Rig (PRESTIGE)
├── depth_of_field.py               # Depth of Field (PRESTIGE)
├── motion_blur.py                  # Motion Blur (PRESTIGE)
├── film_grain.py                   # Film Grain (PRESTIGE)
├── hdr_weather.py                  # HDR Weather (PRESTIGE)
├── golden_hour.py                  # Golden Hour (PRESTIGE)
├── lut_cinema.py                   # LUT Cinema (PRESTIGE)
├── maptiles_renderer.py            # MapTiles Renderer (PRESTIGE)
├── export_8k_ai.py                 # Export 4K/8K (PRESTIGE)
├── video_export_4k.py              # Export 4K (PRESTIGE)
│
├── languages/                      # Traductions i18n
│   ├── fr.json                     # Français (base)
│   ├── en.json                     # English
│   ├── zh.json                     # 中文
│   └── ru.json                     # Русский
│
├── config/                         # Configuration
│   ├── client_profiles.json        # Profils clients
│   └── privacy_config.json         # Config confidentialité
│
├── data_clients_secure/            # Données clients (chiffrées)
│   ├── client_a/
│   │   ├── exports/
│   │   ├── logs/
│   │   └── preferences.json
│   └── shared/
│       └── vault_encrypted.json
│
├── assets/                         # Assets (musiques, LUTs, etc.)
│   ├── music_ai/
│   │   ├── library/                # Bibliothèque musicale
│   │   └── music_tags.json         # Tags musicaux
│   └── luts/                       # LUTs cinéma
│
├── core/                           # Modules core
│   ├── performance_optimizer.py    # Optimisations performance
│   ├── quality_filter.py           # Filtre qualité images
│   └── ai_auto_enhance.py          # Enhancement IA images
│
├── universal/                      # Mode PRESTIGE avancé
│   ├── drone_live_vision/          # DroneLike Live Vision
│   ├── Prestige/                   # Modules Prestige Premium
│   └── prestige_intro.py           # Intro Prestige
│
├── docs/                           # Documentation
│   ├── UNIVERSAL_TECH_OVERVIEW.md  # Vue d'ensemble technique
│   ├── UNIVERSAL_INPI_ESOLEAU.md   # Document officiel INPI
│   └── UNIVERSAL_PITCH_INVESTISSEURS.md  # Pitch investisseurs
│
├── requirements.txt                # Dépendances Python
├── .env                            # Configuration environnement
└── README.md                       # Documentation principale
```

---

## Configuration (.env)

```env
# OpenAI API Key (obligatoire pour IA Texte)
OPENAI_API_KEY=sk-your-key-here

# Langue par défaut (fr, en, zh, ru)
UNIVERSAL_LANG=fr

# Mode strict (true/false)
PRIVACY_STRICT_MODE=false

# Modules activés (auto, manual)
MODULE_ACTIVATION_MODE=auto
```

---

## Tests et validation

### Tests unitaires

```bash
# Test système
python system_check.py

# Test MODE SUPÉRIEUR
python superieur_validator.py

# Test MODE PRESTIGE
python prestige_validator.py

# Test sécurité multilingue
python test_security_i18n.py

# Test profils clients
python client_profiles.py

# Test musique IA
python music_ai.py

# Test texte IA
python text_ai.py
```

### Tests d'intégration

```bash
# Test pipeline complet MODE SUPÉRIEUR
python demo_profils_client.py

# Test pipeline complet MODE PRESTIGE
python demo_prestige_vs_superieur.py

# Test drone virtuel
python demo_phase10a_integration.py

# Test world 3D
python demo_world3d_integration.py

# Test cinematic engine
python demo_cinema_rig.py
```

---

## Performance

### MODE SUPÉRIEUR (Stories)
- **Temps de traitement** : 30-60 secondes par story
- **Résolution** : 1080x1920 (9:16)
- **Modules** : Allégés (pas de 3D/4K)
- **RAM** : 2-4 GB
- **CPU** : Modéré

### MODE PRESTIGE (Vidéos drone 4K/8K)
- **Temps de traitement** : 2-5 minutes par vidéo 4K
- **Résolution** : 3840x2160 (4K) ou 7680x4320 (8K)
- **Modules** : Tous activés
- **RAM** : 8-16 GB
- **CPU** : Élevé
- **GPU** : Recommandé (PyVista, rendering 3D)

---

## Support et contact

- **Documentation complète** : Voir `/docs/`
- **Tests** : Voir section Tests et validation
- **Rapports bugs** : Voir logs dans `data_clients_secure/logs/`

---

**UNIVERSAL v2.0 - 2025**  
Logiciel d'automatisation de contenu vidéo professionnel  
Architecture modulaire - Pipeline intelligent - Sécurité AES-256

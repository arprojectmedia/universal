================================================================================
===== RÉCAPITULATIF UNIVERSAL — DATE : 20/11/2025 =====
================================================================================

Document officiel AR-Project  
Auteur : Équipe Technique AR-Project  
Version Universal : P7.8 (Production Ready)  
Dernière mise à jour : 20 novembre 2025

================================================================================


# 1. INTRODUCTION

## 1.1 Rôle d'Universal

**Universal** est le logiciel central développé par **AR-Project** pour automatiser et optimiser la production de contenus visuels professionnels destinés aux réseaux sociaux.

Universal transforme des photos et vidéos brutes en contenus optimisés, prêts à être publiés sur Instagram, TikTok, Facebook, YouTube, Pinterest, Snapchat, LinkedIn, Twitter/X, WhatsApp Business et Threads.

Il agit comme un **assistant de production intelligent** qui :
- Analyse automatiquement la qualité des médias
- Applique des retouches professionnelles pilotées par IA
- Optimise les formats selon chaque réseau social
- Génère du contenu éditorial (accroches, hashtags, réponses automatiques)
- Gère l'export multi-plateforme en un seul workflow


## 1.2 Objectifs du logiciel

**Objectif principal** : Réduire de 80% le temps de production tout en maintenant une qualité professionnelle constante.

**Objectifs spécifiques** :

1. **Automatisation intelligente**  
   - Détection automatique de l'orientation (portrait/paysage/carré)
   - Analyse qualité (flou, luminosité, contraste)
   - Retouches IA adaptatives selon le contenu
   - Optimisation des couleurs par réseau social

2. **Qualité professionnelle**  
   - Correction automatique des défauts (bruit, netteté, exposition)
   - Application de styles cinématiques (LUT, DOF, motion blur)
   - Respect des standards techniques de chaque plateforme
   - Validation humaine finale sur preview

3. **Productivité maximale**  
   - Traitement batch de centaines de fichiers
   - Export asynchrone (non-bloquant)
   - Cache intelligent (évite les traitements redondants)
   - Workflow complet en moins de 5 minutes

4. **Flexibilité**  
   - Support de 10 réseaux sociaux
   - 15+ formats différents (post, story, reel, carrousel, etc.)
   - 7 profils clients préconfigurés (resto, esthétique, bâtiment, etc.)
   - Modes Supérieur (léger) et Prestige (complet avec drone virtuel)


## 1.3 Vision AR-Project : IA + Humain = Architecture Digitale

**Philosophie** : L'intelligence artificielle ne remplace pas l'humain, elle l'assiste.

Universal incarne cette vision en 3 principes :

### Principe 1 : L'IA analyse et propose
- Détection automatique des problèmes techniques
- Recommandations d'amélioration basées sur deep learning
- Optimisation des paramètres selon le contexte

**Mais** : L'humain valide les résultats via preview collages avant publication.

### Principe 2 : L'automatisation libère du temps créatif
- Les tâches répétitives (redimensionnement, correction couleur, export) sont automatisées
- Le créateur se concentre sur la stratégie éditoriale et la relation client
- Gain de temps réinvesti dans la création de valeur

### Principe 3 : La technologie s'adapte au métier, pas l'inverse
- Profils clients préconçus (restaurateur, esthéticienne, artisan, etc.)
- Vocabulaire métier, pas jargon technique
- Workflow intuitif : "Je choisis mon réseau, mes formats, je lance"

**Résultat** : Universal est un **partenaire digital intelligent** qui augmente les capacités humaines sans les remplacer.

---

**Architecture Digitale AR-Project** :
```
[Humain : Stratégie + Créativité + Validation]
                    ↕
[Universal : Analyse IA + Automatisation + Optimisation]
                    ↕
[Clients finaux : Contenus professionnels constants]
```

Cette approche garantit :
- **Efficacité** : Traitement rapide et précis
- **Qualité** : Standards professionnels maintenus
- **Contrôle** : Décision finale humaine
- **Évolutivité** : IA s'améliore avec les retours terrain


## 1.4 Public cible

**Utilisateurs primaires** :
- Community managers professionnels
- Agences de communication digitale
- Freelances en gestion de réseaux sociaux
- Entreprises avec équipe marketing interne

**Clients finaux** :
- Restaurateurs, hôteliers
- Instituts de beauté, coiffeurs
- Artisans du bâtiment
- Commerces locaux (boulangerie, boucherie, fleuriste, etc.)
- Professionnels libéraux (avocats, architectes, consultants)
- Structures de loisirs (salles de sport, centres de bien-être)


## 1.5 Avantages compétitifs

1. **Système multi-clients intégré**  
   Un seul outil pour gérer 50+ clients différents avec profils personnalisés

2. **IA contextuelle**  
   Adaptation automatique selon le secteur d'activité (resto ≠ esthétique ≠ BTP)

3. **Système de licences P7.x avancé**  
   - Gestion multi-appareils
   - Migration PC-to-PC sécurisée
   - Statuts dynamiques (ACTIVE/SUSPENDED/BLOCKED)

4. **Mode Prestige unique**  
   - Drone virtuel 3D avec moteur physique
   - Effets cinématiques professionnels (Golden Hour, HDR Weather, DOF)
   - Export 4K/8K optimisé

5. **Performance V4**  
   - Cache intelligent (500 entrées)
   - Multi-threading OpenCV (4 threads)
   - Sauvegarde asynchrone non-bloquante
   - Analyse qualité 5.5x plus rapide

================================================================================
FIN SECTION 1 - INTRODUCTION
================================================================================


# 2. ARCHITECTURE GLOBALE

## 2.1 Structure générale du système

Universal est construit sur une **architecture modulaire en phases** permettant une évolution progressive et une maintenance simplifiée.

### Architecture en couches :

```
┌─────────────────────────────────────────────────────────────┐
│                     SCRIPT.PY (Point d'entrée)              │
│                    Orchestrateur principal                   │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              SYSTÈME DE LICENCES P7.x (Core)                │
│   license_manager.py | device_manager.py | migration        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   MOTEURS DE TRAITEMENT                      │
│  • Performance Optimizer V4 (cache + multi-threading)        │
│  • Quality Analyzer (détection flou, luminosité)            │
│  • Image Processor (redimensionnement, corrections)         │
│  • Video Processor (découpage, optimisation)                │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    MODULES IA & PREMIUM                      │
│  Vision AI | Text AI | Cinematic Engine | Drone Virtual     │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   EXPORT MULTI-PLATEFORMES                   │
│  Instagram | TikTok | Facebook | YouTube | LinkedIn | ...   │
└─────────────────────────────────────────────────────────────┘
```


## 2.2 Phases de développement (Historique)

### **Phase P7.1 à P7.5** : Fondations du système de licences
- Création du système de licences multi-appareils
- Structure de base : `License`, `Device`, `LicenseStore`
- Limite d'appareils configurables (max_devices)
- Persistance JSON dans `core/licenses_store.json`

### **Phase P7.6** : Gestion des statuts de licence
- Introduction des statuts dynamiques : ACTIVE, SUSPENDED, BLOCKED, DELETED
- Module `license_status_manager.py`
- Fonctions : `suspend_license()`, `block_license()`, `delete_license()`, `reactivate_license()`
- Sécurité : opérations bloquées sur licences non-ACTIVE

### **Phase P7.7** : Migration PC-to-PC sécurisée
- Système de codes de migration : `MIG-XXXX-XXXX`
- Module `migration_manager.py`
- Workflow : génération code → validation → exécution migration
- Sécurité : codes à usage unique, expiration 24h
- Ancien appareil → REVOKED, nouveau → ACTIVE

### **Phase P7.8** : Interface client intégrée (ACTUEL)
- Menu [D] "Gérer mes appareils" dans script.py
- Interface `manage_devices_client.py`
- Actions : lister appareils, révoquer, migrer, afficher code
- Tests complets (4/4 pass) : `verify_p7_8_devices_flow.py`
- Démo interactive : `demo_phase_p7_8.py`
- Vérification installation : `check_p7_8_installation.py` (29/29 checks)

### **Phases P8 à P11** : Modules avancés
- **P8** : World Renderer 3D interactif
- **P9** : Optimisations performance V4
- **P10** : Map Tiles & textures réalistes
- **P10A** : Premium OpenMapTiles integration
- **P11** : Cinematic Engine complet


## 2.3 Modules principaux (CORE)

### 2.3.1 Système de licences (P7.x)
**Fichiers** :
- `core/license_manager.py` : Gestion licences (création, activation, validation)
- `core/device_manager.py` : Gestion appareils (ajout, révocation, liste)
- `core/migration_manager.py` : Migration PC-to-PC (codes, validation, exécution)
- `core/license_status_manager.py` : Gestion statuts (suspend, block, delete, reactivate)
- `manage_devices_client.py` : Interface client menu [D]
- `license_admin.py` : Menu administrateur (création licences, stats)

**Statut** : ✅ Production Ready (P7.8 complet)

### 2.3.2 Performance Optimizer V4
**Fonctionnalités** :
- Cache intelligent 500 entrées (LRU)
- Cache JSON (profils + config)
- OpenCV multi-threading (4 threads)
- Détection rotation rapide (4x plus rapide)
- Analyse qualité rapide (5.5x plus rapide)
- Sauvegarde asynchrone non-bloquante
- Conversions PIL ↔ CV2 optimisées
- Regex pré-compilées
- Création batch de dossiers
- Traitement parallèle disponible

**Fichier** : `performance_optimizer.py`  
**Statut** : ✅ Actif

### 2.3.3 Quality Analyzer
**Analyses** :
- Détection de flou (variance Laplacian)
- Mesure luminosité (histogramme)
- Mesure contraste (écart-type)
- Détection surexposition/sous-exposition
- Score qualité global (0-100)
- Seuil configurable (défaut: 70)

**Intégré dans** : `script.py` (lignes ~2500-2800)  
**Statut** : ✅ Actif

### 2.3.4 Image Processor
**Traitements** :
- Détection orientation (horizon, balance, EXIF, uncertain)
- Redimensionnement intelligent (préservation ratio)
- Correction couleurs par IA
- Balance des blancs automatique
- Ajustement luminosité/contraste/saturation
- Suppression bruit (cv2.fastNlMeansDenoisingColored)
- Flou arrière-plan (bokeh effect)
- Accentuation adaptative (netteté)
- Export asynchrone qualité 95

**Intégré dans** : `script.py` (lignes ~2800-3500)  
**Statut** : ✅ Actif

### 2.3.5 Video Processor
**Traitements** :
- Découpage intelligent en segments
- Optimisation compression
- Stabilisation (si gyro disponible)
- Metadata injection
- Export multi-formats

**Intégré dans** : `script.py` (lignes ~3500-3800)  
**Statut** : ✅ Actif


## 2.4 Modules optionnels (Premium/Prestige)

### Mode SUPÉRIEUR (Standard+)
**Modules actifs** :
- Performance Optimizer V4
- Quality Analyzer
- Image/Video Processor standard
- Text AI (hooks, hashtags, réponses)
- Profils clients
- Export multi-réseaux

**Modules désactivés** :
- Drone Virtual Engine
- Cinema Rig
- LUT Cinema
- Depth of Field
- Motion Blur
- Golden Hour
- HDR Weather
- Night Mode
- Gyro Stabilization
- Music AI
- Map Tiles Renderer
- Film Grain

**Caractéristiques** :
- Pipeline allégé
- Traitement rapide
- RAM optimisée (~2 GB)
- CPU modéré
- Parfait pour production quotidienne

### Mode PRESTIGE (Premium Complet)
**Tous les modules actifs** :
- Drone Virtual Engine 3D
- World Engine 3D (physique réaliste)
- Vision AI avancée
- Cinema Rig (travelling, zoom, panoramique)
- LUT Cinema (color grading professionnel)
- Depth of Field (bokeh cinématique)
- Motion Blur (effet mouvement)
- Golden Hour (simulation lumière dorée)
- HDR Weather (effets atmosphériques)
- Night Mode (optimisation nocturne)
- Gyro Stabilization (stabilisation gyroscopique)
- Music AI (génération musique adaptative)
- Film Grain (texture argentique)
- Map Tiles Renderer Premium (OpenMapTiles)
- Export 4K/8K optimisé

**Caractéristiques** :
- Pipeline complet
- Qualité cinématique
- RAM élevée (~8 GB)
- GPU recommandé
- Parfait pour projets premium


## 2.5 Dépendances système

### Librairies Python (requirements.txt)
**Essentielles** :
- `Pillow >= 10.0.0` : Traitement d'images
- `opencv-python >= 4.8.0` : Vision par ordinateur
- `numpy >= 1.24.0` : Calculs matriciels
- `moviepy >= 1.0.3` : Traitement vidéo

**IA & ML** :
- `openai >= 1.0.0` : API OpenAI (GPT-4, DALL-E)
- `torch >= 2.0.0` : Deep Learning (optionnel)
- `transformers >= 4.30.0` : Modèles NLP (optionnel)

**Utilitaires** :
- `python-dotenv >= 1.0.0` : Variables d'environnement
- `cryptography >= 41.0.0` : Chiffrement AES-256
- `requests >= 2.31.0` : API calls

**Premium (Prestige)** :
- `pyvista >= 0.42.0` : Rendu 3D drone
- `vtk >= 9.2.0` : Visualisation 3D
- `srtm.py >= 0.3.4` : Données élévation terrain
- `ffmpeg-python >= 0.2.0` : Export vidéo 4K/8K

### Outils externes
- **FFmpeg** : Encodage vidéo H.264/H.265
- **OpenCV** : Détection features, stabilisation
- **CUDA** (optionnel) : Accélération GPU


## 2.6 Configuration système

### Fichiers de configuration

**1. `.env`** (racine projet)
```env
OPENAI_API_KEY=sk-proj-...
UNIVERSAL_DEV_MODE=1
LANGUAGE=fr
CLIENT_CITY=thonon
```

**2. `IA/config_IA.json`**
Configuration OpenAI :
- Modèle GPT (gpt-4, gpt-3.5-turbo)
- Température (créativité)
- Max tokens
- API endpoint

**3. `core/licenses_store.json`**
Base de données licences :
- Clés de licence
- Statuts (ACTIVE/SUSPENDED/BLOCKED/DELETED)
- Appareils activés
- Codes migration
- Dates création/expiration

**4. `ism_profiles.json`**
Profils clients avec blocs 16-42 :
- Hooks & Hashtags (bloc 18)
- Retouches photo/vidéo (bloc 19)
- Réponses automatisées (bloc 20)
- Notifications & Alertes (bloc 21)
- Rapports automatisés (bloc 22)
- Gestion multicanal (bloc 23)
- Archives & Historique (bloc 25)

**5. `profiles.json`**
Profils métiers :
- restoPro, esthetiquePro, batimentPro
- metiersBouchePro, commercantsPro
- transportPro, loisirsPro


## 2.7 Arborescence projet

```
PyCharmMiscProject/
│
├── script.py                      # Point d'entrée principal
├── license_admin.py               # Menu admin licences
├── manage_devices_client.py       # Interface gestion appareils [D]
│
├── core/                          # Modules système P7.x
│   ├── license_manager.py         # Gestion licences
│   ├── device_manager.py          # Gestion appareils
│   ├── migration_manager.py       # Migration PC-to-PC
│   ├── license_status_manager.py  # Statuts licences
│   └── licenses_store.json        # Base données licences
│
├── IA/                            # Configuration IA
│   └── config_IA.json
│
├── demo_*.py                      # Scripts de démonstration
├── verify_*.py                    # Scripts de tests
├── check_*.py                     # Scripts de vérification
│
├── cinema_rig.py                  # Module Cinema Rig
├── cinematic_engine.py            # Moteur cinématique
├── drone_virtual_engine.py        # Drone virtuel 3D
├── drone_world_engine.py          # World Engine 3D
├── drone_vision_ai.py             # Vision AI drone
├── golden_hour.py                 # Effet Golden Hour
├── hdr_weather.py                 # HDR Weather
├── depth_of_field.py              # Depth of Field
├── film_grain.py                  # Film Grain
│
├── ism_profiles.json              # Profils ISM (blocs 16-42)
├── profiles.json                  # Profils métiers
├── client_profiles.py             # Gestion profils clients
│
├── .env                           # Variables d'environnement
├── requirements.txt               # Dépendances Python
│
└── GUIDE_*.md                     # Documentation utilisateur
```

================================================================================
FIN SECTION 2 - ARCHITECTURE GLOBALE
================================================================================

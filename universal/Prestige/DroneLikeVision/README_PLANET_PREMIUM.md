# PlanetEngine PREMIUM - Documentation

## Vue d'ensemble

Le **PlanetEngine PREMIUM** est un moteur planétaire 3D haute qualité pour le Mode Prestige DroneLike Vision. Il supporte trois backends de rendu avec fallback automatique :

1. **CesiumJS** (meilleure qualité) - 3D Tiles + terrain HD
2. **MapTiler** (bon compromis) - 3D + terrain vectoriel
3. **MapLibre GL** (fallback gratuit) - OSM + extrusion bâtiments

## Architecture

```
PlanetEngine.py          # Serveur FastAPI + géocodage + cache
WebGlobe.html            # Interface web (canvas plein écran)
WebGlobeController.js    # Contrôleur 3D (Cesium/MapTiler/MapLibre)
```

## Installation

### 1. Dépendances Python

```bash
pip install fastapi uvicorn geopy python-dotenv
# Optionnel pour screenshots:
pip install playwright
playwright install chromium
```

### 2. Configuration `.env`

Créez un fichier `.env` dans `Universal/Prestige/DroneLikeVision/`:

```bash
# Feature flags
DRONELIKE_ENABLED=true

# Providers (optionnel - fallback MapLibre si absent)
CESIUM_TOKEN=votre_token_cesium       # https://ion.cesium.com/
MAPTILER_KEY=votre_cle_maptiler      # https://cloud.maptiler.com/

# Cache
TILE_CACHE_DIR=Universal/Prestige/DroneLikeVision/.tilecache
```

## Usage

### 1. Démarrage rapide (Python)

```python
from Prestige.DroneLikeVision.PlanetEngine import PlanetEngine

# Initialiser
engine = PlanetEngine()

# Vérifier le provider
health = engine.health()
print(f"Provider: {health['provider']}")  # "cesium", "maptiler" ou "maplibre"

# Géocoder une adresse
coords = engine.geocode("Geneva, Switzerland")
# → (46.2018, 6.1466)

# Définir la caméra
engine.set_view(
    lat=46.2044,
    lon=6.1432,
    alt_m=50000,      # Altitude en mètres
    heading=45,       # Azimuth (0-360°)
    pitch=-60,        # Inclinaison (-90=nadir, 0=horizon)
    fov=70            # Champ de vision
)

# Ajouter une trajectoire
keyframes = [
    {"t": 0.0, "lat": 46.2, "lon": 6.1, "alt": 500000, "heading": 0, "pitch": -90, "fov": 70},
    {"t": 5.0, "lat": 46.2, "lon": 6.1, "alt": 50, "heading": 45, "pitch": -45, "fov": 90}
]
engine.add_path(keyframes)

# Démarrer le serveur HTTP
engine.start_local_server(port=8765, auto_open=True)
```

### 2. Serveur HTTP (FastAPI)

Le serveur démarre automatiquement avec `start_local_server()`.

**URL**: `http://localhost:8765`

#### Endpoints API

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/` | GET | Serve WebGlobe.html (interface 3D) |
| `/health` | GET | Status, provider, attribution |
| `/set_camera` | POST | Définir position caméra |
| `/add_path` | POST | Ajouter trajectoire keyframes |
| `/draw_at_t` | POST | Interpoler caméra au temps t |
| `/render_frame` | GET | Screenshot PNG (Playwright) |

#### Exemples cURL

```bash
# Health check
curl http://localhost:8765/health

# Set camera
curl -X POST http://localhost:8765/set_camera \
  -H "Content-Type: application/json" \
  -d '{"lat":46.2,"lon":6.1,"alt":50000,"heading":45,"pitch":-60}'

# Add path
curl -X POST http://localhost:8765/add_path \
  -H "Content-Type: application/json" \
  -d '{"keyframes":[{"t":0,"lat":46.2,"lon":6.1,"alt":500000,"heading":0,"pitch":-90}]}'

# Interpolate at t=2.5s
curl -X POST http://localhost:8765/draw_at_t \
  -H "Content-Type: application/json" \
  -d '{"t":2.5}'
```

### 3. Interface Web (WebGlobe.html)

Ouvrez `http://localhost:8765` dans votre navigateur.

**Contrôles:**
- **Toggle HUD** : Afficher/masquer les informations caméra
- **Reset Camera** : Retour position par défaut (Geneva)
- **Capture Frame** : Télécharger screenshot PNG

**HUD (Heads-Up Display):**
- LAT/LON : Position géographique
- ALT : Altitude en mètres
- HEADING : Azimuth (0-360°)
- PITCH : Inclinaison (-90 à 90°)
- FPS : Frames par seconde

## Providers

### 1. CesiumJS (PREMIUM)

**Requis**: Token Cesium Ion dans `.env`

```bash
CESIUM_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Features:**
- ✅ Terrain HD (Cesium World Terrain)
- ✅ 3D Tiles Buildings
- ✅ Imagery haute résolution
- ✅ Support 4K/60fps

**Obtenir un token**: https://ion.cesium.com/

### 2. MapTiler (Qualité moyenne)

**Requis**: API Key MapTiler dans `.env`

```bash
MAPTILER_KEY=abc123xyz...
```

**Features:**
- ✅ Terrain vectoriel
- ✅ Bâtiments 3D
- ✅ Tiles optimisés
- ✅ Support HD

**Obtenir une clé**: https://cloud.maptiler.com/

### 3. MapLibre GL (Fallback gratuit)

**Requis**: Rien (OSM tiles gratuits)

**Features:**
- ✅ OSM tiles
- ✅ Extrusion bâtiments (height approximée)
- ✅ Sky/atmosphere shader
- ✅ Attribution légale

**Source**: OpenStreetMap Contributors

## Fonctionnalités

### Geocoding avec cache

```python
# Premier appel : API Nominatim (rate limited 1 req/sec)
coords = engine.geocode("Paris, France")

# Deuxième appel : cache (instantané)
coords = engine.geocode("Paris, France")  # ✓ Cache hit
```

**Features:**
- Rate limiting automatique (1 req/sec Nominatim)
- Cache TTL 24h
- Retries automatiques (3 tentatives)

### Camera interpolation

```python
# Ajouter keyframes
keyframes = [
    {"t": 0.0, "lat": 46.2, "lon": 6.1, "alt": 500000, ...},
    {"t": 5.0, "lat": 46.2, "lon": 6.1, "alt": 50, ...}
]
engine.add_path(keyframes)

# Interpoler au temps t
camera_at_t = engine._interpolate_camera(2.5)
# → Position interpolée linéairement
```

### Cache local tiles

Le cache est géré automatiquement dans `TILE_CACHE_DIR`.

```python
# Vérifier la taille
cache_size = engine.tile_cache.get_size_mb()

# Purge LRU si > 500 MB
if cache_size > 500:
    engine.tile_cache.purge_lru(400)  # Réduire à 400 MB

# Vider complètement
engine.tile_cache.clear()
```

## Tests

### Smoke tests

```bash
cd Universal/Prestige/DroneLikeVision/tests
python test_smoke.py
```

**Tests:**
- ✅ Import PlanetEngine
- ✅ Provider detection
- ✅ Geocoding
- ✅ Camera control
- ✅ Path keyframes

### Demo serveur

```bash
cd Universal/Prestige/DroneLikeVision
python demo_planet_premium.py
```

**Features testées:**
- Geocoding (3 villes)
- Camera control
- Path interpolation
- Serveur HTTP
- API REST

## Performance

### Résolution par défaut

- **Preview**: 1280x720 @ 30fps
- **Final**: 4K (3840x2160) @ 60fps

### LOD adaptatif

Le WebGlobeController ajuste automatiquement la qualité selon le FPS:

- FPS < 40 → Réduction quality
- FPS > 55 → Augmentation quality
- Target: 60 FPS stable

### Throttling intelligent

Si le rendu headless (Playwright) est trop lent:

1. Baisser `renderScale` temporairement
2. Générer frame à résolution réduite
3. Ré-échantillonner à la résolution cible

## Légalité & Attribution

**IMPORTANT**: Respecter les licences des providers.

### Attribution requise

Tous les providers nécessitent une attribution visible:

- **OSM**: `© OpenStreetMap contributors`
- **MapTiler**: `© MapTiler, © OpenStreetMap contributors`
- **Cesium**: `Cesium ion, OSM Contributors`

L'attribution est affichée automatiquement dans WebGlobe.html (bas à droite).

### Interdictions

❌ **AUCUN asset Google** (Google Maps, Google Earth, etc.)  
❌ Pas de scraping tiles sans autorisation  
❌ Respecter rate limits (Nominatim: 1 req/sec)

## API Référence

### PlanetEngine

#### `__init__()`

Initialise le moteur.

#### `choose_provider() -> ProviderInfo`

Détecte le meilleur provider disponible.

**Returns:**
```python
{
    "provider": "cesium",  # ou "maptiler", "maplibre"
    "reason": "CESIUM_TOKEN détecté...",
    "has_elevation": True,
    "has_buildings": True,
    "has_3d_tiles": True,
    "attribution": "Cesium ion, OSM Contributors"
}
```

#### `geocode(address: str) -> Tuple[float, float]`

Géocode une adresse via Nominatim.

**Args:**
- `address`: Adresse textuelle

**Returns:**
- `(latitude, longitude)` ou `None`

#### `set_view(lat, lon, alt_m, heading, pitch, fov)`

Définit la position caméra.

**Args:**
- `lat`: Latitude (-90 à 90)
- `lon`: Longitude (-180 à 180)
- `alt_m`: Altitude en mètres
- `heading`: Azimuth (0-360°)
- `pitch`: Inclinaison (-90 à 90°)
- `fov`: Champ de vision (10-120°)

#### `add_path(keyframes: List[Dict])`

Ajoute une trajectoire.

**Format keyframe:**
```python
{
    "t": 0.0,         # Temps (secondes)
    "lat": 46.2,
    "lon": 6.1,
    "alt": 500000,
    "heading": 0,
    "pitch": -90,
    "fov": 70
}
```

#### `start_local_server(port=8765, auto_open=False)`

Démarre le serveur FastAPI.

**Args:**
- `port`: Port d'écoute
- `auto_open`: Ouvre le navigateur automatiquement

#### `health() -> Dict`

Retourne le status du système.

## Dépannage

### Provider "maplibre" au lieu de "cesium"

**Cause**: Token Cesium manquant ou invalide.

**Solution**:
1. Vérifier `.env` → `CESIUM_TOKEN=...`
2. Obtenir un token: https://ion.cesium.com/
3. Redémarrer le serveur

### Geocoding trop lent

**Cause**: Rate limiting Nominatim (1 req/sec).

**Solution**:
- Utiliser le cache (2e appel instantané)
- Batch geocoding avec délais

### Cache > 500 MB

**Cause**: Tiles accumulés.

**Solution**:
```python
engine.tile_cache.purge_lru(400)  # Purge automatique
```

### FPS < 30

**Cause**: Résolution trop élevée ou GPU faible.

**Solution**:
1. Baisser résolution (1280x720)
2. Désactiver 3D buildings
3. Utiliser provider "maplibre"

## Exemples avancés

### Trajectoire satellite → drone

```python
keyframes = [
    # Départ: vue satellite (500 km)
    {"t": 0.0, "lat": 46.2, "lon": 6.1, "alt": 500000, "heading": 0, "pitch": -90, "fov": 60},
    
    # Descente (100 km)
    {"t": 3.0, "lat": 46.2, "lon": 6.1, "alt": 100000, "heading": 30, "pitch": -75, "fov": 70},
    
    # Approche (1 km)
    {"t": 7.0, "lat": 46.2, "lon": 6.1, "alt": 1000, "heading": 45, "pitch": -60, "fov": 80},
    
    # Vue drone (50 m)
    {"t": 10.0, "lat": 46.2, "lon": 6.1, "alt": 50, "heading": 90, "pitch": -30, "fov": 90}
]

engine.add_path(keyframes)
```

### Rendu frame par frame

```python
import requests

# Ajouter path
requests.post("http://localhost:8765/add_path", json={
    "keyframes": keyframes
})

# Générer 300 frames (10s @ 30fps)
for i in range(300):
    t = i / 30.0
    
    # Interpoler caméra
    response = requests.post("http://localhost:8765/draw_at_t", json={"t": t})
    camera = response.json()["camera"]
    
    # TODO: Screenshot via Playwright
    print(f"Frame {i}: alt={camera['alt']:.0f}m")
```

## Changelog

### v1.0.0 (2025-11-07)

- ✨ Support hiérarchique Cesium/MapTiler/MapLibre
- ✨ Geocoding Nominatim avec cache + retries
- ✨ Serveur FastAPI avec API REST
- ✨ WebGlobe.html + WebGlobeController.js
- ✨ Camera interpolation linéaire
- ✨ Cache local tiles (LRU purge)
- ✨ Attribution légale obligatoire
- ✨ LOD adaptatif (60 FPS target)
- 📝 Documentation complète
- ✅ Tests smoke passing

## Licence

Respecter les licences des providers:
- **OSM**: ODbL 1.0
- **MapTiler**: Commercial (nécessite API key)
- **Cesium**: Apache 2.0 + Commercial ion

## Support

- Documentation: `README_PLANET_PREMIUM.md`
- Demo: `demo_planet_premium.py`
- Tests: `tests/test_smoke.py`
- Issues: Créer un ticket GitHub

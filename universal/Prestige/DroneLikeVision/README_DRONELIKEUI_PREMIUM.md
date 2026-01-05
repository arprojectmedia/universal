# DroneLikeUI PREMIUM

**Interface Cockpit Professionnel pour DroneLike Vision**

Interface utilisateur graphique complète avec panneau cockpit, mini-carte 3D live, gestion presets, et intégration systèmes PREMIUM.

---

## 🎯 Features PREMIUM

### 1. **Panneau Cockpit** 🎮
Interface de contrôle professionnel type cockpit drone:

**Camera Controls:**
- **Altitude** (10-200m): Hauteur caméra
- **Vitesse** (0.5-20 m/s): Vitesse déplacement
- **FOV** (30-120°): Field of view
- **Exposition** (-3 à +3 EV): Compensation exposition
- **Shutter/Blur** (0-1): Intensité motion blur
- **ISO** (100-3200): Sensibilité simulée

**Color Styles:**
- **Neutral**: Rendu naturel standard
- **Film**: Look cinématique (IA Coloriste filmic curves)
- **Vivid**: Couleurs saturées vibrantes
- **Golden Hour**: Tons chauds golden hour

**Trajectory Presets:**
- **Orbit**: Rotation révélatrice autour sujet
- **Dolly**: Translation linéaire smooth
- **Crane**: Mouvement grue (crane down/up)
- **Follow-Target**: Suivi cible avec tracking

**Action Buttons:**
- **👁️ Preview 5s**: Génère aperçu rapide 5 secondes
- **🎬 Export Cinéma 4K/60**: Export final 4K@60fps ProRes/HEVC

---

### 2. **Mini-Map 3D Live** 🗺️
Carte 3D temps réel avec:
- **Position camera**: Marqueur rouge triangle
- **Direction**: Flèche jaune indiquant cap
- **Heading indicator**: Compas 0-360°
- **Pitch indicator**: Inclinaison -90 à +90°
- **Altitude display**: Hauteur temps réel
- **Trajectoire preview**: Ligne cyan path futur

**Modes:**
- **Matplotlib 3D** (si disponible): Carte 3D complète interactive
- **Canvas 2D** (fallback): Carte simplifiée 2D vue dessus

---

### 3. **Provider Credits** ©️
Affichage crédits provider en bas à droite:
- **Cesium**: © Cesium Ion
- **MapTiler**: © MapTiler © OpenStreetMap
- **OSM**: © OpenStreetMap contributors
- **MapLibre**: © MapLibre © OpenStreetMap

**Auto-update** quand provider change dans sélecteur.

---

### 4. **Preset Management** 💾
Système sauvegarde/chargement configuration:

**Fichiers JSON** auto-timestampés:
```json
{
  "project_name": "geneva_skyline",
  "timestamp": "20241107_145230",
  "datetime": "2024-11-07T14:52:30",
  "parameters": {
    "altitude": 120.0,
    "speed": 8.0,
    "fov": 75.0,
    "exposure": 0.5,
    "shutter_blur": 0.7,
    "iso": 800,
    "color_style": "Film",
    "trajectory_preset": "Orbit",
    "location": "Geneva, Switzerland",
    "provider": "cesium"
  }
}
```

**Fonctions:**
- **💾 Save Preset**: Sauvegarde config actuelle (auto timestamp)
- **📂 Load Preset**: Charge config depuis fichier
- **🔄 Reset**: Restaure paramètres par défaut

**Organisation:** `/presets/{project_name}_{timestamp}.json`

---

### 5. **Integration PREMIUM** ✨
Connexion systèmes PREMIUM:
- **DroneLikePREMIUM**: `run_plan()` API
- **IA Coloriste**: Color styles (Neutral/Film/Vivid/Golden Hour)
- **IA Réalisateur**: Trajectory presets (Orbit/Dolly/Crane/Follow)
- **PlanetEngine**: Provider selection (Cesium/MapTiler/OSM/MapLibre)
- **Exporter**: ProRes/HEVC export 4K@60

---

## 📦 Installation

### Prérequis
```bash
# Core dependencies (inclus dans requirements.txt)
tkinter  # Usually included with Python

# Optional (enhanced mini-map 3D)
pip install matplotlib

# PREMIUM Systems (pour fonctionnalités complètes)
- DroneLikeCore PREMIUM
- PlanetEngine PREMIUM
- Renderer PREMIUM
- Exporter PREMIUM
```

### Vérification
```python
import DroneLikeUI

# Check features
print(f"Matplotlib 3D: {DroneLikeUI.MATPLOTLIB_AVAILABLE}")
print(f"DroneLikeCore: {DroneLikeUI.DRONELIKE_CORE_AVAILABLE}")
print(f"PlanetEngine: {DroneLikeUI.PLANET_ENGINE_AVAILABLE}")
```

---

## 🚀 Quick Start

### Lancement Interface

```python
from DroneLikeUI import DroneLikeInterface

# Create interface
ui = DroneLikeInterface()

# Run (blocking - opens window)
ui.run()
```

**Ou depuis terminal:**
```bash
cd universal/Prestige/DroneLikeVision
python DroneLikeUI.py
```

### Usage Basique

1. **Configurer Cockpit:**
   - Ajuster sliders (altitude, vitesse, FOV, etc.)
   - Sélectionner color style (Film, Vivid, etc.)
   - Choisir trajectory preset (Orbit, Dolly, etc.)

2. **Tester Preview:**
   - Cliquer **👁️ Preview 5s**
   - Vérifier mini-map update
   - Valider paramètres

3. **Sauvegarder Preset:**
   - Modifier project name (défaut: "default")
   - Cliquer **💾 Save Preset**
   - Fichier créé: `presets/{project}_{timestamp}.json`

4. **Exporter Final:**
   - Cliquer **🎬 Export Cinéma 4K/60**
   - Choisir .mov (ProRes) ou .mp4 (HEVC)
   - Confirmer export

---

## 📖 API Reference

### Class: `CockpitPanel`

Panneau contrôle cockpit avec sliders, styles, presets.

#### `__init__(parent, on_preview_callback=None, on_export_callback=None)`

**Args:**
- `parent`: Parent tkinter widget
- `on_preview_callback`: Function(params: Dict) appelée sur Preview click
- `on_export_callback`: Function(params: Dict) appelée sur Export click

#### `get_parameters() -> Dict[str, Any]`

Retourne tous paramètres cockpit.

**Returns:**
```python
{
    'altitude': 80.0,           # meters
    'speed': 5.0,               # m/s
    'fov': 90.0,                # degrees
    'exposure': 0.0,            # EV
    'shutter_blur': 0.5,        # 0-1
    'iso': 400,                 # 100-3200
    'color_style': 'Neutral',   # Neutral/Film/Vivid/Golden Hour
    'trajectory_preset': 'Orbit' # Orbit/Dolly/Crane/Follow-Target
}
```

#### `set_parameters(params: Dict)`

Applique paramètres depuis dict.

**Exemple:**
```python
cockpit = CockpitPanel(root)

# Get params
params = cockpit.get_parameters()

# Modify
params['altitude'] = 120.0
params['color_style'] = 'Film'

# Apply
cockpit.set_parameters(params)
```

---

### Class: `MiniMap3D`

Mini-carte 3D live avec indicateurs navigation.

#### `__init__(parent, width=300, height=250)`

**Args:**
- `parent`: Parent widget
- `width`: Largeur canvas (pixels)
- `height`: Hauteur canvas (pixels)

#### `update_camera(pos: tuple, heading: float, pitch: float)`

Update position et orientation caméra.

**Args:**
- `pos`: (x, y, altitude) position 3D
- `heading`: Cap 0-360° (0=Nord, 90=Est)
- `pitch`: Inclinaison -90 à +90° (0=horizontal)

**Exemple:**
```python
mini_map = MiniMap3D(root, width=400, height=300)

# Update position
mini_map.update_camera(
    pos=(50, 30, 80),  # x=50m, y=30m, alt=80m
    heading=45,         # Nord-Est
    pitch=-15           # 15° vers le bas
)
```

---

### Class: `ProviderCredits`

Widget crédits provider.

#### `set_provider(provider: str)`

Update crédits selon provider.

**Providers supportés:**
- `'osm'` → © OpenStreetMap contributors
- `'maptiler'` → © MapTiler © OpenStreetMap
- `'cesium'` → © Cesium Ion
- `'maplibre'` → © MapLibre © OpenStreetMap

**Exemple:**
```python
credits = ProviderCredits(root)

credits.set_provider('cesium')
# Display: "© Cesium Ion"
```

---

### Class: `PresetManager`

Gestionnaire presets JSON.

#### `__init__(preset_dir: str = "./presets")`

**Args:**
- `preset_dir`: Répertoire stockage presets

#### `save_preset(params: Dict, project_name: str = "default") -> str`

Sauvegarde preset avec timestamp automatique.

**Returns:** Path fichier créé

**Exemple:**
```python
manager = PresetManager(preset_dir="./my_presets")

params = {
    'altitude': 100.0,
    'speed': 10.0,
    'color_style': 'Film',
    'trajectory_preset': 'Orbit'
}

filepath = manager.save_preset(params, project_name="geneva_skyline")
# Returns: "./my_presets/geneva_skyline_20241107_145230.json"
```

#### `load_preset(filepath: str) -> Dict`

Charge preset depuis JSON.

**Returns:** Dict parameters

**Exemple:**
```python
params = manager.load_preset("./presets/geneva_skyline_20241107_145230.json")
print(params['altitude'])  # 100.0
```

#### `list_presets(project_name: str = None) -> list`

Liste presets disponibles.

**Args:**
- `project_name`: Filtrer par projet (optionnel)

**Returns:** Liste paths fichiers (triés décroissant timestamp)

**Exemple:**
```python
# All presets
all_presets = manager.list_presets()

# Filter by project
geneva_presets = manager.list_presets(project_name="geneva_skyline")
```

---

### Class: `DroneLikeInterface`

Interface principale PREMIUM.

#### `__init__()`

Initialize interface.

**Attributes:**
- `cockpit_panel`: Instance CockpitPanel
- `mini_map`: Instance MiniMap3D
- `provider_credits`: Instance ProviderCredits
- `preset_manager`: Instance PresetManager
- `status_var`: tk.StringVar status bar

#### `create_window()`

Crée fenêtre Tkinter avec layout complet.

**Layout:**
```
┌─────────────────────────────────────────────────────────┐
│  ✈️ DRONELIKE VISION PREMIUM         Project: [geneva] │
├─────────────────┬───────────────────────────────────────┤
│                 │                                       │
│  🎮 COCKPIT     │   🗺️ Mini-Map 3D Live                │
│                 │                                       │
│  📹 Controls    │   [3D visualization]                  │
│  Altitude ▓▓▓▓  │                                       │
│  Speed   ▓▓░░░  │   Heading: 45°    Pitch: -15°        │
│  FOV     ▓▓▓░░  │   Alt: 80m                           │
│  ...            │                                       │
│                 │   ℹ️ Information                      │
│  🎨 Color Style │   Provider: [Cesium ▼]               │
│  ◉ Neutral      │   Location: Geneva, Switzerland       │
│  ○ Film         │                                       │
│  ○ Vivid        │                                       │
│  ○ Golden Hour  │                                       │
│                 │                                       │
│  ✈️ Trajectory  │                                       │
│  ◉ Orbit        │                                       │
│  ○ Dolly        │                                       │
│  ○ Crane        │                                       │
│  ○ Follow       │                                       │
│                 │                                       │
│  [👁️ Preview]   │                                       │
│  [🎬 Export]    │                                       │
│                 │                                       │
│  [💾 Save]      │                                       │
│  [📂 Load]      │                                       │
│  [🔄 Reset]     │                                       │
│                 │                                       │
├─────────────────┴───────────────────────────────────────┤
│ Status: Ready - DroneLike Vision PREMIUM   © Cesium Ion│
└─────────────────────────────────────────────────────────┘
```

#### `run()`

Lance interface (blocking).

**Exemple:**
```python
ui = DroneLikeInterface()
ui.run()  # Blocks until window closed
```

#### `close()`

Ferme interface programmatically.

---

## 🎨 Color Styles - Détails

### Neutral
**Description:** Rendu naturel standard sans traitement

**Paramètres IA Coloriste:**
- Courbe: Linéaire (pas de filmic curve)
- White balance: Auto minimal
- Saturation: 100% originale

**Usage:** Documentaire, réalisme maximal

---

### Film
**Description:** Look cinématique professionnel

**Paramètres IA Coloriste:**
- Courbe: ACES filmic S-curve (strength 0.6)
- White balance: Auto correction
- Saturation: Protection peau/ciel (85%/92%)
- Tone mapping: Toe lift + shoulder rolloff

**Usage:** Productions cinématiques, narrative content

---

### Vivid
**Description:** Couleurs saturées vibrantes

**Paramètres IA Coloriste:**
- Courbe: Standard + saturation boost
- Saturation: +20% global (sauf peau)
- Contrast: +10%

**Usage:** Marketing, réseaux sociaux, impact visuel

---

### Golden Hour
**Description:** Tons chauds lumière golden hour

**Paramètres IA Coloriste:**
- Courbe: Filmic avec warm shift
- White balance: +500K température couleur
- Saturation: Boost orange/jaune +15%
- Shadows: Lift légèrement pour aérer

**Usage:** Golden hour shooting, ambiance romantique/nostalgique

---

## ✈️ Trajectory Presets - Détails

### Orbit
**Movement:** Rotation autour point central

**Paramètres IA Réalisateur:**
- Type: Circular path avec descent progressif
- Radius: 100m initial
- Altitude: Start → -50% (descent)
- Yaw: 0° → 360° (rotation complète)
- Duration: 10-15s optimal

**Usage:** Révéler architecture, monuments, sujets centrés

**Keyframes Example:**
```python
[
    {'time': 0.0,  'pos': (0, -100, 100), 'rotation': (-10, 0, 0)},
    {'time': 5.0,  'pos': (100, 0, 80),   'rotation': (-15, 90, 0)},
    {'time': 10.0, 'pos': (0, 100, 60),   'rotation': (-20, 180, 0)},
    {'time': 15.0, 'pos': (-100, 0, 50),  'rotation': (-25, 270, 0)}
]
```

---

### Dolly
**Movement:** Translation linéaire smooth

**Paramètres IA Réalisateur:**
- Type: Linear path
- Direction: Configurable (forward/lateral/backward)
- Altitude: Constant ou slight variation
- Yaw: Constant (look ahead)
- Duration: 5-10s optimal

**Usage:** Suivi linéaire, establishing shots, parallax

**Keyframes Example:**
```python
[
    {'time': 0.0, 'pos': (-100, 0, 80), 'rotation': (-15, 0, 0)},
    {'time': 5.0, 'pos': (0, 0, 75),    'rotation': (-15, 0, 0)},
    {'time': 10.0, 'pos': (100, 0, 70), 'rotation': (-15, 0, 0)}
]
```

---

### Crane
**Movement:** Grue verticale (up/down)

**Paramètres IA Réalisateur:**
- Type: Vertical translation + pitch change
- Altitude: Start high → end low (crane down) ou inverse
- Pitch: Increase avec descent (regard vers sujet)
- Yaw: Slight pan optionnel
- Duration: 8-12s optimal

**Usage:** Approche dramatique, reveal vertical, port/waterfront

**Keyframes Example:**
```python
[
    {'time': 0.0,  'pos': (0, -50, 120), 'rotation': (-20, 0, 0)},
    {'time': 4.0,  'pos': (20, -30, 80), 'rotation': (-30, 10, 0)},
    {'time': 8.0,  'pos': (40, -10, 40), 'rotation': (-40, 15, 0)},
    {'time': 12.0, 'pos': (50, 0, 20),   'rotation': (-50, 20, 0)}
]
```

---

### Follow-Target
**Movement:** Suivi cible avec tracking

**Paramètres IA Réalisateur:**
- Type: Curved path suivant target
- Distance: Constant offset depuis cible
- Look-at: Toujours orienté vers target
- Altitude: Adaptive selon terrain
- Duration: Variable selon distance

**Usage:** Suivi véhicule, personne, objet en mouvement

**Keyframes Example:**
```python
# Target path
target_path = [(0, 0), (50, 30), (100, 50), (150, 80)]

# Camera follows at offset
[
    {'time': 0.0, 'pos': (-20, -20, 60), 'rotation': look_at(target_path[0])},
    {'time': 3.0, 'pos': (30, 10, 55),   'rotation': look_at(target_path[1])},
    {'time': 6.0, 'pos': (80, 30, 50),   'rotation': look_at(target_path[2])},
    {'time': 9.0, 'pos': (130, 60, 55),  'rotation': look_at(target_path[3])}
]
```

---

## 🗺️ Mini-Map 3D - Modes

### Mode Matplotlib (Recommandé)

**Activation:** Auto si `matplotlib` installé

**Features:**
- Vue 3D interactive (rotation, zoom)
- Axe X, Y, Z avec labels
- Trajectoire preview (ligne cyan)
- Direction arrow (flèche jaune)
- Camera marker (triangle rouge)
- Grid 3D

**Installation:**
```bash
pip install matplotlib
```

**Performance:** ~30 fps update (suffisant pour UI)

---

### Mode Canvas (Fallback)

**Activation:** Auto si matplotlib non disponible

**Features:**
- Vue 2D dessus (top-down)
- Direction arrow
- Camera triangle indicator
- Grid 2D
- Text labels (Heading, Pitch, Alt)

**Performance:** ~60 fps update (léger)

**Limitations:** Pas de perspective 3D

---

## 💾 Preset Management - Workflow

### Workflow Typique

```python
from DroneLikeUI import DroneLikeInterface, PresetManager

# 1. Create interface
ui = DroneLikeInterface()

# 2. Configure manually (via UI sliders)
# ...user adjusts altitude, speed, style, etc...

# 3. Save preset
# Click "💾 Save Preset" button
# → Creates: ./presets/geneva_skyline_20241107_145230.json

# 4. Later: Load preset
# Click "📂 Load Preset"
# → Select ./presets/geneva_skyline_20241107_145230.json
# → All parameters restored

# 5. Export with preset
# Click "🎬 Export Cinéma 4K/60"
# → Uses loaded/current parameters
```

### Programmatic Usage

```python
manager = PresetManager(preset_dir="./my_project/presets")

# Save
params = {
    'altitude': 150.0,
    'speed': 12.0,
    'fov': 60.0,
    'exposure': 0.5,
    'shutter_blur': 0.8,
    'iso': 1600,
    'color_style': 'Golden Hour',
    'trajectory_preset': 'Orbit',
    'location': 'Mont Blanc, France',
    'provider': 'cesium'
}

preset_file = manager.save_preset(params, project_name="montblanc_sunset")
print(f"Saved: {preset_file}")

# Load
loaded = manager.load_preset(preset_file)
print(f"Loaded altitude: {loaded['altitude']}m")

# List all
all_presets = manager.list_presets()
print(f"Total presets: {len(all_presets)}")

# List project-specific
montblanc_presets = manager.list_presets(project_name="montblanc_sunset")
print(f"Mont Blanc presets: {len(montblanc_presets)}")
```

---

## 🔧 Integration PREMIUM Systems

### Preview 5s → DroneLikePREMIUM

**Flow:**
```python
# 1. User clicks "👁️ Preview 5s"
params = cockpit_panel.get_parameters()

# 2. Create plan
plan = {
    'location': {
        'lat': 46.2044,
        'lon': 6.1432,
        'name': ui.location_var.get()
    },
    'duration': 5.0,
    'trajectory': None,  # Auto via IA Réalisateur
    'datetime': datetime.now()
}

# 3. Run preview
premium = DroneLikePREMIUM()
result = premium.run_plan(
    plan=plan,
    preview=True,         # 720p@30
    export_codec='h264'   # Quick codec
)

# 4. Update mini-map
ui.mini_map.update_camera(
    pos=result['trajectory'][0]['position'],
    heading=result['trajectory'][0]['rotation'][1],
    pitch=result['trajectory'][0]['rotation'][0]
)
```

---

### Export Cinéma 4K/60 → Full Pipeline

**Flow:**
```python
# 1. User clicks "🎬 Export Cinéma 4K/60"
params = cockpit_panel.get_parameters()

# 2. Create full plan
plan = {
    'location': {...},
    'duration': 10.0,
    'trajectory': None,  # Auto via trajectory_preset
    'datetime': datetime.now()
}

# 3. Map trajectory preset → IA Réalisateur
trajectory_map = {
    'Orbit': 'skyline',
    'Dolly': 'parc',
    'Crane': 'port',
    'Follow-Target': 'default'
}

location_type = trajectory_map[params['trajectory_preset']]

# 4. Run full export
premium = DroneLikePREMIUM()
result = premium.run_plan(
    plan=plan,
    preview=False,         # Skip preview
    export_codec='prores'  # Cinema quality
)

# 5. Apply color style via IA Coloriste
# Handled internally in DroneLikePREMIUM based on params['color_style']
```

---

### Color Style → IA Coloriste

**Mapping:**
```python
color_style_map = {
    'Neutral': {
        'filmic_strength': 0.0,
        'saturation_boost': 0.0,
        'white_balance': False
    },
    'Film': {
        'filmic_strength': 0.6,
        'saturation_protection': True,
        'white_balance': True
    },
    'Vivid': {
        'filmic_strength': 0.3,
        'saturation_boost': 0.2,
        'contrast_boost': 0.1
    },
    'Golden Hour': {
        'filmic_strength': 0.5,
        'temperature_shift': +500,  # Kelvin
        'saturation_boost_orange': 0.15
    }
}

# Apply in IA Coloriste
coloriste = IAColoriste()
style_params = color_style_map[params['color_style']]

for frame in frames:
    graded = coloriste.grade(frame, **style_params)
```

---

## 🧪 Tests & Validation

### Test Interface Standalone

```python
from DroneLikeUI import DroneLikeInterface

def test_ui():
    ui = DroneLikeInterface()
    ui.create_window()
    
    # Verify components
    assert ui.cockpit_panel is not None
    assert ui.mini_map is not None
    assert ui.provider_credits is not None
    assert ui.status_var is not None
    
    print("✓ UI components created")
    
    # Get default params
    params = ui.cockpit_panel.get_parameters()
    assert params['altitude'] == 80.0
    assert params['color_style'] == 'Neutral'
    
    print("✓ Default parameters correct")
    
    # ui.run()  # Uncomment to open window

test_ui()
```

### Test Cockpit Panel

```python
from DroneLikeUI import CockpitPanel
import tkinter as tk

def test_cockpit():
    root = tk.Tk()
    
    preview_called = False
    export_called = False
    
    def on_preview(params):
        nonlocal preview_called
        preview_called = True
        print(f"Preview: {params}")
    
    def on_export(params):
        nonlocal export_called
        export_called = True
        print(f"Export: {params}")
    
    cockpit = CockpitPanel(root, on_preview, on_export)
    cockpit.pack()
    
    # Get parameters
    params = cockpit.get_parameters()
    assert 'altitude' in params
    
    # Set parameters
    cockpit.set_parameters({
        'altitude': 150.0,
        'color_style': 'Film',
        'trajectory_preset': 'Orbit'
    })
    
    new_params = cockpit.get_parameters()
    assert new_params['altitude'] == 150.0
    assert new_params['color_style'] == 'Film'
    
    print("✓ Cockpit panel functional")
    
    # root.mainloop()  # Uncomment to test UI

test_cockpit()
```

### Test Mini-Map

```python
from DroneLikeUI import MiniMap3D
import tkinter as tk

def test_minimap():
    root = tk.Tk()
    
    mini_map = MiniMap3D(root, width=400, height=300)
    mini_map.pack()
    
    # Update camera
    mini_map.update_camera(
        pos=(50, 30, 120),
        heading=45,
        pitch=-20
    )
    
    print("✓ Mini-map updated")
    
    # root.mainloop()  # Uncomment to visualize

test_minimap()
```

### Test Preset Manager

```python
from DroneLikeUI import PresetManager
import tempfile
from pathlib import Path

def test_presets():
    with tempfile.TemporaryDirectory() as tmpdir:
        manager = PresetManager(preset_dir=tmpdir)
        
        # Save
        params = {
            'altitude': 100.0,
            'color_style': 'Film',
            'trajectory_preset': 'Orbit'
        }
        
        filepath = manager.save_preset(params, project_name="test")
        assert Path(filepath).exists()
        print(f"✓ Saved: {filepath}")
        
        # Load
        loaded = manager.load_preset(filepath)
        assert loaded['altitude'] == 100.0
        assert loaded['color_style'] == 'Film'
        print("✓ Loaded successfully")
        
        # List
        presets = manager.list_presets()
        assert len(presets) == 1
        print(f"✓ Listed {len(presets)} presets")

test_presets()
```

---

## 🚨 Troubleshooting

### Problème: matplotlib 3D map not showing

**Erreur:**
```
[WARNING] matplotlib not available - mini-map will be simplified
```

**Solution:**
```bash
pip install matplotlib
```

**Vérification:**
```python
import DroneLikeUI
print(f"Matplotlib: {DroneLikeUI.MATPLOTLIB_AVAILABLE}")
```

---

### Problème: DroneLikeCore import error

**Erreur:**
```
[WARNING] DroneLikeCore not available
```

**Solution:**
Vérifier structure fichiers:
```
universal/Prestige/DroneLikeVision/
├── DroneLikeCore.py
├── DroneLikeUI.py
└── __init__.py (optionnel)
```

Ou ajuster imports:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from DroneLikeCore import DroneLikePREMIUM
```

---

### Problème: Preset save permission denied

**Erreur:**
```
PermissionError: [Errno 13] Permission denied: './presets/...'
```

**Solution:**
Créer répertoire avec permissions:
```python
from pathlib import Path

preset_dir = Path("./presets")
preset_dir.mkdir(parents=True, exist_ok=True)

# Ou spécifier répertoire user
import os
preset_dir = Path(os.path.expanduser("~/DroneLike/presets"))
preset_dir.mkdir(parents=True, exist_ok=True)

manager = PresetManager(preset_dir=str(preset_dir))
```

---

### Problème: UI freeze during export

**Symptôme:** Interface freeze pendant export long

**Solution:**
Threading pour operations longues:
```python
import threading

def export_threaded(params):
    def _export():
        # Long operation
        premium = DroneLikePREMIUM()
        result = premium.run_plan(...)
        
        # Update UI (thread-safe)
        ui.root.after(0, lambda: ui.status_var.set("Export complete"))
    
    thread = threading.Thread(target=_export, daemon=True)
    thread.start()

# Use in callback
cockpit = CockpitPanel(root, on_export=export_threaded)
```

---

### Problème: Mini-map not updating

**Symptôme:** Position camera ne change pas sur mini-map

**Solution:**
Forcer refresh:
```python
mini_map.update_camera(pos, heading, pitch)

# Force canvas redraw
if hasattr(mini_map, 'canvas'):
    if hasattr(mini_map.canvas, 'draw'):
        mini_map.canvas.draw()  # matplotlib
    else:
        mini_map.canvas.update_idletasks()  # tkinter canvas
```

---

## 📚 Ressources

### Documentation Liée

- **DroneLikeCore PREMIUM**: `README_DRONELIKECORE_PREMIUM.md`
- **PlanetEngine PREMIUM**: `README_PLANET_PREMIUM.md`
- **Renderer PREMIUM**: `README_RENDERER_PREMIUM.md`
- **Exporter PREMIUM**: `README_EXPORTER_PREMIUM.md`

### Exemples

**Fichiers exemple:**
- `DroneLikeUI.py`: Code source complet
- `presets/`: Exemples presets JSON

### Community

- Issues: Signaler bugs UI
- Features: Demander nouvelles fonctionnalités interface

---

## 📝 Changelog

### v1.0.0 - PREMIUM UI (2024-11-07)

**NEW Features:**
- ✅ **Panneau Cockpit**: 6 sliders camera + 4 color styles + 4 trajectory presets
- ✅ **Mini-Map 3D Live**: Matplotlib 3D ou Canvas 2D fallback
- ✅ **Provider Credits**: Auto-update display (OSM/MapTiler/Cesium/MapLibre)
- ✅ **Preset Management**: Save/Load/Reset JSON avec auto-timestamp
- ✅ **Action Buttons**: Preview 5s + Export Cinéma 4K/60
- ✅ **Dark Theme**: Interface sombre professionnelle
- ✅ **Status Bar**: Feedback temps réel operations

**Integration:**
- ✅ DroneLikePREMIUM `run_plan()` API
- ✅ IA Coloriste color styles mapping
- ✅ IA Réalisateur trajectory presets
- ✅ PlanetEngine provider selection

**Components:**
- ✅ `CockpitPanel`: 250+ lignes
- ✅ `MiniMap3D`: 150+ lignes
- ✅ `ProviderCredits`: 40+ lignes
- ✅ `PresetManager`: 80+ lignes
- ✅ `DroneLikeInterface`: 300+ lignes

**Total:** 900+ lignes code UI PREMIUM

---

## 🎓 Conclusion

**DroneLikeUI PREMIUM** fournit interface cockpit professionnelle complète pour DroneLike Vision.

**Features clés:**
1. **Cockpit complet** → Contrôle précis tous paramètres camera
2. **Mini-map 3D live** → Visualisation temps réel navigation
3. **Provider credits** → Conformité licensing
4. **Preset management** → Workflow répétable, archivage configurations
5. **Integration PREMIUM** → Accès direct IA Coloriste, IA Réalisateur, Export

**Résultat:** Interface utilisateur niveau professionnel pour production vidéo cinématique drone.

✨ **DroneLike Vision PREMIUM UI - Professional Cockpit Interface** ✨

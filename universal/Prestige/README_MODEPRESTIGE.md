# Mode Prestige - Drone-Like Vision

## Vue d'ensemble

Le **Mode Prestige** est un système de contrôle centralisé pour les fonctionnalités avancées de DroneLive Vision. Il permet d'activer/désactiver des sous-systèmes via des feature flags.

## Architecture

```
Prestige/
├── ModePrestige.py          # Panneau de contrôle principal
├── __init__.py              # Exports publics
└── DroneLikeVision/         # Sous-système DroneLike Vision
    ├── DroneLikeCore.py     # Moteur principal + DroneLikeVirtual
    ├── PlanetEngine.py      # Transitions satellite→drone
    ├── Renderer.py          # Rendu de vues satellites
    └── Exporter.py          # Export vidéo
```

## Feature Flags

| Flag | Défaut | Description |
|------|--------|-------------|
| `DRONELIKE_ENABLED` | `True` | Active le sous-système DroneLike Vision |
| `SATELLITE_ENABLED` | `True` | Active les transitions satellite→drone |
| `INTRO_ENABLED` | `True` | Active l'intro cinématique |
| `WATERMARK_ENABLED` | `False` | Active le watermark client |

## Usage

### 1. Activation basique

```python
from Prestige import create_prestige_mode

# Activation avec paramètres par défaut
prestige = create_prestige_mode()

# Vérifier le statut
status = prestige.get_status()
print(status)
# {'dronelike_available': True, 'dronelike_enabled': True, 'dronelike_active': True, ...}
```

### 2. Configuration personnalisée

```python
from Prestige import create_prestige_mode

# Désactiver DroneLike Vision
prestige = create_prestige_mode({
    "DRONELIKE_ENABLED": False,
    "SATELLITE_ENABLED": True,
    "INTRO_ENABLED": True
})
```

### 3. Activation manuelle (feature flag)

```python
from Prestige import ModePrestige

prestige = ModePrestige()

# Activer conditionnellement selon les settings
if prestige.settings.get("DRONELIKE_ENABLED", True):
    prestige.activate_drone_like_vision()
```

### 4. Variables d'environnement

Les feature flags peuvent être contrôlés via variables d'environnement :

```powershell
# Windows PowerShell
$env:DRONELIKE_ENABLED = "true"
& python your_script.py

# Linux/macOS
export DRONELIKE_ENABLED=true
python your_script.py
```

### 5. Intégration dans le pipeline principal

```python
# Dans universal_prestige.py ou votre script principal
from Prestige import create_prestige_mode

def main():
    # Initialiser Mode Prestige
    prestige = create_prestige_mode()
    
    # Le sous-système DroneLike Vision est automatiquement activé
    # si DRONELIKE_ENABLED=True (défaut)
    
    # Vérifier qu'il est actif
    if prestige.get_status()['dronelike_active']:
        print("✓ DroneLike Vision prêt")
    
    # ... reste du pipeline ...
```

## API Référence

### `ModePrestige`

Panneau de contrôle principal pour les fonctionnalités Prestige.

#### Méthodes

- **`__init__(settings: PrestigeSettings = None)`**
  - Initialise le mode Prestige
  - Active automatiquement les sous-systèmes selon les feature flags

- **`activate_drone_like_vision() -> bool`**
  - Active manuellement le sous-système DroneLike Vision
  - Retourne `True` si succès, `False` sinon

- **`deactivate_drone_like_vision() -> bool`**
  - Désactive le sous-système DroneLike Vision
  - Retourne `True` si succès, `False` sinon

- **`get_status() -> Dict`**
  - Retourne le statut de tous les sous-systèmes
  - Exemple:
    ```python
    {
        'dronelike_available': True,
        'dronelike_enabled': True,
        'dronelike_active': True,
        'satellite_enabled': True,
        'intro_enabled': True,
        'watermark_enabled': False
    }
    ```

### `PrestigeSettings`

Gestionnaire de configuration avec priorité : env vars > settings_dict > defaults.

#### Méthodes

- **`get(key: str, default=None)`**
  - Récupère une valeur de configuration
  - Cherche dans : variables d'environnement → dict → défauts

- **`set(key: str, value)`**
  - Définit une valeur de configuration

- **`update(settings_dict: Dict)`**
  - Met à jour plusieurs paramètres d'un coup

### `DroneLikeVirtual`

Interface simplifiée pour activation du système DroneLike Vision.

#### Méthodes

- **`start()`**
  - Active le système
  - Affiche un message de confirmation

- **`stop()`**
  - Désactive le système
  - Réinitialise le moteur

- **`is_active() -> bool`**
  - Retourne `True` si le système est actif

## Exemples complets

### Exemple 1 : Test standalone

```python
from Prestige import create_prestige_mode

prestige = create_prestige_mode()
status = prestige.get_status()

if status['dronelike_active']:
    print("✓ DroneLike Vision opérationnel")
else:
    print("✗ DroneLike Vision inactif")
```

### Exemple 2 : Activation conditionnelle

```python
from Prestige import ModePrestige, PrestigeSettings

# Configuration depuis fichier JSON ou dict
config = {
    "DRONELIKE_ENABLED": True,
    "SATELLITE_ENABLED": False,
    "INTRO_ENABLED": True
}

settings = PrestigeSettings(config)
prestige = ModePrestige(settings)

# Activation manuelle si besoin
if not prestige.get_status()['dronelike_active']:
    prestige.activate_drone_like_vision()
```

### Exemple 3 : Désactivation temporaire

```python
from Prestige import create_prestige_mode

prestige = create_prestige_mode()

# Désactiver temporairement
prestige.deactivate_drone_like_vision()

# Faire quelque chose...

# Réactiver
prestige.activate_drone_like_vision()
```

## Tests

Exécuter les tests :

```powershell
# Test du panneau de contrôle
cd C:\Users\alexa\PyCharmMiscProject\universal\Prestige
& C:\Users\alexa\PyCharmMiscProject\.venv\Scripts\python.exe ModePrestige.py

# Test du sous-système DroneLikeVision
cd C:\Users\alexa\PyCharmMiscProject\universal\Prestige\DroneLikeVision\tests
& C:\Users\alexa\PyCharmMiscProject\.venv\Scripts\python.exe test_smoke.py
```

## Résultat des tests

```
============================================================
  MODE PRESTIGE - Test d'activation
============================================================

[Test 1] Activation avec paramètres par défaut:
[ModePrestige] Initialisation...
[DroneLike Vision] Activation du système...
[DroneLike Vision] ✓ Système activé (1920x1080)
Status: {'dronelike_available': True, 'dronelike_enabled': True, 'dronelike_active': True, ...}

[Test 2] DroneLike Vision désactivé:
[ModePrestige] Initialisation...
Status: {'dronelike_available': True, 'dronelike_enabled': False, 'dronelike_active': False, ...}

[Test 3] Activation manuelle:
[ModePrestige] Initialisation...
[DroneLike Vision] Activation du système...
[DroneLike Vision] ✓ Système activé (1920x1080)
Status: {'dronelike_available': True, 'dronelike_enabled': True, 'dronelike_active': True, ...}
============================================================
```

## Dépannage

### Import Error : "No module named 'Prestige'"

Assurez-vous que le répertoire parent est dans le path Python :

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
```

### DroneLike Vision non disponible

Si vous voyez `dronelike_available: False` :
1. Vérifiez que `DroneLikeVision/DroneLikeCore.py` existe
2. Vérifiez que `DroneLikeVirtual` est bien défini dans ce fichier
3. Vérifiez les dépendances (numpy, etc.)

### Feature flag ignoré

Les feature flags suivent cette priorité :
1. Variable d'environnement (`$env:DRONELIKE_ENABLED`)
2. Paramètre dans `settings_dict`
3. Valeur par défaut dans `PrestigeSettings._defaults`

## Changelog

### v1.1.0 (2025-11-07)
- ✨ Ajout de `ModePrestige.py` (panneau de contrôle)
- ✨ Ajout de `DroneLikeVirtual` dans `DroneLikeCore.py`
- ✨ Feature flags : `DRONELIKE_ENABLED`, `SATELLITE_ENABLED`, etc.
- ✨ Support des variables d'environnement
- ✨ Activation non-bloquante (try/except imports)
- 📝 Documentation complète

### v1.0.0 (2025-11-06)
- 🎉 Version initiale DroneLikeVision
- ✨ PlanetEngine, Renderer, Exporter
- ✨ WebGL globe viewer
- ✨ Smoke tests complets

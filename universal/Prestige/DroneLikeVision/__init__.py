"""
DroneLike Vision - Module principal
Vision virtuelle de drone pour le Mode Prestige

Modules disponibles:
- DroneLikeEngine, DroneLikeRenderer, DroneLikeInterface: Système principal
- PlanetEngine: Moteur de rendu planétaire et transitions satellite→drone
- Renderer: Rendu de vues satellites et séquences de zoom
- Exporter: Export vidéo et intégration pipeline
"""

# Modules principaux (rétrocompatibilité)
from .DroneLikeCore import DroneLikeEngine
from .DroneLikeRender import DroneLikeRenderer
from .DroneLikeUI import DroneLikeInterface

# Nouveaux modules satellite→drone (imports non-bloquants)
try:
    from .PlanetEngine import PlanetEngine, PlanetConfig
    from .Renderer import Renderer
    from .Exporter import Exporter
    SATELLITE_AVAILABLE = True
except ImportError as e:
    # Fallback si dépendances manquantes (moderngl, opencv, etc)
    PlanetEngine = None
    PlanetConfig = None
    Renderer = None
    Exporter = None
    SATELLITE_AVAILABLE = False

__version__ = "1.1.0"
__all__ = [
    # Core
    "DroneLikeEngine", 
    "DroneLikeRenderer", 
    "DroneLikeInterface",
    # Satellite
    "PlanetEngine",
    "PlanetConfig",
    "Renderer",
    "Exporter",
    "SATELLITE_AVAILABLE",
]

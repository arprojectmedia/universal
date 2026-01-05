"""
Prestige - Module principal
Mode Prestige pour Universal DroneLive Vision
"""

# Import non-bloquant du panneau de contrôle
try:
    from .ModePrestige import (
        ModePrestige,
        PrestigeSettings,
        create_prestige_mode,
        DRONELIKE_AVAILABLE
    )
    MODE_PRESTIGE_AVAILABLE = True
except ImportError as e:
    print(f"[Prestige] ModePrestige non disponible: {e}")
    ModePrestige = None
    PrestigeSettings = None
    create_prestige_mode = None
    DRONELIKE_AVAILABLE = False
    MODE_PRESTIGE_AVAILABLE = False

# Import du sous-système DroneLikeVision
try:
    from .DroneLikeVision import (
        DroneLikeEngine,
        DroneLikeRenderer,
        DroneLikeInterface,
        PlanetEngine,
        Renderer,
        Exporter,
        SATELLITE_AVAILABLE
    )
except ImportError:
    # Modules optionnels - non critiques
    pass

__version__ = "1.1.0"
__all__ = [
    # Mode Prestige
    "ModePrestige",
    "PrestigeSettings",
    "create_prestige_mode",
    "MODE_PRESTIGE_AVAILABLE",
    "DRONELIKE_AVAILABLE",
]

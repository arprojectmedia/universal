"""
DroneLive Vision Virtuelle - Module principal
Simulation de vol drone avec géolocalisation intelligente
"""

__version__ = "1.0.0"
__author__ = "UNIVERSAL / AR-Project"

# Import conditionnel pour éviter les erreurs si pas encore installé
try:
    from .pipeline import DronePipeline
    from .geo_utils import to_latlon, validate_coords
    from .camera_profiles import CAMERA_PROFILES
    
    __all__ = [
        "DronePipeline",
        "to_latlon",
        "validate_coords",
        "CAMERA_PROFILES"
    ]
except ImportError:
    # Dépendances pas encore installées
    __all__ = []

"""
Mode Prestige - Configuration et panneau de contrôle
Gestion centralisée des fonctionnalités Prestige
"""

import os
import sys
from pathlib import Path
from typing import Dict, Optional

# Ajouter le parent au path pour imports relatifs
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent.parent))

# Import non-bloquant du sous-système DroneLike Vision
try:
    from Prestige.DroneLikeVision.DroneLikeCore import DroneLikeVirtual
    DRONELIKE_AVAILABLE = True
except ImportError as e:
    print(f"[ModePrestige] DroneLike Vision non disponible: {e}")
    DroneLikeVirtual = None
    DRONELIKE_AVAILABLE = False

# Import non-bloquant des modules Luxury AI
try:
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "modules"))
    from hotel_atmosphere_ai import detect_hotel_atmosphere
    from dynamic_luxury_light_ai import apply_luxury_light_ai
    from cinematone_depth_plus import apply_cinematone_depth_plus
    from premium_sharpness_3d import apply_premium_sharpness
    from slow_motion_reconstruct_ai import enhance_slow_motion
    from warm_glow_luxe import apply_warm_glow_luxe
    LUXURY_MODULES_AVAILABLE = True
except ImportError as e:
    print(f"[ModePrestige] Modules Luxury AI non disponibles: {e}")
    LUXURY_MODULES_AVAILABLE = False


class PrestigeSettings:
    """
    Gestionnaire de paramètres pour Mode Prestige
    """
    
    def __init__(self, settings_dict: Optional[Dict] = None):
        """
        Args:
            settings_dict: Dictionnaire de configuration optionnel
        """
        self._settings = settings_dict or {}
        
        # Valeurs par défaut
        self._defaults = {
            "DRONELIKE_ENABLED": True,  # Feature flag DroneLike Vision
            "SATELLITE_ENABLED": True,   # Transitions satellite→drone
            "INTRO_ENABLED": True,       # Intro cinématique
            "WATERMARK_ENABLED": False,  # Watermark client
            "LUXURY_AI_ENABLED": True,   # Modules Luxury AI
        }
    
    def get(self, key: str, default=None):
        """Récupère une valeur de configuration"""
        # Priorité: env var > settings_dict > defaults > default param
        env_value = os.environ.get(key)
        if env_value is not None:
            # Convertir string env var en bool si nécessaire
            if env_value.lower() in ('true', '1', 'yes'):
                return True
            elif env_value.lower() in ('false', '0', 'no'):
                return False
            return env_value
        
        return self._settings.get(key, self._defaults.get(key, default))
    
    def set(self, key: str, value):
        """Définit une valeur de configuration"""
        self._settings[key] = value
    
    def update(self, settings_dict: Dict):
        """Met à jour plusieurs paramètres"""
        self._settings.update(settings_dict)


class ModePrestige:
    """
    Mode Prestige - Panneau de contrôle principal
    """
    
    def __init__(self, settings: Optional[PrestigeSettings] = None):
        """
        Args:
            settings: Instance de PrestigeSettings (ou None pour défauts)
        """
        self.settings = settings or PrestigeSettings()
        self.dronelike_instance = None
        self.luxury_modules = {
            "hotel_atmosphere": None,
            "dynamic_light": None,
            "cinematone": None,
            "sharpness": None,
            "slow_motion": None,
            "warm_glow": None
        }
        
        print("[ModePrestige] Initialisation...")
        self._initialize_subsystems()
    
    def _initialize_subsystems(self):
        """Initialise les sous-systèmes selon les feature flags"""
        
        # Sous-panneau "Drone-Like Vision"
        if self.settings.get("DRONELIKE_ENABLED", True):
            if DRONELIKE_AVAILABLE:
                self.activate_drone_like_vision()
            else:
                print("[ModePrestige] ⚠ DroneLike Vision activé mais non disponible")
        
        # Modules Luxury AI
        if self.settings.get("LUXURY_AI_ENABLED", True):
            if LUXURY_MODULES_AVAILABLE:
                self.activate_luxury_modules()
            else:
                print("[ModePrestige] ⚠ Luxury AI activé mais modules non disponibles")
    
    def activate_drone_like_vision(self):
        """
        Active le sous-système DroneLike Vision
        Feature flag: DRONELIKE_ENABLED
        """
        if not DRONELIKE_AVAILABLE:
            print("[ModePrestige] ✗ DroneLike Vision non disponible (import failed)")
            return False
        
        if self.dronelike_instance is None:
            self.dronelike_instance = DroneLikeVirtual()
        
        self.dronelike_instance.start()
        return True
    
    def deactivate_drone_like_vision(self):
        """Désactive le sous-système DroneLike Vision"""
        if self.dronelike_instance and self.dronelike_instance.is_active():
            self.dronelike_instance.stop()
            return True
        return False
    
    def activate_luxury_modules(self):
        """
        Active les modules Luxury AI
        Feature flag: LUXURY_AI_ENABLED
        """
        if not LUXURY_MODULES_AVAILABLE:
            print("[ModePrestige] ✗ Luxury AI non disponible (import failed)")
            return False
        
        try:
            # Marquer modules comme activés
            self.luxury_modules = {
                "hotel_atmosphere": detect_hotel_atmosphere,
                "dynamic_light": apply_luxury_light_ai,
                "cinematone": apply_cinematone_depth_plus,
                "sharpness": apply_premium_sharpness,
                "slow_motion": enhance_slow_motion,
                "warm_glow": apply_warm_glow_luxe
            }
            print("[ModePrestige] ✓ 6 modules Luxury AI activés")
            return True
        except Exception as e:
            print(f"[ModePrestige] ✗ Erreur activation Luxury AI: {e}")
            return False
    
    def deactivate_luxury_modules(self):
        """Désactive les modules Luxury AI"""
        self.luxury_modules = {k: None for k in self.luxury_modules.keys()}
        print("[ModePrestige] Luxury AI désactivés")
        return True
    
    def get_status(self) -> Dict:
        """Retourne le statut de tous les sous-systèmes"""
        luxury_active = any(v is not None for v in self.luxury_modules.values())
        return {
            "dronelike_available": DRONELIKE_AVAILABLE,
            "dronelike_enabled": self.settings.get("DRONELIKE_ENABLED", True),
            "dronelike_active": self.dronelike_instance.is_active() if self.dronelike_instance else False,
            "satellite_enabled": self.settings.get("SATELLITE_ENABLED", True),
            "intro_enabled": self.settings.get("INTRO_ENABLED", True),
            "watermark_enabled": self.settings.get("WATERMARK_ENABLED", False),
            "luxury_ai_available": LUXURY_MODULES_AVAILABLE,
            "luxury_ai_enabled": self.settings.get("LUXURY_AI_ENABLED", True),
            "luxury_ai_active": luxury_active,
        }


def create_prestige_mode(settings_dict: Optional[Dict] = None) -> ModePrestige:
    """
    Factory function pour créer une instance ModePrestige
    
    Args:
        settings_dict: Configuration optionnelle
        
    Returns:
        Instance de ModePrestige configurée
    
    Example:
        >>> prestige = create_prestige_mode({"DRONELIKE_ENABLED": True})
        >>> status = prestige.get_status()
    """
    settings = PrestigeSettings(settings_dict)
    return ModePrestige(settings)


if __name__ == "__main__":
    print("=" * 60)
    print("  MODE PRESTIGE - Test d'activation")
    print("=" * 60)
    
    # Test 1: Activation par défaut
    print("\n[Test 1] Activation avec paramètres par défaut:")
    prestige = create_prestige_mode()
    status = prestige.get_status()
    print(f"Status: {status}")
    
    # Test 2: Feature flag désactivé
    print("\n[Test 2] DroneLike Vision désactivé:")
    prestige2 = create_prestige_mode({"DRONELIKE_ENABLED": False})
    status2 = prestige2.get_status()
    print(f"Status: {status2}")
    
    # Test 3: Activation manuelle
    print("\n[Test 3] Activation manuelle:")
    prestige3 = ModePrestige()
    if prestige3.settings.get("DRONELIKE_ENABLED", True):
        prestige3.activate_drone_like_vision()
    print(f"Status: {prestige3.get_status()}")
    
    print("\n" + "=" * 60)

"""
Profils de caméra pour DroneLive Vision
Préréglages "droniste heureux" avec paramètres optimisés
"""

from typing import Dict, Any


# Profils de caméra disponibles
CAMERA_PROFILES = {
    "orbit_45": {
        "name": "Orbite Douce 45°",
        "description": "Orbite circulaire autour du point d'intérêt",
        "duration_sec": 8,
        "altitude_m": 80,
        "radius_m": 150,
        "angle_start": 0,
        "angle_end": 360,
        "tilt_deg": 45,
        "speed": "medium",
        "easing": "ease_in_out"
    },
    
    "flyover_linear": {
        "name": "Survol Linéaire",
        "description": "Survol rectiligne avec légère montée",
        "duration_sec": 8,
        "altitude_start_m": 60,
        "altitude_end_m": 100,
        "distance_m": 300,
        "tilt_deg": 30,
        "speed": "medium",
        "easing": "linear"
    },
    
    "reveal_pullback": {
        "name": "Dévoilement Pullback",
        "description": "Recule en montant pour révéler le paysage",
        "duration_sec": 10,
        "altitude_start_m": 40,
        "altitude_end_m": 120,
        "distance_m": 200,
        "tilt_start_deg": 60,
        "tilt_end_deg": 30,
        "speed": "slow",
        "easing": "ease_out"
    },
    
    "dolly_in_slow": {
        "name": "Approche Lente",
        "description": "Approche lente du sujet",
        "duration_sec": 12,
        "altitude_m": 50,
        "distance_start_m": 300,
        "distance_end_m": 50,
        "tilt_deg": 40,
        "speed": "slow",
        "easing": "ease_in"
    }
}


def get_profile(profile_name: str) -> Dict[str, Any]:
    """
    Récupère un profil de caméra
    
    Args:
        profile_name: Nom du profil
    
    Returns:
        Dictionnaire des paramètres du profil
    
    Raises:
        KeyError si le profil n'existe pas
    """
    if profile_name not in CAMERA_PROFILES:
        available = ", ".join(CAMERA_PROFILES.keys())
        raise KeyError(
            f"Profil '{profile_name}' inconnu. "
            f"Profils disponibles: {available}"
        )
    
    return CAMERA_PROFILES[profile_name].copy()


def list_profiles() -> list:
    """Retourne la liste des noms de profils disponibles"""
    return list(CAMERA_PROFILES.keys())


def ease_in_out(t: float) -> float:
    """Fonction d'easing smooth (ease-in-out)"""
    return t * t * (3 - 2 * t)


def ease_in(t: float) -> float:
    """Fonction d'easing ease-in"""
    return t * t


def ease_out(t: float) -> float:
    """Fonction d'easing ease-out"""
    return 1 - (1 - t) * (1 - t)


def linear(t: float) -> float:
    """Fonction d'easing linéaire"""
    return t


EASING_FUNCTIONS = {
    "linear": linear,
    "ease_in": ease_in,
    "ease_out": ease_out,
    "ease_in_out": ease_in_out
}


def generate_camera_path(profile_name: str, fps: int = 30) -> list:
    """
    Génère le chemin de caméra complet pour un profil donné
    
    Args:
        profile_name: Nom du profil de caméra
        fps: Frames par seconde pour calculer le nombre de frames
    
    Returns:
        Liste de dictionnaires contenant les positions de caméra
        Chaque dict contient: {x, y, z, pitch, yaw, roll, t}
    """
    import math
    
    profile = get_profile(profile_name)
    duration = profile["duration_sec"]
    num_frames = int(duration * fps)
    easing_name = profile.get("easing", "linear")
    easing_func = EASING_FUNCTIONS[easing_name]
    
    path = []
    
    for frame in range(num_frames):
        t_linear = frame / max(num_frames - 1, 1)
        t_eased = easing_func(t_linear)
        
        # Calculs spécifiques selon le profil
        if profile_name == "orbit_45":
            # Orbite circulaire
            radius = profile["radius_m"]
            angle_start = math.radians(profile["angle_start"])
            angle_range = math.radians(profile["angle_end"] - profile["angle_start"])
            angle = angle_start + angle_range * t_eased
            
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            z = profile["altitude_m"]
            
            pitch = -profile["tilt_deg"]
            yaw = math.degrees(angle) + 90
            roll = 0
            
        elif profile_name == "flyover_linear":
            # Survol linéaire
            distance = profile["distance_m"]
            x = -distance / 2 + distance * t_eased
            y = 0
            z = profile["altitude_start_m"] + (profile["altitude_end_m"] - profile["altitude_start_m"]) * t_eased
            
            pitch = -profile["tilt_deg"]
            yaw = 90
            roll = 0
            
        elif profile_name == "reveal_pullback":
            # Recul révélateur
            distance = profile["distance_m"]
            x = -distance * t_eased
            y = 0
            z = profile["altitude_start_m"] + (profile["altitude_end_m"] - profile["altitude_start_m"]) * t_eased
            
            tilt_start = profile["tilt_start_deg"]
            tilt_end = profile["tilt_end_deg"]
            pitch = -(tilt_start + (tilt_end - tilt_start) * t_eased)
            yaw = 0
            roll = 0
            
        elif profile_name == "dolly_in_slow":
            # Approche lente
            distance_start = profile["distance_start_m"]
            distance_end = profile["distance_end_m"]
            x = -(distance_start + (distance_end - distance_start) * t_eased)
            y = 0
            z = profile["altitude_m"]
            
            pitch = -profile["tilt_deg"]
            yaw = 0
            roll = 0
            
        else:
            # Fallback: position statique
            x, y, z = 0, 0, 100
            pitch, yaw, roll = -45, 0, 0
        
        path.append({
            "x": x,
            "y": y,
            "z": z,
            "pitch": pitch,
            "yaw": yaw,
            "roll": roll,
            "t": t_linear
        })
    
    return path

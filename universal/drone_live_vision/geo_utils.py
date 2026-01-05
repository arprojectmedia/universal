"""
Utilitaires géographiques pour DroneLive Vision
Géocodage, validation coordonnées, calcul de bounding box
"""

import os
from typing import Tuple, Optional
from geopy.geocoders import Nominatim
from geopy.exc import GeopyError


def to_latlon(address: str, use_google: bool = False) -> Optional[dict]:
    """
    Convertit une adresse en coordonnées lat/lon
    
    Args:
        address: Adresse à géocoder
        use_google: Si True, utilise Google Maps (nécessite clé API)
    
    Returns:
        Dict avec 'lat', 'lon', 'display_name' ou None si échec
    """
    try:
        if use_google and os.getenv('GOOGLE_MAPS_API_KEY'):
            # TODO: Implémenter Google Maps si clé disponible
            print("[WARN] Google Maps non implémenté, fallback OSM")
        
        # Nominatim (OpenStreetMap) - gratuit, pas de clé requise
        geolocator = Nominatim(user_agent="universal_prestige_1.0")
        location = geolocator.geocode(address, timeout=10)
        
        if location:
            return {
                "lat": location.latitude,
                "lon": location.longitude,
                "display_name": location.address
            }
        return None
        
    except GeopyError as e:
        print(f"[ERROR] Géocodage échoué: {e}")
        return None
    except Exception as e:
        print(f"[ERROR] Erreur inattendue: {e}")
        return None


def validate_coords(lat: float, lon: float) -> bool:
    """
    Valide des coordonnées GPS
    
    Args:
        lat: Latitude (-90 à 90)
        lon: Longitude (-180 à 180)
    
    Returns:
        True si valides
    """
    return -90 <= lat <= 90 and -180 <= lon <= 180


def get_bbox(lat: float, lon: float, meters: int = 200) -> Tuple[float, float, float, float]:
    """
    Calcule un bounding box autour d'un point
    
    Args:
        lat: Latitude centrale
        lon: Longitude centrale
        meters: Rayon en mètres
    
    Returns:
        Tuple (lat_min, lon_min, lat_max, lon_max)
    """
    # Approximation simple: 1 degré ≈ 111 km
    lat_delta = meters / 111000
    lon_delta = meters / (111000 * abs(math.cos(math.radians(lat))))
    
    return (
        lat - lat_delta,
        lon - lon_delta,
        lat + lat_delta,
        lon + lon_delta
    )


import math

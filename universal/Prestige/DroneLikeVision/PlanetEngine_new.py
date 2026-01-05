"""
Planet Engine - Moteur de rendu globe terrestre 3D avec serveur HTTP intégré
Intégré au Mode Prestige pour vues satellitaires réalistes

Fonctionnalités :
- Geocoding via Nominatim (OpenStreetMap)
- Contrôle caméra (lat, lon, altitude, heading, pitch)
- Support MapLibre GL (OSM tiles) et CesiumJS (si token présent)
- Serveur HTTP local FastAPI pour contrôle depuis Python
- API REST : /set_camera, /add_path, /render_frame
"""

import os
import json
import asyncio
import threading
import webbrowser
from pathlib import Path
from typing import Tuple, Optional, List, Dict, Any
from dataclasses import dataclass, asdict
from dotenv import load_dotenv

# Geocoding
try:
    from geopy.geocoders import Nominatim
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False
    print("[PlanetEngine] geopy non disponible - geocoding désactivé")

# Serveur FastAPI
try:
    from fastapi import FastAPI, Request
    from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    print("[PlanetEngine] FastAPI non disponible - serveur HTTP désactivé")

# Charger .env
load_dotenv()


@dataclass
class CameraState:
    """État de la caméra 3D"""
    latitude: float = 0.0
    longitude: float = 0.0
    altitude_m: float = 500000.0  # mètres au-dessus du sol
    heading: float = 0.0  # azimuth (0-360°)
    pitch: float = -90.0  # inclinaison (-90=nadir, 0=horizon)
    roll: float = 0.0


@dataclass
class PlanetConfig:
    """Configuration du globe terrestre"""
    radius_km: float = 6371.0
    enable_clouds: bool = True
    enable_atmosphere: bool = True
    enable_terrain: bool = True
    default_provider: str = "maplibre"  # "maplibre" ou "cesium"


class PlanetEngine:
    """
    Moteur de rendu pour globe terrestre 3D avec serveur HTTP intégré
    
    Utilise MapLibre GL (OSM tiles) par défaut ou CesiumJS si CESIUM_TOKEN présent
    """
    
    def __init__(self, config: Optional[PlanetConfig] = None):
        self.config = config or PlanetConfig()
        self.camera = CameraState()
        self.paths: List[List[Tuple[float, float, float]]] = []
        
        # Serveur FastAPI
        self.app = None
        self.server_thread = None
        self.server_running = False
        self.port = 8765
        
        # Geocoder
        self.geocoder = None
        if GEOPY_AVAILABLE:
            self.geocoder = Nominatim(user_agent="prestige_dronelike_vision/1.0")
    
    def geocode(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Géocode une adresse via Nominatim (OpenStreetMap)
        
        Args:
            address: Adresse textuelle (ex: "Geneva, Switzerland")
            
        Returns:
            (latitude, longitude) ou None si échec
        """
        if not GEOPY_AVAILABLE or self.geocoder is None:
            print("[PlanetEngine] Geocoding non disponible (geopy manquant)")
            return None
        
        try:
            location = self.geocoder.geocode(address, timeout=10)
            if location:
                print(f"[PlanetEngine] ✓ Geocoded: {address} → {location.latitude:.4f}, {location.longitude:.4f}")
                return (location.latitude, location.longitude)
            else:
                print(f"[PlanetEngine] ✗ Adresse non trouvée: {address}")
                return None
        except Exception as e:
            print(f"[PlanetEngine] ✗ Erreur geocoding: {e}")
            return None
    
    def set_view(
        self, 
        lat: float, 
        lon: float, 
        alt_m: float, 
        heading: float = 0.0, 
        pitch: float = -90.0
    ):
        """
        Définit la vue caméra
        
        Args:
            lat: Latitude (-90 à 90)
            lon: Longitude (-180 à 180)
            alt_m: Altitude en mètres au-dessus du sol
            heading: Azimuth en degrés (0=Nord, 90=Est)
            pitch: Inclinaison en degrés (-90=nadir, 0=horizon)
        """
        self.camera.latitude = max(-90, min(90, lat))
        self.camera.longitude = ((lon + 180) % 360) - 180
        self.camera.altitude_m = max(1, alt_m)
        self.camera.heading = heading % 360
        self.camera.pitch = max(-90, min(90, pitch))
        
        print(f"[PlanetEngine] Camera → {lat:.4f}°, {lon:.4f}°, {alt_m:.0f}m")
    
    def choose_provider(self) -> str:
        """
        Choisit le provider de rendu 3D
        
        Returns:
            "maplibre" par défaut, "cesium" si CESIUM_TOKEN présent dans .env
        """
        cesium_token = os.getenv("CESIUM_TOKEN")
        
        if cesium_token and len(cesium_token) > 0:
            print("[PlanetEngine] ✓ CESIUM_TOKEN détecté → utilisation CesiumJS")
            return "cesium"
        else:
            print("[PlanetEngine] ℹ Pas de CESIUM_TOKEN → utilisation MapLibre GL (OSM)")
            return "maplibre"
    
    def start_local_server(self, port: int = 8765, auto_open: bool = True):
        """
        Démarre un serveur HTTP local FastAPI pour servir WebGlobe.html
        
        Args:
            port: Port d'écoute (défaut 8765)
            auto_open: Ouvre automatiquement le navigateur
        """
        if not FASTAPI_AVAILABLE:
            print("[PlanetEngine] ✗ FastAPI non disponible - impossible de démarrer le serveur")
            return False
        
        if self.server_running:
            print(f"[PlanetEngine] Serveur déjà actif sur http://localhost:{self.port}")
            return True
        
        self.port = port
        self._create_app()
        
        # Lancer dans un thread séparé
        self.server_thread = threading.Thread(
            target=self._run_server,
            daemon=True
        )
        self.server_thread.start()
        self.server_running = True
        
        print(f"[PlanetEngine] ✓ Serveur HTTP démarré sur http://localhost:{self.port}")
        
        if auto_open:
            webbrowser.open(f"http://localhost:{self.port}")
        
        return True
    
    def _create_app(self):
        """Crée l'application FastAPI avec routes"""
        self.app = FastAPI(title="PlanetEngine API")
        
        # CORS pour permettre fetch depuis JS
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Route principale : serve WebGlobe.html
        @self.app.get("/", response_class=HTMLResponse)
        async def serve_globe():
            html_path = Path(__file__).parent / "WebGlobe.html"
            if html_path.exists():
                return FileResponse(html_path)
            else:
                return HTMLResponse(
                    "<h1>WebGlobe.html non trouvé</h1>"
                    "<p>Créez WebGlobe.html dans le même répertoire que PlanetEngine.py</p>"
                )
        
        # Route : serve WebGlobeController.js
        @self.app.get("/WebGlobeController.js")
        async def serve_controller():
            js_path = Path(__file__).parent / "WebGlobeController.js"
            if js_path.exists():
                return FileResponse(js_path, media_type="application/javascript")
            else:
                return JSONResponse({"error": "WebGlobeController.js not found"}, status_code=404)
        
        # API : set_camera
        @self.app.post("/set_camera")
        async def api_set_camera(request: Request):
            """
            Définit la position de la caméra
            
            Body JSON: {
                "latitude": float,
                "longitude": float,
                "altitude_m": float,
                "heading": float (optional),
                "pitch": float (optional)
            }
            """
            data = await request.json()
            
            self.set_view(
                lat=data.get("latitude", 0.0),
                lon=data.get("longitude", 0.0),
                alt_m=data.get("altitude_m", 500000.0),
                heading=data.get("heading", 0.0),
                pitch=data.get("pitch", -90.0)
            )
            
            return JSONResponse({
                "status": "ok",
                "camera": asdict(self.camera)
            })
        
        # API : get_camera
        @self.app.get("/get_camera")
        async def api_get_camera():
            """Retourne l'état actuel de la caméra"""
            return JSONResponse(asdict(self.camera))
        
        # API : add_path
        @self.app.post("/add_path")
        async def api_add_path(request: Request):
            """
            Ajoute un chemin (trajectoire) à afficher
            
            Body JSON: {
                "points": [[lat, lon, alt_m], ...]
            }
            """
            data = await request.json()
            points = data.get("points", [])
            
            if len(points) > 0:
                self.paths.append(points)
                print(f"[PlanetEngine] ✓ Path ajouté ({len(points)} points)")
            
            return JSONResponse({
                "status": "ok",
                "total_paths": len(self.paths),
                "points_count": len(points)
            })
        
        # API : render_frame
        @self.app.get("/render_frame")
        async def api_render_frame():
            """
            Déclenche le rendu d'une frame (capture screenshot)
            
            Note: Implémentation frontend via WebGlobeController.js
            """
            return JSONResponse({
                "status": "ok",
                "message": "Frame render requested - see browser console",
                "camera": asdict(self.camera)
            })
        
        # API : config
        @self.app.get("/config")
        async def api_get_config():
            """Retourne la configuration et le provider actuel"""
            provider = self.choose_provider()
            cesium_token = os.getenv("CESIUM_TOKEN", "")
            
            return JSONResponse({
                "provider": provider,
                "has_cesium_token": len(cesium_token) > 0,
                "config": {
                    "radius_km": self.config.radius_km,
                    "enable_clouds": self.config.enable_clouds,
                    "enable_atmosphere": self.config.enable_atmosphere,
                    "enable_terrain": self.config.enable_terrain
                }
            })
        
        print("[PlanetEngine] FastAPI app créée avec routes: /, /set_camera, /add_path, /render_frame, /config")
    
    def _run_server(self):
        """Exécute le serveur uvicorn (appelé dans thread séparé)"""
        uvicorn.run(self.app, host="127.0.0.1", port=self.port, log_level="warning")
    
    def stop_server(self):
        """Arrête le serveur HTTP"""
        if self.server_running:
            print("[PlanetEngine] Arrêt du serveur HTTP...")
            # Note: uvicorn ne supporte pas shutdown graceful facilement
            # Le thread daemon se fermera avec le programme
            self.server_running = False


# Fonctions utilitaires mathématiques (sans dépendance numpy)

def latlon_to_xyz(lat: float, lon: float, radius: float = 6371.0) -> Tuple[float, float, float]:
    """
    Convertit coordonnées lat/lon en position 3D sur sphère
    
    Args:
        lat: Latitude en degrés
        lon: Longitude en degrés
        radius: Rayon de la sphère (km)
    
    Returns:
        (x, y, z) en km
    """
    import math
    
    lat_rad = math.radians(lat)
    lon_rad = math.radians(lon)
    
    x = radius * math.cos(lat_rad) * math.cos(lon_rad)
    y = radius * math.cos(lat_rad) * math.sin(lon_rad)
    z = radius * math.sin(lat_rad)
    
    return (x, y, z)


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcule la distance entre deux points (formule haversine)
    
    Returns:
        Distance en km
    """
    import math
    
    R = 6371.0  # rayon terrestre
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


if __name__ == "__main__":
    print("=" * 70)
    print("  PLANET ENGINE - Test du serveur HTTP")
    print("=" * 70)
    
    # Test 1: Geocoding
    print("\n[Test 1] Geocoding:")
    engine = PlanetEngine()
    
    coords = engine.geocode("Geneva, Switzerland")
    if coords:
        print(f"  ✓ Geneva → {coords}")
    
    coords2 = engine.geocode("New York, USA")
    if coords2:
        print(f"  ✓ New York → {coords2}")
    
    # Test 2: Set view
    print("\n[Test 2] Set view:")
    if coords:
        engine.set_view(coords[0], coords[1], 50000, heading=45, pitch=-60)
        print(f"  ✓ Camera state: {engine.camera}")
    
    # Test 3: Choose provider
    print("\n[Test 3] Provider detection:")
    provider = engine.choose_provider()
    print(f"  ✓ Provider: {provider}")
    
    # Test 4: Start server
    print("\n[Test 4] Démarrage serveur HTTP:")
    if FASTAPI_AVAILABLE:
        engine.start_local_server(auto_open=False)
        print(f"  ✓ Serveur actif - visitez http://localhost:{engine.port}")
        print("\n  Appuyez sur Ctrl+C pour arrêter...")
        
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[PlanetEngine] Arrêt...")
    else:
        print("  ✗ FastAPI non disponible")
    
    print("\n" + "=" * 70)

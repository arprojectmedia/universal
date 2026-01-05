"""
PlanetEngine.py - Moteur planétaire PREMIUM pour Drone-Like Vision
===================================================================

Support hiérarchique :
1. CesiumJS + Cesium World Terrain + 3D Tiles (si CESIUM_TOKEN)
2. MapTiler 3D (si MAPTILER_KEY)
3. MapLibre GL + OSM (fallback gratuit et légal)

Features :
- Geocoding Nominatim avec rate limiting et retries
- Serveur FastAPI pour contrôle HTTP
- Rendu 4K/60fps avec LOD adaptatif
- Cache local des tiles
- Attribution légale obligatoire
"""

import os
import time
import json
import asyncio
import threading
import webbrowser
from pathlib import Path
from typing import Tuple, Optional, List, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import shutil

# Environment
from dotenv import load_dotenv
load_dotenv()

# Geocoding avec rate limiting
try:
    from geopy.geocoders import Nominatim
    from geopy.exc import GeocoderTimedOut, GeocoderServiceError
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False

# Serveur FastAPI
try:
    from fastapi import FastAPI, Request, Response
    from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, StreamingResponse
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

# Screenshot (optionnel - pour render_frame)
try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


@dataclass
class CameraState:
    """État de la caméra 3D"""
    latitude: float = 46.2044
    longitude: float = 6.1432
    altitude_m: float = 500000.0
    heading: float = 0.0
    pitch: float = -90.0
    roll: float = 0.0
    fov: float = 70.0


@dataclass
class ProviderInfo:
    """Information sur le provider de rendu"""
    provider: str  # "cesium", "maptiler", "maplibre"
    reason: str
    has_elevation: bool
    has_buildings: bool
    has_3d_tiles: bool
    attribution: str


class GeocodingCache:
    """Cache simple pour geocoding avec TTL"""
    
    def __init__(self, ttl_hours: int = 24):
        self.cache: Dict[str, Tuple[float, float, datetime]] = {}
        self.ttl = timedelta(hours=ttl_hours)
    
    def get(self, address: str) -> Optional[Tuple[float, float]]:
        if address in self.cache:
            coords, timestamp = self.cache[address][0:2], self.cache[address][2]
            if datetime.now() - timestamp < self.ttl:
                return coords
            else:
                del self.cache[address]
        return None
    
    def set(self, address: str, coords: Tuple[float, float]):
        self.cache[address] = (*coords, datetime.now())


class TileCache:
    """Gestionnaire de cache local pour tiles"""
    
    def __init__(self, cache_dir: str):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_size_mb = 500  # Limite 500 MB
    
    def get_size_mb(self) -> float:
        """Calcule la taille totale du cache"""
        total = 0
        for f in self.cache_dir.rglob('*'):
            if f.is_file():
                total += f.stat().st_size
        return total / (1024 * 1024)
    
    def purge_lru(self, target_mb: float = 400):
        """Purge les fichiers les plus anciens jusqu'à target_mb"""
        current_size = self.get_size_mb()
        
        if current_size <= target_mb:
            return
        
        # Trier par date d'accès
        files = []
        for f in self.cache_dir.rglob('*'):
            if f.is_file():
                files.append((f.stat().st_atime, f))
        
        files.sort()  # Plus ancien d'abord
        
        for atime, filepath in files:
            if current_size <= target_mb:
                break
            
            size_mb = filepath.stat().st_size / (1024 * 1024)
            filepath.unlink()
            current_size -= size_mb
        
        print(f"[TileCache] Purge LRU: {current_size:.1f} MB restants")
    
    def clear(self):
        """Vide complètement le cache"""
        shutil.rmtree(self.cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        print("[TileCache] Cache vidé")


class PlanetEngine:
    """
    Moteur planétaire PREMIUM avec serveur HTTP intégré
    
    Hiérarchie providers :
    1. Cesium (3D Tiles + terrain HD)
    2. MapTiler (3D + terrain)
    3. MapLibre GL (OSM fallback)
    """
    
    def __init__(self):
        self.camera = CameraState()
        self.keyframes: List[Dict] = []
        self.provider_info: Optional[ProviderInfo] = None
        
        # Serveur
        self.app: Optional[FastAPI] = None
        self.server_thread: Optional[threading.Thread] = None
        self.server_running = False
        self.port = 8765
        
        # Geocoding
        self.geocoder = None
        self.geocode_cache = GeocodingCache()
        self.last_geocode_time = 0
        self.geocode_min_interval = 1.0  # Nominatim rate limit
        
        if GEOPY_AVAILABLE:
            self.geocoder = Nominatim(
                user_agent="prestige_dronelike_vision_premium/1.0",
                timeout=10
            )
        
        # Cache tiles
        cache_dir = os.getenv("TILE_CACHE_DIR", "Universal/Prestige/DroneLikeVision/.tilecache")
        self.tile_cache = TileCache(cache_dir)
        
        # Playwright pour screenshots
        self.playwright = None
        self.browser = None
        self.page = None
    
    def choose_provider(self) -> ProviderInfo:
        """
        Détermine le meilleur provider disponible
        
        Returns:
            ProviderInfo avec détails du provider choisi
        """
        cesium_token = os.getenv("CESIUM_TOKEN", "")
        maptiler_key = os.getenv("MAPTILER_KEY", "")
        
        # 1. Cesium (meilleur qualité)
        if cesium_token and len(cesium_token) > 10:
            return ProviderInfo(
                provider="cesium",
                reason="CESIUM_TOKEN détecté - utilisation Cesium World Terrain + 3D Tiles",
                has_elevation=True,
                has_buildings=True,
                has_3d_tiles=True,
                attribution="Cesium ion, OSM Contributors"
            )
        
        # 2. MapTiler (bon compromis)
        if maptiler_key and len(maptiler_key) > 10:
            return ProviderInfo(
                provider="maptiler",
                reason="MAPTILER_KEY détecté - utilisation MapTiler 3D + terrain",
                has_elevation=True,
                has_buildings=True,
                has_3d_tiles=False,
                attribution="© MapTiler, © OpenStreetMap contributors"
            )
        
        # 3. MapLibre GL (fallback gratuit)
        return ProviderInfo(
            provider="maplibre",
            reason="Fallback gratuit - MapLibre GL + OSM tiles + extrusion bâtiments",
            has_elevation=False,
            has_buildings=True,
            has_3d_tiles=False,
            attribution="© OpenStreetMap contributors"
        )
    
    def geocode(
        self, 
        address: str, 
        retries: int = 3, 
        retry_delay: float = 2.0
    ) -> Optional[Tuple[float, float]]:
        """
        Géocode une adresse avec rate limiting et retries
        
        Args:
            address: Adresse textuelle
            retries: Nombre de tentatives
            retry_delay: Délai entre tentatives (secondes)
        
        Returns:
            (latitude, longitude) ou None
        """
        if not GEOPY_AVAILABLE or self.geocoder is None:
            print("[PlanetEngine] ✗ Geocoding non disponible (geopy manquant)")
            return None
        
        # Vérifier cache
        cached = self.geocode_cache.get(address)
        if cached:
            print(f"[PlanetEngine] ✓ Geocode (cache): {address} → {cached[0]:.4f}, {cached[1]:.4f}")
            return cached
        
        # Rate limiting Nominatim (1 req/sec)
        elapsed = time.time() - self.last_geocode_time
        if elapsed < self.geocode_min_interval:
            time.sleep(self.geocode_min_interval - elapsed)
        
        # Tentatives avec retries
        for attempt in range(retries):
            try:
                self.last_geocode_time = time.time()
                location = self.geocoder.geocode(address, timeout=10)
                
                if location:
                    coords = (location.latitude, location.longitude)
                    self.geocode_cache.set(address, coords)
                    print(f"[PlanetEngine] ✓ Geocoded: {address} → {coords[0]:.4f}, {coords[1]:.4f}")
                    return coords
                else:
                    print(f"[PlanetEngine] ✗ Adresse non trouvée: {address}")
                    return None
                    
            except (GeocoderTimedOut, GeocoderServiceError) as e:
                print(f"[PlanetEngine] ⚠ Geocode tentative {attempt+1}/{retries} échouée: {e}")
                if attempt < retries - 1:
                    time.sleep(retry_delay * (attempt + 1))
                else:
                    print(f"[PlanetEngine] ✗ Geocode final échec après {retries} tentatives")
                    return None
            except Exception as e:
                print(f"[PlanetEngine] ✗ Erreur geocode: {e}")
                return None
        
        return None
    
    def set_view(
        self,
        lat: float,
        lon: float,
        alt_m: float,
        heading: float = 0.0,
        pitch: float = -90.0,
        fov: float = 70.0
    ):
        """
        Définit la vue caméra
        
        Args:
            lat: Latitude (-90 à 90)
            lon: Longitude (-180 à 180)
            alt_m: Altitude en mètres
            heading: Azimuth (0-360°)
            pitch: Inclinaison (-90=nadir, 0=horizon, 90=zénith)
            fov: Champ de vision (degrés)
        """
        self.camera.latitude = max(-90, min(90, lat))
        self.camera.longitude = ((lon + 180) % 360) - 180
        self.camera.altitude_m = max(0.1, alt_m)
        self.camera.heading = heading % 360
        self.camera.pitch = max(-90, min(90, pitch))
        self.camera.fov = max(10, min(120, fov))
        
        print(f"[PlanetEngine] Camera → {lat:.4f}°, {lon:.4f}°, {alt_m:.0f}m, H:{heading:.0f}° P:{pitch:.0f}°")
    
    def add_path(self, keyframes: List[Dict]):
        """
        Ajoute une trajectoire (path) avec keyframes
        
        Args:
            keyframes: Liste de [{t, lat, lon, alt, heading, pitch, fov}, ...]
        """
        self.keyframes = keyframes
        print(f"[PlanetEngine] ✓ Path ajouté: {len(keyframes)} keyframes")
    
    def health(self) -> Dict[str, Any]:
        """
        Vérifie l'état de santé du système
        
        Returns:
            Dict avec provider, ready, attribution, cache_size
        """
        if self.provider_info is None:
            self.provider_info = self.choose_provider()
        
        return {
            "provider": self.provider_info.provider,
            "reason": self.provider_info.reason,
            "ready": self.server_running,
            "attribution": self.provider_info.attribution,
            "has_elevation": self.provider_info.has_elevation,
            "has_buildings": self.provider_info.has_buildings,
            "has_3d_tiles": self.provider_info.has_3d_tiles,
            "cache_size_mb": round(self.tile_cache.get_size_mb(), 2),
            "geocoding_available": GEOPY_AVAILABLE,
            "playwright_available": PLAYWRIGHT_AVAILABLE
        }
    
    def start_local_server(self, port: int = 8765, auto_open: bool = False):
        """
        Démarre le serveur FastAPI local
        
        Args:
            port: Port d'écoute
            auto_open: Ouvre le navigateur automatiquement
        """
        if not FASTAPI_AVAILABLE:
            print("[PlanetEngine] ✗ FastAPI non disponible")
            return False
        
        if self.server_running:
            print(f"[PlanetEngine] Serveur déjà actif sur http://localhost:{self.port}")
            return True
        
        self.port = port
        self.provider_info = self.choose_provider()
        
        print(f"[PlanetEngine] Provider: {self.provider_info.provider} - {self.provider_info.reason}")
        
        self._create_fastapi_app()
        
        # Thread daemon pour serveur
        self.server_thread = threading.Thread(
            target=self._run_server,
            daemon=True
        )
        self.server_thread.start()
        self.server_running = True
        
        print(f"[PlanetEngine] ✓ Serveur HTTP actif sur http://localhost:{self.port}")
        
        if auto_open:
            webbrowser.open(f"http://localhost:{self.port}")
        
        return True
    
    def _create_fastapi_app(self):
        """Crée l'application FastAPI avec toutes les routes"""
        self.app = FastAPI(
            title="PlanetEngine PREMIUM API",
            version="1.0.0",
            description="Moteur planétaire 3D avec support Cesium/MapTiler/MapLibre"
        )
        
        # CORS - localhost uniquement
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=[
                "http://localhost:*",
                f"http://localhost:{self.port}",
                "http://127.0.0.1:*"
            ],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Route principale: WebGlobe.html
        @self.app.get("/", response_class=HTMLResponse)
        async def serve_globe():
            html_path = Path(__file__).parent / "WebGlobe.html"
            if html_path.exists():
                return FileResponse(html_path)
            return HTMLResponse("<h1>WebGlobe.html non trouvé</h1>")
        
        # Route: WebGlobeController.js
        @self.app.get("/WebGlobeController.js")
        async def serve_controller():
            js_path = Path(__file__).parent / "WebGlobeController.js"
            if js_path.exists():
                return FileResponse(js_path, media_type="application/javascript")
            return JSONResponse({"error": "WebGlobeController.js not found"}, status_code=404)
        
        # API: Health check
        @self.app.get("/health")
        async def api_health():
            return JSONResponse(self.health())
        
        # API: Set camera
        @self.app.post("/set_camera")
        async def api_set_camera(request: Request):
            data = await request.json()
            
            self.set_view(
                lat=data.get("lat", 0.0),
                lon=data.get("lon", 0.0),
                alt_m=data.get("alt", 500000.0),
                heading=data.get("heading", 0.0),
                pitch=data.get("pitch", -90.0),
                fov=data.get("fov", 70.0)
            )
            
            return JSONResponse({
                "status": "ok",
                "camera": asdict(self.camera)
            })
        
        # API: Add path
        @self.app.post("/add_path")
        async def api_add_path(request: Request):
            data = await request.json()
            keyframes = data.get("keyframes", [])
            
            self.add_path(keyframes)
            
            return JSONResponse({
                "status": "ok",
                "keyframes_count": len(self.keyframes)
            })
        
        # API: Draw at time t
        @self.app.post("/draw_at_t")
        async def api_draw_at_t(request: Request):
            data = await request.json()
            t = data.get("t", 0.0)
            
            # Interpoler caméra au temps t
            if len(self.keyframes) > 0:
                camera_at_t = self._interpolate_camera(t)
                return JSONResponse({
                    "status": "ok",
                    "t": t,
                    "camera": camera_at_t,
                    "message": "Frame ready - use GET /render_frame for PNG"
                })
            else:
                return JSONResponse({
                    "status": "no_path",
                    "t": t,
                    "camera": asdict(self.camera)
                })
        
        # API: Render frame (PNG screenshot)
        @self.app.get("/render_frame")
        async def api_render_frame():
            """
            Retourne un screenshot PNG de la vue actuelle
            Nécessite Playwright pour headless browser
            """
            if not PLAYWRIGHT_AVAILABLE:
                return JSONResponse({
                    "error": "Playwright non disponible - installez avec: pip install playwright"
                }, status_code=501)
            
            # TODO: Implémenter screenshot via Playwright
            # Pour l'instant, retourne placeholder
            return JSONResponse({
                "status": "not_implemented",
                "message": "Screenshot via Playwright à implémenter"
            })
        
        print("[PlanetEngine] FastAPI routes créées: /, /health, /set_camera, /add_path, /draw_at_t, /render_frame")
    
    def _run_server(self):
        """Exécute uvicorn dans thread séparé"""
        uvicorn.run(
            self.app,
            host="127.0.0.1",
            port=self.port,
            log_level="warning"
        )
    
    def _interpolate_camera(self, t: float) -> Dict:
        """Interpolate camera entre keyframes au temps t"""
        if len(self.keyframes) == 0:
            return asdict(self.camera)
        
        # Trouver keyframes avant/après
        before = None
        after = None
        
        for kf in self.keyframes:
            if kf["t"] <= t:
                before = kf
            if kf["t"] >= t and after is None:
                after = kf
                break
        
        if before is None:
            before = self.keyframes[0]
        if after is None:
            after = self.keyframes[-1]
        
        # Interpolation linéaire
        if before["t"] == after["t"]:
            alpha = 0
        else:
            alpha = (t - before["t"]) / (after["t"] - before["t"])
        
        return {
            "lat": before["lat"] + (after["lat"] - before["lat"]) * alpha,
            "lon": before["lon"] + (after["lon"] - before["lon"]) * alpha,
            "alt": before["alt"] + (after["alt"] - before["alt"]) * alpha,
            "heading": before["heading"] + (after["heading"] - before["heading"]) * alpha,
            "pitch": before["pitch"] + (after["pitch"] - before["pitch"]) * alpha,
            "fov": before.get("fov", 70) + (after.get("fov", 70) - before.get("fov", 70)) * alpha
        }
    
    def stop(self):
        """Arrête le serveur et nettoie les ressources"""
        print("[PlanetEngine] Arrêt du serveur...")
        self.server_running = False
        
        # Purge cache si trop gros
        if self.tile_cache.get_size_mb() > 500:
            self.tile_cache.purge_lru(400)


if __name__ == "__main__":
    print("=" * 80)
    print("  PLANET ENGINE PREMIUM - Test du serveur")
    print("=" * 80)
    
    engine = PlanetEngine()
    
    # Test 1: Health check
    print("\n[Test 1] Health check:")
    health = engine.health()
    for key, value in health.items():
        print(f"  {key}: {value}")
    
    # Test 2: Geocoding
    print("\n[Test 2] Geocoding:")
    coords = engine.geocode("Geneva, Switzerland")
    if coords:
        engine.set_view(coords[0], coords[1], 50000, heading=45, pitch=-60)
    
    # Test 3: Path
    print("\n[Test 3] Add path:")
    keyframes = [
        {"t": 0.0, "lat": 46.2044, "lon": 6.1432, "alt": 500000, "heading": 0, "pitch": -90, "fov": 70},
        {"t": 5.0, "lat": 46.2044, "lon": 6.1432, "alt": 50, "heading": 45, "pitch": -45, "fov": 90}
    ]
    engine.add_path(keyframes)
    
    # Test 4: Serveur
    print("\n[Test 4] Démarrage serveur:")
    if FASTAPI_AVAILABLE:
        engine.start_local_server(auto_open=False)
        print(f"\n  ✓ Serveur actif: http://localhost:{engine.port}")
        print("  ✓ Test health: http://localhost:8765/health")
        print("\n  Appuyez sur Ctrl+C pour arrêter...")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            engine.stop()
            print("\n[PlanetEngine] Arrêté")
    else:
        print("  ✗ FastAPI non disponible")
    
    print("\n" + "=" * 80)

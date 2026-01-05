"""
Demo PREMIUM PlanetEngine - Test complet du serveur HTTP
=========================================================

Test toutes les fonctionnalités:
- Geocoding avec cache
- Provider detection (Cesium/MapTiler/MapLibre)
- Serveur FastAPI
- API REST (/health, /set_camera, /add_path)
- WebGlobe.html + WebGlobeController.js
"""

import sys
import time
from pathlib import Path

# Ajouter parent au path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from Prestige.DroneLikeVision.PlanetEngine import PlanetEngine


def main():
    print("=" * 80)
    print("  PLANET ENGINE PREMIUM - Demo complète")
    print("=" * 80)
    
    # Initialiser
    engine = PlanetEngine()
    
    # Test 1: Health check
    print("\n[1/6] Health Check:")
    health = engine.health()
    print(f"  Provider: {health['provider']}")
    print(f"  Reason: {health['reason']}")
    print(f"  Elevation: {health['has_elevation']}")
    print(f"  Buildings: {health['has_buildings']}")
    print(f"  3D Tiles: {health['has_3d_tiles']}")
    print(f"  Cache size: {health['cache_size_mb']} MB")
    print(f"  Attribution: {health['attribution']}")
    
    # Test 2: Geocoding
    print("\n[2/6] Geocoding:")
    locations = [
        "Geneva, Switzerland",
        "New York, USA",
        "Tokyo, Japan"
    ]
    
    for address in locations:
        coords = engine.geocode(address)
        if coords:
            print(f"  ✓ {address}: {coords[0]:.4f}°, {coords[1]:.4f}°")
        else:
            print(f"  ✗ {address}: Failed")
        time.sleep(1)  # Rate limiting
    
    # Test 3: Camera control
    print("\n[3/6] Camera Control:")
    engine.set_view(
        lat=46.2044,
        lon=6.1432,
        alt_m=50000,
        heading=45,
        pitch=-60,
        fov=70
    )
    print(f"  Camera: {engine.camera}")
    
    # Test 4: Path avec keyframes
    print("\n[4/6] Path (keyframes):")
    keyframes = [
        {"t": 0.0, "lat": 46.2044, "lon": 6.1432, "alt": 500000, "heading": 0, "pitch": -90, "fov": 70},
        {"t": 2.5, "lat": 46.2044, "lon": 6.1432, "alt": 100000, "heading": 15, "pitch": -75, "fov": 75},
        {"t": 5.0, "lat": 46.2044, "lon": 6.1432, "alt": 50, "heading": 45, "pitch": -45, "fov": 90}
    ]
    engine.add_path(keyframes)
    
    # Interpolation test
    for t in [0.0, 1.0, 2.5, 4.0, 5.0]:
        camera = engine._interpolate_camera(t)
        print(f"  t={t:.1f}s: alt={camera['alt']:.0f}m, pitch={camera['pitch']:.0f}°")
    
    # Test 5: Serveur HTTP
    print("\n[5/6] Serveur HTTP:")
    success = engine.start_local_server(port=8765, auto_open=False)
    
    if success:
        print(f"  ✓ Serveur actif sur http://localhost:{engine.port}")
        print("\n  Endpoints disponibles:")
        print("    GET  /           - WebGlobe.html")
        print("    GET  /health     - Health check")
        print("    POST /set_camera - Définir caméra")
        print("    POST /add_path   - Ajouter trajectoire")
        print("    POST /draw_at_t  - Interpoler au temps t")
        print("    GET  /render_frame - Screenshot PNG")
        
        # Test 6: API REST
        print("\n[6/6] Test API REST:")
        print("  Test avec curl ou navigateur:")
        print(f"    curl http://localhost:{engine.port}/health")
        print(f"    curl -X POST http://localhost:{engine.port}/set_camera -H 'Content-Type: application/json' -d '{{\"lat\":46.2,\"lon\":6.1,\"alt\":50000}}'")
        
        print("\n" + "=" * 80)
        print("  SERVEUR ACTIF - Ouvrez http://localhost:8765 dans votre navigateur")
        print("  Appuyez sur Ctrl+C pour arrêter")
        print("=" * 80)
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n[PlanetEngine] Arrêt du serveur...")
            engine.stop()
            print("[PlanetEngine] ✓ Arrêté")
    else:
        print("  ✗ Serveur n'a pas pu démarrer (FastAPI manquant?)")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

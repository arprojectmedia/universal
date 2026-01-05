"""
Test Smoke - Tests rapides pour DroneLike Vision
Vérifie que tous les modules s'importent et fonctionnent
"""

import sys
from pathlib import Path

# Ajouter parent au path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

def test_imports():
    """Test que tous les modules s'importent"""
    print("[TEST] Testing imports...")
    
    try:
        from Prestige.DroneLikeVision import DroneLikeEngine, DroneLikeRenderer, DroneLikeInterface
        print("  ✓ DroneLikeCore modules OK")
    except ImportError as e:
        print(f"  ✗ DroneLikeCore import failed: {e}")
        return False
    
    try:
        from Prestige.DroneLikeVision.PlanetEngine import PlanetEngine
        print("  ✓ PlanetEngine OK")
    except ImportError as e:
        print(f"  ✗ PlanetEngine import failed: {e}")
        return False
    
    try:
        from Prestige.DroneLikeVision.Renderer import RendererPREMIUM, QUALITY_PRESETS
        print("  ✓ Renderer PREMIUM OK")
    except ImportError as e:
        print(f"  ✗ Renderer import failed: {e}")
        return False
    
    try:
        from Prestige.DroneLikeVision.Exporter import ExporterPREMIUM, ExportMetadata
        print("  ✓ Exporter PREMIUM OK")
    except ImportError as e:
        print(f"  ✗ Exporter import failed: {e}")
        return False
    
    return True


def test_planet_engine():
    """Test PlanetEngine PREMIUM"""
    print("\n[TEST] Testing PlanetEngine PREMIUM...")
    
    try:
        from Prestige.DroneLikeVision.PlanetEngine import PlanetEngine
        
        engine = PlanetEngine()
        
        # Test 1: Health check
        health = engine.health()
        assert health['provider'] in ['cesium', 'maptiler', 'maplibre'], "Invalid provider"
        print(f"  ✓ Provider detected: {health['provider']}")
        print(f"  ✓ Elevation: {health['has_elevation']}, Buildings: {health['has_buildings']}")
        
        # Test 2: Geocoding
        if health['geocoding_available']:
            coords = engine.geocode("Geneva, Switzerland")
            if coords:
                print(f"  ✓ Geocoding OK: {coords}")
            else:
                print("  ⚠ Geocoding failed (rate limit?)")
        
        # Test 3: Camera control
        engine.set_view(46.2044, 6.1432, 50000, heading=45, pitch=-60, fov=70)
        camera = engine.camera
        assert camera.latitude == 46.2044, "Latitude not set"
        assert camera.altitude_m == 50000, "Altitude not set"
        print(f"  ✓ Camera set: {camera.latitude:.2f}°, {camera.longitude:.2f}°, {camera.altitude_m}m")
        
        # Test 4: Path keyframes
        keyframes = [
            {"t": 0.0, "lat": 46.2044, "lon": 6.1432, "alt": 500000, "heading": 0, "pitch": -90, "fov": 70},
            {"t": 5.0, "lat": 46.2044, "lon": 6.1432, "alt": 50, "heading": 45, "pitch": -45, "fov": 90}
        ]
        engine.add_path(keyframes)
        assert len(engine.keyframes) == 2, "Keyframes not added"
        print(f"  ✓ Path added: {len(engine.keyframes)} keyframes")
        
        print("  ✓ PlanetEngine PREMIUM tests passed")
        return True
        
    except Exception as e:
        print(f"  ✗ PlanetEngine test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_renderer():
    """Test Renderer PREMIUM"""
    print("\n[TEST] Testing Renderer PREMIUM...")
    
    try:
        from Prestige.DroneLikeVision.Renderer import RendererPREMIUM, QUALITY_PRESETS
        
        # Test 1: Initialization
        renderer = RendererPREMIUM()
        print(f"  ✓ Renderer initialized (GPU: {renderer.gpu_info['name']}, score: {renderer.gpu_info['score']}/10)")
        
        # Test 2: Quality presets available
        assert "preview" in QUALITY_PRESETS, "Preview preset missing"
        assert "final" in QUALITY_PRESETS, "Final preset missing"
        assert "ultra" in QUALITY_PRESETS, "Ultra preset missing"
        print(f"  ✓ Quality presets: {list(QUALITY_PRESETS.keys())}")
        
        # Test 3: Plan interpolation
        plan = [
            {"t": 0.0, "lat": 46.2044, "lon": 6.1432, "alt": 500000, "heading": 0, "pitch": -90, "fov": 70},
            {"t": 1.0, "lat": 46.2044, "lon": 6.1432, "alt": 50, "heading": 45, "pitch": -45, "fov": 90}
        ]
        camera = renderer._interpolate_plan(plan, 0.5)
        assert abs(camera['alt'] - 250025) < 100, f"Interpolation error: {camera['alt']}"
        print(f"  ✓ Interpolation working (t=0.5 → alt={camera['alt']:.0f}m)")
        
        # Test 4: GPU adaptation
        quality = QUALITY_PRESETS["final"]
        adjusted = renderer._adjust_quality_for_gpu(quality)
        assert adjusted.render_scale > 0, "RenderScale invalid"
        print(f"  ✓ GPU adaptation: renderScale={adjusted.render_scale:.2f}")
        
        print("  ✓ Renderer PREMIUM tests passed")
        return True
        
    except Exception as e:
        print(f"  ✗ Renderer test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_exporter():
    """Test Exporter PREMIUM"""
    print("\n[TEST] Testing Exporter PREMIUM...")
    
    try:
        from Prestige.DroneLikeVision.Exporter import ExporterPREMIUM, ExportMetadata
        from PIL import Image
        
        # Test 1: Initialization + codec detection
        exporter = ExporterPREMIUM("test_output")
        print(f"  ✓ Exporter initialized (FFmpeg: {exporter.ffmpeg_available})")
        
        if exporter.ffmpeg_available:
            print(f"  ✓ Codecs available: {list(exporter.codecs_available.keys())}")
        
        # Test 2: Export frames (basic)
        test_frames = [
            Image.new('RGB', (100, 100), (i * 25, 50, 100))
            for i in range(5)
        ]
        
        paths = exporter.export_frames(test_frames, prefix="test")
        assert len(paths) == 5, f"Expected 5 paths, got {len(paths)}"
        print(f"  ✓ Exported 5 frames")
        
        # Test 3: Metadata creation
        metadata = ExportMetadata(
            location="Test Location",
            provider="test",
            backend="GPU"
        )
        assert metadata.project == "DroneLike Vision", "Project name incorrect"
        print(f"  ✓ Metadata creation working")
        
        print("  ✓ Exporter PREMIUM tests passed")
        return True
        
    except Exception as e:
        print(f"  ✗ Exporter test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
        traceback.print_exc()
        return False


def test_presets():
    """Test que les presets se chargent"""
    print("\n[TEST] Testing presets...")
    
    try:
        import json
        preset_dir = Path(__file__).parent.parent / "presets"
        
        presets_found = list(preset_dir.glob("*.json"))
        assert len(presets_found) >= 2, f"Expected at least 2 presets, found {len(presets_found)}"
        
        for preset_file in presets_found:
            with open(preset_file, 'r') as f:
                data = json.load(f)
            
            assert 'name' in data, f"Preset {preset_file.name} missing 'name'"
            assert 'camera' in data, f"Preset {preset_file.name} missing 'camera'"
            
            print(f"  ✓ Preset '{data['name']}' OK")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Presets test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Lance tous les tests smoke"""
    print("=" * 60)
    print("  DRONELIKE VISION - SMOKE TESTS")
    print("=" * 60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("PlanetEngine", test_planet_engine()))
    results.append(("Renderer", test_renderer()))
    results.append(("Exporter", test_exporter()))
    results.append(("Presets", test_presets()))
    
    # Résumé
    print("\n" + "=" * 60)
    print("  RESULTS")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {test_name:20s} {status}")
    
    print("=" * 60)
    print(f"  Total: {passed}/{total} tests passed")
    print("=" * 60)
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

"""
Test DroneLike PREMIUM - Preview et Export Final
Exemples: Lac Léman (5s preview) et Central Park (10s cinéma 4K/60)
"""
import sys
from pathlib import Path

# Add universal path
sys.path.insert(0, str(Path(__file__).parent / 'universal' / 'Prestige' / 'DroneLikeVision'))

try:
    from DroneLikeCore import DroneLikePREMIUM  # type: ignore
except ImportError as e:
    print(f"[ERROR] Cannot import DroneLikeCore: {e}")
    print("Make sure you're running from the project root directory")
    sys.exit(1)
import json
from datetime import datetime

def load_preset(preset_name: str) -> dict:
    """Load preset JSON file"""
    preset_path = Path(__file__).parent / 'universal' / 'Prestige' / 'DroneLikeVision' / 'presets' / preset_name
    with open(preset_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def convert_preset_to_plan(preset: dict, duration: float = 10.0, quality: str = 'preview') -> dict:
    """
    Convert old preset format to run_plan() API format
    
    Args:
        preset: Original preset with planet/camera/zoom_trajectory structure
        duration: Override duration
        quality: 'preview' or 'final'
    
    Returns:
        Plan dict compatible with run_plan()
    """
    # Extract location from camera
    camera = preset.get('camera', {})
    metadata = preset.get('metadata', {})
    
    plan = {
        'location': {
            'lat': camera.get('latitude', 0.0),
            'lon': camera.get('longitude', 0.0),
            'name': metadata.get('location_name', 'Unknown')
        },
        'duration': duration,
        'datetime': datetime.now(),
        'quality': quality
    }
    
    # Add trajectory if specified
    zoom = preset.get('zoom_trajectory', {})
    if zoom:
        plan['trajectory'] = {
            'type': zoom.get('trajectory_type', 'exponential'),
            'start_altitude_km': zoom.get('start_altitude_km', 100.0),
            'end_altitude_km': zoom.get('end_altitude_km', 0.1)
        }
    
    return plan

def test_preview_lac_leman():
    """Test 1: Preview 5s sur le Léman"""
    print("=" * 70)
    print("TEST 1: Preview 5s - Lac Léman")
    print("=" * 70)
    
    try:
        # Load preset
        preset = load_preset('example_lac_leman.json')
        print(f"✓ Preset loaded: {preset.get('name', 'Unknown')}")
        
        # Convert to plan
        plan = convert_preset_to_plan(preset, duration=5.0, quality='preview')
        print(f"✓ Plan created: {plan['location']['name']} ({plan['location']['lat']:.4f}, {plan['location']['lon']:.4f})")
        
        # Initialize PREMIUM engine
        engine = DroneLikePREMIUM()
        print(f"✓ DroneLike PREMIUM initialized")
        
        # Run preview
        print("\n[Running preview...]")
        result = engine.run_plan(plan, preview=True, export_codec='h264')
        
        print("\n✓ Preview completed!")
        print(f"  - Preview path: {result.get('preview_path', 'N/A')}")
        print(f"  - Log file: {result.get('log_file', 'N/A')}")
        print(f"  - Statistics: {result.get('statistics', {})}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Preview failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_final_central_park():
    """Test 2: Final cinéma 4K/60 Central Park"""
    print("\n" + "=" * 70)
    print("TEST 2: Final Cinéma 4K/60 - Central Park")
    print("=" * 70)
    
    try:
        # Load preset
        preset = load_preset('example_central_park.json')
        print(f"✓ Preset loaded: {preset.get('name', 'Unknown')}")
        
        # Convert to plan with final quality
        plan = convert_preset_to_plan(preset, duration=10.0, quality='final')
        print(f"✓ Plan created: {plan['location']['name']} ({plan['location']['lat']:.4f}, {plan['location']['lon']:.4f})")
        
        # Initialize PREMIUM engine
        engine = DroneLikePREMIUM()
        print(f"✓ DroneLike PREMIUM initialized")
        
        # Run final export with ProRes
        print("\n[Running final export ProRes 4K/60...]")
        result = engine.run_plan(plan, preview=False, export_codec='prores')
        
        print("\n✓ Final export completed!")
        print(f"  - Final path: {result.get('final_path', 'N/A')}")
        print(f"  - Export result: {result.get('export_result', 'N/A')}")
        print(f"  - Log file: {result.get('log_file', 'N/A')}")
        print(f"  - Statistics: {result.get('statistics', {})}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Final export failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚁 DroneLike PREMIUM - Tests Preview & Export Final")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Test 1: Preview Lac Léman
    success1 = test_preview_lac_leman()
    
    # Test 2: Final Central Park
    success2 = test_final_central_park()
    
    # Summary
    print("\n" + "=" * 70)
    print("RÉSUMÉ DES TESTS")
    print("=" * 70)
    print(f"Test 1 (Preview Lac Léman): {'✓ PASSED' if success1 else '✗ FAILED'}")
    print(f"Test 2 (Final Central Park): {'✓ PASSED' if success2 else '✗ FAILED'}")
    print(f"\nGlobal: {'✓ ALL TESTS PASSED' if success1 and success2 else '✗ SOME TESTS FAILED'}")

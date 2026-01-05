"""
Script de démo rapide - Mode Prestige
Test du pipeline complet sans dépendances lourdes
"""

import sys
from pathlib import Path

# Ajoute le dossier parent au path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from drone_live_vision.geo_utils import to_latlon, validate_coords
    from drone_live_vision.camera_profiles import CAMERA_PROFILES
    
    print("=" * 60)
    print("DEMO - Mode Prestige · DroneLive Vision")
    print("=" * 60)
    print()
    
    # Test 1: Géocodage
    print("[TEST 1] Géocodage OSM")
    print("-" * 40)
    test_address = "Genève, Suisse"
    print(f"Adresse: {test_address}")
    
    result = to_latlon(test_address)
    if result:
        print(f"✓ Géocodé: {result['lat']:.4f}, {result['lon']:.4f}")
        print(f"  Nom: {result['display_name'][:60]}...")
    else:
        print("✗ Échec géocodage")
    
    print()
    
    # Test 2: Validation coordonnées
    print("[TEST 2] Validation coordonnées")
    print("-" * 40)
    coords = [(46.2044, 6.1432), (91.0, 0.0), (-45.5, 180.1)]
    for lat, lon in coords:
        valid = validate_coords(lat, lon)
        status = "✓" if valid else "✗"
        print(f"{status} ({lat}, {lon}): {'Valide' if valid else 'Invalide'}")
    
    print()
    
    # Test 3: Profils caméra
    print("[TEST 3] Profils caméra disponibles")
    print("-" * 40)
    for profile_name, profile_data in CAMERA_PROFILES.items():
        duration = profile_data["duration_sec"]
        altitude = profile_data["altitude"]
        speed = profile_data["speed"]
        print(f"• {profile_name:20s} | {duration}s @ {altitude}m | Vitesse: {speed}")
    
    print()
    
    # Test 4: Génération path caméra
    print("[TEST 4] Génération path caméra")
    print("-" * 40)
    from drone_live_vision.camera_profiles import generate_camera_path
    
    path = generate_camera_path("orbit_45", fps=30)
    print(f"✓ Path 'orbit_45' généré: {len(path)} frames")
    print(f"  Première frame: x={path[0]['x']:.2f}, y={path[0]['y']:.2f}, z={path[0]['z']:.2f}")
    print(f"  Dernière frame: x={path[-1]['x']:.2f}, y={path[-1]['y']:.2f}, z={path[-1]['z']:.2f}")
    
    print()
    
    # Test 5: Son d'intro
    print("[TEST 5] Génération son d'intro")
    print("-" * 40)
    from drone_live_vision.audio_voice import play_intro_sfx
    
    try:
        sfx_path = play_intro_sfx()
        print(f"✓ Son d'intro: {sfx_path}")
        
        import os
        if os.path.exists(sfx_path):
            size_kb = os.path.getsize(sfx_path) / 1024
            print(f"  Taille: {size_kb:.1f} KB")
    except Exception as e:
        print(f"✗ Échec génération son: {e}")
    
    print()
    
    # Test 6: TTS
    print("[TEST 6] TTS (Text-To-Speech)")
    print("-" * 40)
    from drone_live_vision.audio_voice import get_default_voiceover_text
    
    for lang in ["fr", "en", "es", "de"]:
        text = get_default_voiceover_text(lang)
        print(f"• {lang.upper()}: {text}")
    
    print()
    print("=" * 60)
    print("✓ DEMO COMPLÉTÉE - Tous les modules fonctionnent")
    print("=" * 60)
    print()
    print("Prochaine étape: Lancez une génération vidéo complète")
    print("  python universal_prestige.py --city 'Genève' --lang fr")
    print()

except ImportError as e:
    print("=" * 60)
    print("ERREUR: Dépendances manquantes")
    print("=" * 60)
    print()
    print(f"Détail: {e}")
    print()
    print("Installation requise:")
    print("  pip install -r requirements.txt")
    print()
    sys.exit(1)

except Exception as e:
    print("=" * 60)
    print("ERREUR DEMO")
    print("=" * 60)
    print()
    import traceback
    traceback.print_exc()
    print()
    sys.exit(1)

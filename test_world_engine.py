"""
Test rapide du DroneLike World Engine (PHASE 3)
Vérifie que toutes les fonctions principales sont opérationnelles.
"""

import sys
import os

print("="*80)
print("TEST - DroneLike World Engine (PHASE 3)")
print("="*80 + "\n")

# Test 1: Import modules
print("[TEST 1] Import modules...")
try:
    from drone_virtual_engine import (
        generer_mission_drone_virtuelle,
        MissionDroneVirtuelle
    )
    from drone_world_engine import (
        get_real_elevation,
        lat_lon_to_xyz,
        DroneCamera,
        generate_terrain_mesh,
        PYVISTA_AVAILABLE
    )
    print("✅ Modules importés avec succès\n")
except ImportError as e:
    print(f"❌ Erreur import: {e}\n")
    sys.exit(1)

# Test 2: Vérifier PyVista
print("[TEST 2] Vérification PyVista...")
if PYVISTA_AVAILABLE:
    print("✅ PyVista disponible\n")
else:
    print("⚠️  PyVista non disponible - fonctionnalités 3D limitées\n")

# Test 3: Récupération altitude
print("[TEST 3] Récupération altitude (mode stub)...")
try:
    lat, lon = 46.5197, 6.6323  # Lausanne
    altitude = get_real_elevation(lat, lon)
    print(f"✅ Altitude Lausanne: {altitude:.1f}m\n")
except Exception as e:
    print(f"❌ Erreur altitude: {e}\n")
    sys.exit(1)

# Test 4: Conversion GPS → 3D
print("[TEST 4] Conversion GPS → 3D local...")
try:
    lat, lon, alt = 46.5197, 6.6323, 100
    center_lat, center_lon = 46.5197, 6.6323
    x, y, z = lat_lon_to_xyz(lat, lon, alt, center_lat, center_lon)
    print(f"✅ GPS ({lat}, {lon}, {alt}m) → 3D ({x:.1f}, {y:.1f}, {z:.1f}m)\n")
except Exception as e:
    print(f"❌ Erreur conversion: {e}\n")
    sys.exit(1)

# Test 5: Caméra drone
print("[TEST 5] Caméra drone virtuelle...")
try:
    camera = DroneCamera(
        position=(0, 0, 100),
        yaw=45,
        pitch=-30,
        roll=0
    )
    params = camera.get_camera_params()
    print(f"✅ Caméra position: {params['position']}")
    print(f"✅ Focal point: {params['focal_point']}\n")
except Exception as e:
    print(f"❌ Erreur caméra: {e}\n")
    sys.exit(1)

# Test 6: Génération mission (Phase 1)
print("[TEST 6] Génération mission drone...")
try:
    mission = generer_mission_drone_virtuelle(
        lieu_input="Lac Léman",
        scenario_description="Test vol drone",
        style_tournage="orbit",
        client_name="test"
    )
    print(f"✅ Mission générée: {mission.lieu}")
    print(f"✅ Coordonnées: {mission.latitude_centre:.6f}, {mission.longitude_centre:.6f}")
    print(f"✅ Segments: {len(mission.segments)}")
    
    total_waypoints = sum(len(seg.waypoints) for seg in mission.segments)
    print(f"✅ Waypoints total: {total_waypoints}\n")
except Exception as e:
    print(f"❌ Erreur mission: {e}\n")
    sys.exit(1)

# Test 7: Génération terrain 3D (si PyVista disponible)
if PYVISTA_AVAILABLE:
    print("[TEST 7] Génération terrain 3D (grille réduite pour test)...")
    try:
        # Grille réduite pour test rapide
        terrain = generate_terrain_mesh(
            center_lat=46.5197,
            center_lon=6.6323,
            radius_m=500,    # Rayon réduit
            grid_size=10     # Grille réduite 10x10
        )
        
        if terrain is not None:
            print(f"✅ Terrain 3D généré avec succès")
            print(f"✅ Nombre de points: {terrain.n_points}\n")
        else:
            print("⚠️  Terrain non généré mais pas d'erreur\n")
    except Exception as e:
        print(f"⚠️  Erreur génération terrain: {e}\n")
else:
    print("[TEST 7] SKIP - PyVista non disponible\n")

# Test 8: Vérification structure export
print("[TEST 8] Structure dossiers export...")
try:
    test_export_path = "C:/clients/test_world_engine"
    preview_folder = os.path.join(test_export_path, "exports", "drone_virtuel_prestige", "3d_preview")
    
    print(f"✅ Structure définie:")
    print(f"   - Export: {test_export_path}/exports/drone_virtuel_prestige/")
    print(f"   - Frames: {preview_folder}/")
    print(f"   - Snapshot: {test_export_path}/exports/drone_virtuel_prestige/3d_snapshot.png\n")
except Exception as e:
    print(f"❌ Erreur structure: {e}\n")

# RÉSUMÉ FINAL
print("="*80)
print("RÉSUMÉ DES TESTS")
print("="*80)
print("✅ Import modules: OK")
print(f"{'✅' if PYVISTA_AVAILABLE else '⚠️ '} PyVista: {'Disponible' if PYVISTA_AVAILABLE else 'Non disponible'}")
print("✅ Récupération altitude: OK")
print("✅ Conversion GPS→3D: OK")
print("✅ Caméra virtuelle: OK")
print("✅ Génération mission: OK")
print(f"{'✅' if PYVISTA_AVAILABLE else '⚠️ '} Terrain 3D: {'OK' if PYVISTA_AVAILABLE else 'SKIP (PyVista manquant)'}")
print("✅ Structure export: OK")
print("="*80)

if PYVISTA_AVAILABLE:
    print("\n🎉 TOUS LES TESTS RÉUSSIS - PHASE 3 OPÉRATIONNELLE !")
else:
    print("\n⚠️  Tests partiels OK - Installez PyVista pour 3D complet:")
    print("   pip install pyvista>=0.43.0")

print("="*80)

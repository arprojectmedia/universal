#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MINI DRONE CHECK - Test simple post-Phase P7.3
Vérifie que le moteur drone virtuel fonctionne SANS dépendances optionnelles.

Ce script ne modifie AUCUN fichier existant.
Il utilise uniquement les modules natifs du projet.
"""

import sys
import os

print("\n" + "="*70)
print("MINI DRONE CHECK - Vérification Moteur Drone Virtuel")
print("="*70 + "\n")

# ============================================================================
# TEST 1: Chargement du moteur drone
# ============================================================================

print("[TEST 1] Chargement moteur drone virtuel...")

try:
    from drone_virtual_engine import (
        Waypoint,
        SegmentDeVol,
        MissionDroneVirtuelle
    )
    print("[OK] Moteur drone chargé (classes: Waypoint, SegmentDeVol, MissionDroneVirtuelle)")
except ImportError as e:
    print(f"[ERROR] Impossible de charger le moteur drone: {e}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Erreur inattendue lors du chargement: {e}")
    sys.exit(1)

# ============================================================================
# TEST 2: Création waypoints de base
# ============================================================================

print("\n[TEST 2] Création waypoints de base...")

try:
    # Waypoint 1: Point de départ
    wp1 = Waypoint(
        latitude=48.8566,      # Paris centre
        longitude=2.3522,
        altitude_m=50.0,
        vitesse_m_s=5.0,
        duree_s=3.0,
        yaw_deg=0.0,
        pitch_deg=-20.0,
        roll_deg=0.0,
        type_mouvement="static"
    )
    
    # Waypoint 2: Déplacement avant
    wp2 = Waypoint(
        latitude=48.8576,
        longitude=2.3532,
        altitude_m=60.0,
        vitesse_m_s=8.0,
        duree_s=5.0,
        yaw_deg=45.0,
        pitch_deg=-30.0,
        roll_deg=5.0,
        type_mouvement="flyby"
    )
    
    # Waypoint 3: Orbit
    wp3 = Waypoint(
        latitude=48.8586,
        longitude=2.3542,
        altitude_m=70.0,
        vitesse_m_s=6.0,
        duree_s=8.0,
        yaw_deg=90.0,
        pitch_deg=-45.0,
        roll_deg=10.0,
        type_mouvement="orbit"
    )
    
    print(f"[OK] 3 waypoints créés:")
    print(f"     - WP1: static (alt={wp1.altitude_m}m, durée={wp1.duree_s}s)")
    print(f"     - WP2: flyby (alt={wp2.altitude_m}m, vitesse={wp2.vitesse_m_s}m/s)")
    print(f"     - WP3: orbit (alt={wp3.altitude_m}m, yaw={wp3.yaw_deg}°)")

except Exception as e:
    print(f"[ERROR] Erreur création waypoints: {e}")
    sys.exit(1)

# ============================================================================
# TEST 3: Création segment de vol
# ============================================================================

print("\n[TEST 3] Création segment de vol...")

try:
    segment = SegmentDeVol(
        id_segment=1,
        nom="Approche cinématique",
        description="Test mini vol: départ -> flyby -> orbit",
        waypoints=[wp1, wp2, wp3]
    )
    
    duree = segment.duree_totale()
    nb_wp = segment.nombre_waypoints()
    
    print(f"[OK] Segment créé: '{segment.nom}'")
    print(f"     - Waypoints: {nb_wp}")
    print(f"     - Durée totale: {duree}s")
    print(f"     - Description: {segment.description}")

except Exception as e:
    print(f"[ERROR] Erreur création segment: {e}")
    sys.exit(1)

# ============================================================================
# TEST 4: Création mission complète
# ============================================================================

print("\n[TEST 4] Création mission drone complète...")

try:
    mission = MissionDroneVirtuelle(
        lieu="Paris Test Zone",
        latitude_centre=48.8566,
        longitude_centre=2.3522,
        segments=[segment],
        client_name="Test Client",
        scenario_description="Mini test post-Phase P7.3",
        style_tournage="cinematic"
    )
    
    print(f"[OK] Mission créée:")
    print(f"     - Lieu: {mission.lieu}")
    print(f"     - Client: {mission.client_name}")
    print(f"     - Segments: {len(mission.segments)}")
    print(f"     - Waypoints totaux: {mission.nombre_total_waypoints()}")
    print(f"     - Durée totale: {mission.duree_totale()}s")
    print(f"     - Date création: {mission.date_creation}")

except Exception as e:
    print(f"[ERROR] Erreur création mission: {e}")
    sys.exit(1)

# ============================================================================
# TEST 5: Export JSON (optionnel)
# ============================================================================

print("\n[TEST 5] Export JSON mission...")

try:
    mission_dict = mission.to_dict()
    
    # Vérifier structure JSON
    assert 'metadata' in mission_dict
    assert 'position_centrale' in mission_dict
    assert 'segments' in mission_dict
    
    print(f"[OK] Export JSON réussi:")
    print(f"     - Metadata: {len(mission_dict['metadata'])} clés")
    print(f"     - Position centrale: lat={mission_dict['position_centrale']['latitude']:.4f}")
    print(f"     - Segments exportés: {len(mission_dict['segments'])}")

except Exception as e:
    print(f"[ERROR] Erreur export JSON: {e}")
    sys.exit(1)

# ============================================================================
# TEST 6: Simulation de vol (calculs basiques)
# ============================================================================

print("\n[TEST 6] Simulation vol basique...")

try:
    print("[SIMULATION] Étapes de vol:")
    
    for i, wp in enumerate(segment.waypoints, 1):
        print(f"     Step {i}/{len(segment.waypoints)}: {wp.type_mouvement.upper()}")
        print(f"        Position: ({wp.latitude:.6f}, {wp.longitude:.6f})")
        print(f"        Altitude: {wp.altitude_m}m")
        print(f"        Caméra: yaw={wp.yaw_deg}°, pitch={wp.pitch_deg}°")
        print(f"        Durée: {wp.duree_s}s")
    
    print(f"[OK] Simulation {len(segment.waypoints)} steps terminée")

except Exception as e:
    print(f"[ERROR] Erreur simulation: {e}")
    sys.exit(1)

# ============================================================================
# RÉSULTAT FINAL
# ============================================================================

print("\n" + "="*70)
print("✓✓✓ MINI DRONE CHECK: TOUS LES TESTS PASS ✓✓✓")
print("="*70)
print("\nMoteur drone virtuel fonctionnel après Phase P7.3")
print("Aucune dépendance optionnelle requise")
print("Aucun fichier modifié\n")

sys.exit(0)

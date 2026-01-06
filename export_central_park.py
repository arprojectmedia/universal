#!/usr/bin/env python3
"""
Export Final Cinéma 4K/60 - Central Park
Usage rapide depuis la racine du projet
"""
import sys
from pathlib import Path

# Add path
sys.path.insert(0, str(Path(__file__).parent / 'universal' / 'Prestige' / 'DroneLikeVision'))

try:
    from DroneLikeCore import DroneLikePREMIUM  # type: ignore
except ImportError as e:
    print(f"[ERROR] Cannot import DroneLikeCore: {e}")
    print("Make sure you're running from the project root directory")
    sys.exit(1)
import json

# Load preset
plan = json.load(open('universal/Prestige/DroneLikeVision/presets/example_central_park.json'))

# Override for 10s final cinema
plan_config = {
    'location': {
        'lat': plan['camera']['latitude'],
        'lon': plan['camera']['longitude'],
        'name': plan['metadata']['location_name']
    },
    'duration': 10.0,
    'quality': 'final',
    'trajectory': {
        'type': plan['zoom_trajectory']['trajectory_type'],
        'start_altitude_km': plan['zoom_trajectory']['start_altitude_km'],
        'end_altitude_km': plan['zoom_trajectory']['end_altitude_km']
    }
}

# Run final with ProRes
dlv = DroneLikePREMIUM()
print("Final:", dlv.run_plan(plan_config, preview=False, export_codec='prores'))

#!/usr/bin/env python3
"""
Preview 5s sur le Lac Léman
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
plan = json.load(open('universal/Prestige/DroneLikeVision/presets/example_lac_leman.json'))

# Override for 5s preview
plan_config = {
    'location': {
        'lat': plan['camera']['latitude'],
        'lon': plan['camera']['longitude'],
        'name': plan['metadata']['location_name']
    },
    'duration': 5.0,
    'quality': 'preview',
    'trajectory': {
        'type': plan['zoom_trajectory']['trajectory_type'],
        'start_altitude_km': plan['zoom_trajectory']['start_altitude_km'],
        'end_altitude_km': plan['zoom_trajectory']['end_altitude_km']
    }
}

# Run
dlv = DroneLikePREMIUM()
print("Preview:", dlv.run_plan(plan_config, preview=True, export_codec='h264'))

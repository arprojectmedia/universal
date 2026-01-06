"""
Test validation PHASE 11 - Cinematic Engine
"""

print('[VALIDATION PHASE 11]')
print()

# Test 1: Imports
from cinematic_engine import (
    CinematicEngine,
    create_cinematic_from_session,
    RESOLUTION_FHD,
    FPS_STANDARD,
    COLOR_GRADE_PRESETS
)

print('[1/4] cinematic_engine imports: OK')
print(f'  - CinematicEngine: {CinematicEngine.__name__}')
print(f'  - create_cinematic_from_session: OK')
print(f'  - RESOLUTION_FHD: {RESOLUTION_FHD}')
print(f'  - FPS_STANDARD: {FPS_STANDARD}')
print()

# Test 2: Init engine
engine = CinematicEngine('test', fps=30)
print('[2/4] CinematicEngine init: OK')
print()

# Test 3: Color grading presets
print('[3/4] Color grading presets:')
for name in COLOR_GRADE_PRESETS.keys():
    print(f'  - {name}')
print()

# Test 4: Trajectoires
print('[4/4] Tests trajectoires:')

path_orbital = engine.cinematic_path_orbital((0, 0, 50), 30, 30, 5)
print(f'  - Orbital: {len(path_orbital.keyframes)} keyframes')

path_push = engine.cinematic_path_push_in((0, 0, 100), (0, 0, 10), 3)
print(f'  - Push-in: {len(path_push.keyframes)} keyframes')

path_pull = engine.cinematic_path_pull_back((0, 0, 20), (0, 0, 10), 4)
print(f'  - Pull-back: {len(path_pull.keyframes)} keyframes')

path_reveal = engine.cinematic_path_pan_reveal((0, 0, 50), (100, 100, 30), 6)
print(f'  - Reveal: {len(path_reveal.keyframes)} keyframes')

print()
print('[PHASE 11] ✅ Tous les tests passés!')

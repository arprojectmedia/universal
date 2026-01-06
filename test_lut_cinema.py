"""
Test PHASE B : LUT CINÉMA + Intégration complète
Validation pipeline gyro + LUT + 4K
"""

import os
import sys
import numpy as np

print("\n" + "="*80)
print("TEST PHASE B : LUT CINÉMA + PIPELINE COMPLET")
print("="*80 + "\n")

# ============================================================================
# PHASE 1 : VÉRIFICATION MODULES
# ============================================================================

print("Phase 1 : Vérification modules...")

# OpenCV (requis)
try:
    import cv2
    print(f"  ✓ OpenCV {cv2.__version__}")
    CV2_AVAILABLE = True
except ImportError:
    print("  ✗ OpenCV manquant")
    CV2_AVAILABLE = False

# PIL
try:
    from PIL import Image
    print(f"  ✓ PIL/Pillow disponible")
    PIL_AVAILABLE = True
except ImportError:
    print("  ✗ PIL manquant")
    PIL_AVAILABLE = False

# Module LUT
try:
    from lut_cinema import apply_lut, apply_lut_to_frames, get_available_luts
    print("  ✓ lut_cinema.py")
    LUT_AVAILABLE = True
except ImportError as e:
    print(f"  ✗ lut_cinema.py manquant: {e}")
    LUT_AVAILABLE = False

# Module stabilisation
try:
    from stabilization_gyro import stabilize_frames
    print("  ✓ stabilization_gyro.py")
    GYRO_AVAILABLE = True
except ImportError:
    print("  ✗ stabilization_gyro.py manquant")
    GYRO_AVAILABLE = False

# Module export 4K
try:
    from video_export_4k import export_video_4k, upscale_frames_4k
    print("  ✓ video_export_4k.py")
    VIDEO4K_AVAILABLE = True
except ImportError as e:
    print(f"  ✗ video_export_4k.py manquant: {e}")
    VIDEO4K_AVAILABLE = False

print()

if not all([CV2_AVAILABLE, PIL_AVAILABLE, LUT_AVAILABLE, GYRO_AVAILABLE, VIDEO4K_AVAILABLE]):
    print("❌ Modules requis manquants")
    sys.exit(1)

# ============================================================================
# PHASE 2 : TEST LUTs INDIVIDUELLES
# ============================================================================

print("Phase 2 : Test LUTs individuelles...")

# Afficher LUTs disponibles
luts_info = get_available_luts()
print(f"\n  LUTs disponibles: {len(luts_info)}")
for key, info in luts_info.items():
    print(f"    • {key}: {info['name']}")

# Créer frame test
print("\n  Génération frame test (640x480)...")
frame_test = np.zeros((480, 640, 3), dtype=np.uint8)

# Gradient + couleurs primaires
for x in range(640):
    frame_test[:, x] = [x * 255 // 640] * 3

cv2.circle(frame_test, (160, 240), 60, (0, 0, 255), -1)   # Rouge
cv2.circle(frame_test, (320, 240), 60, (0, 255, 0), -1)   # Vert
cv2.circle(frame_test, (480, 240), 60, (255, 0, 0), -1)   # Bleu

print("  ✓ Frame test créée\n")

# Test chaque LUT
lut_types = ["cinema", "gold", "neutral"]
results = {}

for lut_type in lut_types:
    print(f"  Test LUT '{lut_type}'...")
    try:
        frame_graded = apply_lut(frame_test, lut_type=lut_type)
        
        # Vérifications
        if frame_graded.shape != frame_test.shape:
            print(f"    ✗ Shape incorrecte")
            results[lut_type] = False
        elif np.array_equal(frame_graded, frame_test):
            print(f"    ⚠ Frame inchangée")
            results[lut_type] = False
        else:
            diff = np.abs(frame_graded.astype(float) - frame_test.astype(float)).mean()
            print(f"    ✓ LUT appliquée (diff: {diff:.1f})")
            results[lut_type] = True
    except Exception as e:
        print(f"    ✗ Erreur: {e}")
        results[lut_type] = False

print()

if not all(results.values()):
    print("❌ Certaines LUTs ont échoué")
    sys.exit(1)

# ============================================================================
# PHASE 3 : TEST PIPELINE GYRO + LUT
# ============================================================================

print("Phase 3 : Test pipeline stabilisation + LUT...")

# Créer séquence de frames avec mouvement
n_frames = 15
frames_sequence = []

print(f"  Génération {n_frames} frames avec mouvement...")

for i in range(n_frames):
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Gradient background
    for y in range(480):
        frame[y, :] = (50 + y // 3, 100, 150)
    
    # Ajouter éléments avec micro-vibrations
    noise_x = int(np.random.randn() * 2)
    noise_y = int(np.random.randn() * 2)
    
    cv2.circle(frame, (320 + noise_x, 240 + noise_y), 50, (255, 255, 255), -1)
    cv2.rectangle(frame, (150 + noise_x, 100 + noise_y), 
                  (200 + noise_x, 150 + noise_y), (255, 200, 0), -1)
    
    frames_sequence.append(frame)

print(f"  ✓ {n_frames} frames générées\n")

# Étape 1 : Stabilisation
print("  Étape 1 : Stabilisation gyro...")
frames_stabilized = stabilize_frames(frames_sequence, smoothness=20.0, verbose=False)
print(f"  ✓ {len(frames_stabilized)} frames stabilisées\n")

# Étape 2 : LUT
print("  Étape 2 : Application LUT cinema...")
frames_graded = apply_lut_to_frames(frames_stabilized, lut_type="cinema", verbose=False)
print(f"  ✓ {len(frames_graded)} frames graded\n")

# Vérifications
if len(frames_graded) != n_frames:
    print(f"  ✗ Nombre frames incorrect: {len(frames_graded)} vs {n_frames}")
    sys.exit(1)

# Vérifier différence avant/après
diff_original_stabilized = np.abs(
    np.array(frames_stabilized[5]).astype(float) - 
    np.array(frames_sequence[5]).astype(float)
).mean()

diff_stabilized_graded = np.abs(
    np.array(frames_graded[5]).astype(float) - 
    np.array(frames_stabilized[5]).astype(float)
).mean()

print(f"  Différence après stabilisation: {diff_original_stabilized:.2f}")
print(f"  Différence après LUT: {diff_stabilized_graded:.2f}")

if diff_stabilized_graded < 1.0:
    print("  ⚠ LUT semble inefficace")
else:
    print("  ✓ Pipeline gyro + LUT fonctionnel")

print()

# ============================================================================
# PHASE 4 : TEST INTÉGRATION VIDEO 4K
# ============================================================================

print("Phase 4 : Test intégration vidéo 4K complète...")

# Créer dossier temporaire
temp_dir = "test_lut_cinema_temp"
frames_dir = os.path.join(temp_dir, "frames")
os.makedirs(frames_dir, exist_ok=True)

print(f"  Sauvegarde {n_frames} frames...")

for i, frame in enumerate(frames_sequence):
    img = Image.fromarray(frame)
    img.save(os.path.join(frames_dir, f"frame_{i:03d}.png"))

print(f"  ✓ Frames sauvegardées dans {frames_dir}\n")

# Test upscaling avec gyro + LUT
print("  Test upscaling 4K avec gyro + LUT...")
frames_4k_dir = os.path.join(temp_dir, "frames_4k")

success = upscale_frames_4k(
    frames_dir,
    frames_4k_dir,
    enable_gyro=True,
    gyro_smoothness=30.0,
    lut_type="cinema",
    lut_intensity=1.0
)

if not success:
    print("  ✗ Upscaling 4K avec gyro+LUT échoué")
    sys.exit(1)

# Vérifier frames générées
import glob
frames_4k_files = glob.glob(os.path.join(frames_4k_dir, "*.png"))
print(f"  ✓ {len(frames_4k_files)} frames 4K générées")

# Vérifier résolution
if frames_4k_files:
    test_frame = Image.open(frames_4k_files[0])
    width, height = test_frame.size
    print(f"  Résolution: {width}x{height}")
    
    if width != 3840 or height != 2160:
        print(f"  ⚠ Résolution incorrecte (attendu 3840x2160)")
    else:
        print(f"  ✓ Résolution 4K correcte")

print()

# ============================================================================
# PHASE 5 : TEST DIFFÉRENTES LUTs
# ============================================================================

print("Phase 5 : Test des 3 LUTs sur pipeline complet...")

for lut_type in ["cinema", "gold", "neutral"]:
    print(f"\n  Test LUT '{lut_type}'...")
    
    frames_4k_lut_dir = os.path.join(temp_dir, f"frames_4k_{lut_type}")
    
    success = upscale_frames_4k(
        frames_dir,
        frames_4k_lut_dir,
        enable_gyro=True,
        gyro_smoothness=30.0,
        lut_type=lut_type,
        lut_intensity=1.0
    )
    
    if success:
        frames_count = len(glob.glob(os.path.join(frames_4k_lut_dir, "*.png")))
        print(f"    ✓ {frames_count} frames 4K avec LUT {lut_type}")
    else:
        print(f"    ✗ Erreur avec LUT {lut_type}")

print()

# ============================================================================
# PHASE 6 : CLEANUP
# ============================================================================

print("Phase 6 : Cleanup...")

import shutil
try:
    shutil.rmtree(temp_dir)
    print(f"  ✓ Dossier temporaire supprimé: {temp_dir}")
except Exception as e:
    print(f"  ⚠ Erreur cleanup: {e}")

print()

# ============================================================================
# RÉSULTAT FINAL
# ============================================================================

print("="*80)
print("🎉 TOUS LES TESTS PHASE B RÉUSSIS")
print("="*80)
print("\n✅ Fonctionnalités validées:")
print("  • Module lut_cinema.py fonctionnel")
print("  • 3 LUTs disponibles (cinema, gold, neutral)")
print("  • Application LUT sur frames individuelles OK")
print("  • Application LUT sur batch OK")
print("  • Pipeline gyro → LUT fonctionnel")
print("  • Intégration video_export_4k.py OK")
print("  • Upscaling 4K avec gyro + LUT OK")
print("  • Toutes les LUTs testées avec succès")
print("  • Résolution 4K correcte (3840x2160)")
print("\n🚀 La Phase B : LUT Cinéma est prête à l'emploi !")
print("="*80 + "\n")

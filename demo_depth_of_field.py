"""
DÉMONSTRATION DEPTH OF FIELD CINÉMATOGRAPHIQUE
===============================================
Démo visuelle du module depth_of_field.py avec comparaison de différentes ouvertures.
"""

import os
import sys
import numpy as np
import cv2
from pathlib import Path

print("="*80)
print("=== DÉMONSTRATION DEPTH OF FIELD CINÉMATOGRAPHIQUE ===")
print("="*80)

# Vérifier imports
try:
    from depth_of_field import (
        apply_dof_to_frames,
        get_dof_presets,
        CinematicDOF
    )
    print("✓ Module depth_of_field importé")
except ImportError as e:
    print(f"✗ Erreur import: {e}")
    sys.exit(1)

# ============================================================================
# CRÉER SCÈNE DE TEST
# ============================================================================
print("\n[ÉTAPE 1] Création scène de test...")

def create_test_scene(frame_idx: int, total_frames: int) -> np.ndarray:
    """Crée une scène avec objets à différentes profondeurs."""
    h, w = 1080, 1920
    frame = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Fond dégradé (loin)
    for i in range(h):
        intensity = int(30 + (i / h) * 40)
        frame[i, :] = (intensity, intensity, intensity + 10)
    
    # Sol avec grille (profondeur visible)
    for y in range(600, h, 40):
        # Perspective: lignes plus rapprochées vers le haut
        thickness = max(1, int(6 * (y - 600) / (h - 600)))
        cv2.line(frame, (0, y), (w, y), (80, 80, 80), thickness)
    
    for x in range(0, w, 60):
        # Lignes verticales avec perspective
        cv2.line(frame, (x, 600), (int(w/2 + (x-w/2)*1.5), h), (80, 80, 80), 2)
    
    # Objet LOIN (arrière-plan)
    cv2.rectangle(frame, (1600, 200), (1800, 400), (100, 100, 180), -1)
    cv2.putText(frame, "LOIN", (1620, 310), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (200, 200, 255), 3)
    
    # Bâtiment moyen-loin
    cv2.rectangle(frame, (1200, 300), (1400, 500), (120, 100, 100), -1)
    cv2.rectangle(frame, (1230, 330), (1270, 380), (200, 180, 100), -1)
    cv2.rectangle(frame, (1330, 330), (1370, 380), (200, 180, 100), -1)
    
    # Objet MOYEN (au focus - centre scène)
    t = frame_idx / total_frames
    car_x = int(700 + 100 * np.sin(t * 2 * np.pi))  # Oscille légèrement
    car_y = 550
    
    # Voiture (objet principal au focus)
    cv2.rectangle(frame, (car_x, car_y-40), (car_x+200, car_y+40), (0, 140, 220), -1)
    cv2.rectangle(frame, (car_x+20, car_y-30), (car_x+80, car_y-10), (150, 200, 255), -1)
    cv2.rectangle(frame, (car_x+120, car_y-30), (car_x+180, car_y-10), (150, 200, 255), -1)
    cv2.circle(frame, (car_x+50, car_y+40), 25, (40, 40, 40), -1)
    cv2.circle(frame, (car_x+150, car_y+40), 25, (40, 40, 40), -1)
    cv2.putText(frame, "FOCUS", (car_x+40, car_y), 
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    
    # Objet PROCHE (premier plan)
    cv2.rectangle(frame, (100, 700), (300, 900), (180, 100, 100), -1)
    cv2.rectangle(frame, (130, 730), (170, 780), (255, 180, 100), -1)
    cv2.rectangle(frame, (210, 730), (250, 780), (255, 180, 100), -1)
    cv2.putText(frame, "PROCHE", (120, 850), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    
    # Texte dans le ciel (très loin)
    cv2.putText(frame, f"Frame {frame_idx+1}/{total_frames}", 
                (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (200, 200, 200), 3)
    
    return frame

# Générer séquence
num_frames = 30
frames_original = []

print(f"Génération de {num_frames} frames...")
for i in range(num_frames):
    frame = create_test_scene(i, num_frames)
    frames_original.append(frame)
    
    if (i + 1) % 10 == 0:
        print(f"  {i+1}/{num_frames} frames générés")

print(f"✓ {len(frames_original)} frames créés (1920x1080)")

# ============================================================================
# APPLIQUER DOF - DIFFÉRENTES OUVERTURES
# ============================================================================
print("\n[ÉTAPE 2] Application DOF avec différentes ouvertures...")

# Test différentes ouvertures
apertures = {
    "f/1.4 (très peu de profondeur)": 1.4,
    "f/2.8 (portrait)": 2.8,
    "f/5.6 (équilibré)": 5.6,
    "f/11 (nette)": 11.0
}

results = {"ORIGINAL (sans DOF)": frames_original}

for aperture_name, aperture_value in apertures.items():
    print(f"\nTraitement: {aperture_name}")
    
    import time
    start = time.time()
    
    dof_engine = CinematicDOF(
        aperture=aperture_value,
        focal_length=50.0,
        focus_distance=7.0,  # Focus sur la voiture (moyen plan)
        bokeh_quality="balanced"
    )
    
    frames_dof = []
    for i, frame in enumerate(frames_original):
        frame_processed = dof_engine.process_frame(frame, focus_point=(0.5, 0.5))
        frames_dof.append(frame_processed)
    
    elapsed = time.time() - start
    results[aperture_name] = frames_dof
    print(f"  ✓ Traité en {elapsed:.2f}s ({elapsed/len(frames_original):.3f}s/frame)")

# ============================================================================
# TEST AVEC LES 3 PRESETS
# ============================================================================
print("\n[ÉTAPE 3] Test des 3 presets de qualité...")

presets_test = {
    "PRESET FAST": get_dof_presets("fast"),
    "PRESET BALANCED": get_dof_presets("balanced"),
    "PRESET CINEMATIC": get_dof_presets("cinematic")
}

for preset_name, preset in presets_test.items():
    print(f"\n{preset_name}: f/{preset['aperture']}, {preset['focal_length']}mm, {preset['bokeh_quality']}")
    
    import time
    start = time.time()
    
    frames_preset = apply_dof_to_frames(
        frames_original.copy(),
        **preset,
        verbose=False
    )
    
    elapsed = time.time() - start
    results[preset_name] = frames_preset
    print(f"  ✓ Traité en {elapsed:.2f}s ({elapsed/len(frames_original):.3f}s/frame)")

# ============================================================================
# SAUVEGARDER RÉSULTATS
# ============================================================================
print("\n[ÉTAPE 4] Sauvegarde comparaisons...")

output_dir = Path("demo_dof_output")
output_dir.mkdir(exist_ok=True)

# Sauvegarder quelques frames de comparaison
comparison_frames = [0, 10, 20]

for frame_idx in comparison_frames:
    print(f"\nFrame {frame_idx}:")
    
    # Créer comparaison 2x4 (8 versions)
    h, w = 1080, 1920
    h_half, w_half = h // 2, w // 2
    comparison = np.zeros((h * 2, w * 2, 3), dtype=np.uint8)
    
    # Layouts
    positions = [
        (0, 0),           # Top-left
        (0, w),           # Top-right
        (h, 0),           # Bottom-left
        (h, w),           # Bottom-right
    ]
    
    # Sélectionner 4 résultats à afficher
    selected_results = [
        ("ORIGINAL (sans DOF)", results["ORIGINAL (sans DOF)"][frame_idx]),
        ("f/1.4 (très peu de profondeur)", results["f/1.4 (très peu de profondeur)"][frame_idx]),
        ("f/2.8 (portrait)", results["f/2.8 (portrait)"][frame_idx]),
        ("f/11 (nette)", results["f/11 (nette)"][frame_idx])
    ]
    
    for idx, ((y, x), (name, frame)) in enumerate(zip(positions, selected_results)):
        # Redimensionner frame
        frame_resized = cv2.resize(frame, (w, h))
        
        # Ajouter label
        label_bg = frame_resized.copy()
        cv2.rectangle(label_bg, (10, 10), (w-10, 90), (0, 0, 0), -1)
        cv2.addWeighted(label_bg, 0.7, frame_resized, 0.3, 0, frame_resized)
        cv2.putText(frame_resized, name, (20, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 0), 3)
        
        comparison[y:y+h, x:x+w] = frame_resized
    
    # Sauvegarder
    output_path = output_dir / f"comparison_apertures_frame_{frame_idx:03d}.jpg"
    cv2.imwrite(str(output_path), comparison)
    print(f"  ✓ Sauvegardé: {output_path}")

# Sauvegarder comparaison presets
print(f"\nComparaison presets...")
for frame_idx in [15]:  # Frame milieu
    h, w = 1080, 1920
    comparison = np.zeros((h, w * 3, 3), dtype=np.uint8)
    
    preset_names = ["PRESET FAST", "PRESET BALANCED", "PRESET CINEMATIC"]
    
    for idx, name in enumerate(preset_names):
        frame = results[name][frame_idx]
        
        # Ajouter label
        frame = frame.copy()
        cv2.rectangle(frame, (10, 10), (w-10, 100), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (w-10, 100), (255, 255, 255), 3)
        cv2.putText(frame, name, (30, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 0), 4)
        
        comparison[:, idx*w:(idx+1)*w] = frame
    
    output_path = output_dir / f"comparison_presets_frame_{frame_idx:03d}.jpg"
    cv2.imwrite(str(output_path), comparison)
    print(f"  ✓ Sauvegardé: {output_path}")

# Sauvegarder séquences complètes
for result_name, frames in results.items():
    safe_name = result_name.replace(" ", "_").replace("/", "").replace("(", "").replace(")", "")
    result_dir = output_dir / safe_name
    result_dir.mkdir(exist_ok=True)
    
    print(f"\nSauvegarde séquence {result_name}...")
    for i, frame in enumerate(frames):
        output_path = result_dir / f"frame_{i:04d}.jpg"
        cv2.imwrite(str(output_path), frame)
    
    print(f"  ✓ {len(frames)} frames sauvegardés dans {result_dir}")

# ============================================================================
# CRÉER VIDÉO DE COMPARAISON (optionnel)
# ============================================================================
print("\n[ÉTAPE 5] Création vidéo de comparaison...")

try:
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    fps = 30
    
    # Vidéo side-by-side: Original vs f/2.8 vs f/1.4
    video_path = output_dir / "comparison_dof_apertures.mp4"
    video_writer = cv2.VideoWriter(str(video_path), fourcc, fps, (w*3, h))
    
    for i in range(len(frames_original)):
        frame_orig = results["ORIGINAL (sans DOF)"][i].copy()
        frame_f28 = results["f/2.8 (portrait)"][i].copy()
        frame_f14 = results["f/1.4 (très peu de profondeur)"][i].copy()
        
        # Ajouter labels
        cv2.putText(frame_orig, "ORIGINAL (tout net)", (50, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 255, 255), 4)
        cv2.putText(frame_f28, "f/2.8 PORTRAIT", (50, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 255, 255), 4)
        cv2.putText(frame_f14, "f/1.4 CINEMATIQUE", (50, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 255, 255), 4)
        
        # Combiner
        combined = np.hstack([frame_orig, frame_f28, frame_f14])
        video_writer.write(combined)
    
    video_writer.release()
    print(f"✓ Vidéo créée: {video_path}")
    
except Exception as e:
    print(f"⚠ Erreur création vidéo: {e}")

# ============================================================================
# RÉSULTATS
# ============================================================================
print("\n" + "="*80)
print("=== DÉMONSTRATION TERMINÉE ===")
print("="*80)
print(f"\nRésultats sauvegardés dans: {output_dir}")
print("\nFichiers créés:")
print(f"  • Images de comparaison avec différentes ouvertures")
print(f"  • Comparaison des 3 presets (fast/balanced/cinematic)")
print(f"  • {len(results)} dossiers avec séquences complètes")
print(f"  • 1 vidéo de comparaison side-by-side")
print("\nOuvrez les fichiers comparison_*.jpg pour voir l'effet!")
print("\nObservations attendues:")
print("  • f/1.4: Bokeh maximum, focus très sélectif (portrait/cinéma)")
print("  • f/2.8: Bokeh modéré, bon compromis (standard cinéma)")
print("  • f/5.6: Profondeur de champ moyenne (équilibré)")
print("  • f/11: Quasi tout net (paysage)")
print("\nLe DOF améliore la profondeur et le réalisme cinématographique! 📷")

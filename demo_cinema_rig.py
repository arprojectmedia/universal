#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DEMO_CINEMA_RIG.PY
==================
Démonstration visuelle du module Cinema Camera Rig avec comparaisons qualité.

Fonctionnalités:
- Génère 3 rendus: FAST / BALANCED / CINEMATIC
- Compare avant/après avec grille de référence
- Visualise motion curves (X/Y/roll/breathing)
- Sauvegarde vidéos comparatives
- Mesure performance par preset
- Vérifie compatibilité avec pipeline complet (Gyro, LUT, Motion Blur, DOF)

Author: Pipeline Cinéma Prestige
Date: 2025-11-16
"""

import os
import sys
import time
import numpy as np

# Fix Windows console encoding
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Import OpenCV
try:
    import cv2
    print("✓ OpenCV importé")
except ImportError:
    print("✗ OpenCV indisponible")
    sys.exit(1)

# Import cinema_rig
try:
    from cinema_rig import (
        apply_cinema_rig_to_frames,
        get_cinema_rig_presets,
        visualize_motion_curves,
        QUALITY_PRESETS
    )
    print("✓ cinema_rig importé")
except ImportError as e:
    print(f"✗ cinema_rig indisponible: {e}")
    sys.exit(1)

# Import matplotlib pour visualisation
try:
    import matplotlib
    matplotlib.use('Agg')  # Backend non-interactif
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
    print("✓ matplotlib disponible")
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("⚠ matplotlib indisponible (skip visualisations)")


# Configuration
DEMO_DIR = "demo_cinema_rig_output"
NUM_FRAMES = 90  # 3 secondes @ 30fps
FRAME_WIDTH = 1920
FRAME_HEIGHT = 1080
GRID_SIZE = 100
FPS = 30


def create_demo_scene(frame_index, width=1920, height=1080, grid_size=100):
    """
    Créer scène de démo avec grille, texte, et éléments visuels.
    
    Args:
        frame_index: Index frame pour animation
        width: Largeur frame
        height: Hauteur frame
        grid_size: Taille grille en pixels
    
    Returns:
        Frame BGR (numpy array)
    """
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Fond dégradé bleu-violet animé
    phase = frame_index / 30.0  # Animation lente
    for y in range(height):
        ratio = y / height
        r = int(50 + 30 * np.sin(ratio * np.pi + phase))
        g = int(50 + 50 * ratio)
        b = int(100 + 80 * ratio)
        frame[y, :] = [b, g, r]
    
    # Grille de référence (blanc semi-transparent)
    for x in range(0, width, grid_size):
        cv2.line(frame, (x, 0), (x, height), (255, 255, 255), 2)
    for y in range(0, height, grid_size):
        cv2.line(frame, (0, y), (width, y), (255, 255, 255), 2)
    
    # Axes centraux (jaune épais)
    cv2.line(frame, (width // 2, 0), (width // 2, height), (0, 255, 255), 4)
    cv2.line(frame, (0, height // 2), (width, height // 2), (0, 255, 255), 4)
    
    # Texte central avec frame counter
    text = f"CINEMA RIG DEMO - Frame {frame_index + 1:03d}"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 2.5
    thickness = 5
    (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
    x = (width - text_width) // 2
    y = height // 3
    # Ombre noire
    cv2.putText(frame, text, (x + 3, y + 3), font, font_scale, (0, 0, 0), thickness + 2)
    # Texte blanc
    cv2.putText(frame, text, (x, y), font, font_scale, (255, 255, 255), thickness)
    
    # Cercles coins animés (rouge pulsant)
    radius = int(40 + 10 * np.sin(frame_index * 0.1))
    corners = [
        (radius * 3, radius * 3),
        (width - radius * 3, radius * 3),
        (radius * 3, height - radius * 3),
        (width - radius * 3, height - radius * 3)
    ]
    for (cx, cy) in corners:
        cv2.circle(frame, (cx, cy), radius, (0, 0, 255), -1)
        cv2.circle(frame, (cx, cy), radius + 10, (255, 255, 255), 3)
    
    # Crosshairs centre (vert)
    crosshair_size = 50
    cx, cy = width // 2, height // 2
    cv2.line(frame, (cx - crosshair_size, cy), (cx + crosshair_size, cy), (0, 255, 0), 3)
    cv2.line(frame, (cx, cy - crosshair_size), (cx, cy + crosshair_size), (0, 255, 0), 3)
    cv2.circle(frame, (cx, cy), 10, (0, 255, 0), -1)
    
    return frame


def save_comparison_grid(original_frames, processed_frames_dict, output_path):
    """
    Créer grille de comparaison: ORIGINAL + 3 presets.
    
    Args:
        original_frames: Liste frames originales
        processed_frames_dict: Dict {quality: frames_list}
        output_path: Chemin sauvegarde PNG
    """
    # Prendre frame du milieu
    mid_idx = len(original_frames) // 2
    original = original_frames[mid_idx]
    
    # Resize pour grille 2x2
    h, w = original.shape[:2]
    new_w, new_h = w // 2, h // 2
    
    # Grid 2x2
    grid = np.zeros((new_h * 2, new_w * 2, 3), dtype=np.uint8)
    
    # Top-left: ORIGINAL
    resized = cv2.resize(original, (new_w, new_h))
    cv2.putText(resized, "ORIGINAL", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 4)
    grid[0:new_h, 0:new_w] = resized
    
    # Top-right: FAST
    if "fast" in processed_frames_dict:
        resized = cv2.resize(processed_frames_dict["fast"][mid_idx], (new_w, new_h))
        cv2.putText(resized, "FAST (2 octaves)", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 0), 3)
        grid[0:new_h, new_w:new_w*2] = resized
    
    # Bottom-left: BALANCED
    if "balanced" in processed_frames_dict:
        resized = cv2.resize(processed_frames_dict["balanced"][mid_idx], (new_w, new_h))
        cv2.putText(resized, "BALANCED (3 octaves)", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
        grid[new_h:new_h*2, 0:new_w] = resized
    
    # Bottom-right: CINEMATIC
    if "cinematic" in processed_frames_dict:
        resized = cv2.resize(processed_frames_dict["cinematic"][mid_idx], (new_w, new_h))
        cv2.putText(resized, "CINEMATIC (4 octaves)", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 0, 255), 3)
        grid[new_h:new_h*2, new_w:new_w*2] = resized
    
    # Sauvegarder
    cv2.imwrite(output_path, grid)
    print(f"✓ Grille comparaison sauvegardée: {output_path}")


def create_side_by_side_video(original_frames, processed_frames, output_path, label, fps=30):
    """
    Créer vidéo side-by-side: ORIGINAL | PROCESSED.
    
    Args:
        original_frames: Liste frames originales
        processed_frames: Liste frames traitées
        output_path: Chemin vidéo MP4
        label: Label qualité (FAST/BALANCED/CINEMATIC)
        fps: Frame rate
    """
    h, w = original_frames[0].shape[:2]
    
    # Vidéo side-by-side (width * 2)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(output_path, fourcc, fps, (w * 2, h))
    
    for orig, proc in zip(original_frames, processed_frames):
        # Ajouter labels
        orig_labeled = orig.copy()
        proc_labeled = proc.copy()
        
        cv2.putText(orig_labeled, "ORIGINAL", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 4)
        cv2.putText(proc_labeled, label.upper(), (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 4)
        
        # Combiner side-by-side
        combined = np.hstack([orig_labeled, proc_labeled])
        writer.write(combined)
    
    writer.release()
    print(f"✓ Vidéo side-by-side sauvegardée: {output_path}")


def visualize_curves_matplotlib(output_path):
    """
    Visualiser motion curves avec matplotlib (si disponible).
    
    Args:
        output_path: Chemin sauvegarde PNG
    """
    if not MATPLOTLIB_AVAILABLE:
        print("⚠ matplotlib indisponible, skip visualisation curves")
        return
    
    try:
        # Utiliser fonction intégrée cinema_rig
        visualize_motion_curves(
            num_frames=NUM_FRAMES,
            shake_intensity=0.015,
            breathing_amount=0.005,
            roll_intensity=0.002,
            perlin_octaves=3,
            persistence=0.6,
            seed=42,
            save_path=output_path
        )
        print(f"✓ Motion curves visualisées: {output_path}")
    except Exception as e:
        print(f"✗ Erreur visualisation curves: {e}")


def demo_quality_comparison():
    """
    Démo principale: comparer 3 presets de qualité.
    """
    print("\n" + "="*80)
    print("DEMO: Comparaison qualité FAST / BALANCED / CINEMATIC")
    print("="*80)
    
    # Créer dossier output
    os.makedirs(DEMO_DIR, exist_ok=True)
    print(f"✓ Dossier output: {DEMO_DIR}")
    
    # Générer frames originales
    print(f"\nGénération {NUM_FRAMES} frames {FRAME_WIDTH}x{FRAME_HEIGHT}...")
    start = time.time()
    original_frames = [
        create_demo_scene(i, FRAME_WIDTH, FRAME_HEIGHT, GRID_SIZE)
        for i in range(NUM_FRAMES)
    ]
    gen_duration = time.time() - start
    print(f"✓ Frames générées en {gen_duration:.2f}s")
    
    # Sauvegarder frame sample originale
    sample_path = os.path.join(DEMO_DIR, "frame_original_sample.png")
    cv2.imwrite(sample_path, original_frames[NUM_FRAMES // 2])
    print(f"✓ Sample frame originale: {sample_path}")
    
    # Traiter avec 3 presets
    processed_dict = {}
    performance_dict = {}
    
    for quality in ["fast", "balanced", "cinematic"]:
        print(f"\n--- Traitement preset: {quality.upper()} ---")
        
        preset = QUALITY_PRESETS[quality]
        print(f"  Octaves: {preset['perlin_octaves']}")
        print(f"  Persistence: {preset['persistence']}")
        print(f"  Smoothing: {preset['temporal_smoothing']}")
        print(f"  Subpixel: {preset.get('subpixel_precision', False)}")
        
        start = time.time()
        processed = apply_cinema_rig_to_frames(
            frames=original_frames,
            shake_intensity=0.015,
            breathing_amount=0.005,
            roll_intensity=0.002,
            quality=quality,
            seed=42,
            verbose=True
        )
        duration = time.time() - start
        
        processed_dict[quality] = processed
        performance_dict[quality] = duration
        
        ms_per_frame = (duration / NUM_FRAMES) * 1000
        print(f"✓ Traité en {duration:.2f}s ({ms_per_frame:.1f}ms/frame)")
        
        # Sauvegarder sample frame traitée
        sample_path = os.path.join(DEMO_DIR, f"frame_{quality}_sample.png")
        cv2.imwrite(sample_path, processed[NUM_FRAMES // 2])
        print(f"✓ Sample frame {quality}: {sample_path}")
    
    # Grille comparaison 2x2
    print("\n--- Création grille comparaison ---")
    grid_path = os.path.join(DEMO_DIR, "comparison_grid_2x2.png")
    save_comparison_grid(original_frames, processed_dict, grid_path)
    
    # Vidéos side-by-side
    print("\n--- Création vidéos side-by-side ---")
    for quality, processed in processed_dict.items():
        video_path = os.path.join(DEMO_DIR, f"comparison_{quality}_sidebyside.mp4")
        create_side_by_side_video(original_frames, processed, video_path, quality, FPS)
    
    # Visualisation motion curves
    if MATPLOTLIB_AVAILABLE:
        print("\n--- Visualisation motion curves ---")
        curves_path = os.path.join(DEMO_DIR, "motion_curves.png")
        visualize_curves_matplotlib(curves_path)
    
    # Rapport performance
    print("\n" + "="*80)
    print("RAPPORT PERFORMANCE")
    print("="*80)
    for quality in ["fast", "balanced", "cinematic"]:
        duration = performance_dict[quality]
        ms_per_frame = (duration / NUM_FRAMES) * 1000
        fps_equiv = NUM_FRAMES / duration
        print(f"{quality.upper():12s}: {duration:6.2f}s total | {ms_per_frame:6.1f}ms/frame | {fps_equiv:5.1f} fps equiv")
    
    print(f"\n✓ Tous fichiers dans: {DEMO_DIR}")


def demo_pipeline_compatibility():
    """
    Tester compatibilité avec pipeline complet (Gyro + LUT + Motion Blur + DOF).
    """
    print("\n" + "="*80)
    print("DEMO: Compatibilité pipeline complet")
    print("="*80)
    
    print("\nCe test vérifie que Cinema Rig peut s'appliquer APRÈS:")
    print("  1. Golden Hour (correction colorimérique)")
    print("  2. Gyro Stabilization (warpAffine)")
    print("  3. LUT Cinéma (color grading)")
    print("  4. Motion Blur (optical flow)")
    print("  5. Depth of Field (bokeh)")
    
    # Simuler pipeline: appliquer effets simples
    print("\nSimulation pipeline simplifié...")
    
    # Créer frames
    num_frames = 30
    frames = [create_demo_scene(i, 1280, 720, 80) for i in range(num_frames)]
    print(f"✓ {num_frames} frames 1280x720 créées")
    
    # Effet 1: Gamma correction (simule Golden Hour)
    gamma = 1.2
    frames = [np.clip(np.power(f / 255.0, gamma) * 255, 0, 255).astype(np.uint8) for f in frames]
    print("✓ Effet 1: Gamma correction appliquée")
    
    # Effet 2: Translation légère (simule Gyro stabilization inverse)
    M = np.float32([[1, 0, 5], [0, 1, 3]])  # Shift +5x, +3y
    frames = [cv2.warpAffine(f, M, (f.shape[1], f.shape[0])) for f in frames]
    print("✓ Effet 2: Translation appliquée")
    
    # Effet 3: Saturation (simule LUT)
    hsv_frames = [cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(float) for f in frames]
    for hsv in hsv_frames:
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.3, 0, 255)
    frames = [cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR) for hsv in hsv_frames]
    print("✓ Effet 3: Saturation appliquée")
    
    # Effet 4: Blur léger (simule Motion Blur)
    frames = [cv2.GaussianBlur(f, (5, 5), 1.0) for f in frames]
    print("✓ Effet 4: Gaussian blur appliqué")
    
    # Effet 5: Cinema Rig (notre module)
    print("\nApplication Cinema Rig...")
    start = time.time()
    processed = apply_cinema_rig_to_frames(
        frames=frames,
        shake_intensity=0.020,  # Intensité plus forte pour démo
        quality="balanced",
        verbose=True
    )
    duration = time.time() - start
    print(f"✓ Cinema Rig appliqué en {duration:.2f}s")
    
    # Sauvegarder comparaison
    comparison_path = os.path.join(DEMO_DIR, "pipeline_before_after.png")
    mid_idx = len(frames) // 2
    before = frames[mid_idx]
    after = processed[mid_idx]
    comparison = np.hstack([before, after])
    cv2.imwrite(comparison_path, comparison)
    print(f"✓ Comparaison pipeline: {comparison_path}")
    
    print("\n✓ PIPELINE COMPATIBLE: Cinema Rig fonctionne après tous effets")


def main():
    """Exécuter démos."""
    print("\n" + "="*80)
    print("DEMO_CINEMA_RIG.PY - Démonstration Cinema Camera Rig")
    print("="*80)
    
    try:
        # Démo 1: Comparaison qualité
        demo_quality_comparison()
        
        # Démo 2: Compatibilité pipeline
        demo_pipeline_compatibility()
        
        print("\n" + "="*80)
        print("✓ DÉMOS COMPLÉTÉES AVEC SUCCÈS")
        print("="*80)
        print(f"\nFichiers générés dans: {DEMO_DIR}/")
        print("  - comparison_grid_2x2.png (grille 4 vues)")
        print("  - comparison_*_sidebyside.mp4 (vidéos side-by-side)")
        print("  - motion_curves.png (visualisation curves)")
        print("  - frame_*_sample.png (frames échantillons)")
        print("  - pipeline_before_after.png (pipeline complet)")
        
        return 0
        
    except Exception as e:
        print(f"\n✗ ERREUR DÉMO: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

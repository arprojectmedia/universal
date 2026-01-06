"""
DÉMONSTRATION MOTION BLUR CINÉMA
=================================
Démo visuelle du module motion_blur.py avec comparaison avant/après.
"""

import os
import sys
import numpy as np
import cv2
from pathlib import Path

print("="*80)
print("=== DÉMONSTRATION MOTION BLUR CINÉMA ===")
print("="*80)

# Vérifier imports
try:
    from motion_blur import (
        apply_motion_blur_to_frames,
        get_recommended_settings
    )
    print("✓ Module motion_blur importé")
except ImportError as e:
    print(f"✗ Erreur import: {e}")
    sys.exit(1)

# ============================================================================
# CRÉER SCÈNE DE TEST
# ============================================================================
print("\n[ÉTAPE 1] Création scène de test...")

def create_test_scene(frame_idx: int, total_frames: int) -> np.ndarray:
    """Crée une scène avec mouvement de caméra et objets."""
    h, w = 1080, 1920
    frame = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Fond dégradé qui bouge (mouvement caméra)
    t = frame_idx / total_frames
    offset_x = int(200 * np.sin(t * 2 * np.pi))
    offset_y = int(100 * np.cos(t * 2 * np.pi))
    
    # Dessiner grille de fond
    for i in range(0, w + 200, 100):
        x = (i + offset_x) % w
        cv2.line(frame, (x, 0), (x, h), (30, 30, 30), 2)
    
    for i in range(0, h + 100, 100):
        y = (i + offset_y) % h
        cv2.line(frame, (0, y), (w, y), (30, 30, 30), 2)
    
    # Objet qui se déplace rapidement (voiture)
    car_x = int(100 + (w - 200) * t)
    car_y = h // 2
    cv2.rectangle(frame, (car_x, car_y-30), (car_x+120, car_y+30), (0, 120, 255), -1)
    cv2.rectangle(frame, (car_x+10, car_y-20), (car_x+50, car_y-10), (200, 200, 255), -1)
    cv2.rectangle(frame, (car_x+70, car_y-20), (car_x+110, car_y-10), (200, 200, 255), -1)
    
    # Objet statique (bâtiment)
    cv2.rectangle(frame, (50, h-300), (200, h), (80, 80, 120), -1)
    cv2.rectangle(frame, (70, h-280), (90, h-240), (200, 200, 100), -1)
    cv2.rectangle(frame, (110, h-280), (130, h-240), (200, 200, 100), -1)
    cv2.rectangle(frame, (150, h-280), (170, h-240), (200, 200, 100), -1)
    
    # Ajouter texte info
    cv2.putText(frame, f"Frame {frame_idx+1}/{total_frames}", 
                (w-300, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    
    return frame

# Générer séquence
num_frames = 60
frames_original = []

print(f"Génération de {num_frames} frames...")
for i in range(num_frames):
    frame = create_test_scene(i, num_frames)
    frames_original.append(frame)
    
    if (i + 1) % 10 == 0:
        print(f"  {i+1}/{num_frames} frames générés")

print(f"✓ {len(frames_original)} frames créés (1920x1080)")

# ============================================================================
# APPLIQUER MOTION BLUR - 3 QUALITÉS
# ============================================================================
print("\n[ÉTAPE 2] Application motion blur...")

# Test 3 presets
presets = ["fast", "balanced", "quality"]
results = {"original": frames_original}

for preset in presets:
    print(f"\nTraitement preset: {preset.upper()}")
    settings = get_recommended_settings(fps=60, quality=preset)
    
    print(f"  Settings: shutter={settings['shutter_angle']}°, "
          f"samples={settings['samples']}, mode={settings['mode']}")
    
    import time
    start = time.time()
    frames_blurred = apply_motion_blur_to_frames(
        frames_original.copy(),
        shutter_angle=settings["shutter_angle"],
        samples=settings["samples"],
        intensity=settings["intensity"],
        mode=settings["mode"],
        verbose=False
    )
    elapsed = time.time() - start
    
    results[preset] = frames_blurred
    print(f"  ✓ Traité en {elapsed:.2f}s ({elapsed/len(frames_original):.3f}s/frame)")

# ============================================================================
# SAUVEGARDER RÉSULTATS
# ============================================================================
print("\n[ÉTAPE 3] Sauvegarde comparaisons...")

output_dir = Path("demo_motion_blur_output")
output_dir.mkdir(exist_ok=True)

# Sauvegarder quelques frames de comparaison
comparison_frames = [0, 15, 30, 45]

for frame_idx in comparison_frames:
    print(f"\nFrame {frame_idx}:")
    
    # Créer image de comparaison 2x2
    h, w = 1080, 1920
    comparison = np.zeros((h*2, w*2, 3), dtype=np.uint8)
    
    # Original (haut gauche)
    frame_orig = results["original"][frame_idx].copy()
    cv2.putText(frame_orig, "ORIGINAL (sans blur)", (50, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 0), 3)
    comparison[0:h, 0:w] = frame_orig
    
    # Fast (haut droite)
    frame_fast = results["fast"][frame_idx].copy()
    cv2.putText(frame_fast, "FAST (7 samples, uniform)", (50, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 0), 3)
    comparison[0:h, w:w*2] = frame_fast
    
    # Balanced (bas gauche)
    frame_balanced = results["balanced"][frame_idx].copy()
    cv2.putText(frame_balanced, "BALANCED (15 samples, auto)", (50, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 0), 3)
    comparison[h:h*2, 0:w] = frame_balanced
    
    # Quality (bas droite)
    frame_quality = results["quality"][frame_idx].copy()
    cv2.putText(frame_quality, "QUALITY (25 samples, directional)", (50, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 0), 3)
    comparison[h:h*2, w:w*2] = frame_quality
    
    # Sauvegarder
    output_path = output_dir / f"comparison_frame_{frame_idx:03d}.jpg"
    cv2.imwrite(str(output_path), comparison)
    print(f"  ✓ Sauvegardé: {output_path}")

# Sauvegarder séquence complète pour chaque preset
for preset_name, frames in results.items():
    preset_dir = output_dir / preset_name
    preset_dir.mkdir(exist_ok=True)
    
    print(f"\nSauvegarde séquence {preset_name.upper()}...")
    for i, frame in enumerate(frames):
        output_path = preset_dir / f"frame_{i:04d}.jpg"
        cv2.imwrite(str(output_path), frame)
    
    print(f"  ✓ {len(frames)} frames sauvegardés dans {preset_dir}")

# ============================================================================
# CRÉER VIDÉO DE COMPARAISON (optionnel)
# ============================================================================
print("\n[ÉTAPE 4] Création vidéo de comparaison...")

try:
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    fps = 30
    
    # Vidéo side-by-side original vs quality
    video_path = output_dir / "comparison_original_vs_quality.mp4"
    video_writer = cv2.VideoWriter(str(video_path), fourcc, fps, (w*2, h))
    
    for i in range(len(frames_original)):
        frame_left = results["original"][i]
        frame_right = results["quality"][i]
        
        # Ajouter labels
        frame_left = frame_left.copy()
        frame_right = frame_right.copy()
        
        cv2.putText(frame_left, "ORIGINAL", (50, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 255, 255), 3)
        cv2.putText(frame_right, "MOTION BLUR QUALITY", (50, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 255, 255), 3)
        
        # Combiner
        combined = np.hstack([frame_left, frame_right])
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
print(f"  • {len(comparison_frames)} images de comparaison 4-up")
print(f"  • 4 dossiers avec séquences complètes (original + 3 presets)")
print(f"  • 1 vidéo de comparaison original vs quality")
print("\nOuvrez les fichiers comparison_frame_*.jpg pour voir l'effet!")
print("\nObservations attendues:")
print("  • ORIGINAL: Mouvement net et saccadé")
print("  • FAST: Blur uniforme rapide (bon pour caméra mobile)")
print("  • BALANCED: Blur adaptatif (meilleur compromis)")
print("  • QUALITY: Blur directionnel précis (plus cinématique)")
print("\n🎬 Le motion blur améliore le réalisme du mouvement!")

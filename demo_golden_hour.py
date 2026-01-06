"""
DEMO GOLDEN HOUR AI
====================
Démo visuelle des effets Golden Hour avec comparaison presets.
"""

import cv2
import numpy as np
import sys
from pathlib import Path

print("="*80)
print("=== DEMO GOLDEN HOUR AI ===")
print("="*80)

# ============================================================================
# Imports
# ============================================================================
try:
    from golden_hour import GoldenHourEngine, apply_golden_hour_to_frames, get_golden_hour_presets
    print("✓ Module golden_hour importé")
except ImportError as e:
    print(f"✗ Erreur: {e}")
    sys.exit(1)

# ============================================================================
# Créer scène test réaliste
# ============================================================================
print("\n[1] Création scène test...")

def create_test_scene():
    """Crée une scène type drone: ciel, bâtiments, soleil."""
    h, w = 1080, 1920
    scene = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Gradient ciel (bleu)
    for y in range(h//2):
        intensity = 1.0 - (y / (h//2))
        scene[y, :] = (
            int(220 * intensity),  # B
            int(140 * intensity),  # G
            int(80 * intensity)    # R
        )
    
    # Sol/lac (vert-bleu)
    for y in range(h//2, h):
        scene[y, :] = (120, 140, 90)
    
    # Soleil (highlight intense)
    sun_pos = (1500, 250)
    cv2.circle(scene, sun_pos, 80, (200, 220, 255), -1)
    
    # Halo autour soleil
    cv2.circle(scene, sun_pos, 150, (180, 200, 240), -1)
    cv2.circle(scene, sun_pos, 80, (200, 220, 255), -1)
    
    # Nuages blancs
    cv2.ellipse(scene, (600, 300), (200, 80), 0, 0, 360, (200, 210, 220), -1)
    cv2.ellipse(scene, (1200, 400), (180, 70), 0, 0, 360, (190, 200, 210), -1)
    
    # Bâtiments (silhouette)
    buildings = [
        (200, 700, 150, 380),   # x, y, w, h
        (400, 650, 180, 430),
        (650, 720, 200, 360),
        (900, 680, 170, 400),
        (1200, 640, 220, 440),
        (1500, 700, 160, 380),
    ]
    
    for x, y, bw, bh in buildings:
        # Corps bâtiment
        cv2.rectangle(scene, (x, y), (x+bw, y+bh), (60, 70, 75), -1)
        # Fenêtres
        for fy in range(y+20, y+bh-20, 40):
            for fx in range(x+15, x+bw-15, 30):
                # Fenêtres allumées (jaune chaud)
                if np.random.rand() > 0.3:
                    cv2.rectangle(scene, (fx, fy), (fx+15, fy+25), (80, 150, 200), -1)
    
    # Reflets eau
    water_region = scene[h//2:, :]
    water_reflection = cv2.flip(scene[:h//2, :], 0)
    water_reflection = cv2.GaussianBlur(water_reflection, (0, 0), 8)
    water_blend = cv2.addWeighted(water_region, 0.7, water_reflection[:h//2, :], 0.3, 0)
    scene[h//2:, :] = water_blend
    
    return scene

scene_original = create_test_scene()
print(f"✓ Scène créée: {scene_original.shape}")
print("  • Ciel bleu avec gradient")
print("  • Soleil avec halo")
print("  • Bâtiments avec fenêtres")
print("  • Reflets eau")

# ============================================================================
# Tester les 3 presets
# ============================================================================
print("\n[2] Application presets...")

presets_to_test = ["subtle", "balanced", "dramatic"]
results = {}

for preset_name in presets_to_test:
    print(f"\n  Preset: {preset_name.upper()}")
    
    # Récupérer config preset
    preset_config = get_golden_hour_presets(preset_name)
    print(f"    Warmth: {preset_config['warmth']}x")
    print(f"    Bloom: {preset_config['bloom_amount']*100:.0f}%")
    print(f"    Contrast: {preset_config['contrast_boost']}x")
    
    # Créer engine
    engine = GoldenHourEngine(preset=preset_name)
    
    # Appliquer
    result = engine.process_frame(scene_original.copy())
    results[preset_name] = result
    
    print(f"    ✓ Traité")

# ============================================================================
# Créer comparaison visuelle
# ============================================================================
print("\n[3] Génération comparaison...")

# Grid 2x2: Original + 3 presets
grid_h, grid_w = 1080, 1920
comparison = np.zeros((grid_h * 2, grid_w * 2, 3), dtype=np.uint8)

# Redimensionner pour grid
def resize_for_grid(img):
    return cv2.resize(img, (grid_w, grid_h))

# Position images
images_grid = {
    "ORIGINAL": (0, 0),
    "SUBTLE": (1, 0),
    "BALANCED": (0, 1),
    "DRAMATIC": (1, 1),
}

for label, (col, row) in images_grid.items():
    x = col * grid_w
    y = row * grid_h
    
    if label == "ORIGINAL":
        img = resize_for_grid(scene_original)
    else:
        img = resize_for_grid(results[label.lower()])
    
    comparison[y:y+grid_h, x:x+grid_w] = img
    
    # Ajouter label
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(comparison, label, (x+20, y+50), font, 1.5, (255, 255, 255), 3)

# Sauvegarder
output_path = Path("demo_golden_hour_comparison.jpg")
cv2.imwrite(str(output_path), comparison, [cv2.IMWRITE_JPEG_QUALITY, 95])
print(f"✓ Comparaison sauvegardée: {output_path}")

# ============================================================================
# Créer vidéo transition
# ============================================================================
print("\n[4] Génération vidéo transition...")

output_video = Path("demo_golden_hour_transition.mp4")

# Paramètres vidéo
fps = 30
duration = 12  # 3 secondes par preset
total_frames = fps * duration

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(str(output_video), fourcc, fps, (1920, 1080))

print(f"  Vidéo: {fps}fps, {duration}s, {total_frames} frames")

for i in range(total_frames):
    # Déterminer preset actuel
    section = i // (fps * 3)
    
    if section == 0:
        current_preset = "subtle"
        label = "SUBTLE"
    elif section == 1:
        current_preset = "balanced"
        label = "BALANCED"
    elif section == 2:
        current_preset = "dramatic"
        label = "DRAMATIC"
    else:
        current_preset = "dramatic"
        label = "DRAMATIC"
    
    # Récupérer frame
    frame = results[current_preset].copy()
    
    # Ajouter overlay info
    overlay = frame.copy()
    cv2.rectangle(overlay, (20, 20), (500, 120), (0, 0, 0), -1)
    frame = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)
    
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(frame, f"GOLDEN HOUR AI - {label}", (40, 60), font, 1.2, (255, 255, 255), 2)
    
    preset_config = get_golden_hour_presets(current_preset)
    cv2.putText(frame, f"Warmth: {preset_config['warmth']}x | Bloom: {preset_config['bloom_amount']*100:.0f}%", 
                (40, 95), font, 0.8, (200, 200, 200), 1)
    
    out.write(frame)
    
    if (i + 1) % fps == 0:
        print(f"  Frame {i+1}/{total_frames}")

out.release()
print(f"✓ Vidéo créée: {output_video}")

# ============================================================================
# Comparaison avant/après
# ============================================================================
print("\n[5] Comparaison avant/après (Balanced)...")

# Split screen
h, w = 1080, 1920
split_comparison = np.zeros((h, w, 3), dtype=np.uint8)

# Moitié gauche: original
split_comparison[:, :w//2] = scene_original[:, :w//2]

# Moitié droite: golden hour balanced
split_comparison[:, w//2:] = results["balanced"][:, w//2:]

# Ligne séparation
cv2.line(split_comparison, (w//2, 0), (w//2, h), (255, 255, 255), 4)

# Labels
font = cv2.FONT_HERSHEY_SIMPLEX
cv2.putText(split_comparison, "ORIGINAL", (50, 60), font, 1.5, (255, 255, 255), 3)
cv2.putText(split_comparison, "GOLDEN HOUR", (w//2 + 50, 60), font, 1.5, (255, 200, 100), 3)

# Sauvegarder
split_path = Path("demo_golden_hour_split.jpg")
cv2.imwrite(str(split_path), split_comparison, [cv2.IMWRITE_JPEG_QUALITY, 95])
print(f"✓ Split screen sauvegardé: {split_path}")

# ============================================================================
# Analyse effets
# ============================================================================
print("\n[6] Analyse effets...")

def analyze_warmth(img):
    """Calcule ratio warmth (R+G vs B)."""
    r_mean = np.mean(img[:, :, 2])
    g_mean = np.mean(img[:, :, 1])
    b_mean = np.mean(img[:, :, 0])
    return (r_mean + g_mean) / (2 * b_mean) if b_mean > 0 else 0

warmth_original = analyze_warmth(scene_original)
print(f"\n  ORIGINAL:")
print(f"    Warmth ratio: {warmth_original:.3f}")

for preset_name in presets_to_test:
    warmth = analyze_warmth(results[preset_name])
    increase = ((warmth / warmth_original) - 1) * 100
    print(f"\n  {preset_name.upper()}:")
    print(f"    Warmth ratio: {warmth:.3f} (+{increase:.1f}%)")

# ============================================================================
# Résumé
# ============================================================================
print("\n" + "="*80)
print("=== DEMO TERMINÉE ===")
print("="*80)
print(f"\nFichiers générés:")
print(f"  • {output_path} (comparaison 2x2)")
print(f"  • {output_video} (transition animée)")
print(f"  • {split_path} (avant/après)")
print(f"\nEffets Golden Hour:")
print(f"  • Warmth: +{increase:.0f}% tons chauds (rouge/orange/jaune)")
print(f"  • Bloom: halo cinématographique sur highlights")
print(f"  • Contrast: courbe S douce pour profondeur")
print(f"  • Vignette: focus naturel sur centre (preset dramatic)")
print(f"\nPresets disponibles:")
print(f"  • SUBTLE: effet léger (0.5 intensity)")
print(f"  • BALANCED: équilibré (0.7 intensity) ⭐ recommandé")
print(f"  • DRAMATIC: effet marqué (0.9 intensity)")
print(f"\nLe module Golden Hour AI est prêt! 🌅")

"""
DEMO HDR WEATHER
================
Démo visuelle des effets météo atmosphériques HDR.
Génère comparaisons des 6 presets météo.
"""

import cv2
import numpy as np
import sys
from pathlib import Path

print("="*80)
print("=== DEMO HDR WEATHER ===")
print("="*80)

# ============================================================================
# Imports
# ============================================================================
try:
    from hdr_weather import (
        HDRWeatherEngine,
        apply_hdr_weather_to_frames,
        get_weather_presets,
        list_available_presets
    )
    print("✓ Module hdr_weather importé")
except ImportError as e:
    print(f"✗ Erreur: {e}")
    sys.exit(1)

# ============================================================================
# Créer scène test urbaine réaliste
# ============================================================================
print("\n[1] Création scène urbaine drone...")

def create_urban_scene():
    """Crée scène urbaine type vue drone: ciel, bâtiments, sol."""
    h, w = 1080, 1920
    scene = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Gradient ciel (bleu → blanc horizon)
    for y in range(int(h * 0.6)):
        # Bleu intense en haut, plus pâle vers horizon
        progress = y / (h * 0.6)
        b = int(220 - progress * 40)   # 220 → 180
        g = int(180 - progress * 40)   # 180 → 140
        r = int(120 - progress * 40)   # 120 → 80
        scene[y, :] = (b, g, r)
    
    # Horizon (transition ciel-sol)
    horizon_y = int(h * 0.6)
    for y in range(horizon_y, horizon_y + 50):
        progress = (y - horizon_y) / 50
        scene[y, :] = (
            int(180 + progress * 20),  # B
            int(140 + progress * 20),  # G
            int(80 + progress * 20)    # R
        )
    
    # Sol/route (gris asphalte)
    scene[horizon_y + 50:, :] = (100, 110, 115)
    
    # Ajouter bâtiments (différentes hauteurs)
    buildings = [
        # (x, y_top, width, height)
        (150, 600, 180, 480),    # Gauche
        (380, 550, 200, 530),
        (650, 620, 170, 460),
        (880, 580, 220, 500),
        (1160, 640, 190, 440),
        (1420, 600, 210, 480),
        (1680, 570, 180, 510),
    ]
    
    for x, y_top, bw, bh in buildings:
        # Corps bâtiment (gris béton)
        base_color = np.random.randint(55, 75)
        cv2.rectangle(scene, (x, y_top), (x + bw, y_top + bh), 
                     (base_color, base_color + 5, base_color + 10), -1)
        
        # Fenêtres (grille régulière)
        window_spacing_x = 25
        window_spacing_y = 35
        window_w, window_h = 12, 20
        
        for wy in range(y_top + 15, y_top + bh - 20, window_spacing_y):
            for wx in range(x + 10, x + bw - 15, window_spacing_x):
                # Fenêtres allumées (jaune) ou éteintes (sombre)
                if np.random.rand() > 0.4:
                    # Allumée
                    window_color = (80, 150, 200)  # Jaune chaud
                else:
                    # Éteinte
                    window_color = (base_color - 20, base_color - 15, base_color - 10)
                
                cv2.rectangle(scene, (wx, wy), (wx + window_w, wy + window_h), 
                             window_color, -1)
    
    # Ajouter nuages (formes ovales)
    clouds = [
        ((400, 200), (180, 60)),
        ((900, 250), (200, 70)),
        ((1400, 180), (170, 55)),
        ((600, 350), (150, 50)),
    ]
    
    for center, axes in clouds:
        cv2.ellipse(scene, center, axes, 0, 0, 360, (230, 220, 200), -1)
        cv2.ellipse(scene, center, axes, 0, 0, 360, (240, 235, 220), -1)
    
    # Soleil (pour volumétric scattering)
    sun_pos = (1600, 300)
    cv2.circle(scene, sun_pos, 70, (200, 230, 255), -1)
    cv2.circle(scene, sun_pos, 100, (210, 235, 250), -1)  # Halo
    
    return scene

scene_original = create_urban_scene()
print(f"✓ Scène créée: {scene_original.shape}")
print("  • Ciel gradient bleu")
print("  • 7 bâtiments avec fenêtres")
print("  • Nuages")
print("  • Soleil avec halo")

# ============================================================================
# Tester tous les presets
# ============================================================================
print("\n[2] Application presets météo...")

presets_to_test = list_available_presets()
results = {}

for preset_name in presets_to_test:
    print(f"\n  Preset: {preset_name.upper()}")
    
    # Récupérer config
    config = get_weather_presets(preset_name)
    print(f"    Fog density: {config['fog_density']:.2f}")
    print(f"    Haze amount: {config['haze_amount']:.2f}")
    print(f"    Volumetric: {config['volumetric_strength']:.2f}")
    print(f"    Description: {config['description']}")
    
    # Créer engine et traiter
    engine = HDRWeatherEngine(preset=preset_name)
    result = engine.process_frame(scene_original.copy())
    results[preset_name] = result
    
    print(f"    ✓ Traité")

# ============================================================================
# Créer comparaison grid 3x2
# ============================================================================
print("\n[3] Génération comparaison grid...")

# Grid 3 lignes x 2 colonnes
grid_h, grid_w = 1080, 1920
comparison_grid = np.zeros((grid_h * 3, grid_w * 2, 3), dtype=np.uint8)

def resize_for_grid(img):
    return cv2.resize(img, (grid_w, grid_h))

# Ordre affichage
grid_order = [
    ("clear", 0, 0),
    ("blue", 1, 0),
    ("urban", 0, 1),
    ("desert", 1, 1),
    ("fog", 0, 2),
    ("storm", 1, 2),
]

for preset_name, col, row in grid_order:
    if preset_name not in results:
        continue
    
    x = col * grid_w
    y = row * grid_h
    
    img = resize_for_grid(results[preset_name])
    comparison_grid[y:y+grid_h, x:x+grid_w] = img
    
    # Ajouter label + description
    font = cv2.FONT_HERSHEY_SIMPLEX
    
    # Fond semi-transparent pour texte
    overlay = img.copy()
    cv2.rectangle(overlay, (x+20, y+20), (x+600, y+120), (0, 0, 0), -1)
    comparison_grid[y:y+grid_h, x:x+grid_w] = cv2.addWeighted(
        comparison_grid[y:y+grid_h, x:x+grid_w], 0.7,
        overlay, 0.3, 0
    )
    
    # Texte label
    cv2.putText(comparison_grid, preset_name.upper(), 
                (x+40, y+70), font, 1.8, (255, 255, 255), 3)
    
    # Description
    config = get_weather_presets(preset_name)
    desc_text = f"Fog: {config['fog_density']:.1f} | Haze: {config['haze_amount']:.1f}"
    cv2.putText(comparison_grid, desc_text,
                (x+40, y+105), font, 0.7, (200, 200, 200), 1)

# Sauvegarder
output_grid = Path("demo_hdr_weather_comparison_grid.jpg")
cv2.imwrite(str(output_grid), comparison_grid, [cv2.IMWRITE_JPEG_QUALITY, 95])
print(f"✓ Grid comparaison sauvegardé: {output_grid}")

# ============================================================================
# Créer vidéo transition presets
# ============================================================================
print("\n[4] Génération vidéo transition...")

output_video = Path("demo_hdr_weather_transition.mp4")

fps = 30
duration_per_preset = 3  # secondes
total_frames = fps * duration_per_preset * len(presets_to_test)

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(str(output_video), fourcc, fps, (1920, 1080))

print(f"  Vidéo: {fps}fps, {duration_per_preset}s x {len(presets_to_test)} presets = {total_frames} frames")

frame_count = 0
for preset_name in presets_to_test:
    print(f"  Preset: {preset_name.upper()}")
    
    result_frame = results[preset_name].copy()
    config = get_weather_presets(preset_name)
    
    # Générer frames pour ce preset
    for i in range(fps * duration_per_preset):
        frame = result_frame.copy()
        
        # Overlay info
        overlay = frame.copy()
        cv2.rectangle(overlay, (30, 30), (700, 180), (0, 0, 0), -1)
        frame = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(frame, f"HDR WEATHER: {preset_name.upper()}", 
                   (50, 80), font, 1.5, (255, 255, 255), 3)
        
        cv2.putText(frame, config['description'],
                   (50, 120), font, 0.9, (200, 200, 200), 2)
        
        info_text = f"Fog: {config['fog_density']:.2f} | Haze: {config['haze_amount']:.2f} | Volumetric: {config['volumetric_strength']:.2f}"
        cv2.putText(frame, info_text,
                   (50, 155), font, 0.7, (180, 180, 180), 1)
        
        out.write(frame)
        frame_count += 1
    
    print(f"    ✓ {fps * duration_per_preset} frames")

out.release()
print(f"✓ Vidéo créée: {output_video} ({frame_count} frames)")

# ============================================================================
# Comparaison progressive fog density
# ============================================================================
print("\n[5] Génération comparaison progressive fog...")

# Tester différentes densités fog
fog_densities = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
fog_results = []

for density in fog_densities:
    engine = HDRWeatherEngine(
        preset="urban",
        fog_density=density,
        haze_amount=0.2
    )
    result = engine.process_frame(scene_original.copy())
    fog_results.append(result)

# Grid 2x3
fog_comparison = np.zeros((grid_h * 2, grid_w * 3, 3), dtype=np.uint8)

for idx, (density, result) in enumerate(zip(fog_densities, fog_results)):
    col = idx % 3
    row = idx // 3
    
    x = col * grid_w
    y = row * grid_h
    
    img = resize_for_grid(result)
    fog_comparison[y:y+grid_h, x:x+grid_w] = img
    
    # Label
    font = cv2.FONT_HERSHEY_SIMPLEX
    overlay = img.copy()
    cv2.rectangle(overlay, (x+20, y+20), (x+400, y+90), (0, 0, 0), -1)
    fog_comparison[y:y+grid_h, x:x+grid_w] = cv2.addWeighted(
        fog_comparison[y:y+grid_h, x:x+grid_w], 0.7,
        overlay, 0.3, 0
    )
    
    cv2.putText(fog_comparison, f"FOG DENSITY: {density:.1f}",
               (x+40, y+65), font, 1.2, (255, 255, 255), 2)

output_fog = Path("demo_hdr_weather_fog_progression.jpg")
cv2.imwrite(str(output_fog), fog_comparison, [cv2.IMWRITE_JPEG_QUALITY, 95])
print(f"✓ Fog progression sauvegardé: {output_fog}")

# ============================================================================
# Split screen avant/après (URBAN)
# ============================================================================
print("\n[6] Comparaison avant/après (URBAN)...")

h, w = 1080, 1920
split = np.zeros((h, w, 3), dtype=np.uint8)

# Moitié gauche: original
split[:, :w//2] = scene_original[:, :w//2]

# Moitié droite: urban weather
split[:, w//2:] = results["urban"][:, w//2:]

# Ligne séparation
cv2.line(split, (w//2, 0), (w//2, h), (255, 255, 255), 5)

# Labels
font = cv2.FONT_HERSHEY_SIMPLEX
cv2.putText(split, "ORIGINAL", (80, 80), font, 2.0, (255, 255, 255), 4)
cv2.putText(split, "HDR WEATHER - URBAN", (w//2 + 80, 80), font, 2.0, (100, 200, 255), 4)

output_split = Path("demo_hdr_weather_split.jpg")
cv2.imwrite(str(output_split), split, [cv2.IMWRITE_JPEG_QUALITY, 95])
print(f"✓ Split screen sauvegardé: {output_split}")

# ============================================================================
# Analyse quantitative effets
# ============================================================================
print("\n[7] Analyse quantitative effets...")

def analyze_scene(img, name):
    """Calcule métriques image."""
    mean_brightness = np.mean(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    mean_saturation = np.mean(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 1])
    return {
        "name": name,
        "brightness": mean_brightness,
        "saturation": mean_saturation
    }

original_metrics = analyze_scene(scene_original, "ORIGINAL")
print(f"\n  ORIGINAL:")
print(f"    Luminosité moyenne: {original_metrics['brightness']:.1f}")
print(f"    Saturation moyenne: {original_metrics['saturation']:.1f}")

for preset_name in ["clear", "blue", "urban", "desert", "fog", "storm"]:
    metrics = analyze_scene(results[preset_name], preset_name.upper())
    
    brightness_change = metrics['brightness'] - original_metrics['brightness']
    saturation_change = metrics['saturation'] - original_metrics['saturation']
    
    print(f"\n  {preset_name.upper()}:")
    print(f"    Luminosité: {metrics['brightness']:.1f} ({brightness_change:+.1f})")
    print(f"    Saturation: {metrics['saturation']:.1f} ({saturation_change:+.1f})")

# ============================================================================
# Résumé
# ============================================================================
print("\n" + "="*80)
print("=== DEMO TERMINÉE ===")
print("="*80)
print(f"\nFichiers générés:")
print(f"  • {output_grid} (grid 3x2 comparaison tous presets)")
print(f"  • {output_video} (transition animée {len(presets_to_test)} presets)")
print(f"  • {output_fog} (progression fog density)")
print(f"  • {output_split} (avant/après URBAN)")
print(f"\nEffets HDR Weather:")
print(f"  • Brume exponentielle distance-based")
print(f"  • Haze atmosphérique (3 types: urban/desert/blue)")
print(f"  • Diffusion volumétrique (god rays)")
print(f"  • Gradient altitude (brume + dense sol)")
print(f"\nPresets disponibles: {len(presets_to_test)}")
for preset_name in presets_to_test:
    config = get_weather_presets(preset_name)
    print(f"  • {preset_name.upper()}: {config['description']}")
print(f"\nLe module HDR Weather est prêt pour production! 🌫️")

"""Test script pour Renderer PREMIUM"""
import json
from Renderer import RendererPREMIUM, QUALITY_PRESETS

print("=" * 80)
print("  RENDERER PREMIUM - Quick Test")
print("=" * 80)

# Init renderer
renderer = RendererPREMIUM()

# GPU info
print("\n[GPU Detection]")
print(f"Name: {renderer.gpu_info['name']}")
print(f"Score: {renderer.gpu_info['score']}/10")
print(f"Recommended Scale: {renderer.gpu_info['recommended_scale']:.2f}x")
print(f"Available: {renderer.gpu_info['available']}")

# Quality presets
print("\n[Quality Presets]")
for name, preset in QUALITY_PRESETS.items():
    print(f"{name.upper()}: {preset.width}x{preset.height} @ {preset.fps}fps")
    print(f"  - Motion blur: {preset.motion_blur_samples} samples")
    print(f"  - Bloom: {preset.enable_bloom}, Vignette: {preset.enable_vignette}")
    print(f"  - HUD: {preset.enable_hud}, Tone: {preset.tone_mapping}")

print("\n" + "=" * 80)
print("✓ Renderer PREMIUM initialized successfully")

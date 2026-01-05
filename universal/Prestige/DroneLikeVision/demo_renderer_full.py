"""Demo Renderer PREMIUM - Full render test"""
from pathlib import Path
from Renderer import RendererPREMIUM

print("=" * 80)
print("  RENDERER PREMIUM - Full Render Demo")
print("=" * 80)

# Init
renderer = RendererPREMIUM()

# Plan de vol (Geneva zoom - 3 secondes)
plan = [
    {"t": 0.0, "lat": 46.2044, "lon": 6.1432, "alt": 500000, "heading": 0, "pitch": -90, "fov": 70},
    {"t": 1.0, "lat": 46.2044, "lon": 6.1432, "alt": 100000, "heading": 30, "pitch": -75, "fov": 75},
    {"t": 2.0, "lat": 46.2044, "lon": 6.1432, "alt": 10000, "heading": 60, "pitch": -60, "fov": 80},
    {"t": 3.0, "lat": 46.2044, "lon": 6.1432, "alt": 1000, "heading": 90, "pitch": -45, "fov": 90}
]

# Test 1: PREVIEW (rapide)
print("\n[1/2] Render PREVIEW (720p@30fps - 3s = 90 frames)")
print("-" * 80)
frames_preview = renderer.render_plan(
    plan, 
    quality="preview", 
    output_dir=Path("demo_preview")
)
print(f"\n✓ Preview frames: {frames_preview}")
print(f"  Backend: {renderer.stats.backend}")
print(f"  FPS actual: {renderer.stats.fps_actual:.2f}")
print(f"  Render time: {renderer.stats.render_time_sec:.1f}s")

# Test 2: FINAL (production)
print("\n[2/2] Render FINAL (4K@60fps - 3s = 180 frames)")
print("-" * 80)
frames_final = renderer.render_plan(
    plan, 
    quality="final", 
    output_dir=Path("demo_final")
)
print(f"\n✓ Final frames: {frames_final}")
print(f"  Backend: {renderer.stats.backend}")
print(f"  FPS actual: {renderer.stats.fps_actual:.2f}")
print(f"  Render time: {renderer.stats.render_time_sec:.1f}s")

print("\n" + "=" * 80)
print("✓ Demo complete!")
print(f"Preview: {frames_preview}")
print(f"Final: {frames_final}")
print("=" * 80)

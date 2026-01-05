"""
Demo COMPLET : Renderer PREMIUM + Exporter PREMIUM
===================================================

Pipeline end-to-end :
1. Render frames 4K/60fps avec Renderer PREMIUM
2. Export multi-codec avec Exporter PREMIUM
3. Vérification intégrité

"""
from pathlib import Path
from Renderer import RendererPREMIUM
from Exporter import ExporterPREMIUM, ExportMetadata

print("=" * 80)
print("  DRONELIKE VISION - PIPELINE PREMIUM")
print("=" * 80)

# ========================================
# 1. RENDER FRAMES (Renderer PREMIUM)
# ========================================

print("\n[STEP 1/3] RENDERING FRAMES")
print("-" * 80)

# Plan de vol Geneva (5 secondes)
plan = [
    {"t": 0.0, "lat": 46.2044, "lon": 6.1432, "alt": 500000, "heading": 0, "pitch": -90, "fov": 70},
    {"t": 1.5, "lat": 46.2044, "lon": 6.1432, "alt": 100000, "heading": 30, "pitch": -75, "fov": 75},
    {"t": 3.0, "lat": 46.2044, "lon": 6.1432, "alt": 10000, "heading": 60, "pitch": -60, "fov": 80},
    {"t": 4.5, "lat": 46.2044, "lon": 6.1432, "alt": 1000, "heading": 90, "pitch": -45, "fov": 90},
    {"t": 5.0, "lat": 46.2044, "lon": 6.1432, "alt": 50, "heading": 120, "pitch": -30, "fov": 95}
]

# Initialiser renderer
renderer = RendererPREMIUM()
print(f"GPU: {renderer.gpu_info['name']} (score {renderer.gpu_info['score']}/10)")

# Render PREVIEW (rapide pour validation)
print("\n[1a] Rendering PREVIEW (720p@30fps)...")
frames_preview = renderer.render_plan(
    plan, 
    quality="preview",
    output_dir=Path("pipeline_preview")
)
print(f"✓ Preview: {renderer.stats.total_frames} frames in {renderer.stats.render_time_sec:.1f}s")
print(f"  FPS: {renderer.stats.fps_actual:.2f}")

# Render FINAL (4K@60fps)
print("\n[1b] Rendering FINAL (4K@60fps)...")
print("⏳ This will take a few minutes...")
frames_final = renderer.render_plan(
    plan,
    quality="final",
    output_dir=Path("pipeline_final")
)
print(f"✓ Final: {renderer.stats.total_frames} frames in {renderer.stats.render_time_sec:.1f}s")
print(f"  FPS: {renderer.stats.fps_actual:.2f}")
print(f"  Backend: {renderer.stats.backend}")
print(f"  RenderScale: {renderer.stats.render_scale:.2f}")

# ========================================
# 2. EXPORT VIDEO (Exporter PREMIUM)
# ========================================

print("\n[STEP 2/3] EXPORTING VIDEO")
print("-" * 80)

# Initialiser exporter
exporter = ExporterPREMIUM("pipeline_exports")
print(f"FFmpeg: {exporter.ffmpeg_available}")
print(f"Codecs: {list(exporter.codecs_available.keys())}")

# Métadonnées communes
base_metadata = ExportMetadata(
    project="DroneLike Vision - Geneva Flight",
    location="Geneva, Switzerland (46.2044°, 6.1432°)",
    provider="procedural",  # Placeholder (en attendant PlanetEngine intégration)
    backend=renderer.stats.backend
)

# Export 1: H.264 (web/streaming)
print("\n[2a] Export H.264 (web)...")
metadata_h264 = ExportMetadata(**base_metadata.__dict__)
metadata_h264.color_primaries = "bt709"

result_h264 = exporter.assemble_video(
    frames_dir=frames_final,
    out_path="geneva_web_h264.mp4",
    fps=60,
    codec="h264",
    bitrate="auto",
    audio="auto",
    metadata=metadata_h264,
    watermark=False
)

print(f"✓ H.264:")
print(f"  File: {result_h264.out}")
print(f"  Size: {result_h264.size_mb:.1f} MB")
print(f"  Bitrate: {result_h264.bitrate_mbps:.1f} Mbps")
print(f"  MD5: {result_h264.md5}")

# Export 2: HEVC (premium distribution)
if "hevc" in exporter.codecs_available:
    print("\n[2b] Export HEVC Main10 (premium)...")
    metadata_hevc = ExportMetadata(**base_metadata.__dict__)
    metadata_hevc.color_primaries = "bt2020"  # Wide gamut
    
    result_hevc = exporter.assemble_video(
        frames_dir=frames_final,
        out_path="geneva_premium_hevc.mp4",
        fps=60,
        codec="hevc",
        bitrate="auto",
        audio="auto",
        metadata=metadata_hevc,
        watermark=True  # Avec filigrane
    )
    
    print(f"✓ HEVC:")
    print(f"  File: {result_hevc.out}")
    print(f"  Size: {result_hevc.size_mb:.1f} MB")
    print(f"  Bitrate: {result_hevc.bitrate_mbps:.1f} Mbps")
    print(f"  Watermark: Yes")
    print(f"  MD5: {result_hevc.md5}")
else:
    print("\n[2b] HEVC not available (skipped)")

# Export 3: ProRes (archive master)
if "prores" in exporter.codecs_available:
    print("\n[2c] Export ProRes 422 HQ (master archive)...")
    metadata_prores = ExportMetadata(**base_metadata.__dict__)
    metadata_prores.color_primaries = "bt709"
    
    result_prores = exporter.assemble_video(
        frames_dir=frames_final,
        out_path="geneva_master_prores.mov",
        fps=60,
        codec="prores",
        bitrate="auto",
        audio="auto",
        metadata=metadata_prores,
        watermark=False
    )
    
    print(f"✓ ProRes:")
    print(f"  File: {result_prores.out}")
    print(f"  Size: {result_prores.size_mb:.1f} MB")
    print(f"  Codec: {result_prores.codec}")
    print(f"  MD5: {result_prores.md5}")
else:
    print("\n[2c] ProRes not available (skipped)")

# ========================================
# 3. SUMMARY
# ========================================

print("\n[STEP 3/3] PIPELINE SUMMARY")
print("-" * 80)

print("\n📊 RENDER STATS:")
print(f"  Quality: {renderer.stats.quality_preset}")
print(f"  Resolution: {renderer.stats.resolution}")
print(f"  Frames: {renderer.stats.total_frames}")
print(f"  Duration: {renderer.stats.render_time_sec:.1f}s")
print(f"  FPS: {renderer.stats.fps_actual:.2f}")
print(f"  Backend: {renderer.stats.backend} ({renderer.stats.gpu_name})")
print(f"  Motion blur: {renderer.stats.motion_blur_samples} samples")
print(f"  RenderScale: {renderer.stats.render_scale:.2f}x")

print("\n📦 EXPORT FILES:")
exports = [
    ("H.264 Web", result_h264),
]

if "hevc" in exporter.codecs_available:
    exports.append(("HEVC Premium", result_hevc))

if "prores" in exporter.codecs_available:
    exports.append(("ProRes Master", result_prores))

for name, result in exports:
    ratio = (result.size_mb / result_h264.size_mb) if result != result_h264 else 1.0
    print(f"  {name:15} {result.size_mb:8.1f} MB  ({ratio:4.1f}x)  {result.md5[:16]}...")

print("\n✅ PIPELINE COMPLETE!")
print(f"   Preview frames: {frames_preview}")
print(f"   Final frames: {frames_final}")
print(f"   Exports: pipeline_exports/")

print("\n" + "=" * 80)

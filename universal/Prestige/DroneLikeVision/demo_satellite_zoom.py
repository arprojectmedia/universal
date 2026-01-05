"""
Demo Satellite Zoom - Transition satellite→drone
Génère une séquence de zoom orbital complète
"""

import sys
from pathlib import Path

# Ajouter parent au path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from Prestige.DroneLikeVision import PlanetEngine, Renderer, Exporter

def generate_satellite_zoom(
    latitude=46.2044,
    longitude=6.1432,
    start_altitude=500.0,
    end_altitude=0.05,
    duration=10.0,
    fps=30,
    resolution=(1920, 1080),
    output_path=None
):
    """
    Génère une transition satellite→drone complète
    
    Args:
        latitude: Latitude cible
        longitude: Longitude cible
        start_altitude: Altitude de départ (km)
        end_altitude: Altitude d'arrivée (km)
        duration: Durée totale (secondes)
        fps: Images par seconde
        resolution: Résolution (width, height)
        output_path: Chemin de sortie (ou None pour auto)
    """
    
    print("=" * 60)
    print("  DRONELIKE VISION - SATELLITE ZOOM DEMO")
    print("=" * 60)
    print(f"Location: {latitude:.4f}°, {longitude:.4f}°")
    print(f"Zoom: {start_altitude:.1f}km → {end_altitude:.2f}km")
    print(f"Duration: {duration}s @ {fps} fps")
    print(f"Resolution: {resolution[0]}x{resolution[1]}")
    print("=" * 60)
    
    # 1. Générer trajectoire
    print("\n[1/3] Generating trajectory...")
    engine = PlanetEngine()
    trajectory = engine.generate_zoom_trajectory(
        start_altitude_km=start_altitude,
        end_altitude_km=end_altitude,
        duration_sec=duration,
        fps=fps
    )
    print(f"  ✓ Generated {len(trajectory)} frames")
    
    # 2. Render frames
    print("\n[2/3] Rendering frames...")
    renderer = Renderer(width=resolution[0], height=resolution[1])
    
    frames = []
    for i, (alt, _) in enumerate(trajectory):
        if i % 30 == 0:
            print(f"  Frame {i+1}/{len(trajectory)} ({alt:.2f} km)")
        
        frame = renderer.render_satellite_view(
            latitude=latitude,
            longitude=longitude,
            altitude_km=alt,
            add_hud=True
        )
        frames.append(frame)
    
    print(f"  ✓ Rendered {len(frames)} frames")
    
    # 3. Export video
    print("\n[3/3] Exporting video...")
    
    if output_path is None:
        output_dir = Path(__file__).parent / "export"
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / "satellite_zoom_demo.mp4"
    
    exporter = Exporter(str(output_dir))
    video_path = exporter.export_video(
        frames=frames,
        output_path=str(output_path),
        fps=fps,
        codec='libx264',
        bitrate='5000k'
    )
    
    print(f"  ✓ Video saved: {video_path}")
    
    # Metadata
    metadata_path = exporter.create_metadata(
        video_path=video_path,
        config={
            'location': {'lat': latitude, 'lon': longitude},
            'zoom': {'start_km': start_altitude, 'end_km': end_altitude},
            'duration_sec': duration,
            'fps': fps,
            'resolution': resolution,
            'total_frames': len(frames)
        }
    )
    print(f"  ✓ Metadata saved: {metadata_path}")
    
    print("\n" + "=" * 60)
    print("  DEMO COMPLETE")
    print("=" * 60)
    
    return video_path


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Satellite→Drone zoom demo")
    parser.add_argument('--lat', type=float, default=46.2044, help='Latitude')
    parser.add_argument('--lon', type=float, default=6.1432, help='Longitude')
    parser.add_argument('--start-alt', type=float, default=500.0, help='Start altitude (km)')
    parser.add_argument('--end-alt', type=float, default=0.05, help='End altitude (km)')
    parser.add_argument('--duration', type=float, default=10.0, help='Duration (sec)')
    parser.add_argument('--fps', type=int, default=30, help='FPS')
    parser.add_argument('--width', type=int, default=1920, help='Width')
    parser.add_argument('--height', type=int, default=1080, help='Height')
    parser.add_argument('--output', type=str, default=None, help='Output path')
    
    args = parser.parse_args()
    
    video_path = generate_satellite_zoom(
        latitude=args.lat,
        longitude=args.lon,
        start_altitude=args.start_alt,
        end_altitude=args.end_alt,
        duration=args.duration,
        fps=args.fps,
        resolution=(args.width, args.height),
        output_path=args.output
    )
    
    print(f"\nVideo ready: {video_path}")

#!/usr/bin/env python3
"""Test autonome pour intro Prestige"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from prestige_intro import render_intro

def main():
    parser = argparse.ArgumentParser(description="Intro Prestige standalone")
    parser.add_argument("--duration", type=float, default=6.5, help="Durée en secondes")
    parser.add_argument("--no-watermark", action="store_true", help="Sans watermark")
    parser.add_argument("--output", type=str, default=None, help="Chemin de sortie")
    args = parser.parse_args()
    
    if args.output:
        output_path = args.output
    else:
        script_dir = Path(__file__).parent.parent
        output_dir = script_dir / "out"
        output_dir.mkdir(exist_ok=True)
        output_path = str(output_dir / "intro_test.mp4")
    
    print("=" * 70)
    print("  PRESTIGE INTRO - TEST")
    print("=" * 70)
    print(f"  Duration : {args.duration}s")
    print(f"  Output   : {output_path}")
    print("=" * 70)
    
    intro_clip = render_intro(duration_s=args.duration, watermark=not args.no_watermark)
    
    if not intro_clip:
        print("[ERROR] Failed")
        sys.exit(1)
    
    print("[TEST] Exporting...")
    intro_clip.write_videofile(output_path, codec='libx264', bitrate='8M', logger=None)
    
    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print()
    print("=" * 70)
    print("  SUCCESS")
    print("=" * 70)
    print(f"  File : {output_path}")
    print(f"  Size : {file_size_mb:.2f} MB")
    print("=" * 70)

if __name__ == "__main__":
    main()

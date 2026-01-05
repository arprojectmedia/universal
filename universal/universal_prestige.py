#!/usr/bin/env python3
"""
UNIVERSAL - Mode Prestige · DroneLive Vision Virtuelle
Point d'entrée CLI

Usage:
    python universal_prestige.py --city "Lac Léman, Genève" --lang fr --client MyClient
    python universal_prestige.py --address "1600 Pennsylvania Avenue, Washington DC" --lang en
    python universal_prestige.py --latlon 46.2044,6.1432 --camera-profile flyover_linear
    python universal_prestige.py --input-video my_drone_footage.mp4 --client "AR-Project"
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Charge les variables d'environnement
load_dotenv()

from drone_live_vision.pipeline import DronePipeline
from prestige_intro import render_intro

# Import MoviePy pour concaténation
try:
    from moviepy import concatenate_videoclips
except ImportError:
    try:
        from moviepy.editor import concatenate_videoclips  # type: ignore
    except ImportError:
        print("[WARNING] moviepy not installed - video concatenation will be disabled")
        concatenate_videoclips = None


def load_config(config_path: str = "config/prestige.json") -> dict:
    """Charge la configuration depuis JSON"""
    full_path = Path(__file__).parent / config_path
    
    if not full_path.exists():
        print(f"[WARN] Config non trouvée: {full_path}, utilise valeurs par défaut")
        return {
            "render": {
                "resolution": {"width": 1920, "height": 1080},
                "fps": 30,
                "bitrate": "12M",
                "codec": "libx264"
            },
            "audio": {
                "intro_sfx": True,
                "voiceover": True
            },
            "camera": {
                "default_profile": "orbit_45",
                "default_altitude": 80
            },
            "export": {
                "platforms": ["youtube", "instagram", "tiktok"]
            }
        }
    
    with open(full_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_client_config(client_name: str) -> dict:
    """Charge la configuration client depuis JSON"""
    client_path = Path(__file__).parent / "config" / "clients" / f"{client_name}.json"
    
    if not client_path.exists():
        print(f"[INFO] Config client non trouvée: {client_path}, utilise nom seul")
        return {"name": client_name}
    
    with open(client_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def parse_args():
    """Parse les arguments CLI"""
    parser = argparse.ArgumentParser(
        description="UNIVERSAL - Mode Prestige · DroneLive Vision Virtuelle",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  python universal_prestige.py --city "Lac Léman, Genève" --lang fr --client MyClient
  python universal_prestige.py --address "Tour Eiffel, Paris" --camera-profile orbit_45
  python universal_prestige.py --latlon 46.2044,6.1432 --export-4k
  python universal_prestige.py --input-video footage.mp4 --client "AR-Project"
        """
    )
    
    # Groupe: Source de données
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        "--city",
        type=str,
        help="Nom de ville/lieu (ex: 'Genève, Suisse')"
    )
    source_group.add_argument(
        "--address",
        type=str,
        help="Adresse complète (ex: 'Tour Eiffel, Paris')"
    )
    source_group.add_argument(
        "--latlon",
        type=str,
        help="Coordonnées GPS (ex: '46.2044,6.1432')"
    )
    source_group.add_argument(
        "--input-video",
        type=str,
        help="Chemin vers vidéo drone existante"
    )
    
    # Paramètres généraux
    parser.add_argument(
        "--lang",
        type=str,
        default="fr",
        choices=["fr", "en", "es", "de"],
        help="Langue de la voix-off (défaut: fr)"
    )
    parser.add_argument(
        "--client",
        type=str,
        default="Universal",
        help="Nom du client (défaut: Universal)"
    )
    
    # Paramètres caméra
    parser.add_argument(
        "--camera-profile",
        type=str,
        choices=["orbit_45", "flyover_linear", "reveal_pullback", "dolly_in_slow"],
        help="Profil de caméra (défaut: depuis config)"
    )
    parser.add_argument(
        "--altitude",
        type=float,
        help="Altitude caméra en mètres (défaut: depuis config)"
    )
    
    # Flags audio
    parser.add_argument(
        "--no-intro-audio",
        action="store_true",
        help="Désactive le son d'intro"
    )
    parser.add_argument(
        "--intro-seconds",
        type=float,
        default=6.5,
        help="Durée de l'intro Prestige en secondes (défaut: 6.5, recommandé: 6-8)"
    )
    parser.add_argument(
        "--no-watermark",
        action="store_true",
        help="Désactive le watermark UNIVERSAL sur l'intro"
    )
    parser.add_argument(
        "--mute-voice",
        action="store_true",
        help="Désactive la voix-off"
    )
    
    # Export
    parser.add_argument(
        "--export-4k",
        action="store_true",
        help="Exporte en 4K (3840x2160)"
    )
    parser.add_argument(
        "--export-variants",
        action="store_true",
        help="Exporte aussi les variantes plateformes (IG, TikTok, YT)"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Chemin de sortie personnalisé (optionnel)"
    )
    
    return parser.parse_args()


def main():
    """Point d'entrée principal"""
    args = parse_args()
    
    print("=" * 60)
    print("UNIVERSAL - Mode Prestige · DroneLive Vision Virtuelle")
    print("=" * 60)
    print()
    
    # Charge les configurations
    config = load_config()
    client_config = load_client_config(args.client)
    
    # Initialise le pipeline
    pipeline = DronePipeline(config)
    
    # Configure les paramètres
    pipeline.lang = args.lang
    pipeline.client_name = client_config.get("name", args.client)
    
    if args.camera_profile:
        pipeline.camera_profile = args.camera_profile
    
    if args.altitude:
        pipeline.altitude = args.altitude
    
    if args.no_intro_audio:
        pipeline.enable_intro_audio = False
    
    if args.mute_voice:
        pipeline.enable_voiceover = False
    
    if args.export_4k:
        pipeline.export_4k = True
    
    # Détermine la source
    address = None
    latlon = None
    input_video = None
    
    if args.city:
        address = args.city
    elif args.address:
        address = args.address
    elif args.latlon:
        try:
            lat_str, lon_str = args.latlon.split(',')
            latlon = (float(lat_str.strip()), float(lon_str.strip()))
        except:
            print(f"[ERROR] Format latlon invalide: {args.latlon}")
            print("Utilisez: --latlon 'latitude,longitude' (ex: 46.2044,6.1432)")
            sys.exit(1)
    elif args.input_video:
        input_video = args.input_video
        if not os.path.exists(input_video):
            print(f"[ERROR] Vidéo non trouvée: {input_video}")
            sys.exit(1)
    
    # Détermine le chemin de sortie
    if args.output:
        output_path = args.output
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path(__file__).parent / "out"
        output_dir.mkdir(exist_ok=True)
        output_filename = f"Prestige_{args.client}_{timestamp}.mp4"
        output_path = str(output_dir / output_filename)
    
    # Exécute le pipeline
    try:
        print("[PIPELINE] Démarrage...")
        print()
        
        # === GÉNÉRATION INTRO PRESTIGE ===
        intro_clip = None
        if not args.no_intro_audio:
            print("[INTRO] === Génération Prestige Intro ===")
            intro_clip = render_intro(
                duration_s=args.intro_seconds,
                watermark=not args.no_watermark
            )
            if intro_clip:
                print(f"[INTRO] ✓ Intro prête ({args.intro_seconds}s)")
            else:
                print("[INTRO] ⚠ Intro failed, continuing without intro")
            print()
        
        pipeline.ingest(
            address=address,
            latlon=latlon,
            input_video=input_video
        )
        
        if not input_video:
            pipeline.geocode()
        
        pipeline.build_scene()
        pipeline.simulate_camera()
        pipeline.apply_overlays()
        pipeline.voiceover()
        pipeline.render()
        
        # === CONCATÉNATION INTRO + DRONE ===
        if intro_clip:
            print("[PIPELINE] Concatenating intro + drone footage...")
            
            # Récupérer le clip drone du pipeline
            drone_clip = pipeline.video_clip
            
            # Concaténer
            final_clip = concatenate_videoclips([intro_clip, drone_clip], method="compose")
            
            # Remplacer le clip du pipeline
            pipeline.video_clip = final_clip
            
            print(f"[PIPELINE] ✓ Final clip: {intro_clip.duration:.1f}s intro + {drone_clip.duration:.1f}s drone = {final_clip.duration:.1f}s total")
        
        final_path = pipeline.export(
            output_path,
            export_variants=args.export_variants
        )
        
        print()
        print("=" * 60)
        print(f"[SUCCESS] Vidéo générée: {final_path}")
        print("=" * 60)
        
        # Nettoyage
        pipeline.cleanup()
        
    except Exception as e:
        print()
        print("=" * 60)
        print(f"[ERROR] Échec du pipeline: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        
        pipeline.cleanup()
        sys.exit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Générateur de musiques placeholder pour tests
==============================================

Crée des musiques silencieuses de démonstration pour tester
le module musique_ai sans dépendances externes.

Usage:
    python tools/generate_demo_music.py
"""

import os
import subprocess
from pathlib import Path

# Dossier de destination
MUSIC_DIR = Path(__file__).parent.parent / "assets" / "music_ai" / "library"

# Musiques à créer (nom: durée en secondes)
DEMO_TRACKS = {
    "piano_luxury_elegant.mp3": 30,
    "lounge_soft_chill.mp3": 30,
    "acoustic_calm_ambient.mp3": 30,
    "zen_water_relax.mp3": 30,
    "jazz_soft_dining.mp3": 30,
    "modern_soft_chill_pop.mp3": 30,
    "cinematic_soft_ambient.mp3": 30,
    "hotel_lounge_piano.mp3": 30
}


def generate_silent_mp3(output_path: Path, duration: float):
    """
    Génère un MP3 silencieux avec FFmpeg.
    
    Args:
        output_path: Chemin de sortie
        duration: Durée en secondes
    """
    try:
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"anullsrc=r=44100:cl=stereo",
            "-t", str(duration),
            "-c:a", "libmp3lame",
            "-b:a", "128k",
            str(output_path)
        ]
        
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode == 0:
            print(f"✓ Créé: {output_path.name}")
            return True
        else:
            print(f"✗ Erreur: {output_path.name}")
            print(f"   {result.stderr}")
            return False
    
    except FileNotFoundError:
        print("✗ FFmpeg non trouvé. Veuillez installer FFmpeg.")
        return False
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False


def main():
    """Génère toutes les musiques de démonstration."""
    print("="*70)
    print("GÉNÉRATEUR DE MUSIQUES PLACEHOLDER")
    print("="*70)
    
    # Créer le dossier si nécessaire
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\n📁 Dossier: {MUSIC_DIR}\n")
    
    # Générer les musiques
    success_count = 0
    for filename, duration in DEMO_TRACKS.items():
        output_path = MUSIC_DIR / filename
        
        if output_path.exists():
            print(f"⊙ Existe déjà: {filename}")
            success_count += 1
        else:
            if generate_silent_mp3(output_path, duration):
                success_count += 1
    
    # Résumé
    print("\n" + "="*70)
    print(f"RÉSULTAT: {success_count}/{len(DEMO_TRACKS)} musiques disponibles")
    print("="*70)
    
    if success_count == len(DEMO_TRACKS):
        print("\n✓ Toutes les musiques de démonstration sont prêtes!")
        print("  Vous pouvez maintenant tester le module music_ai.")
    else:
        print(f"\n⚠ {len(DEMO_TRACKS) - success_count} musique(s) manquante(s)")
        print("  Vérifiez que FFmpeg est installé et accessible.")


if __name__ == "__main__":
    main()

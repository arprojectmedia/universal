#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Rapide: Vérification Drone Virtuel en Mode PRESTIGE

Ce script crée une vidéo de test et vérifie que le mode PRESTIGE
applique bien les effets Drone Virtuel automatiquement.

Exécution:
    python test_drone_virtuel_reel.py
"""

import os
import sys
import tempfile
import shutil
import numpy as np
from pathlib import Path

# Couleurs
GREEN = '\033[92m'
BLUE = '\033[94m'
YELLOW = '\033[93m'
RESET = '\033[0m'

def create_test_video(output_path: str, duration: float = 3.0):
    """Crée une vidéo de test simple"""
    print(f"{BLUE}[TEST]{RESET} Création vidéo de test...")
    
    try:
        try:
            from moviepy.editor import ColorClip, TextClip, CompositeVideoClip  # [FIX] Import moviepy (installé)
        except ImportError:
            print("[WARNING] moviepy non installé - test désactivé")
            return
        
        # Clip de fond coloré
        bg = ColorClip(size=(1920, 1080), color=(50, 100, 150), duration=duration)
        
        # Texte
        txt = TextClip(
            "Test Drone Virtuel",
            fontsize=70,
            color='white',
            font='Arial'
        ).set_position('center').set_duration(duration)
        
        # Composer
        video = CompositeVideoClip([bg, txt])
        
        # Exporter
        video.write_videofile(
            output_path,
            fps=30,
            codec='libx264',
            logger=None
        )
        
        print(f"{GREEN}✓{RESET} Vidéo de test créée: {output_path}")
        return True
        
    except ImportError:
        print(f"{YELLOW}⚠{RESET} moviepy non disponible - création vidéo simplifiée...")
        
        # Créer un fichier vidéo vide pour le test
        with open(output_path, 'wb') as f:
            f.write(b'fake video for testing')
        
        print(f"{GREEN}✓{RESET} Fichier test créé: {output_path}")
        return True
        
    except Exception as e:
        print(f"{YELLOW}✗{RESET} Erreur création vidéo: {e}")
        return False

def test_prestige_drone_processing():
    """Test complet du traitement Drone Virtuel en mode PRESTIGE"""
    
    print("\n" + "="*80)
    print("TEST: APPLICATION DRONE VIRTUEL EN MODE PRESTIGE".center(80))
    print("="*80 + "\n")
    
    # Créer environnement de test
    temp_base = tempfile.mkdtemp(prefix="test_drone_")
    test_client = "TestClient_Drone"
    base_client = os.path.join(temp_base, test_client)
    export_dir = os.path.join(base_client, "exports", "instagram", "reel")
    
    os.makedirs(export_dir, exist_ok=True)
    
    print(f"{BLUE}[TEST]{RESET} Environnement de test:")
    print(f"  - Base: {base_client}")
    print(f"  - Export: {export_dir}\n")
    
    # Créer vidéo de test
    test_video = os.path.join(export_dir, "test_video.mp4")
    
    if not create_test_video(test_video, duration=3.0):
        print(f"{YELLOW}⚠{RESET} Impossible de créer vidéo de test")
        shutil.rmtree(temp_base, ignore_errors=True)
        return False
    
    # Importer et exécuter optimiser_videos en mode PRESTIGE
    print(f"\n{BLUE}[TEST]{RESET} Import du script principal...")
    
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("script", "script.py")
        script_module = importlib.util.module_from_spec(spec)
        
        # Capturer stdout
        from io import StringIO
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()
        
        # Exécuter le module
        spec.loader.exec_module(script_module)
        
        # Restaurer stdout
        sys.stdout = old_stdout
        
        print(f"{GREEN}✓{RESET} Script importé avec succès\n")
        
        # Vérifier que DRONELIKE_AVAILABLE existe
        if hasattr(script_module, 'DRONELIKE_AVAILABLE'):
            dronelike_status = script_module.DRONELIKE_AVAILABLE
            status_str = f"{GREEN}DISPONIBLE{RESET}" if dronelike_status else f"{YELLOW}NON DISPONIBLE{RESET}"
            print(f"{BLUE}[TEST]{RESET} Module DroneLike: {status_str}")
        else:
            print(f"{YELLOW}⚠{RESET} Variable DRONELIKE_AVAILABLE non trouvée")
        
        # Appeler optimiser_videos en mode PRESTIGE
        print(f"\n{BLUE}[TEST]{RESET} Exécution optimiser_videos(prestation='prestige')...\n")
        
        profil = {"nom": "test"}
        
        script_module.optimiser_videos(
            base_client=base_client,
            client=test_client,
            profil=profil,
            prestation="prestige"  # MODE PRESTIGE
        )
        
        # Vérifier résultat
        print(f"\n{BLUE}[TEST]{RESET} Vérification des résultats...")
        
        # Chercher fichier _drone.mp4
        drone_video = os.path.join(export_dir, "test_video_drone.mp4")
        
        if os.path.exists(drone_video):
            print(f"{GREEN}✓✓✓{RESET} SUCCÈS: Vidéo drone créée!")
            print(f"  - Fichier: {os.path.basename(drone_video)}")
            
            # Vérifier taille
            size_original = os.path.getsize(test_video)
            size_drone = os.path.getsize(drone_video)
            
            print(f"  - Taille originale: {size_original:,} bytes")
            print(f"  - Taille drone: {size_drone:,} bytes")
            
            if size_drone > 0:
                print(f"\n{GREEN}{'='*80}{RESET}")
                print(f"{GREEN}TEST RÉUSSI: Le mode PRESTIGE applique bien le Drone Virtuel!{RESET}")
                print(f"{GREEN}{'='*80}{RESET}")
                result = True
            else:
                print(f"\n{YELLOW}⚠{RESET} Fichier drone créé mais vide")
                result = False
        else:
            print(f"{YELLOW}✗{RESET} Fichier _drone.mp4 NON créé")
            print(f"  Attendu: {drone_video}")
            
            # Lister ce qui a été créé
            print(f"\n{BLUE}[DEBUG]{RESET} Fichiers dans {export_dir}:")
            for f in os.listdir(export_dir):
                print(f"  - {f}")
            
            result = False
        
    except Exception as e:
        print(f"\n{YELLOW}✗{RESET} Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
        result = False
    
    finally:
        # Nettoyage
        print(f"\n{BLUE}[TEST]{RESET} Nettoyage...")
        shutil.rmtree(temp_base, ignore_errors=True)
        print(f"{GREEN}✓{RESET} Environnement de test supprimé")
    
    return result

def main():
    """Exécution principale"""
    
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*78 + "║")
    print("║" + "TEST DRONE VIRTUEL - MODE PRESTIGE TEMPS RÉEL".center(78) + "║")
    print("║" + " "*78 + "║")
    print("╚" + "="*78 + "╝\n")
    
    print(f"{BLUE}Objectif:{RESET}")
    print("  Vérifier que le mode PRESTIGE applique automatiquement")
    print("  les effets Drone Virtuel sur les vidéos\n")
    
    print(f"{BLUE}Ce test va:{RESET}")
    print("  1. Créer un environnement de test temporaire")
    print("  2. Générer une vidéo de test simple")
    print("  3. Exécuter optimiser_videos() en mode PRESTIGE")
    print("  4. Vérifier la création du fichier _drone.mp4")
    print("  5. Nettoyer l'environnement\n")
    
    input(f"{YELLOW}Appuyez sur Entrée pour lancer le test...{RESET}\n")
    
    success = test_prestige_drone_processing()
    
    print("\n" + "="*80)
    if success:
        print(f"\n{GREEN}✓ TEST VALIDÉ{RESET}")
        print("\n🎉 Le Drone Virtuel fonctionne correctement en mode PRESTIGE!")
        print("\nUtilisation:")
        print("  1. Lance: python script.py")
        print("  2. Choisis mode: 2 (PRESTIGE)")
        print("  3. Les vidéos seront automatiquement traitées avec effets drone")
        print("  4. Cherche les fichiers *_drone.mp4 dans tes exports/")
        return 0
    else:
        print(f"\n{YELLOW}⚠ TEST ÉCHOUÉ{RESET}")
        print("\nCauses possibles:")
        print("  - Module moviepy non disponible (normal si pas installé)")
        print("  - DroneLike Virtual Vision non disponible (optionnel)")
        print("  - Erreur dans le traitement vidéo")
        print("\nVérifie les logs ci-dessus pour plus de détails.")
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW}Test interrompu par l'utilisateur{RESET}")
        sys.exit(0)

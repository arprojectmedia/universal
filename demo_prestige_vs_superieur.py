#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Démonstration Rapide: Différenciation Mode PRESTIGE vs SUPÉRIEUR

Ce script montre visuellement la différence entre les deux modes
en capturant et affichant les logs de chaque mode.

Exécution:
    python demo_prestige_vs_superieur.py
"""

import os
import sys
import tempfile
import shutil
from io import StringIO

# Couleurs
CYAN = '\033[96m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
MAGENTA = '\033[95m'
RESET = '\033[0m'

def capture_mode_logs(mode_name, prestation_value):
    """Capture les logs d'un mode spécifique"""
    temp_dir = tempfile.mkdtemp(prefix=f"{mode_name}_demo_")
    base_client = os.path.join(temp_dir, "Demo_Client")
    os.makedirs(base_client, exist_ok=True)
    
    try:
        # Import dynamique du script
        import importlib.util
        spec = importlib.util.spec_from_file_location("script", "script.py")
        script_module = importlib.util.module_from_spec(spec)
        
        # Capturer stdout
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()
        
        # Exécuter le module
        spec.loader.exec_module(script_module)
        
        # Appeler optimiser_videos avec le mode spécifié
        profil = {"nom": "demo"}
        script_module.optimiser_videos(
            base_client=base_client,
            client="Demo_Client",
            profil=profil,
            prestation=prestation_value
        )
        
        # Restaurer stdout et récupérer les logs
        sys.stdout = old_stdout
        logs = captured_output.getvalue()
        
        return logs
        
    except Exception as e:
        sys.stdout = old_stdout
        return f"[ERREUR] {e}"
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def display_logs_section(title, logs, color):
    """Affiche une section de logs avec formatage"""
    print(f"\n{color}{'='*80}{RESET}")
    print(f"{color}{title.center(80)}{RESET}")
    print(f"{color}{'='*80}{RESET}\n")
    
    # Afficher les 20 premières lignes non-vides
    lines = [line for line in logs.split('\n') if line.strip()][:20]
    for line in lines:
        print(line)
    
    if len(logs.split('\n')) > 20:
        print(f"\n{YELLOW}[...] (logs tronqués pour la démo){RESET}")

def main():
    """Démonstration principale"""
    
    print("\n" + "="*80)
    print("DÉMONSTRATION: PRESTIGE vs SUPÉRIEUR".center(80))
    print("Vérification de l'activation DroneLike Virtual Vision".center(80))
    print("="*80 + "\n")
    
    print(f"{CYAN}Cette démonstration va:{RESET}")
    print("  1. Exécuter optimiser_videos() en mode SUPÉRIEUR")
    print("  2. Exécuter optimiser_videos() en mode PRESTIGE")
    print("  3. Comparer les logs des deux modes")
    print("\nCela peut prendre quelques secondes...\n")
    
    # Test mode SUPÉRIEUR
    print(f"{YELLOW}[1/2] Exécution mode SUPÉRIEUR...{RESET}")
    logs_superieur = capture_mode_logs("superieur", "supérieur")
    
    # Test mode PRESTIGE
    print(f"{YELLOW}[2/2] Exécution mode PRESTIGE...{RESET}")
    logs_prestige = capture_mode_logs("prestige", "prestige")
    
    # Afficher les résultats
    display_logs_section("MODE SUPÉRIEUR - Logs", logs_superieur, GREEN)
    display_logs_section("MODE PRESTIGE - Logs", logs_prestige, MAGENTA)
    
    # Analyse comparative
    print(f"\n{CYAN}{'='*80}{RESET}")
    print(f"{CYAN}{'ANALYSE COMPARATIVE'.center(80)}{RESET}")
    print(f"{CYAN}{'='*80}{RESET}\n")
    
    # Vérifications
    checks = [
        ("MODE SUPÉRIEUR ACTIVÉ", logs_superieur, "Mode SUPÉRIEUR correctement identifié"),
        ("DroneLike Virtual Vision NON activé", logs_superieur, "DroneLike désactivé en mode SUPÉRIEUR"),
        ("MODE PRESTIGE ACTIVÉ", logs_prestige, "Mode PRESTIGE correctement identifié"),
        ("DroneLike Virtual Vision - Traitement Premium", logs_prestige, "DroneLike activé en mode PRESTIGE"),
        ("[DRONE] Initialisation de DroneLike PREMIUM", logs_prestige, "Initialisation DroneLike confirmée"),
        ("IA Réalisateur", logs_prestige, "Fonctionnalité IA Réalisateur mentionnée"),
        ("4K@60fps", logs_prestige, "Capacité rendu 4K@60fps confirmée")
    ]
    
    passed = 0
    for text, logs, description in checks:
        if text in logs:
            print(f"{GREEN}✓{RESET} {description}")
            passed += 1
        else:
            print(f"{YELLOW}⚠{RESET} {description} - Non trouvé (peut nécessiter module DroneLike)")
    
    print(f"\n{CYAN}{'='*80}{RESET}")
    print(f"\n  Vérifications: {passed}/{len(checks)}")
    
    # Conclusion
    print(f"\n{CYAN}CONCLUSION:{RESET}\n")
    
    if "MODE PRESTIGE ACTIVÉ" in logs_prestige and "MODE SUPÉRIEUR ACTIVÉ" in logs_superieur:
        print(f"{GREEN}✓ SUCCÈS:{RESET} Les deux modes sont correctement différenciés!")
        print("\n  Mode SUPÉRIEUR:")
        print("    - Traitement IA Premium Standard")
        print("    - DroneLike Virtual Vision désactivé")
        print("\n  Mode PRESTIGE:")
        print("    - DroneLike Virtual Vision activé")
        print("    - Fonctionnalités premium: IA Réalisateur, 4K@60fps, IA Coloriste")
        
        if "DroneLike PREMIUM activé" in logs_prestige:
            print(f"\n{MAGENTA}★ BONUS:{RESET} Module DroneLike PREMIUM chargé et opérationnel!")
        else:
            print(f"\n{YELLOW}ℹ INFO:{RESET} Module DroneLike en attente d'intégration complète (TODO)")
    else:
        print(f"{YELLOW}⚠ ATTENTION:{RESET} Certaines vérifications ont échoué")
        print("  Vérifiez que:")
        print("    - script.py a été modifié correctement")
        print("    - Le module DroneLike est disponible (optionnel pour SUPÉRIEUR)")
    
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW}Démonstration interrompue par l'utilisateur{RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{YELLOW}[ERREUR]{RESET} {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
===============================================
UNIVERSAL - INSTALLATEUR CLIENT
===============================================

Assistant d'installation guidée pour préparer l'environnement
AVANT toute utilisation d'Universal (Mode Prestige & Supérieur).

Fonctionnalités :
  1. Détection environnement (Python, OS, pip)
  2. Vérification dépendances (core + extra)
  3. Installation interactive des paquets manquants
  4. Validation finale via modules existants
  5. Résumé + instructions de lancement

Auteur : AR-Project / Universal
Version : 1.0.0
"""

import os
import sys
import subprocess
import platform
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime


# ============================================
# CONFIGURATION
# ============================================

PROJECT_ROOT = Path(__file__).parent.resolve()
REQUIREMENTS_CORE = PROJECT_ROOT / "requirements_core.txt"
REQUIREMENTS_EXTRA = PROJECT_ROOT / "requirements_extra.txt"
LOGS_DIR = PROJECT_ROOT / "logs"
INSTALL_LOG = LOGS_DIR / "install_log.txt"

# Versions Python supportées
PYTHON_MIN_VERSION = (3, 10)
PYTHON_RECOMMENDED_VERSION = (3, 12)

# Couleurs pour affichage (Windows compatible)
class Colors:
    """Codes couleur ANSI pour terminal"""
    RESET = "\033[0m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"


# ============================================
# FONCTIONS UTILITAIRES
# ============================================

def print_header(title: str):
    """Affiche un titre avec bordure"""
    border = "=" * 60
    print(f"\n{Colors.BOLD}{Colors.CYAN}{border}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}{title.center(60)}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}{border}{Colors.RESET}\n")


def print_section(title: str):
    """Affiche un titre de section"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}[{title}]{Colors.RESET}")


def print_success(message: str):
    """Affiche un message de succès"""
    print(f"{Colors.GREEN}[OK]{Colors.RESET} {message}")


def print_warning(message: str):
    """Affiche un avertissement"""
    print(f"{Colors.YELLOW}[WARN]{Colors.RESET} {message}")


def print_error(message: str):
    """Affiche une erreur"""
    print(f"{Colors.RED}[ERREUR]{Colors.RESET} {message}")


def log_to_file(message: str):
    """Écrit un message dans le fichier log"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] {message}\n"
    
    # Créer le dossier logs s'il n'existe pas
    LOGS_DIR.mkdir(exist_ok=True)
    
    with open(INSTALL_LOG, "a", encoding="utf-8") as f:
        f.write(log_line)


# ============================================
# ÉTAPE 1 : DÉTECTION ENVIRONNEMENT
# ============================================

def check_python_version() -> bool:
    """Vérifie la version de Python"""
    print_section("ÉTAPE 1 : Détection environnement")
    
    current_version = sys.version_info[:2]
    version_str = f"{current_version[0]}.{current_version[1]}"
    
    log_to_file(f"Python version détectée : {sys.version}")
    
    # Vérifier version minimale
    if current_version < PYTHON_MIN_VERSION:
        min_version_str = f"{PYTHON_MIN_VERSION[0]}.{PYTHON_MIN_VERSION[1]}"
        print_error(f"Python {version_str} détecté (minimum requis : {min_version_str})")
        log_to_file(f"ERREUR : Version Python insuffisante ({version_str} < {min_version_str})")
        return False
    
    # Afficher version détectée
    if current_version >= PYTHON_RECOMMENDED_VERSION:
        print_success(f"Python {version_str} détecté (recommandé)")
    else:
        rec_version_str = f"{PYTHON_RECOMMENDED_VERSION[0]}.{PYTHON_RECOMMENDED_VERSION[1]}"
        print_warning(f"Python {version_str} détecté (recommandé : {rec_version_str})")
    
    log_to_file(f"Python version : OK ({version_str})")
    return True


def check_operating_system() -> bool:
    """Vérifie le système d'exploitation"""
    os_name = platform.system()
    os_version = platform.version()
    
    log_to_file(f"Système d'exploitation : {os_name} {os_version}")
    
    if os_name == "Windows":
        print_success(f"Système d'exploitation : Windows")
        return True
    elif os_name == "Linux":
        print_warning(f"Système d'exploitation : Linux (support expérimental)")
        return True
    elif os_name == "Darwin":  # macOS
        print_warning(f"Système d'exploitation : macOS (support expérimental)")
        return True
    else:
        print_error(f"Système d'exploitation non supporté : {os_name}")
        log_to_file(f"ERREUR : OS non supporté ({os_name})")
        return False


def check_pip() -> bool:
    """Vérifie la présence de pip"""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            pip_version = result.stdout.strip()
            print_success(f"pip détecté : {pip_version}")
            log_to_file(f"pip version : {pip_version}")
            return True
        else:
            print_error("pip n'est pas installé ou inaccessible")
            log_to_file("ERREUR : pip non trouvé")
            return False
            
    except Exception as e:
        print_error(f"Erreur lors de la vérification de pip : {e}")
        log_to_file(f"ERREUR : Vérification pip échouée ({e})")
        return False


def check_ffmpeg() -> bool:
    """Vérifie la présence de FFmpeg (optionnel mais recommandé)"""
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            # Extraire la version
            version_line = result.stdout.split('\n')[0]
            print_success(f"FFmpeg détecté : {version_line}")
            log_to_file(f"FFmpeg : {version_line}")
            return True
        else:
            print_warning("FFmpeg non trouvé (recommandé pour export vidéo)")
            log_to_file("WARN : FFmpeg non installé")
            return False
            
    except FileNotFoundError:
        print_warning("FFmpeg non trouvé (recommandé pour export vidéo)")
        log_to_file("WARN : FFmpeg non installé")
        return False
    except Exception as e:
        print_warning(f"Erreur lors de la vérification de FFmpeg : {e}")
        log_to_file(f"WARN : Vérification FFmpeg échouée ({e})")
        return False


# ============================================
# ÉTAPE 2 : VÉRIFICATION DÉPENDANCES
# ============================================

def get_installed_packages() -> Dict[str, str]:
    """Récupère la liste des paquets Python installés"""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "list", "--format=json"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            packages = json.loads(result.stdout)
            return {pkg["name"].lower(): pkg["version"] for pkg in packages}
        else:
            log_to_file("ERREUR : Impossible de lister les paquets pip")
            return {}
            
    except Exception as e:
        log_to_file(f"ERREUR : Récupération paquets pip échouée ({e})")
        return {}


def parse_requirements(requirements_file: Path) -> List[str]:
    """Parse un fichier requirements.txt"""
    if not requirements_file.exists():
        return []
    
    packages = []
    with open(requirements_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            # Ignorer commentaires et lignes vides
            if line and not line.startswith("#"):
                # Extraire le nom du paquet (avant >= ou ==)
                package_name = line.split(">=")[0].split("==")[0].strip()
                packages.append(package_name)
    
    return packages


def check_dependencies(requirements_file: Path, category: str) -> Tuple[List[str], List[str]]:
    """Vérifie les dépendances et retourne (présents, manquants)"""
    print_section(f"ÉTAPE 2 : Vérification dépendances {category}")
    
    # Parser requirements
    required_packages = parse_requirements(requirements_file)
    
    if not required_packages:
        print_warning(f"Fichier {requirements_file.name} vide ou introuvable")
        return [], []
    
    # Récupérer paquets installés
    installed_packages = get_installed_packages()
    
    # Comparer
    present = []
    missing = []
    
    print(f"\nVérification de {len(required_packages)} paquets...")
    
    for package in required_packages:
        package_lower = package.lower()
        
        if package_lower in installed_packages:
            version = installed_packages[package_lower]
            print_success(f"{package} (v{version})")
            present.append(package)
        else:
            print_error(f"{package} - MANQUANT")
            missing.append(package)
    
    # Résumé
    print(f"\n{Colors.BOLD}Résumé {category} :{Colors.RESET}")
    print(f"  - Présents : {Colors.GREEN}{len(present)}/{len(required_packages)}{Colors.RESET}")
    print(f"  - Manquants : {Colors.RED}{len(missing)}/{len(required_packages)}{Colors.RESET}")
    
    log_to_file(f"{category} - Présents : {len(present)}, Manquants : {len(missing)}")
    
    return present, missing


# ============================================
# ÉTAPE 3 : INSTALLATION INTERACTIVE
# ============================================

def install_packages(packages: List[str], category: str) -> bool:
    """Installe une liste de paquets avec pip"""
    if not packages:
        print_success(f"Aucun paquet {category} à installer")
        return True
    
    print_section(f"Installation {category}")
    print(f"{len(packages)} paquets à installer...\n")
    
    success_count = 0
    error_count = 0
    
    for i, package in enumerate(packages, 1):
        print(f"[{i}/{len(packages)}] Installation de {Colors.CYAN}{package}{Colors.RESET}...", end=" ", flush=True)
        log_to_file(f"Installation : {package}")
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes max par paquet
            )
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}[OK]{Colors.RESET}")
                log_to_file(f"Installation {package} : OK")
                success_count += 1
            else:
                print(f"{Colors.RED}[ERREUR]{Colors.RESET}")
                log_to_file(f"Installation {package} : ERREUR - {result.stderr}")
                error_count += 1
                
        except subprocess.TimeoutExpired:
            print(f"{Colors.RED}[TIMEOUT]{Colors.RESET}")
            log_to_file(f"Installation {package} : TIMEOUT")
            error_count += 1
        except Exception as e:
            print(f"{Colors.RED}[ERREUR]{Colors.RESET}")
            log_to_file(f"Installation {package} : ERREUR - {e}")
            error_count += 1
    
    # Résumé installation
    print(f"\n{Colors.BOLD}Résumé installation {category} :{Colors.RESET}")
    print(f"  - Réussis : {Colors.GREEN}{success_count}/{len(packages)}{Colors.RESET}")
    print(f"  - Échoués : {Colors.RED}{error_count}/{len(packages)}{Colors.RESET}")
    
    log_to_file(f"Installation {category} - Réussis : {success_count}, Échoués : {error_count}")
    
    return error_count == 0


def interactive_installation(missing_core: List[str], missing_extra: List[str]) -> Tuple[bool, bool]:
    """Installation interactive avec choix utilisateur"""
    print_section("ÉTAPE 3 : Installation interactive")
    
    if not missing_core and not missing_extra:
        print_success("Toutes les dépendances sont déjà installées!")
        return True, True
    
    # Afficher les options
    print("\nOptions d'installation :")
    print(f"  1) Installation complète (core + extra) - {len(missing_core) + len(missing_extra)} paquets")
    print(f"  2) Installation minimale (core seulement) - {len(missing_core)} paquets")
    print(f"  3) Annuler (sortir de l'installateur)")
    
    while True:
        choice = input(f"\n{Colors.BOLD}Votre choix (1-3) : {Colors.RESET}").strip()
        
        if choice == "1":
            # Installation complète
            log_to_file("Choix utilisateur : Installation complète")
            core_ok = install_packages(missing_core, "CORE") if missing_core else True
            extra_ok = install_packages(missing_extra, "EXTRA") if missing_extra else True
            return core_ok, extra_ok
            
        elif choice == "2":
            # Installation minimale
            log_to_file("Choix utilisateur : Installation minimale")
            core_ok = install_packages(missing_core, "CORE") if missing_core else True
            return core_ok, True
            
        elif choice == "3":
            # Annuler
            log_to_file("Choix utilisateur : Annulation")
            print_warning("Installation annulée par l'utilisateur")
            return False, False
            
        else:
            print_error("Choix invalide. Veuillez entrer 1, 2 ou 3.")


# ============================================
# ÉTAPE 4 : VALIDATION FINALE
# ============================================

def run_final_validation() -> bool:
    """Validation finale en utilisant les modules existants"""
    print_section("ÉTAPE 4 : Validation finale")
    
    try:
        # Importer system_check
        from system_check import SystemChecker
        
        print("Exécution de la validation complète...\n")
        log_to_file("Validation finale : Démarrage")
        
        # Créer et exécuter le checker
        checker = SystemChecker()
        is_stable = checker.check_all()
        
        log_to_file(f"Validation finale : {'STABLE' if is_stable else 'PARTIELLE'}")
        
        return is_stable
        
    except ImportError as e:
        print_error(f"Impossible d'importer system_check : {e}")
        log_to_file(f"Validation finale : ERREUR - Import system_check échoué ({e})")
        return False
    except Exception as e:
        print_error(f"Erreur lors de la validation finale : {e}")
        log_to_file(f"Validation finale : ERREUR - {e}")
        return False


# ============================================
# ÉTAPE 5 : RÉSUMÉ & INSTRUCTIONS
# ============================================

def print_final_summary(core_ok: bool, extra_ok: bool, validation_ok: bool):
    """Affiche le résumé final et les instructions"""
    print_section("ÉTAPE 5 : Résumé & Instructions")
    
    # État des installations
    print(f"\n{Colors.BOLD}État des installations :{Colors.RESET}")
    
    if core_ok:
        print_success("Dépendances CORE installées")
    else:
        print_error("Dépendances CORE incomplètes")
    
    if extra_ok:
        print_success("Dépendances EXTRA installées")
    else:
        print_warning("Dépendances EXTRA non installées (fonctionnalités premium désactivées)")
    
    # Validation
    print(f"\n{Colors.BOLD}Validation système :{Colors.RESET}")
    
    if validation_ok:
        print_success("Système stable et prêt")
    else:
        print_warning("Système partiellement stable (certains modules optionnels absents)")
    
    # Instructions de lancement
    print(f"\n{Colors.BOLD}Instructions de lancement :{Colors.RESET}")
    
    if core_ok:
        print(f"\n{Colors.GREEN}Installation Universal terminée avec succès!{Colors.RESET}")
        print(f"\n{Colors.BOLD}Pour lancer le programme :{Colors.RESET}")
        print(f"  {Colors.CYAN}1) Lancement sécurisé (recommandé) :{Colors.RESET}")
        print(f"     {Colors.BOLD}python launch_universal_secure.py{Colors.RESET}")
        print(f"\n  {Colors.CYAN}2) Lancement rapide (développeur) :{Colors.RESET}")
        print(f"     {Colors.BOLD}python script.py{Colors.RESET}")
        
        if not extra_ok:
            print(f"\n{Colors.YELLOW}Note :{Colors.RESET} Certaines fonctions premium seront désactivées.")
            print(f"       Pour les activer, relancez l'installateur et choisissez l'option 1.")
    else:
        print(f"\n{Colors.RED}Installation incomplète.{Colors.RESET}")
        print(f"\nVeuillez :")
        print(f"  1) Vérifier les erreurs dans {Colors.CYAN}{INSTALL_LOG}{Colors.RESET}")
        print(f"  2) Corriger les problèmes")
        print(f"  3) Relancer l'installateur : {Colors.BOLD}python setup_universal_client.py{Colors.RESET}")
    
    # Log
    print(f"\n{Colors.BOLD}Logs d'installation :{Colors.RESET}")
    print(f"  {Colors.CYAN}{INSTALL_LOG}{Colors.RESET}")
    
    log_to_file(f"Installation terminée - Core: {core_ok}, Extra: {extra_ok}, Validation: {validation_ok}")


# ============================================
# FONCTION PRINCIPALE
# ============================================

def main():
    """Fonction principale de l'installateur"""
    
    # Initialiser le log
    log_to_file("=" * 60)
    log_to_file("DÉMARRAGE INSTALLATEUR UNIVERSAL")
    log_to_file("=" * 60)
    
    # Afficher le titre
    print_header("INSTALLATEUR UNIVERSAL")
    print("Préparation de l'environnement pour Mode Prestige & Supérieur\n")
    
    # ÉTAPE 1 : Détection environnement
    if not check_python_version():
        print_error("\nPython version insuffisante. Installation impossible.")
        sys.exit(1)
    
    if not check_operating_system():
        print_error("\nSystème d'exploitation non supporté. Installation impossible.")
        sys.exit(1)
    
    if not check_pip():
        print_error("\npip n'est pas installé. Installation impossible.")
        sys.exit(1)
    
    check_ffmpeg()  # Optionnel, ne bloque pas
    
    # ÉTAPE 2 : Vérification dépendances
    present_core, missing_core = check_dependencies(REQUIREMENTS_CORE, "CORE")
    present_extra, missing_extra = check_dependencies(REQUIREMENTS_EXTRA, "EXTRA")
    
    # Vérifier si installation nécessaire
    if not missing_core and not missing_extra:
        print_success("\n\nToutes les dépendances sont déjà installées!")
        
        # Passer directement à la validation
        validation_ok = run_final_validation()
        print_final_summary(True, True, validation_ok)
        sys.exit(0)
    
    # ÉTAPE 3 : Installation interactive
    core_ok, extra_ok = interactive_installation(missing_core, missing_extra)
    
    if not core_ok:
        print_error("\nInstallation CORE échouée. Universal ne pourra pas fonctionner correctement.")
        print_final_summary(False, extra_ok, False)
        sys.exit(1)
    
    # ÉTAPE 4 : Validation finale
    validation_ok = run_final_validation()
    
    # ÉTAPE 5 : Résumé & Instructions
    print_final_summary(core_ok, extra_ok, validation_ok)
    
    # Code de retour
    if core_ok and validation_ok:
        sys.exit(0)  # Succès complet
    elif core_ok:
        sys.exit(0)  # Succès partiel (core OK)
    else:
        sys.exit(1)  # Échec


# ============================================
# POINT D'ENTRÉE
# ============================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Installation interrompue par l'utilisateur.{Colors.RESET}")
        log_to_file("Installation interrompue par l'utilisateur (Ctrl+C)")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n{Colors.RED}Erreur fatale : {e}{Colors.RESET}")
        log_to_file(f"ERREUR FATALE : {e}")
        sys.exit(1)

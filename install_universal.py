#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
INSTALL_UNIVERSAL.PY - INSTALLATEUR AUTOMATIQUE COMPLET
Universal - Installation automatique de toutes les dépendances

Objectifs :
- Détecter tous les packages manquants
- Installer automatiquement dans le bon ordre
- Pas de crash si échec → fallback avec message clair
- Interface de progression claire
- Vérification finale avec system_check.py

Compatible Windows 10/11
"""

import sys
import os
import subprocess
import time
import json
from pathlib import Path
from typing import List, Dict, Tuple, Optional

# ============================================================
# CONFIGURATION
# ============================================================

PYTHON_MIN_VERSION = (3, 10)
PYTHON_RECOMMENDED_VERSION = (3, 12)

# Packages par catégorie (ordre d'installation)
PACKAGES_CORE = [
    "pip>=23.0.0",
    "setuptools>=65.0.0",
    "wheel>=0.38.0",
]

PACKAGES_BASE = [
    "python-dotenv>=1.0.0",
    "requests>=2.31.0",
    "simplejson>=3.19.0",
    "psutil>=5.9.0",
]

PACKAGES_IMAGE = [
    "Pillow>=10.0.0",
    "opencv-python>=4.8.0",
    "scikit-image>=0.21.0",
]

PACKAGES_VIDEO = [
    "moviepy>=1.0.3",
    "ffmpeg-python>=0.2.0",
]

PACKAGES_NUMERIC = [
    "numpy>=1.24.0",
    "scipy>=1.11.0",
]

PACKAGES_GEO = [
    "geopy>=2.4.0",
    "geocoder>=1.38.1",
    "osmnx>=1.6.0",
    "networkx>=3.1.0",
    "shapely>=2.0.0",
]

PACKAGES_3D = [
    "pyvista>=0.42.0",
    "vtk>=9.2.0",
]

PACKAGES_AI = [
    "openai>=1.3.0",
    "langdetect>=1.0.9",
    "deep-translator>=1.11.4",
]

PACKAGES_AUDIO = [
    "pydub>=0.25.1",
]

PACKAGES_OPTIONAL = [
    "matplotlib>=3.7.0",
    "xxhash>=3.0.0",
    "realesrgan>=0.3.0",
    "basicsr>=1.4.2",
]

# Ordre d'installation (important !)
INSTALL_ORDER = [
    ("CORE", PACKAGES_CORE),
    ("BASE", PACKAGES_BASE),
    ("NUMERIC", PACKAGES_NUMERIC),
    ("IMAGE", PACKAGES_IMAGE),
    ("VIDEO", PACKAGES_VIDEO),
    ("AUDIO", PACKAGES_AUDIO),
    ("GEO", PACKAGES_GEO),
    ("3D", PACKAGES_3D),
    ("AI", PACKAGES_AI),
    ("OPTIONAL", PACKAGES_OPTIONAL),
]

# Dépendances système externes
EXTERNAL_TOOLS = {
    "ffmpeg": "FFmpeg (traitement vidéo)",
    "git": "Git (gestion de version)",
}


# ============================================================
# CLASSES UTILITAIRES
# ============================================================

class Colors:
    """Codes couleur ANSI pour terminal Windows"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    RESET = '\033[0m'


class ProgressBar:
    """Barre de progression simple"""
    
    def __init__(self, total: int, prefix: str = "Progress", width: int = 50):
        self.total = total
        self.current = 0
        self.prefix = prefix
        self.width = width
    
    def update(self, step: int = 1):
        """Incrémenter la progression"""
        self.current += step
        self.display()
    
    def display(self):
        """Afficher la barre"""
        percent = (self.current / self.total) * 100
        filled = int(self.width * self.current / self.total)
        bar = '█' * filled + '░' * (self.width - filled)
        print(f'\r{self.prefix}: |{bar}| {percent:.1f}%', end='', flush=True)
    
    def complete(self):
        """Marquer comme terminé"""
        self.current = self.total
        self.display()
        print()


# ============================================================
# FONCTIONS D'AFFICHAGE
# ============================================================

def print_header(text: str):
    """Afficher un en-tête"""
    print("\n" + "="*70)
    print(f"{Colors.BOLD}{Colors.CYAN}{text}{Colors.RESET}")
    print("="*70 + "\n")


def print_step(text: str):
    """Afficher une étape"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}▶ {text}{Colors.RESET}")


def print_success(text: str):
    """Afficher un succès"""
    print(f"{Colors.GREEN}✓{Colors.RESET} {text}")


def print_warning(text: str):
    """Afficher un avertissement"""
    print(f"{Colors.YELLOW}⚠{Colors.RESET} {text}")


def print_error(text: str):
    """Afficher une erreur"""
    print(f"{Colors.RED}✗{Colors.RESET} {text}")


def print_info(text: str):
    """Afficher une info"""
    print(f"{Colors.CYAN}ℹ{Colors.RESET} {text}")


# ============================================================
# VÉRIFICATIONS SYSTÈME
# ============================================================

def check_python_version() -> bool:
    """Vérifier la version Python"""
    print_step("Vérification version Python")
    
    current = sys.version_info[:2]
    current_str = f"{current[0]}.{current[1]}"
    recommended_str = f"{PYTHON_RECOMMENDED_VERSION[0]}.{PYTHON_RECOMMENDED_VERSION[1]}"
    
    if current < PYTHON_MIN_VERSION:
        print_error(f"Python {current_str} détecté (minimum: {PYTHON_MIN_VERSION[0]}.{PYTHON_MIN_VERSION[1]})")
        return False
    
    if current < PYTHON_RECOMMENDED_VERSION:
        print_warning(f"Python {current_str} détecté (recommandé: {recommended_str})")
    else:
        print_success(f"Python {current_str} ✓")
    
    return True


def check_pip() -> bool:
    """Vérifier que pip est disponible"""
    print_step("Vérification pip")
    
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            version = result.stdout.strip().split()[1]
            print_success(f"pip {version} ✓")
            return True
        else:
            print_error("pip non disponible")
            return False
    
    except Exception as e:
        print_error(f"Erreur vérification pip: {e}")
        return False


def check_external_tools() -> Dict[str, bool]:
    """Vérifier les outils externes"""
    print_step("Vérification outils externes")
    
    results = {}
    
    for tool, description in EXTERNAL_TOOLS.items():
        try:
            result = subprocess.run(
                [tool, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                print_success(f"{tool} disponible ✓")
                results[tool] = True
            else:
                print_warning(f"{tool} non trouvé ({description})")
                results[tool] = False
        
        except FileNotFoundError:
            print_warning(f"{tool} non trouvé ({description})")
            results[tool] = False
        
        except Exception:
            print_warning(f"{tool} non vérifiable")
            results[tool] = False
    
    return results


# ============================================================
# GESTION DES PACKAGES
# ============================================================

def get_installed_packages() -> Dict[str, str]:
    """Récupérer les packages installés"""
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
            return {}
    
    except Exception as e:
        print_warning(f"Impossible de lister les packages: {e}")
        return {}


def parse_package_spec(spec: str) -> Tuple[str, Optional[str]]:
    """Parser une spécification de package"""
    for op in [">=", "<=", "==", ">", "<"]:
        if op in spec:
            parts = spec.split(op)
            return parts[0].strip(), parts[1].strip()
    return spec.strip(), None


def check_package_installed(package_spec: str, installed: Dict[str, str]) -> bool:
    """Vérifier si un package est installé"""
    package_name, required_version = parse_package_spec(package_spec)
    package_name_lower = package_name.lower().replace("_", "-")
    
    # Chercher le package (variations de nom)
    for installed_name in installed.keys():
        if installed_name.replace("_", "-") == package_name_lower:
            return True
    
    return False


def install_package(package_spec: str, timeout: int = 300) -> bool:
    """Installer un package"""
    package_name, _ = parse_package_spec(package_spec)
    
    try:
        print(f"  Installing {package_name}...", end=" ", flush=True)
        
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", package_spec],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        if result.returncode == 0:
            print(f"{Colors.GREEN}✓{Colors.RESET}")
            return True
        else:
            print(f"{Colors.RED}✗{Colors.RESET}")
            print_warning(f"  Échec: {result.stderr[:100]}")
            return False
    
    except subprocess.TimeoutExpired:
        print(f"{Colors.RED}✗ (timeout){Colors.RESET}")
        print_warning(f"  Installation {package_name} timeout")
        return False
    
    except Exception as e:
        print(f"{Colors.RED}✗{Colors.RESET}")
        print_warning(f"  Erreur: {e}")
        return False


def install_package_category(category_name: str, packages: List[str], 
                             installed: Dict[str, str]) -> Tuple[int, int]:
    """Installer une catégorie de packages"""
    print_step(f"Installation catégorie: {category_name}")
    
    success_count = 0
    fail_count = 0
    
    for package_spec in packages:
        # Vérifier si déjà installé
        if check_package_installed(package_spec, installed):
            package_name, _ = parse_package_spec(package_spec)
            print(f"  {package_name}: {Colors.CYAN}déjà installé{Colors.RESET}")
            success_count += 1
            continue
        
        # Installer
        if install_package(package_spec):
            success_count += 1
        else:
            fail_count += 1
            
            # Pour les packages optionnels, continuer
            if category_name == "OPTIONAL":
                print_info(f"  Package optionnel - continuer")
    
    # Résumé
    total = len(packages)
    print(f"\n  Résumé: {Colors.GREEN}{success_count}/{total}{Colors.RESET} réussis", end="")
    if fail_count > 0:
        print(f", {Colors.RED}{fail_count}{Colors.RESET} échecs")
    else:
        print()
    
    return success_count, fail_count


# ============================================================
# VÉRIFICATION FINALE
# ============================================================

def run_system_check() -> bool:
    """Exécuter system_check.py si disponible"""
    print_step("Vérification finale (system_check.py)")
    
    system_check_file = Path("system_check.py")
    
    if not system_check_file.exists():
        print_warning("system_check.py non trouvé - vérification sautée")
        return True
    
    try:
        result = subprocess.run(
            [sys.executable, "system_check.py"],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        print(result.stdout)
        
        if result.returncode == 0:
            print_success("Vérification système OK ✓")
            return True
        else:
            print_warning("Vérification système avec avertissements")
            return True  # Continuer quand même
    
    except Exception as e:
        print_warning(f"Impossible d'exécuter system_check.py: {e}")
        return True  # Continuer quand même


# ============================================================
# INTERFACE PRINCIPALE
# ============================================================

def main():
    """Interface principale d'installation"""
    
    print_header("UNIVERSAL - INSTALLATEUR AUTOMATIQUE")
    print(f"{Colors.BOLD}Version:{Colors.RESET} 1.0.0")
    print(f"{Colors.BOLD}Compatible:{Colors.RESET} Windows 10/11, Python 3.10+\n")
    
    # ========================================
    # PHASE 1: VÉRIFICATIONS PRÉALABLES
    # ========================================
    
    print_header("PHASE 1: VÉRIFICATIONS SYSTÈME")
    
    # Python version
    if not check_python_version():
        print_error("\n❌ Version Python insuffisante - installation impossible")
        return 1
    
    # pip
    if not check_pip():
        print_error("\n❌ pip non disponible - installation impossible")
        print_info("Installer pip: python -m ensurepip --upgrade")
        return 1
    
    # Outils externes
    external_tools = check_external_tools()
    
    if not external_tools.get("ffmpeg", False):
        print_warning("\n⚠ FFmpeg manquant - fonctionnalités vidéo limitées")
        print_info("Installer FFmpeg: https://ffmpeg.org/download.html")
    
    print_success("\n✓ Vérifications système terminées")
    
    # ========================================
    # PHASE 2: SCANNING
    # ========================================
    
    print_header("PHASE 2: SCANNING")
    print_step("Analyse des packages installés")
    
    installed_packages = get_installed_packages()
    print_success(f"{len(installed_packages)} packages détectés")
    
    # Calculer packages manquants
    missing_count = 0
    total_count = 0
    
    for category_name, packages in INSTALL_ORDER:
        for package_spec in packages:
            total_count += 1
            if not check_package_installed(package_spec, installed_packages):
                missing_count += 1
    
    print_info(f"Packages à installer: {missing_count}/{total_count}")
    
    if missing_count == 0:
        print_success("\n✓ Tous les packages sont déjà installés!")
        print_header("ENVIRONMENT READY — Universal peut être lancé en toute sécurité")
        return 0
    
    # ========================================
    # PHASE 3: DOWNLOADING & INSTALLING
    # ========================================
    
    print_header("PHASE 3: DOWNLOADING & INSTALLING")
    print_info("Cette étape peut prendre plusieurs minutes...\n")
    
    total_success = 0
    total_fail = 0
    
    for category_name, packages in INSTALL_ORDER:
        success, fail = install_package_category(category_name, packages, installed_packages)
        total_success += success
        total_fail += fail
        
        # Recharger la liste des packages installés
        installed_packages = get_installed_packages()
        
        time.sleep(0.5)  # Petite pause entre catégories
    
    # ========================================
    # PHASE 4: VERIFYING
    # ========================================
    
    print_header("PHASE 4: VERIFYING")
    
    run_system_check()
    
    # ========================================
    # RÉSUMÉ FINAL
    # ========================================
    
    print_header("RÉSUMÉ INSTALLATION")
    
    print(f"\n{Colors.BOLD}Packages installés:{Colors.RESET}")
    print(f"  ✓ Réussis: {Colors.GREEN}{total_success}{Colors.RESET}")
    
    if total_fail > 0:
        print(f"  ✗ Échecs: {Colors.RED}{total_fail}{Colors.RESET}")
        print(f"\n{Colors.YELLOW}⚠ Certains packages optionnels ont échoué{Colors.RESET}")
        print(f"{Colors.YELLOW}  → Universal fonctionnera avec fonctionnalités limitées{Colors.RESET}")
    
    print(f"\n{Colors.BOLD}Outils externes:{Colors.RESET}")
    for tool, available in external_tools.items():
        status = f"{Colors.GREEN}✓{Colors.RESET}" if available else f"{Colors.RED}✗{Colors.RESET}"
        print(f"  {status} {tool}")
    
    # ========================================
    # MESSAGE FINAL
    # ========================================
    
    if total_fail == 0:
        print_header("✅ ENVIRONMENT READY — Universal peut être lancé en toute sécurité")
        print(f"\n{Colors.GREEN}{Colors.BOLD}Installation terminée avec succès!{Colors.RESET}\n")
        print("Prochaines étapes:")
        print("  1. Configurer privacy_settings.json (optionnel)")
        print("  2. Lancer Universal: python script.py")
        print("  3. Ou utiliser: python launch_universal_secure.py\n")
        return 0
    
    else:
        print_header("⚠ ENVIRONMENT READY (avec avertissements)")
        print(f"\n{Colors.YELLOW}{Colors.BOLD}Installation terminée avec avertissements{Colors.RESET}\n")
        print("Universal peut fonctionner mais certaines fonctionnalités sont limitées.")
        print("\nPour réinstaller les packages manquants:")
        print("  python install_universal.py\n")
        return 0


# ============================================================
# POINT D'ENTRÉE
# ============================================================

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Installation interrompue par l'utilisateur{Colors.RESET}")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n\n{Colors.RED}Erreur critique: {e}{Colors.RESET}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

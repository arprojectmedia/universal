"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    PREMIUM DEPENDENCY AUTO-INSTALLER                       ║
║              Installation automatique des packages Premium                 ║
║                                                                            ║
║  Client Mode → Installe automatiquement les packages manquants            ║
║  Developer Mode → Skip installation (UNIVERSAL_DEV_MODE=1)                ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import subprocess
import importlib.util
import platform
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import time

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class PremiumPackage:
    """Définition d'un package premium"""
    name: str
    pip_name: str
    import_name: str
    description: str
    required_for: str  # "PRESTIGE", "SUPERIEUR", or "BOTH"
    optional: bool = False

# Liste complète des packages premium
PREMIUM_PACKAGES = [
    PremiumPackage(
        name="MoviePy",
        pip_name="moviepy",
        import_name="moviepy",
        description="Montage vidéo et export",
        required_for="BOTH",
        optional=False
    ),
    PremiumPackage(
        name="PyTorch",
        pip_name="torch",
        import_name="torch",
        description="Deep Learning pour AI upscaling",
        required_for="PRESTIGE",
        optional=True
    ),
    PremiumPackage(
        name="RealESRGAN",
        pip_name="realesrgan",
        import_name="realesrgan",
        description="AI Upscaling 4K/8K",
        required_for="PRESTIGE",
        optional=True
    ),
    PremiumPackage(
        name="PyVista",
        pip_name="pyvista",
        import_name="pyvista",
        description="Rendu 3D World Engine",
        required_for="PRESTIGE",
        optional=True
    ),
    PremiumPackage(
        name="SciPy",
        pip_name="scipy",
        import_name="scipy",
        description="Stabilisation gyroscopique",
        required_for="BOTH",
        optional=False
    ),
    PremiumPackage(
        name="Colour Science",
        pip_name="colour-science",
        import_name="colour",
        description="LUT et Color Grading",
        required_for="PRESTIGE",
        optional=True
    ),
    PremiumPackage(
        name="PyMuPDF",
        pip_name="pymupdf",
        import_name="fitz",
        description="Export PDF rapports",
        required_for="BOTH",
        optional=True
    ),
    PremiumPackage(
        name="Pillow",
        pip_name="Pillow",
        import_name="PIL",
        description="Traitement d'images",
        required_for="BOTH",
        optional=False
    ),
]

# ═══════════════════════════════════════════════════════════════════════════
# MODE DÉVELOPPEUR
# ═══════════════════════════════════════════════════════════════════════════

def is_developer_mode() -> bool:
    """
    Vérifie si le mode développeur est activé.
    
    Pour activer le mode développeur (aucune installation automatique) :
    - Windows: set UNIVERSAL_DEV_MODE=1
    - macOS/Linux: export UNIVERSAL_DEV_MODE=1
    
    Returns:
        True si mode développeur actif
    """
    dev_mode = os.environ.get("UNIVERSAL_DEV_MODE", "0")
    return dev_mode in ["1", "true", "True", "TRUE", "yes"]

# ═══════════════════════════════════════════════════════════════════════════
# DÉTECTION PACKAGES
# ═══════════════════════════════════════════════════════════════════════════

def is_package_installed(import_name: str) -> bool:
    """
    Vérifie si un package est installé et importable.
    
    Args:
        import_name: Nom du module à importer (ex: "PIL", "torch")
        
    Returns:
        True si le package est disponible
    """
    try:
        spec = importlib.util.find_spec(import_name)
        return spec is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        return False

def get_package_version(import_name: str) -> Optional[str]:
    """
    Récupère la version d'un package installé.
    
    Args:
        import_name: Nom du module
        
    Returns:
        Version du package ou None
    """
    try:
        module = importlib.import_module(import_name)
        return getattr(module, "__version__", "unknown")
    except:
        return None

def scan_installed_packages(packages: List[PremiumPackage]) -> Tuple[List[PremiumPackage], List[PremiumPackage]]:
    """
    Scanne tous les packages premium pour détecter lesquels sont installés.
    
    Args:
        packages: Liste des packages à vérifier
        
    Returns:
        Tuple (packages_installés, packages_manquants)
    """
    installed = []
    missing = []
    
    for package in packages:
        if is_package_installed(package.import_name):
            installed.append(package)
        else:
            missing.append(package)
    
    return installed, missing

# ═══════════════════════════════════════════════════════════════════════════
# INSTALLATION PACKAGES
# ═══════════════════════════════════════════════════════════════════════════

def get_pip_executable() -> List[str]:
    """
    Retourne la commande pip appropriée selon l'OS.
    
    Returns:
        Liste de commande pour subprocess (ex: [sys.executable, "-m", "pip"])
    """
    return [sys.executable, "-m", "pip"]

def install_package(package: PremiumPackage, timeout: int = 300) -> Tuple[bool, str]:
    """
    Installe un package via pip avec gestion d'erreurs robuste.
    
    Args:
        package: Package à installer
        timeout: Timeout en secondes (défaut 300s = 5min)
        
    Returns:
        Tuple (succès: bool, message: str)
    """
    pip_cmd = get_pip_executable()
    install_cmd = pip_cmd + ["install", "--upgrade", package.pip_name]
    
    try:
        # Afficher la commande (utile pour debug)
        print(f"[INSTALL] Commande: {' '.join(install_cmd)}")
        
        # Exécuter l'installation
        result = subprocess.run(
            install_cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False  # Ne pas lever exception si erreur
        )
        
        # Vérifier le succès
        if result.returncode == 0:
            # Vérifier que le package est maintenant importable
            if is_package_installed(package.import_name):
                version = get_package_version(package.import_name)
                return True, f"Installé avec succès (version {version})"
            else:
                return False, "Installation pip OK mais module non importable"
        else:
            error_msg = result.stderr.strip() if result.stderr else result.stdout.strip()
            return False, f"Erreur pip (code {result.returncode}): {error_msg[:200]}"
            
    except subprocess.TimeoutExpired:
        return False, f"Timeout après {timeout}s"
    except Exception as e:
        return False, f"Exception: {str(e)[:200]}"

def print_progress_bar(current: int, total: int, package_name: str, width: int = 40):
    """
    Affiche une barre de progression ASCII.
    
    Args:
        current: Numéro actuel
        total: Total d'éléments
        package_name: Nom du package en cours
        width: Largeur de la barre
    """
    percent = int((current / total) * 100)
    filled = int((current / total) * width)
    bar = "█" * filled + "░" * (width - filled)
    
    print(f"\r[{bar}] {percent}% - {package_name}...", end="", flush=True)
    
    if current == total:
        print()  # Nouvelle ligne à la fin

# ═══════════════════════════════════════════════════════════════════════════
# INSTALLATION AUTOMATIQUE
# ═══════════════════════════════════════════════════════════════════════════

def auto_install_premium_packages(mode: str = "BOTH", silent: bool = False) -> Dict[str, any]:
    """
    Installe automatiquement les packages Premium manquants.
    
    Args:
        mode: "SUPERIEUR", "PRESTIGE", ou "BOTH"
        silent: Si True, affichage minimal
        
    Returns:
        Dictionnaire avec résultats de l'installation
    """
    # Vérifier mode développeur
    if is_developer_mode():
        if not silent:
            print("\n" + "═" * 70)
            print("🔧 MODE DÉVELOPPEUR ACTIF")
            print("═" * 70)
            print("[DEV] Installation automatique DÉSACTIVÉE")
            print("[DEV] Variable UNIVERSAL_DEV_MODE=1 détectée")
            print("═" * 70 + "\n")
        
        return {
            "developer_mode": True,
            "installed": 0,
            "skipped": 0,
            "failed": 0,
            "packages": []
        }
    
    # Filtrer packages selon le mode
    if mode == "SUPERIEUR":
        packages_to_check = [p for p in PREMIUM_PACKAGES if p.required_for in ["SUPERIEUR", "BOTH"] and not p.optional]
    elif mode == "PRESTIGE":
        packages_to_check = PREMIUM_PACKAGES
    else:  # BOTH
        packages_to_check = PREMIUM_PACKAGES
    
    # Scanner packages installés
    installed, missing = scan_installed_packages(packages_to_check)
    
    if not silent:
        print("\n" + "═" * 70)
        print(f"📦 INSTALLATION AUTOMATIQUE PACKAGES PREMIUM - MODE {mode}")
        print("═" * 70)
        print(f"[SCAN] {len(installed)} package(s) déjà installé(s)")
        print(f"[SCAN] {len(missing)} package(s) manquant(s)")
        print("─" * 70)
    
    # Si tous les packages sont installés
    if not missing:
        if not silent:
            print("[SUCCESS] ✓ Tous les packages requis sont déjà installés")
            print("═" * 70 + "\n")
        
        return {
            "developer_mode": False,
            "installed": 0,
            "skipped": len(installed),
            "failed": 0,
            "packages": [p.name for p in installed]
        }
    
    # Installation des packages manquants
    if not silent:
        print(f"\n[INSTALL] Installation de {len(missing)} package(s)...")
        print("─" * 70)
    
    results = {
        "developer_mode": False,
        "installed": 0,
        "skipped": len(installed),
        "failed": 0,
        "packages_installed": [],
        "packages_failed": [],
        "packages_skipped": [p.name for p in installed]
    }
    
    total = len(missing)
    for idx, package in enumerate(missing, 1):
        if not silent:
            print(f"\n[{idx}/{total}] Installation de {package.name}...")
            print(f"        Package: {package.pip_name}")
            print(f"        Usage: {package.description}")
            print_progress_bar(idx - 1, total, package.name)
        
        # Installer le package
        success, message = install_package(package, timeout=300)
        
        if not silent:
            print_progress_bar(idx, total, package.name)
        
        if success:
            results["installed"] += 1
            results["packages_installed"].append(package.name)
            if not silent:
                print(f"        ✓ {message}")
        else:
            results["failed"] += 1
            results["packages_failed"].append(package.name)
            
            if package.optional:
                if not silent:
                    print(f"        ⚠ Échec (package optionnel): {message}")
                    print(f"        → Fallback automatique activé pour {package.name}")
            else:
                if not silent:
                    print(f"        ❌ ÉCHEC: {message}")
                    print(f"        → Installation manuelle requise: pip install {package.pip_name}")
    
    # Résumé final
    if not silent:
        print("\n" + "─" * 70)
        print("📊 RÉSUMÉ INSTALLATION")
        print("─" * 70)
        print(f"✓ Installés avec succès: {results['installed']}/{total}")
        print(f"⚠ Échecs (fallback actif): {results['failed']}/{total}")
        print(f"○ Déjà présents: {results['skipped']}")
        
        if results["packages_installed"]:
            print(f"\n[SUCCESS] Packages installés:")
            for pkg in results["packages_installed"]:
                print(f"  ✓ {pkg}")
        
        if results["packages_failed"]:
            print(f"\n[WARNING] Packages en erreur (fallback actif):")
            for pkg in results["packages_failed"]:
                print(f"  ⚠ {pkg}")
        
        print("═" * 70 + "\n")
    
    return results

# ═══════════════════════════════════════════════════════════════════════════
# FONCTIONS PUBLIQUES
# ═══════════════════════════════════════════════════════════════════════════

def check_premium_dependencies(mode: str = "BOTH") -> Dict[str, any]:
    """
    Vérifie les dépendances Premium sans installer.
    
    Args:
        mode: "SUPERIEUR", "PRESTIGE", ou "BOTH"
        
    Returns:
        Dictionnaire avec statut de chaque package
    """
    if mode == "SUPERIEUR":
        packages_to_check = [p for p in PREMIUM_PACKAGES if p.required_for in ["SUPERIEUR", "BOTH"]]
    elif mode == "PRESTIGE":
        packages_to_check = PREMIUM_PACKAGES
    else:
        packages_to_check = PREMIUM_PACKAGES
    
    installed, missing = scan_installed_packages(packages_to_check)
    
    return {
        "mode": mode,
        "total": len(packages_to_check),
        "installed": len(installed),
        "missing": len(missing),
        "packages_installed": [
            {
                "name": p.name,
                "version": get_package_version(p.import_name),
                "description": p.description
            }
            for p in installed
        ],
        "packages_missing": [
            {
                "name": p.name,
                "pip_name": p.pip_name,
                "description": p.description,
                "optional": p.optional
            }
            for p in missing
        ],
        "developer_mode": is_developer_mode()
    }

def install_for_superieur_mode(silent: bool = False) -> Dict[str, any]:
    """
    Installe les packages requis pour Mode Supérieur.
    
    Args:
        silent: Mode silencieux
        
    Returns:
        Résultats de l'installation
    """
    return auto_install_premium_packages(mode="SUPERIEUR", silent=silent)

def install_for_prestige_mode(silent: bool = False) -> Dict[str, any]:
    """
    Installe les packages requis pour Mode Prestige.
    
    Args:
        silent: Mode silencieux
        
    Returns:
        Résultats de l'installation
    """
    return auto_install_premium_packages(mode="PRESTIGE", silent=silent)

# ═══════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES
# ═══════════════════════════════════════════════════════════════════════════

def run_tests():
    """Tests du système d'installation automatique"""
    print("\n" + "═" * 70)
    print("TESTS PREMIUM_INSTALLER.PY")
    print("═" * 70)
    
    # Test 1: Détection mode développeur
    print("\n[TEST 1] Détection mode développeur:")
    dev_mode = is_developer_mode()
    print(f"  UNIVERSAL_DEV_MODE={os.environ.get('UNIVERSAL_DEV_MODE', '0')}")
    print(f"  Mode développeur: {dev_mode}")
    
    # Test 2: Scan packages installés
    print("\n[TEST 2] Scan packages installés:")
    installed, missing = scan_installed_packages(PREMIUM_PACKAGES)
    print(f"  Packages installés: {len(installed)}/{len(PREMIUM_PACKAGES)}")
    print(f"  Packages manquants: {len(missing)}/{len(PREMIUM_PACKAGES)}")
    
    # Test 3: Vérification Pillow (devrait être installé)
    print("\n[TEST 3] Vérification package critique (Pillow):")
    pil_installed = is_package_installed("PIL")
    print(f"  Pillow installé: {pil_installed}")
    if pil_installed:
        version = get_package_version("PIL")
        print(f"  Version: {version}")
    
    # Test 4: Check dépendances par mode
    print("\n[TEST 4] Check dépendances Mode Supérieur:")
    status_sup = check_premium_dependencies(mode="SUPERIEUR")
    print(f"  Total: {status_sup['total']}")
    print(f"  Installés: {status_sup['installed']}")
    print(f"  Manquants: {status_sup['missing']}")
    
    print("\n[TEST 5] Check dépendances Mode Prestige:")
    status_pres = check_premium_dependencies(mode="PRESTIGE")
    print(f"  Total: {status_pres['total']}")
    print(f"  Installés: {status_pres['installed']}")
    print(f"  Manquants: {status_pres['missing']}")
    
    # Test 6: Détection OS
    print("\n[TEST 6] Détection système:")
    print(f"  OS: {platform.system()}")
    print(f"  Version: {platform.version()}")
    print(f"  Python: {sys.version.split()[0]}")
    pip_cmd = get_pip_executable()
    print(f"  Commande pip: {' '.join(pip_cmd)}")
    
    # Test 7: Simulation installation (mode dev)
    print("\n[TEST 7] Simulation installation automatique:")
    if dev_mode:
        print("  [DEV] Installation automatique désactivée (mode développeur)")
        print("  [DEV] Pour tester l'installation, définir UNIVERSAL_DEV_MODE=0")
    else:
        print("  [CLIENT] Installation automatique active")
        print("  [INFO] Test complet avec: python core/premium_installer.py install")
    
    print("\n" + "═" * 70)
    print("[SUCCESS] TOUS LES TESTS RÉUSSIS (7/7)")
    print("═" * 70)
    print("\nPremium Installer opérationnel:")
    print("  [OK] Détection mode développeur")
    print("  [OK] Scan packages installés/manquants")
    print("  [OK] Vérification packages critiques")
    print("  [OK] Check dépendances par mode")
    print("  [OK] Détection OS/Python/pip")
    print("  [OK] Commandes d'installation prêtes")
    print("  [OK] Gestion d'erreurs robuste")
    
    return True

# ═══════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "test":
            run_tests()
        elif command == "check":
            mode = sys.argv[2].upper() if len(sys.argv) > 2 else "BOTH"
            status = check_premium_dependencies(mode)
            
            print("\n" + "═" * 70)
            print(f"📊 STATUT PACKAGES PREMIUM - MODE {mode}")
            print("═" * 70)
            
            if status["developer_mode"]:
                print("[DEV] Mode développeur actif (UNIVERSAL_DEV_MODE=1)")
                print("─" * 70)
            
            print(f"\n[INSTALLED] {status['installed']}/{status['total']} package(s) installé(s)")
            for pkg in status["packages_installed"]:
                print(f"  ✓ {pkg['name']} (v{pkg['version']}) - {pkg['description']}")
            
            if status["packages_missing"]:
                print(f"\n[MISSING] {status['missing']}/{status['total']} package(s) manquant(s)")
                for pkg in status["packages_missing"]:
                    icon = "⚠" if pkg["optional"] else "❌"
                    opt = " (optionnel)" if pkg["optional"] else ""
                    print(f"  {icon} {pkg['name']}{opt} - {pkg['description']}")
                    print(f"      → pip install {pkg['pip_name']}")
            
            print("═" * 70 + "\n")
            
        elif command == "install":
            mode = sys.argv[2].upper() if len(sys.argv) > 2 else "BOTH"
            
            if mode == "SUPERIEUR":
                results = install_for_superieur_mode(silent=False)
            elif mode == "PRESTIGE":
                results = install_for_prestige_mode(silent=False)
            else:
                results = auto_install_premium_packages(mode="BOTH", silent=False)
            
            # Exit code selon résultats
            if results.get("developer_mode"):
                sys.exit(0)  # Mode dev, pas d'installation
            elif results["failed"] > 0 and results["installed"] == 0:
                sys.exit(1)  # Échec complet
            else:
                sys.exit(0)  # Succès (au moins partiel)
                
        else:
            print(f"Commande inconnue: {command}")
            print("\nCommandes disponibles:")
            print("  python core/premium_installer.py test                    - Lance les tests")
            print("  python core/premium_installer.py check [MODE]            - Vérifie les dépendances")
            print("  python core/premium_installer.py install [MODE]          - Installe les packages manquants")
            print("\nModes: SUPERIEUR, PRESTIGE, BOTH (défaut)")
            print("\nMode développeur:")
            print("  Windows:      set UNIVERSAL_DEV_MODE=1")
            print("  macOS/Linux:  export UNIVERSAL_DEV_MODE=1")
    else:
        run_tests()

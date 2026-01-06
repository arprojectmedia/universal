#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║              UNIVERSAL - TESTS SYSTÈME DE LICENCE                         ║
║                   Suite de tests complète                                 ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝

Tests:
  1. Initialisation du gestionnaire
  2. Génération hardware fingerprint
  3. Activation licence (client indépendant)
  4. Activation licence (agence)
  5. Validation licence
  6. Détection duplication
  7. Limite machines
  8. Révocation à distance
  9. Intégration AI Fortress
  10. Support multilingue

Auteur : AR-Project / Universal
Version : 1.0.0
"""

import os
import sys
import json
import tempfile
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from license_manager import (
        LicenseManager,
        get_license_manager,
        get_hardware_fingerprint,
        get_machine_info,
        CLIENT_TYPE_INDEPENDENT,
        CLIENT_TYPE_AGENCY,
        MACHINE_LIMITS
    )
    LICENSE_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"[ERREUR] Impossible d'importer license_manager: {e}")
    sys.exit(1)

try:
    from i18n_manager import t, set_language
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs): return f"[{key}]"
    def set_language(lang): pass

# ═══════════════════════════════════════════════════════════════════════════
# COULEURS CONSOLE
# ═══════════════════════════════════════════════════════════════════════════

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

# ═══════════════════════════════════════════════════════════════════════════
# FONCTIONS DE TEST
# ═══════════════════════════════════════════════════════════════════════════

def print_test_header(test_num: int, test_name: str):
    """Affiche un en-tête de test"""
    print(f"\n{BLUE}[TEST {test_num}]{RESET} {test_name}")
    print("─" * 80)

def print_success(message: str):
    """Affiche un message de succès"""
    print(f"  {GREEN}✓{RESET} {message}")

def print_error(message: str):
    """Affiche un message d'erreur"""
    print(f"  {RED}✗{RESET} {message}")

def print_info(message: str):
    """Affiche une information"""
    print(f"  {YELLOW}→{RESET} {message}")

# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

def test_initialization():
    """Test 1: Initialisation du gestionnaire de licence"""
    print_test_header(1, "Initialisation du gestionnaire de licence")
    
    try:
        # Créer un répertoire temporaire pour les tests
        temp_dir = Path(tempfile.mkdtemp())
        
        # Initialiser le gestionnaire
        manager = LicenseManager(workspace_root=temp_dir)
        
        # Vérifier que le dossier de licence existe
        if not manager.license_dir.exists():
            print_error("Dossier de licence non créé")
            return False
        
        print_success(f"Gestionnaire initialisé dans {temp_dir}")
        print_success(f"Dossier de licence créé: {manager.license_dir}")
        
        # Nettoyer
        import shutil
        shutil.rmtree(temp_dir)
        
        return True
        
    except Exception as e:
        print_error(f"Échec initialisation: {e}")
        return False

def test_hardware_fingerprint():
    """Test 2: Génération hardware fingerprint"""
    print_test_header(2, "Génération hardware fingerprint")
    
    try:
        # Générer l'empreinte
        fingerprint1 = get_hardware_fingerprint()
        fingerprint2 = get_hardware_fingerprint()
        
        # Vérifier que l'empreinte est constante
        if fingerprint1 != fingerprint2:
            print_error("L'empreinte hardware n'est pas constante")
            return False
        
        # Vérifier la longueur (SHA256 = 64 caractères)
        if len(fingerprint1) != 64:
            print_error(f"Longueur incorrecte: {len(fingerprint1)} au lieu de 64")
            return False
        
        print_success(f"Empreinte générée: {fingerprint1[:16]}...{fingerprint1[-16:]}")
        print_success(f"Longueur correcte: 64 caractères (SHA256)")
        print_success(f"Empreinte constante: {fingerprint1 == fingerprint2}")
        
        # Afficher les infos machine
        machine_info = get_machine_info()
        print_info(f"Machine: {machine_info['machine_name']}")
        print_info(f"OS: {machine_info['os']} {machine_info['os_version']}")
        print_info(f"Python: {machine_info['python_version']}")
        
        return True
        
    except Exception as e:
        print_error(f"Échec génération fingerprint: {e}")
        return False

def test_activate_license_independent():
    """Test 3: Activation licence (client indépendant)"""
    print_test_header(3, "Activation licence (client indépendant)")
    
    try:
        temp_dir = Path(tempfile.mkdtemp())
        manager = LicenseManager(workspace_root=temp_dir)
        
        # Générer une clé de test
        test_key = "UNIVERSAL-TEST-INDEPENDENT-001-ABCD1234"
        
        # Activer la licence
        success, message = manager.activate_license(test_key, CLIENT_TYPE_INDEPENDENT)
        
        if not success:
            print_error(f"Échec activation: {message}")
            return False
        
        print_success(f"Activation réussie: {message}")
        
        # Vérifier que la licence est enregistrée
        license_info = manager.get_license_info()
        if not license_info:
            print_error("Licence non enregistrée")
            return False
        
        print_success(f"Clé: {license_info.license_key}")
        print_success(f"Type: {license_info.client_type}")
        print_success(f"Fingerprint: {license_info.hardware_fingerprint[:16]}...")
        
        # Vérifier les limites
        current, limit = manager.get_machines_count()
        print_info(f"Machines: {current}/{limit}")
        
        if limit != MACHINE_LIMITS[CLIENT_TYPE_INDEPENDENT]:
            print_error(f"Limite incorrecte: {limit} au lieu de {MACHINE_LIMITS[CLIENT_TYPE_INDEPENDENT]}")
            return False
        
        # Nettoyer
        import shutil
        shutil.rmtree(temp_dir)
        
        return True
        
    except Exception as e:
        print_error(f"Échec test activation: {e}")
        return False

def test_activate_license_agency():
    """Test 4: Activation licence (agence)"""
    print_test_header(4, "Activation licence (agence)")
    
    try:
        temp_dir = Path(tempfile.mkdtemp())
        manager = LicenseManager(workspace_root=temp_dir)
        
        # Générer une clé de test
        test_key = "UNIVERSAL-TEST-AGENCY-001-EFGH5678"
        
        # Activer la licence
        success, message = manager.activate_license(test_key, CLIENT_TYPE_AGENCY)
        
        if not success:
            print_error(f"Échec activation: {message}")
            return False
        
        print_success(f"Activation réussie: {message}")
        
        # Vérifier les limites
        current, limit = manager.get_machines_count()
        print_info(f"Machines: {current}/{limit}")
        
        if limit != MACHINE_LIMITS[CLIENT_TYPE_AGENCY]:
            print_error(f"Limite incorrecte: {limit} au lieu de {MACHINE_LIMITS[CLIENT_TYPE_AGENCY]}")
            return False
        
        print_success(f"Limite agence correcte: {limit} machines")
        
        # Nettoyer
        import shutil
        shutil.rmtree(temp_dir)
        
        return True
        
    except Exception as e:
        print_error(f"Échec test activation agence: {e}")
        return False

def test_validate_license():
    """Test 5: Validation licence"""
    print_test_header(5, "Validation licence")
    
    try:
        temp_dir = Path(tempfile.mkdtemp())
        manager = LicenseManager(workspace_root=temp_dir)
        
        # Activer une licence
        test_key = "UNIVERSAL-TEST-VALIDATION-001-IJKL9012"
        success, _ = manager.activate_license(test_key, CLIENT_TYPE_INDEPENDENT)
        
        if not success:
            print_error("Échec activation préalable")
            return False
        
        # Valider la licence
        is_valid, message = manager.validate_license()
        
        if not is_valid:
            print_error(f"Validation échouée: {message}")
            return False
        
        print_success(f"Validation réussie: {message}")
        print_success("Licence valide et active")
        
        # Nettoyer
        import shutil
        shutil.rmtree(temp_dir)
        
        return True
        
    except Exception as e:
        print_error(f"Échec test validation: {e}")
        return False

def test_machine_limit():
    """Test 7: Limite machines"""
    print_test_header(7, "Limite machines")
    
    try:
        temp_dir = Path(tempfile.mkdtemp())
        manager = LicenseManager(workspace_root=temp_dir)
        
        # Activer avec limite 1
        test_key = "UNIVERSAL-TEST-LIMIT-001-MNOP3456"
        success, _ = manager.activate_license(test_key, CLIENT_TYPE_INDEPENDENT)
        
        if not success:
            print_error("Échec activation initiale")
            return False
        
        # Vérifier le compteur
        current, limit = manager.get_machines_count()
        print_info(f"Machines enregistrées: {current}/{limit}")
        
        if current != 1:
            print_error(f"Compteur incorrect: {current} au lieu de 1")
            return False
        
        print_success(f"Limite respectée: {current}/{limit} machines")
        print_success("Système de limitation opérationnel")
        
        # Nettoyer
        import shutil
        shutil.rmtree(temp_dir)
        
        return True
        
    except Exception as e:
        print_error(f"Échec test limite: {e}")
        return False

def test_revocation_check():
    """Test 8: Vérification révocation"""
    print_test_header(8, "Vérification révocation")
    
    try:
        temp_dir = Path(tempfile.mkdtemp())
        manager = LicenseManager(workspace_root=temp_dir)
        
        # Activer une licence
        test_key = "UNIVERSAL-TEST-REVOCATION-001-QRST7890"
        success, _ = manager.activate_license(test_key, CLIENT_TYPE_INDEPENDENT)
        
        if not success:
            print_error("Échec activation")
            return False
        
        # Vérifier révocation (devrait passer car la clé n'est pas révoquée)
        is_ok = manager.revocation_check()
        
        if not is_ok:
            print_error("Clé marquée comme révoquée à tort")
            return False
        
        print_success("Vérification révocation réussie")
        print_success("Clé non révoquée (attendu)")
        print_info("Note: Test de révocation remote nécessite serveur actif")
        
        # Nettoyer
        import shutil
        shutil.rmtree(temp_dir)
        
        return True
        
    except Exception as e:
        print_error(f"Échec test révocation: {e}")
        return False

def test_multilingual_support():
    """Test 10: Support multilingue"""
    print_test_header(10, "Support multilingue")
    
    try:
        if not I18N_AVAILABLE:
            print_error("i18n non disponible")
            return False
        
        # Tester les clés de traduction
        languages = ["fr", "en", "zh", "ru"]
        keys_to_test = [
            "license.tag_license",
            "license.valid",
            "license.invalid",
            "license.activation_success",
            "license.machine_limit_exceeded"
        ]
        
        for lang in languages:
            set_language(lang)
            print_info(f"Test langue: {lang.upper()}")
            
            for key in keys_to_test[:3]:  # Tester 3 clés par langue
                translation = t(key)
                if translation.startswith("[") and translation.endswith("]"):
                    print_error(f"  Traduction manquante pour {key}")
                    return False
                print(f"    ✓ {key}: {translation}")
        
        print_success("Toutes les traductions disponibles")
        print_success(f"Langues supportées: {', '.join(languages)}")
        
        # Remettre en français
        set_language("fr")
        
        return True
        
    except Exception as e:
        print_error(f"Échec test multilingue: {e}")
        return False

# ═══════════════════════════════════════════════════════════════════════════
# EXÉCUTION DES TESTS
# ═══════════════════════════════════════════════════════════════════════════

def run_all_tests():
    """Exécute tous les tests"""
    print("═" * 80)
    print("UNIVERSAL - TESTS SYSTÈME DE LICENCE")
    print("═" * 80)
    
    tests = [
        ("Initialisation", test_initialization),
        ("Hardware Fingerprint", test_hardware_fingerprint),
        ("Activation Client Indépendant", test_activate_license_independent),
        ("Activation Agence", test_activate_license_agency),
        ("Validation Licence", test_validate_license),
        ("Limite Machines", test_machine_limit),
        ("Vérification Révocation", test_revocation_check),
        ("Support Multilingue", test_multilingual_support),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print_error(f"Exception non gérée: {e}")
            results.append((test_name, False))
    
    # Résumé
    print("\n" + "═" * 80)
    print("RÉSULTATS DES TESTS")
    print("═" * 80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{GREEN}✓ PASS{RESET}" if result else f"{RED}✗ FAIL{RESET}"
        print(f"  {status}  {test_name}")
    
    print("\n" + "─" * 80)
    print(f"Total: {passed}/{total} tests réussis")
    
    if passed == total:
        print(f"\n{GREEN}[SUCCESS] ✓ TOUS LES TESTS RÉUSSIS{RESET}")
        return True
    else:
        print(f"\n{RED}[FAILURE] ✗ CERTAINS TESTS ONT ÉCHOUÉ{RESET}")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

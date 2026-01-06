#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test d'intégration: Vérification du mode PRESTIGE avec DroneLike Virtual Vision

Ce test vérifie que:
1. Le module DroneLike peut être importé
2. La fonction optimiser_videos accepte le paramètre 'prestation'
3. Le mode PRESTIGE active bien DroneLike Virtual Vision
4. Les logs explicites sont affichés
5. Le mode SUPÉRIEUR n'active PAS DroneLike

Exécution:
    python test_prestige_dronelike_integration.py
"""

import os
import sys
import tempfile
import shutil

# Couleurs pour les logs
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def test_dronelike_import():
    """Test 1: Vérifier que le module DroneLike peut être importé"""
    print(f"\n{BLUE}[TEST 1]{RESET} Import du module DroneLike Virtual Vision...")
    try:
        from universal.Prestige.DroneLikeVision.DroneLikeCore import DroneLikePREMIUM
        print(f"{GREEN}✓ Module DroneLike importé avec succès{RESET}")
        return True, DroneLikePREMIUM
    except ImportError as e:
        print(f"{RED}✗ Échec import DroneLike: {e}{RESET}")
        return False, None

def test_function_signature():
    """Test 2: Vérifier que optimiser_videos accepte le paramètre 'prestation'"""
    print(f"\n{BLUE}[TEST 2]{RESET} Vérification de la signature de optimiser_videos...")
    try:
        # Import de la fonction depuis script.py
        import importlib.util
        spec = importlib.util.spec_from_file_location("script", "script.py")
        script_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script_module)
        
        # Vérifier la signature
        import inspect
        sig = inspect.signature(script_module.optimiser_videos)
        params = list(sig.parameters.keys())
        
        print(f"   Paramètres détectés: {params}")
        
        if 'prestation' in params:
            print(f"{GREEN}✓ Paramètre 'prestation' présent dans la signature{RESET}")
            return True
        else:
            print(f"{RED}✗ Paramètre 'prestation' ABSENT de la signature{RESET}")
            return False
    except Exception as e:
        print(f"{RED}✗ Erreur lors de la vérification: {e}{RESET}")
        return False

def test_mode_prestige_activation():
    """Test 3: Simuler l'appel en mode PRESTIGE"""
    print(f"\n{BLUE}[TEST 3]{RESET} Test activation mode PRESTIGE...")
    
    # Créer des répertoires temporaires pour le test
    temp_dir = tempfile.mkdtemp(prefix="prestige_test_")
    base_client = os.path.join(temp_dir, "Client_Test")
    os.makedirs(base_client, exist_ok=True)
    
    try:
        # Import de la fonction
        import importlib.util
        spec = importlib.util.spec_from_file_location("script", "script.py")
        script_module = importlib.util.module_from_spec(spec)
        
        # Capturer stdout pour vérifier les logs
        from io import StringIO
        import sys
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()
        
        # Exécuter le module pour initialiser les variables globales
        spec.loader.exec_module(script_module)
        
        # Appeler la fonction en mode PRESTIGE
        profil = {"nom": "test"}
        script_module.optimiser_videos(
            base_client=base_client,
            client="Client_Test",
            profil=profil,
            prestation="prestige"
        )
        
        # Récupérer les logs
        sys.stdout = old_stdout
        output = captured_output.getvalue()
        
        # Vérifier les logs attendus
        checks = [
            ("MODE PRESTIGE ACTIVÉ", "Titre mode PRESTIGE"),
            ("DroneLike Virtual Vision", "Mention DroneLike"),
            ("[DRONE]", "Logs DroneLike"),
            ("PRESTIGE", "Confirmation PRESTIGE")
        ]
        
        print(f"\n   Vérification des logs:")
        all_passed = True
        for text, description in checks:
            if text in output:
                print(f"{GREEN}   ✓ {description}: '{text}' trouvé{RESET}")
            else:
                print(f"{RED}   ✗ {description}: '{text}' ABSENT{RESET}")
                all_passed = False
        
        # Afficher un extrait des logs
        print(f"\n   {YELLOW}Extrait des logs capturés:{RESET}")
        for line in output.split('\n')[:15]:
            if line.strip():
                print(f"   {line}")
        
        return all_passed
        
    except Exception as e:
        print(f"{RED}✗ Erreur lors du test: {e}{RESET}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Nettoyer
        shutil.rmtree(temp_dir, ignore_errors=True)

def test_mode_superieur_no_dronelike():
    """Test 4: Vérifier que le mode SUPÉRIEUR n'active PAS DroneLike"""
    print(f"\n{BLUE}[TEST 4]{RESET} Test mode SUPÉRIEUR (DroneLike désactivé)...")
    
    temp_dir = tempfile.mkdtemp(prefix="superieur_test_")
    base_client = os.path.join(temp_dir, "Client_Test")
    os.makedirs(base_client, exist_ok=True)
    
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("script", "script.py")
        script_module = importlib.util.module_from_spec(spec)
        
        from io import StringIO
        import sys
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()
        
        spec.loader.exec_module(script_module)
        
        # Appeler en mode SUPÉRIEUR
        profil = {"nom": "test"}
        script_module.optimiser_videos(
            base_client=base_client,
            client="Client_Test",
            profil=profil,
            prestation="supérieur"
        )
        
        sys.stdout = old_stdout
        output = captured_output.getvalue()
        
        # Vérifier que DroneLike N'EST PAS activé
        checks_negative = [
            ("MODE SUPÉRIEUR ACTIVÉ", True, "Mode SUPÉRIEUR confirmé"),
            ("DroneLike Virtual Vision NON activé", True, "DroneLike désactivé"),
            ("DroneLike PREMIUM activé", False, "DroneLike PAS activé")
        ]
        
        print(f"\n   Vérification des logs:")
        all_passed = True
        for text, should_exist, description in checks_negative:
            exists = text in output
            if exists == should_exist:
                symbol = "✓" if should_exist else "✓ (absent)"
                print(f"{GREEN}   {symbol} {description}{RESET}")
            else:
                print(f"{RED}   ✗ {description}: comportement inattendu{RESET}")
                all_passed = False
        
        print(f"\n   {YELLOW}Extrait des logs capturés:{RESET}")
        for line in output.split('\n')[:10]:
            if line.strip():
                print(f"   {line}")
        
        return all_passed
        
    except Exception as e:
        print(f"{RED}✗ Erreur lors du test: {e}{RESET}")
        return False
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def main():
    """Exécuter tous les tests"""
    print("="*80)
    print(" "*20 + "TEST INTÉGRATION PRESTIGE + DRONELIKE")
    print("="*80)
    
    results = []
    
    # Test 1: Import module
    test1_pass, dronelike_class = test_dronelike_import()
    results.append(("Import DroneLike", test1_pass))
    
    # Test 2: Signature fonction
    test2_pass = test_function_signature()
    results.append(("Signature fonction", test2_pass))
    
    # Test 3: Mode PRESTIGE
    test3_pass = test_mode_prestige_activation()
    results.append(("Activation PRESTIGE", test3_pass))
    
    # Test 4: Mode SUPÉRIEUR
    test4_pass = test_mode_superieur_no_dronelike()
    results.append(("Mode SUPÉRIEUR", test4_pass))
    
    # Résumé
    print("\n" + "="*80)
    print(" "*30 + "RÉSUMÉ DES TESTS")
    print("="*80)
    
    passed = 0
    for name, result in results:
        status = f"{GREEN}PASS{RESET}" if result else f"{RED}FAIL{RESET}"
        print(f"  {name:.<50} {status}")
        if result:
            passed += 1
    
    print("="*80)
    print(f"\n  Total: {passed}/{len(results)} tests réussis")
    
    if passed == len(results):
        print(f"\n{GREEN}✓ TOUS LES TESTS SONT PASSÉS{RESET}")
        print(f"\n{BLUE}Conclusion:{RESET}")
        print("  - Le mode PRESTIGE active correctement DroneLike Virtual Vision")
        print("  - Le mode SUPÉRIEUR n'active PAS DroneLike (comportement attendu)")
        print("  - Les logs explicites sont affichés pour chaque mode")
        return 0
    else:
        print(f"\n{RED}✗ CERTAINS TESTS ONT ÉCHOUÉ{RESET}")
        print(f"\n{YELLOW}Action requise:{RESET} Vérifier les erreurs ci-dessus")
        return 1

if __name__ == "__main__":
    sys.exit(main())

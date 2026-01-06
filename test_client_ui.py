"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    TESTS - CLIENT UI (Option A)                            ║
║              Tests automatisés pour l'interface client                     ║
║                                                                            ║
║  • Test route GET /client                                                 ║
║  • Test route POST /api/client/activate                                   ║
║  • Test validation de licence                                             ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import time
import requests
from pathlib import Path

# Configuration
BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 10

# Couleurs pour affichage console
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

# ═══════════════════════════════════════════════════════════════════════════
# FONCTIONS UTILITAIRES
# ═══════════════════════════════════════════════════════════════════════════

def print_test(name: str, status: str, message: str = ""):
    """Affiche le résultat d'un test"""
    status_color = GREEN if status == "PASS" else RED if status == "FAIL" else YELLOW
    print(f"{BLUE}[TEST]{RESET} {name:<50} [{status_color}{status}{RESET}]")
    if message:
        print(f"       → {message}")

def wait_for_server(max_retries: int = 5) -> bool:
    """Attend que le serveur soit disponible"""
    print(f"\n{YELLOW}[INFO]{RESET} Vérification disponibilité du serveur...")
    
    for i in range(max_retries):
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=2)
            if response.status_code == 200:
                print(f"{GREEN}[OK]{RESET} Serveur disponible\n")
                return True
        except requests.exceptions.RequestException:
            if i < max_retries - 1:
                print(f"{YELLOW}[WAIT]{RESET} Tentative {i+1}/{max_retries}...")
                time.sleep(2)
    
    print(f"{RED}[ERROR]{RESET} Serveur non disponible après {max_retries} tentatives\n")
    return False

# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

def test_1_health_check():
    """Test 1: Health check du serveur"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "ok":
                print_test("Health check", "PASS", f"Service: {data.get('service', 'Unknown')}")
                return True
        
        print_test("Health check", "FAIL", f"Status code: {response.status_code}")
        return False
        
    except Exception as e:
        print_test("Health check", "FAIL", str(e))
        return False

def test_2_client_route():
    """Test 2: Route GET /client retourne HTML"""
    try:
        response = requests.get(f"{BASE_URL}/client", timeout=TIMEOUT)
        
        if response.status_code == 200:
            content = response.text
            if "<!DOCTYPE html>" in content and "Universal Pro" in content:
                print_test("Route GET /client", "PASS", "HTML retourné correctement")
                return True
            else:
                print_test("Route GET /client", "FAIL", "Contenu HTML invalide")
                return False
        else:
            print_test("Route GET /client", "FAIL", f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_test("Route GET /client", "FAIL", str(e))
        return False

def test_3_activate_invalid_key():
    """Test 3: Activation avec clé invalide"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/client/activate",
            json={"license_key": "INVALID-KEY-12345"},
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("ok") == False:
                print_test("Activation clé invalide", "PASS", f"Message: {data.get('message', '')[:50]}...")
                return True
            else:
                print_test("Activation clé invalide", "FAIL", "Devrait retourner ok=false")
                return False
        else:
            print_test("Activation clé invalide", "FAIL", f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_test("Activation clé invalide", "FAIL", str(e))
        return False

def test_4_activate_demo_license():
    """Test 4: Activation avec licence de démo (si disponible)"""
    # Cette clé doit exister dans licenses_store.json pour le test
    # Vous devrez créer une licence de démo avant d'exécuter ce test
    demo_key = "UNI-DEMO-2025-XXXX-XXXX"
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/client/activate",
            json={"license_key": demo_key},
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Vérifier la structure de la réponse
            required_fields = ["ok", "status", "message"]
            missing_fields = [f for f in required_fields if f not in data]
            
            if missing_fields:
                print_test("Activation licence démo", "FAIL", f"Champs manquants: {missing_fields}")
                return False
            
            # Si la licence n'existe pas, c'est normal pour ce test
            if data.get("ok") == False and "invalide" in data.get("message", "").lower():
                print_test("Activation licence démo", "PASS", "Licence démo non configurée (normal)")
                return True
            
            # Si la licence existe et fonctionne
            if data.get("ok") == True:
                print_test("Activation licence démo", "PASS", f"Client: {data.get('client_name', 'N/A')}")
                return True
            
            print_test("Activation licence démo", "PASS", "Réponse valide")
            return True
            
        else:
            print_test("Activation licence démo", "FAIL", f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_test("Activation licence démo", "FAIL", str(e))
        return False

def test_5_api_response_structure():
    """Test 5: Structure de la réponse API /api/client/activate"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/client/activate",
            json={"license_key": "TEST-KEY"},
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Vérifier présence des champs obligatoires
            required_fields = ["ok", "status", "message"]
            optional_fields = ["mode", "client_name"]
            
            missing_required = [f for f in required_fields if f not in data]
            
            if missing_required:
                print_test("Structure réponse API", "FAIL", f"Champs manquants: {missing_required}")
                return False
            
            print_test("Structure réponse API", "PASS", "Tous les champs requis présents")
            return True
        else:
            print_test("Structure réponse API", "FAIL", f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_test("Structure réponse API", "FAIL", str(e))
        return False

def test_6_client_static_files():
    """Test 6: Fichiers statiques client accessibles"""
    files_to_test = [
        "/client_ui/client.css",
        "/client_ui/client.js"
    ]
    
    all_ok = True
    for file_path in files_to_test:
        try:
            response = requests.get(f"{BASE_URL}{file_path}", timeout=TIMEOUT)
            if response.status_code != 200:
                print_test(f"Fichier {file_path}", "FAIL", f"Status: {response.status_code}")
                all_ok = False
        except Exception as e:
            print_test(f"Fichier {file_path}", "FAIL", str(e))
            all_ok = False
    
    if all_ok:
        print_test("Fichiers statiques client", "PASS", f"{len(files_to_test)} fichiers accessibles")
    
    return all_ok

# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Exécute tous les tests"""
    print("\n" + "=" * 80)
    print("  TESTS - CLIENT UI (Option A)")
    print("=" * 80)
    
    # Vérifier que le serveur est disponible
    if not wait_for_server():
        print(f"\n{RED}[ERROR]{RESET} Impossible de se connecter au serveur")
        print(f"{YELLOW}[INFO]{RESET} Démarrez le serveur avec: python start_admin.py")
        return 1
    
    # Liste des tests
    tests = [
        ("Test 1", test_1_health_check),
        ("Test 2", test_2_client_route),
        ("Test 3", test_3_activate_invalid_key),
        ("Test 4", test_4_activate_demo_license),
        ("Test 5", test_5_api_response_structure),
        ("Test 6", test_6_client_static_files),
    ]
    
    # Exécution
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print_test(name, "FAIL", f"Exception: {str(e)}")
            results.append(False)
    
    # Résumé
    print("\n" + "=" * 80)
    total = len(results)
    passed = sum(results)
    failed = total - passed
    
    print(f"\n{BLUE}[RÉSUMÉ]{RESET}")
    print(f"  Total:  {total} tests")
    print(f"  {GREEN}PASS{RESET}:   {passed}")
    print(f"  {RED}FAIL{RESET}:   {failed}")
    
    success_rate = (passed / total * 100) if total > 0 else 0
    print(f"  Taux:   {success_rate:.1f}%")
    
    print("\n" + "=" * 80 + "\n")
    
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())

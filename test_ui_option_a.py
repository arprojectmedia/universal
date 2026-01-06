#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    TEST UI OPTION A - ADMIN DASHBOARD                      ║
║              Validation du tableau de bord admin fonctionnel               ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import time
from pathlib import Path
import requests

# Configuration
API_BASE = "http://127.0.0.1:8000"
TIMEOUT = 5

def print_section(title):
    """Affiche une section"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_server_health():
    """Test 1: Vérification que le serveur répond"""
    print_section("TEST 1: HEALTH CHECK")
    
    try:
        response = requests.get(f"{API_BASE}/health", timeout=TIMEOUT)
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Serveur accessible")
            print(f"  • Status: {data['status']}")
            print(f"  • Module licences: {'✓' if data['license_module'] else '✗'}")
            print(f"  • Module update: {'✓' if data['update_module'] else '✗'}")
            return True
        else:
            print(f"✗ Erreur HTTP {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ Impossible de se connecter au serveur")
        print("  ⚠ Assurez-vous que admin_server.py est lancé")
        return False
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def test_license_stats():
    """Test 2: Statistiques licences"""
    print_section("TEST 2: STATISTIQUES LICENCES")
    
    try:
        response = requests.get(f"{API_BASE}/api/stats/licenses", timeout=TIMEOUT)
        
        if response.status_code == 200:
            stats = response.json()
            print("✓ API /api/stats/licenses OK")
            print(f"  • Total: {stats['total']}")
            print(f"  • Actives: {stats['active']}")
            print(f"  • Suspendues: {stats['suspended']}")
            print(f"  • Bloquées: {stats['blocked']}")
            print(f"  • Supprimées: {stats['deleted']}")
            print(f"  • Expirées: {stats['expired']}")
            return True
        else:
            print(f"✗ Erreur HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def test_update_status():
    """Test 3: Statut mise à jour"""
    print_section("TEST 3: STATUT MISE À JOUR")
    
    try:
        response = requests.get(f"{API_BASE}/api/stats/update", timeout=TIMEOUT)
        
        if response.status_code == 200:
            status = response.json()
            print("✓ API /api/stats/update OK")
            print(f"  • Version actuelle: {status['current_version']}")
            print(f"  • Version serveur: {status['server_version']}")
            print(f"  • Statut: {status['status']}")
            
            if status['status'] == 'update_available':
                print(f"  • Nouvelle version disponible !")
                if 'changelog' in status:
                    print(f"  • Changements: {len(status['changelog'])} items")
            
            return True
        else:
            print(f"✗ Erreur HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def test_billing_stats():
    """Test 4: Statistiques billing"""
    print_section("TEST 4: STATISTIQUES BILLING")
    
    try:
        response = requests.get(f"{API_BASE}/api/stats/billing", timeout=TIMEOUT)
        
        if response.status_code == 200:
            stats = response.json()
            print("✓ API /api/stats/billing OK")
            print(f"  • Payés: {stats['paid']}")
            print(f"  • En attente: {stats['pending']}")
            print(f"  • En retard: {stats['late']}")
            print(f"  • Trial: {stats['trial']}")
            print(f"  • Annulés: {stats['canceled']}")
            return True
        else:
            print(f"✗ Erreur HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def test_create_license():
    """Test 5: Création de licence"""
    print_section("TEST 5: CRÉATION DE LICENCE")
    
    try:
        data = {
            "client_name": f"Test Client {int(time.time())}",
            "max_devices": 3,
            "billing_plan": "Mensuel 149€",
            "billing_status": "paid",
            "notes": "Licence de test automatisé"
        }
        
        response = requests.post(
            f"{API_BASE}/api/licenses/create",
            json=data,
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✓ API /api/licenses/create OK")
            print(f"  • Client: {result['client_name']}")
            print(f"  • Clé: {result['license_key']}")
            print(f"  • Postes: {result['max_devices']}")
            print(f"  • Plan: {result['billing_plan']}")
            return result['license_key']
        else:
            error = response.json()
            print(f"✗ Erreur HTTP {response.status_code}")
            print(f"  • Détail: {error.get('detail', 'Erreur inconnue')}")
            return None
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return None

def test_test_license(license_key):
    """Test 6: Test de licence"""
    print_section("TEST 6: TEST DE LICENCE")
    
    if not license_key:
        print("⚠ Pas de clé de licence à tester (test 5 a échoué)")
        return False
    
    try:
        data = {"license_key": license_key}
        
        response = requests.post(
            f"{API_BASE}/api/licenses/test",
            json=data,
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✓ API /api/licenses/test OK")
            print(f"  • Valide: {'OUI' if result['valid'] else 'NON'}")
            print(f"  • Statut: {result['status']}")
            print(f"  • Client: {result['client_name']}")
            print(f"  • Appareils: {result['devices_count']}/{result['max_devices']}")
            return True
        else:
            print(f"✗ Erreur HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def test_suspend_license(license_key):
    """Test 7: Suspension de licence"""
    print_section("TEST 7: SUSPENSION DE LICENCE")
    
    if not license_key:
        print("⚠ Pas de clé de licence à suspendre")
        return False
    
    try:
        data = {
            "license_key": license_key,
            "reason": "Test automatisé - Suspension"
        }
        
        response = requests.post(
            f"{API_BASE}/api/licenses/suspend",
            json=data,
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✓ API /api/licenses/suspend OK")
            print(f"  • Statut: {result['status']}")
            print(f"  • Message: {result['message']}")
            return True
        else:
            print(f"✗ Erreur HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def test_reactivate_license(license_key):
    """Test 8: Réactivation de licence"""
    print_section("TEST 8: RÉACTIVATION DE LICENCE")
    
    if not license_key:
        print("⚠ Pas de clé de licence à réactiver")
        return False
    
    try:
        data = {
            "license_key": license_key,
            "reason": "Test automatisé - Réactivation"
        }
        
        response = requests.post(
            f"{API_BASE}/api/licenses/reactivate",
            json=data,
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✓ API /api/licenses/reactivate OK")
            print(f"  • Statut: {result['status']}")
            print(f"  • Message: {result['message']}")
            return True
        else:
            print(f"✗ Erreur HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def test_list_licenses():
    """Test 9: Liste des licences"""
    print_section("TEST 9: LISTE DES LICENCES")
    
    try:
        response = requests.get(f"{API_BASE}/api/licenses/list", timeout=TIMEOUT)
        
        if response.status_code == 200:
            result = response.json()
            print("✓ API /api/licenses/list OK")
            print(f"  • Nombre de licences: {result['count']}")
            
            if result['count'] > 0:
                print(f"  • Exemple (première licence):")
                first = result['licenses'][0]
                print(f"    - Client: {first['client_name']}")
                print(f"    - Statut: {first['status']}")
                print(f"    - Appareils: {first['devices_count']}/{first['max_devices']}")
            
            return True
        else:
            print(f"✗ Erreur HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Erreur: {e}")
        return False

def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "═" * 70)
    print("  TESTS AUTOMATISÉS - ADMIN DASHBOARD (OPTION A)")
    print("═" * 70)
    print("\n[INFO] Ces tests vérifient que le serveur admin FastAPI")
    print("[INFO] est fonctionnel et connecté aux modules Universal.")
    print("\n[IMPORTANT] Lancez d'abord : python admin_server.py")
    
    input("\n[Appuyez sur ENTRÉE pour commencer les tests...]")
    
    results = []
    test_license_key = None
    
    # Test 1: Health
    results.append(("Health Check", test_server_health()))
    
    if not results[-1][1]:
        print("\n[ERREUR] Le serveur n'est pas accessible.")
        print("[ACTION] Lancez admin_server.py dans un autre terminal")
        return False
    
    # Test 2-4: Stats
    results.append(("License Stats", test_license_stats()))
    results.append(("Update Status", test_update_status()))
    results.append(("Billing Stats", test_billing_stats()))
    
    # Test 5: Création
    test_license_key = test_create_license()
    results.append(("Create License", test_license_key is not None))
    
    # Test 6-8: Test + Suspend + Reactivate
    results.append(("Test License", test_test_license(test_license_key)))
    results.append(("Suspend License", test_suspend_license(test_license_key)))
    results.append(("Reactivate License", test_reactivate_license(test_license_key)))
    
    # Test 9: Liste
    results.append(("List Licenses", test_list_licenses()))
    
    # Résumé
    print("\n" + "═" * 70)
    print("  RÉSUMÉ DES TESTS")
    print("═" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}  {test_name}")
    
    print("\n" + "-" * 70)
    print(f"  Résultat: {passed}/{total} tests réussis")
    print("=" * 70 + "\n")
    
    if passed == total:
        print("✓ TOUS LES TESTS SONT PASSÉS")
        print("✓ Le dashboard admin est OPÉRATIONNEL")
        return True
    else:
        print(f"⚠ {total - passed} test(s) ont échoué")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

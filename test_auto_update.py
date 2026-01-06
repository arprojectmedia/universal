"""
Test du système Auto-Update (Phase P8.1)

Ce script teste toutes les fonctionnalités du système de mise à jour automatique.
"""

import sys
from pathlib import Path

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent))

from core.update import (
    check_for_update,
    get_current_version,
    get_server_version,
    compare_versions,
    is_developer_mode,
    UpdateStatus
)

def test_version_info():
    """Test 1: Informations de version"""
    print("\n" + "=" * 70)
    print("TEST 1: INFORMATIONS DE VERSION")
    print("=" * 70)
    
    current = get_current_version()
    print(f"✓ Version locale : {current.get('version')}")
    print(f"  Phase          : {current.get('phase')}")
    print(f"  Build          : {current.get('build')}")
    
    server = get_server_version()
    if server:
        print(f"\n✓ Version serveur : {server.get('latest_version')}")
        print(f"  Phase           : {server.get('phase')}")
        print(f"  Build           : {server.get('build')}")
    else:
        print("\n✗ Impossible de récupérer la version serveur")
    
    return current, server


def test_version_comparison():
    """Test 2: Comparaison de versions"""
    print("\n" + "=" * 70)
    print("TEST 2: COMPARAISON DE VERSIONS")
    print("=" * 70)
    
    test_cases = [
        ("8.0.0", "8.1.0", -1),
        ("8.1.0", "8.0.0", 1),
        ("8.1.0", "8.1.0", 0),
        ("7.9.9", "8.0.0", -1),
    ]
    
    for v1, v2, expected in test_cases:
        result = compare_versions(v1, v2)
        status = "✓" if result == expected else "✗"
        print(f"{status} compare_versions('{v1}', '{v2}') = {result} (attendu: {expected})")


def test_update_check():
    """Test 3: Vérification mise à jour"""
    print("\n" + "=" * 70)
    print("TEST 3: VÉRIFICATION MISE À JOUR")
    print("=" * 70)
    
    status, update_info = check_for_update(silent=False)
    
    print(f"\nStatut : {status.value}")
    
    if status == UpdateStatus.UPDATE_AVAILABLE:
        print("✓ Une mise à jour est disponible")
        print(f"  Nouvelle version : {update_info.get('latest_version')}")
        print(f"  Taille           : {update_info.get('size_mb')} MB")
        
        if update_info.get('changelog'):
            print("\n  Changements :")
            for change in update_info['changelog']:
                print(f"    • {change}")
    
    elif status == UpdateStatus.UP_TO_DATE:
        print("✓ Version à jour")
    
    elif status == UpdateStatus.DISABLED:
        print("⚠ Auto-Update désactivé (mode développeur)")
    
    elif status == UpdateStatus.NO_CONNECTION:
        print("✗ Pas de connexion au serveur")
    
    return status, update_info


def test_developer_mode():
    """Test 4: Mode développeur"""
    print("\n" + "=" * 70)
    print("TEST 4: MODE DÉVELOPPEUR")
    print("=" * 70)
    
    is_dev = is_developer_mode()
    print(f"Mode développeur : {'✓ Activé' if is_dev else '✗ Désactivé'}")
    
    if is_dev:
        print("  → Auto-Update sera désactivé")
        print("  → UNIVERSAL_DEV_MODE=1 détecté")
    else:
        print("  → Auto-Update actif")
        print("  → UNIVERSAL_DEV_MODE=0 ou non défini")


def run_all_tests():
    """Exécute tous les tests"""
    print("=" * 70)
    print("🧪 TESTS AUTO-UPDATE SYSTEM (PHASE P8.1)")
    print("=" * 70)
    
    try:
        # Test 1: Versions
        current, server = test_version_info()
        
        # Test 2: Comparaison
        test_version_comparison()
        
        # Test 3: Vérification
        status, info = test_update_check()
        
        # Test 4: Mode dev
        test_developer_mode()
        
        # Résumé
        print("\n" + "=" * 70)
        print("✓ TOUS LES TESTS TERMINÉS")
        print("=" * 70)
        
        print("\nRÉSUMÉ:")
        print(f"  Version actuelle  : {current.get('version')}")
        if server:
            print(f"  Version serveur   : {server.get('latest_version')}")
        print(f"  Statut            : {status.value}")
        print(f"  Mode développeur  : {'Oui' if is_developer_mode() else 'Non'}")
        
    except Exception as e:
        print(f"\n✗ ERREUR LORS DES TESTS : {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()

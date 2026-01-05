"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                   TESTS PHASE P7.8 - DEVICE FLOW                           ║
║              Vérification complète workflow appareils                      ║
║                                                                            ║
║  • Test ajout/révocation appareils                                        ║
║  • Test génération codes migration                                        ║
║  • Test validation/exécution migration                                    ║
║  • Test sécurité statut licence                                           ║
║  • Test interface client                                                  ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Imports
try:
    from core.license_manager import (
        create_license,
        LicenseStatus,
        get_machine_id
    )
    from core.device_manager import (
        list_devices,
        add_device,
        revoke_device,
        get_device_summary,
        count_active_devices
    )
    from core.migration_manager import (
        generate_migration_code,
        validate_migration_code,
        execute_migration
    )
    from core.license_status_manager import (
        suspend_license,
        block_license,
        reactivate_license
    )
except ImportError as e:
    print(f"[ERROR] Modules manquants: {e}")
    print("[INFO] Assurez-vous que tous les modules P7.6, P7.7, P7.8 sont présents")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES
# ═══════════════════════════════════════════════════════════════════════════

def test_device_management():
    """Test 1: Gestion basique des appareils"""
    print("\n" + "="*70)
    print("TEST 1: GESTION DES APPAREILS")
    print("="*70)
    
    # Créer une licence de test
    test_key = f"UNIV-TEST-P78-{datetime.now().strftime('%H%M%S')}-0001"
    test_client = "Test Client P7.8"
    max_devices = 3
    
    print(f"\n[INFO] Création licence test: {test_key}")
    success, msg = create_license(test_key, test_client, max_devices)
    
    if not success:
        print(f"[FAIL] Impossible de créer licence test: {msg}")
        return False
    
    print(f"[OK] Licence créée: {msg}")
    
    # Test 1.1: Ajouter 3 appareils
    print("\n[TEST] Ajout de 3 appareils...")
    devices_to_add = [
        ("device_001", "PC-Windows-01", "Windows 11"),
        ("device_002", "MacBook-Pro-01", "macOS 14.0"),
        ("device_003", "Linux-Workstation", "Ubuntu 22.04")
    ]
    
    for machine_id, hostname, platform in devices_to_add:
        success, msg = add_device(test_key, machine_id, hostname, platform)
        if success:
            print(f"  [OK] {msg}")
        else:
            print(f"  [FAIL] {msg}")
            return False
    
    # Test 1.2: Vérifier liste appareils
    devices = list_devices(test_key)
    if devices and len(devices) == 3:
        print(f"\n[OK] {len(devices)} appareils enregistrés")
    else:
        print(f"\n[FAIL] Nombre appareils incorrect: {len(devices) if devices else 0}")
        return False
    
    # Test 1.3: Tenter ajout 4ème appareil (devrait échouer)
    print("\n[TEST] Tentative ajout 4ème appareil (max=3)...")
    success, msg = add_device(test_key, "device_004", "Extra-PC", "Windows")
    
    if not success and "maximum" in msg.lower():
        print(f"  [OK] Rejet correct: {msg}")
    else:
        print(f"  [FAIL] Devrait rejeter: {msg}")
        return False
    
    # Test 1.4: Révoquer un appareil
    print("\n[TEST] Révocation appareil device_001...")
    success, msg = revoke_device(test_key, "device_001")
    
    if success:
        print(f"  [OK] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        return False
    
    # Test 1.5: Vérifier nombre appareils actifs
    active_count = count_active_devices(test_key)
    if active_count == 2:
        print(f"  [OK] Appareils actifs: {active_count}/3")
    else:
        print(f"  [FAIL] Nombre actifs incorrect: {active_count}")
        return False
    
    # Test 1.6: Ajouter nouvel appareil (slot libéré)
    print("\n[TEST] Ajout nouvel appareil (slot libéré)...")
    success, msg = add_device(test_key, "device_004", "New-PC", "Windows 11")
    
    if success:
        print(f"  [OK] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        return False
    
    # Test 1.7: Résumé final
    summary = get_device_summary(test_key)
    if summary:
        print(f"\n[RÉSUMÉ] Appareils:")
        print(f"  • Max autorisés: {summary['max_devices']}")
        print(f"  • Actifs: {summary['active_devices']}")
        print(f"  • Révoqués: {summary['revoked_devices']}")
        print(f"  • Total: {summary['total_devices']}")
    
    print("\n" + "="*70)
    print("[SUCCESS] TEST 1 RÉUSSI")
    print("="*70)
    return True

def test_migration_workflow():
    """Test 2: Workflow complet de migration"""
    print("\n" + "="*70)
    print("TEST 2: MIGRATION PC-TO-PC")
    print("="*70)
    
    # Créer une licence de test
    test_key = f"UNIV-TEST-MIG-{datetime.now().strftime('%H%M%S')}-0002"
    test_client = "Test Migration P7.8"
    max_devices = 2
    
    print(f"\n[INFO] Création licence test: {test_key}")
    success, msg = create_license(test_key, test_client, max_devices)
    
    if not success:
        print(f"[FAIL] {msg}")
        return False
    
    # Test 2.1: Ajouter 2 appareils
    print("\n[TEST] Ajout de 2 appareils...")
    success1, _ = add_device(test_key, "old_pc_123", "OLD-PC-Windows", "Windows 10")
    success2, _ = add_device(test_key, "other_device", "Other-PC", "macOS")
    
    if not (success1 and success2):
        print("[FAIL] Impossible d'ajouter les appareils")
        return False
    
    print("[OK] 2 appareils ajoutés")
    
    # Test 2.2: Générer code migration
    print("\n[TEST] Génération code migration pour old_pc_123...")
    success, result = generate_migration_code(test_key, "old_pc_123")
    
    if not success:
        print(f"[FAIL] {result}")
        return False
    
    migration_code = result
    print(f"  [OK] Code généré: {migration_code}")
    
    if not migration_code.startswith("MIG-"):
        print(f"  [FAIL] Format code invalide: {migration_code}")
        return False
    
    # Test 2.3: Valider le code
    print("\n[TEST] Validation du code...")
    valid, license_key_found, old_machine_id = validate_migration_code(migration_code)
    
    if valid and license_key_found == test_key and old_machine_id == "old_pc_123":
        print(f"  [OK] Code valide pour licence {license_key_found}")
    else:
        print(f"  [FAIL] Validation échouée")
        return False
    
    # Test 2.4: Exécuter migration
    print("\n[TEST] Exécution migration vers new_pc_456...")
    success, msg = execute_migration(migration_code, "new_pc_456")
    
    if not success:
        print(f"[FAIL] {msg}")
        return False
    
    print(f"  [OK] {msg}")
    
    # Test 2.5: Vérifier état final
    devices = list_devices(test_key)
    
    old_pc_found = False
    new_pc_found = False
    
    for device in devices:
        if device['machine_id'] == "old_pc_123":
            old_pc_found = True
            if device['status'] != 'revoked':
                print(f"  [FAIL] old_pc devrait être révoqué, statut: {device['status']}")
                return False
        
        if device['machine_id'] == "new_pc_456":
            new_pc_found = True
            if device['status'] != 'active':
                print(f"  [FAIL] new_pc devrait être actif, statut: {device['status']}")
                return False
    
    if not (old_pc_found and new_pc_found):
        print(f"  [FAIL] Appareils manquants (old: {old_pc_found}, new: {new_pc_found})")
        return False
    
    print("  [OK] Old PC révoqué, New PC actif")
    
    # Test 2.6: Vérifier code invalidé
    print("\n[TEST] Vérification code invalidé (single-use)...")
    valid, _, _ = validate_migration_code(migration_code)
    
    if not valid:
        print("  [OK] Code correctement invalidé")
    else:
        print("  [FAIL] Code devrait être invalidé")
        return False
    
    print("\n" + "="*70)
    print("[SUCCESS] TEST 2 RÉUSSI")
    print("="*70)
    return True

def test_license_status_security():
    """Test 3: Sécurité selon statut licence"""
    print("\n" + "="*70)
    print("TEST 3: SÉCURITÉ STATUT LICENCE")
    print("="*70)
    
    # Créer une licence de test
    test_key = f"UNIV-TEST-SEC-{datetime.now().strftime('%H%M%S')}-0003"
    test_client = "Test Security P7.8"
    max_devices = 5
    
    print(f"\n[INFO] Création licence test: {test_key}")
    success, msg = create_license(test_key, test_client, max_devices)
    
    if not success:
        print(f"[FAIL] {msg}")
        return False
    
    # Test 3.1: Ajouter appareil (licence ACTIVE)
    print("\n[TEST] Ajout appareil avec licence ACTIVE...")
    success, msg = add_device(test_key, "device_active", "PC-Active", "Windows")
    
    if success:
        print(f"  [OK] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        return False
    
    # Test 3.2: Suspendre licence
    print("\n[TEST] Suspension de la licence...")
    success, msg = suspend_license(test_key, "Test suspension P7.8")
    
    if success:
        print(f"  [OK] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        return False
    
    # Test 3.3: Tenter ajout appareil (devrait échouer)
    print("\n[TEST] Tentative ajout appareil avec licence SUSPENDED...")
    success, msg = add_device(test_key, "device_suspended", "PC-Suspended", "macOS")
    
    if not success and "SUSPENDED" in msg.upper():
        print(f"  [OK] Rejet correct: {msg}")
    else:
        print(f"  [FAIL] Devrait rejeter: {msg}")
        return False
    
    # Test 3.4: Tenter génération code migration (devrait échouer)
    print("\n[TEST] Tentative migration avec licence SUSPENDED...")
    success, msg = generate_migration_code(test_key, "device_active")
    
    if not success and "SUSPENDED" in msg.upper():
        print(f"  [OK] Rejet correct: {msg}")
    else:
        print(f"  [FAIL] Devrait rejeter: {msg}")
        return False
    
    # Test 3.5: Réactiver licence
    print("\n[TEST] Réactivation de la licence...")
    success, msg = reactivate_license(test_key)
    
    if success:
        print(f"  [OK] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        return False
    
    # Test 3.6: Ajouter appareil (devrait réussir)
    print("\n[TEST] Ajout appareil après réactivation...")
    success, msg = add_device(test_key, "device_reactivated", "PC-Reactivated", "Linux")
    
    if success:
        print(f"  [OK] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        return False
    
    print("\n" + "="*70)
    print("[SUCCESS] TEST 3 RÉUSSI")
    print("="*70)
    return True

def test_retrocompatibility():
    """Test 4: Rétrocompatibilité avec anciennes licences"""
    print("\n" + "="*70)
    print("TEST 4: RÉTROCOMPATIBILITÉ")
    print("="*70)
    
    print("\n[INFO] Test des licences sans champs migration_code...")
    print("[INFO] Les anciennes licences doivent fonctionner normalement")
    
    # Créer une licence
    test_key = f"UNIV-TEST-RETRO-{datetime.now().strftime('%H%M%S')}-0004"
    success, msg = create_license(test_key, "Test Retro", 2)
    
    if not success:
        print(f"[FAIL] {msg}")
        return False
    
    # Ajouter un appareil
    success, msg = add_device(test_key, "retro_device", "Retro-PC", "Windows")
    
    if success:
        print(f"[OK] Appareil ajouté sans problème")
    else:
        print(f"[FAIL] {msg}")
        return False
    
    # Lister appareils
    devices = list_devices(test_key)
    
    if devices and len(devices) == 1:
        print(f"[OK] Liste appareils fonctionne")
        
        # Vérifier champs par défaut
        device = devices[0]
        if device.get('status', 'active') == 'active':
            print("[OK] Statut par défaut = 'active'")
        else:
            print(f"[FAIL] Statut incorrect: {device.get('status')}")
            return False
    else:
        print(f"[FAIL] Erreur liste appareils")
        return False
    
    print("\n" + "="*70)
    print("[SUCCESS] TEST 4 RÉUSSI")
    print("="*70)
    return True

# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Exécute tous les tests"""
    print("\n" + "="*70)
    print("║" + " "*68 + "║")
    print("║" + " "*20 + "TESTS PHASE P7.8 - DEVICE FLOW" + " "*19 + "║")
    print("║" + " "*68 + "║")
    print("="*70)
    
    tests = [
        ("Gestion des appareils", test_device_management),
        ("Migration PC-to-PC", test_migration_workflow),
        ("Sécurité statut licence", test_license_status_security),
        ("Rétrocompatibilité", test_retrocompatibility)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"\n[EXCEPTION] Erreur dans {test_name}: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Résumé final
    print("\n" + "="*70)
    print("RÉSUMÉ DES TESTS")
    print("="*70)
    
    passed = 0
    failed = 0
    
    for test_name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"  {status} - {test_name}")
        
        if success:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "-"*70)
    print(f"Total: {len(results)} tests")
    print(f"Réussis: {passed}")
    print(f"Échoués: {failed}")
    print("-"*70)
    
    if failed == 0:
        print("\n[SUCCESS] ✓ TOUS LES TESTS PHASE P7.8 SONT RÉUSSIS")
        return 0
    else:
        print(f"\n[FAIL] ✗ {failed} TEST(S) ÉCHOUÉ(S)")
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n[INFO] Tests interrompus par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERREUR FATALE] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

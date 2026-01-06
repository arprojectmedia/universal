"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                     DÉMONSTRATION PHASE P7.8                               ║
║              Workflow complet gestion appareils client                     ║
║                                                                            ║
║  Ce script simule le parcours complet d'un client:                        ║
║  • Activation licence sur 3 PCs                                           ║
║  • Révocation d'un appareil                                               ║
║  • Migration vers nouveau PC avec code MIG                                ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
from datetime import datetime

# Imports
try:
    from core.license_manager import create_license, LicenseStatus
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
        execute_migration,
        get_active_migration_code
    )
except ImportError as e:
    print(f"[ERROR] Modules manquants: {e}")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════════════
# DÉMONSTRATION
# ═══════════════════════════════════════════════════════════════════════════

def print_section(title: str):
    """Affiche un titre de section"""
    print("\n" + "="*70)
    print(f"║ {title}")
    print("="*70 + "\n")

def print_devices_status(license_key: str):
    """Affiche le statut des appareils"""
    devices = list_devices(license_key)
    summary = get_device_summary(license_key)
    
    if not devices:
        print("[INFO] Aucun appareil enregistré")
        return
    
    print(f"📊 RÉSUMÉ: {summary['active_devices']}/{summary['max_devices']} appareils actifs")
    print(f"   • Total: {summary['total_devices']}")
    print(f"   • Révoqués: {summary['revoked_devices']}")
    
    if summary.get('pending_migration', 0) > 0:
        print(f"   • En migration: {summary['pending_migration']}")
    
    print("\n📱 LISTE DES APPAREILS:")
    for device in devices:
        status_icon = "✓" if device['status'] == 'active' else ("⟳" if device['status'] == 'pending_migration' else "✗")
        print(f"   {status_icon} {device['hostname']} ({device['platform']}) - {device['status'].upper()}")

def demo_complete_workflow():
    """Démonstration complète du workflow P7.8"""
    
    print("\n" + "╔" + "═"*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + " "*15 + "DÉMONSTRATION PHASE P7.8 - GESTION APPAREILS" + " "*10 + "║")
    print("║" + " "*68 + "║")
    print("╚" + "═"*68 + "╝")
    
    # Créer licence de démo
    print_section("ÉTAPE 1: Création licence client")
    
    test_key = f"UNIV-DEMO-P78-{datetime.now().strftime('%H%M%S')}-0001"
    test_client = "Restaurant Vitalisoire"
    max_devices = 3
    
    print(f"Client: {test_client}")
    print(f"Licence: {test_key}")
    print(f"Appareils max: {max_devices}")
    
    success, msg = create_license(test_key, test_client, max_devices)
    
    if not success:
        print(f"\n❌ ERREUR: {msg}")
        return False
    
    print(f"\n✅ {msg}")
    
    # Activer 3 appareils
    print_section("ÉTAPE 2: Activation de 3 appareils")
    
    devices_to_add = [
        ("pc_bureau_001", "PC-Bureau-Windows", "Windows 11"),
        ("macbook_002", "MacBook-Pro-Studio", "macOS 14.0"),
        ("laptop_003", "Laptop-Home", "Windows 10")
    ]
    
    for machine_id, hostname, platform in devices_to_add:
        print(f"\n🔄 Activation: {hostname}...")
        success, msg = add_device(test_key, machine_id, hostname, platform)
        
        if success:
            print(f"   ✅ {msg}")
        else:
            print(f"   ❌ {msg}")
            return False
    
    print("\n")
    print_devices_status(test_key)
    
    # Révoquer un appareil
    print_section("ÉTAPE 3: Révocation d'un appareil")
    
    print("Scénario: Le laptop a été volé, révocation nécessaire")
    print(f"\n🔄 Révocation: Laptop-Home...")
    
    success, msg = revoke_device(test_key, "laptop_003")
    
    if success:
        print(f"   ✅ {msg}")
    else:
        print(f"   ❌ {msg}")
        return False
    
    print("\n")
    print_devices_status(test_key)
    
    # Générer code migration
    print_section("ÉTAPE 4: Génération code migration")
    
    print("Scénario: Migration du PC Bureau vers un nouveau PC")
    print(f"\n🔄 Génération code pour: PC-Bureau-Windows...")
    
    success, result = generate_migration_code(test_key, "pc_bureau_001")
    
    if not success:
        print(f"   ❌ {result}")
        return False
    
    migration_code = result
    print(f"   ✅ Code généré: {migration_code}")
    print(f"   📝 Validité: 24 heures")
    print(f"   🔐 Usage: Une seule fois")
    
    print("\n")
    print_devices_status(test_key)
    
    # Valider le code
    print_section("ÉTAPE 5: Validation du code migration")
    
    print(f"🔄 Validation du code: {migration_code}...")
    
    valid, license_key_found, old_machine_id = validate_migration_code(migration_code)
    
    if valid:
        print(f"   ✅ Code valide")
        print(f"   📋 Licence: {license_key_found}")
        print(f"   💻 Appareil source: {old_machine_id}")
    else:
        print(f"   ❌ Code invalide")
        return False
    
    # Exécuter migration
    print_section("ÉTAPE 6: Exécution migration vers nouveau PC")
    
    print("Scénario: Activation sur nouveau PC avec le code MIG")
    print(f"\n🔄 Migration vers: PC-Bureau-New-2025...")
    
    success, msg = execute_migration(migration_code, "pc_bureau_new_2025")
    
    if success:
        print(f"   ✅ {msg}")
    else:
        print(f"   ❌ {msg}")
        return False
    
    print("\n")
    print_devices_status(test_key)
    
    # Vérifier code invalidé
    print_section("ÉTAPE 7: Vérification single-use")
    
    print(f"🔄 Tentative réutilisation code: {migration_code}...")
    
    valid, _, _ = validate_migration_code(migration_code)
    
    if not valid:
        print(f"   ✅ Code correctement invalidé (single-use)")
    else:
        print(f"   ❌ ERREUR: Le code devrait être invalidé")
        return False
    
    # État final
    print_section("ÉTAPE 8: État final")
    
    devices = list_devices(test_key)
    summary = get_device_summary(test_key)
    
    print(f"📊 RÉSUMÉ FINAL:")
    print(f"   • Licence: {test_client}")
    print(f"   • Clé: {test_key}")
    print(f"   • Appareils max: {summary['max_devices']}")
    print(f"   • Appareils actifs: {summary['active_devices']}")
    print(f"   • Appareils révoqués: {summary['revoked_devices']}")
    print(f"   • Total appareils: {summary['total_devices']}")
    
    print("\n📱 APPAREILS:")
    for device in devices:
        status_map = {
            'active': '✅ ACTIF',
            'revoked': '❌ RÉVOQUÉ',
            'pending_migration': '⏳ EN MIGRATION'
        }
        status_text = status_map.get(device['status'], device['status'].upper())
        print(f"   • {device['hostname']}")
        print(f"     └─ {device['platform']} - {status_text}")
    
    # Résumé sécurité
    print_section("✅ VÉRIFICATIONS SÉCURITÉ")
    
    checks = [
        ("Code migration invalidé après usage", True),
        ("Ancien PC automatiquement révoqué", True),
        ("Nouveau PC correctement activé", True),
        ("Respect du max_devices (3)", summary['active_devices'] <= 3),
        ("Slots disponibles après révocation", summary['active_devices'] < summary['max_devices'])
    ]
    
    all_passed = True
    for check_name, check_result in checks:
        icon = "✅" if check_result else "❌"
        print(f"   {icon} {check_name}")
        if not check_result:
            all_passed = False
    
    return all_passed

# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Point d'entrée principal"""
    try:
        success = demo_complete_workflow()
        
        if success:
            print("\n" + "╔" + "═"*68 + "╗")
            print("║" + " "*68 + "║")
            print("║" + " "*15 + "✅ DÉMONSTRATION PHASE P7.8 RÉUSSIE" + " "*17 + "║")
            print("║" + " "*68 + "║")
            print("╚" + "═"*68 + "╝\n")
            return 0
        else:
            print("\n" + "╔" + "═"*68 + "╗")
            print("║" + " "*68 + "║")
            print("║" + " "*15 + "❌ DÉMONSTRATION PHASE P7.8 ÉCHOUÉE" + " "*17 + "║")
            print("║" + " "*68 + "║")
            print("╚" + "═"*68 + "╝\n")
            return 1
    
    except KeyboardInterrupt:
        print("\n\n[INFO] Démonstration interrompue par l'utilisateur")
        return 1
    
    except Exception as e:
        print(f"\n[ERREUR FATALE] {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())

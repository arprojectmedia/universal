"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                  VÉRIFICATION RAPIDE PHASE P7.8                            ║
║              Checklist installation et fonctionnement                      ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
from pathlib import Path

def check_file_exists(filepath: str, description: str) -> bool:
    """Vérifie qu'un fichier existe"""
    exists = os.path.exists(filepath)
    icon = "✅" if exists else "❌"
    print(f"  {icon} {description}")
    if not exists:
        print(f"      └─ Fichier manquant: {filepath}")
    return exists

def check_module_import(module_name: str, description: str) -> bool:
    """Vérifie qu'un module peut être importé"""
    try:
        __import__(module_name)
        print(f"  ✅ {description}")
        return True
    except ImportError as e:
        print(f"  ❌ {description}")
        print(f"      └─ Erreur: {e}")
        return False

def check_function_exists(module_name: str, function_name: str, description: str) -> bool:
    """Vérifie qu'une fonction existe dans un module"""
    try:
        module = __import__(module_name, fromlist=[function_name])
        if hasattr(module, function_name):
            print(f"  ✅ {description}")
            return True
        else:
            print(f"  ❌ {description}")
            print(f"      └─ Fonction manquante: {function_name}")
            return False
    except Exception as e:
        print(f"  ❌ {description}")
        print(f"      └─ Erreur: {e}")
        return False

def main():
    """Vérification complète Phase P7.8"""
    
    print("\n" + "="*70)
    print("║" + " "*68 + "║")
    print("║" + " "*15 + "VÉRIFICATION PHASE P7.8 - INSTALLATION" + " "*15 + "║")
    print("║" + " "*68 + "║")
    print("="*70)
    
    all_checks = []
    
    # ========================================================================
    # 1. FICHIERS PRINCIPAUX
    # ========================================================================
    
    print("\n📁 FICHIERS PRINCIPAUX\n")
    
    checks = [
        ("manage_devices_client.py", "Interface client"),
        ("verify_p7_8_devices_flow.py", "Tests automatisés"),
        ("demo_phase_p7_8.py", "Démonstration"),
        ("core/device_manager.py", "Device Manager"),
        ("core/migration_manager.py", "Migration Manager"),
        ("core/license_manager.py", "License Manager"),
        ("core/license_status_manager.py", "Status Manager"),
        ("script.py", "Script principal Universal")
    ]
    
    for filepath, description in checks:
        result = check_file_exists(filepath, description)
        all_checks.append(result)
    
    # ========================================================================
    # 2. DOCUMENTATION
    # ========================================================================
    
    print("\n📚 DOCUMENTATION\n")
    
    docs = [
        ("PHASE_P7_8_SUMMARY.md", "Documentation technique P7.8"),
        ("GUIDE_GERER_MES_APPAREILS.md", "Guide utilisateur"),
        ("PHASE_P7_8_FILES.md", "Liste fichiers P7.8")
    ]
    
    for filepath, description in docs:
        result = check_file_exists(filepath, description)
        all_checks.append(result)
    
    # ========================================================================
    # 3. IMPORTS MODULES
    # ========================================================================
    
    print("\n📦 IMPORTS MODULES\n")
    
    modules = [
        ("core.license_manager", "License Manager"),
        ("core.device_manager", "Device Manager"),
        ("core.migration_manager", "Migration Manager"),
        ("core.license_status_manager", "Status Manager"),
        ("manage_devices_client", "Interface Client")
    ]
    
    for module_name, description in modules:
        result = check_module_import(module_name, description)
        all_checks.append(result)
    
    # ========================================================================
    # 4. FONCTIONS CRITIQUES
    # ========================================================================
    
    print("\n🔧 FONCTIONS CRITIQUES\n")
    
    functions = [
        ("core.device_manager", "list_devices", "list_devices()"),
        ("core.device_manager", "add_device", "add_device()"),
        ("core.device_manager", "revoke_device", "revoke_device()"),
        ("core.device_manager", "get_device_summary", "get_device_summary()"),
        ("core.migration_manager", "generate_migration_code", "generate_migration_code()"),
        ("core.migration_manager", "validate_migration_code", "validate_migration_code()"),
        ("core.migration_manager", "execute_migration", "execute_migration()"),
        ("manage_devices_client", "show_devices_menu", "show_devices_menu()")
    ]
    
    for module_name, function_name, description in functions:
        result = check_function_exists(module_name, function_name, description)
        all_checks.append(result)
    
    # ========================================================================
    # 5. VÉRIFICATION SÉCURITÉ
    # ========================================================================
    
    print("\n🛡️  VÉRIFICATION SÉCURITÉ\n")
    
    # Vérifier _check_license_status dans device_manager
    try:
        from core import device_manager
        if hasattr(device_manager, '_check_license_status'):
            print("  ✅ Fonction _check_license_status() dans device_manager")
            all_checks.append(True)
        else:
            print("  ❌ Fonction _check_license_status() manquante dans device_manager")
            all_checks.append(False)
    except Exception as e:
        print(f"  ❌ Erreur vérification device_manager: {e}")
        all_checks.append(False)
    
    # Vérifier _check_license_status dans migration_manager
    try:
        from core import migration_manager
        if hasattr(migration_manager, '_check_license_status'):
            print("  ✅ Fonction _check_license_status() dans migration_manager")
            all_checks.append(True)
        else:
            print("  ❌ Fonction _check_license_status() manquante dans migration_manager")
            all_checks.append(False)
    except Exception as e:
        print(f"  ❌ Erreur vérification migration_manager: {e}")
        all_checks.append(False)
    
    # ========================================================================
    # 6. INTÉGRATION SCRIPT.PY
    # ========================================================================
    
    print("\n🔗 INTÉGRATION SCRIPT.PY\n")
    
    # Vérifier que script.py importe manage_devices_client
    try:
        with open("script.py", "r", encoding="utf-8") as f:
            content = f.read()
            
        if "from manage_devices_client import show_devices_menu" in content:
            print("  ✅ Import manage_devices_client dans script.py")
            all_checks.append(True)
        else:
            print("  ❌ Import manage_devices_client manquant dans script.py")
            all_checks.append(False)
        
        if "show_devices_menu()" in content:
            print("  ✅ Appel show_devices_menu() dans script.py")
            all_checks.append(True)
        else:
            print("  ❌ Appel show_devices_menu() manquant dans script.py")
            all_checks.append(False)
        
        if "[D] Gérer mes appareils" in content or "[D] Gerer mes appareils" in content:
            print("  ✅ Menu [D] présent dans script.py")
            all_checks.append(True)
        else:
            print("  ❌ Menu [D] manquant dans script.py")
            all_checks.append(False)
    
    except Exception as e:
        print(f"  ❌ Erreur lecture script.py: {e}")
        all_checks.extend([False, False, False])
    
    # ========================================================================
    # RÉSUMÉ FINAL
    # ========================================================================
    
    print("\n" + "="*70)
    print("RÉSUMÉ VÉRIFICATION")
    print("="*70)
    
    total_checks = len(all_checks)
    passed_checks = sum(all_checks)
    failed_checks = total_checks - passed_checks
    
    print(f"\nTotal vérifications: {total_checks}")
    print(f"✅ Réussies: {passed_checks}")
    print(f"❌ Échouées: {failed_checks}")
    
    percentage = (passed_checks / total_checks * 100) if total_checks > 0 else 0
    
    print(f"\nTaux de réussite: {percentage:.1f}%")
    
    print("\n" + "-"*70)
    
    if failed_checks == 0:
        print("\n✅ INSTALLATION PHASE P7.8 COMPLÈTE ET FONCTIONNELLE")
        print("\nVous pouvez maintenant:")
        print("  • Lancer Universal: python script.py")
        print("  • Tester P7.8: python verify_p7_8_devices_flow.py")
        print("  • Voir démo: python demo_phase_p7_8.py")
        return 0
    else:
        print(f"\n❌ {failed_checks} VÉRIFICATION(S) ÉCHOUÉE(S)")
        print("\nActions recommandées:")
        print("  1. Vérifier les fichiers manquants ci-dessus")
        print("  2. Réinstaller les modules manquants")
        print("  3. Contacter support@ar-project.com si problème persiste")
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n[INFO] Vérification interrompue")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERREUR FATALE] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

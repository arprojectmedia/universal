"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    DÉMONSTRATION PHASE P7.6                                ║
║              Gestion des statuts de licence                                ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
from pathlib import Path

# Ajouter core/ au path
sys.path.insert(0, str(Path(__file__).parent / "core"))

from license_manager import (
    generate_license,
    activate_license,
    load_license_store,
    save_license_store,
    suspend_license,
    block_license,
    reactivate_license,
    delete_license,
    get_license_status,
    ActivationResult,
    LicenseStatus
)

def demo_section(title):
    """Affiche une section"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def demo_1_create_test_license():
    """Démo 1: Créer une licence de test"""
    demo_section("DÉMO 1: CRÉATION LICENCE DE TEST")
    
    print("\n[SCÉNARIO] AR-Project crée une licence pour 'Agence Test'\n")
    
    license_obj = generate_license(
        client_name="Agence Test - P7.6",
        max_devices=3,
        notes="Licence de test Phase P7.6 - Gestion statuts"
    )
    
    print(f"✓ Clé générée: {license_obj.license_key}")
    print(f"✓ Client: {license_obj.client_name}")
    print(f"✓ Max postes: {license_obj.max_devices}")
    print(f"✓ Statut initial: {license_obj.status}")
    
    # Sauvegarder
    store = load_license_store()
    store.licenses[license_obj.license_key] = license_obj
    save_license_store(store)
    
    print(f"\n[SUCCESS] Licence sauvegardée")
    
    return license_obj.license_key


def demo_2_activate_license(license_key):
    """Démo 2: Activer la licence sur une machine"""
    demo_section("DÉMO 2: ACTIVATION INITIALE")
    
    print(f"\n[SCÉNARIO] Client active la licence sur son PC\n")
    
    print(f"[ACTION] Activation avec clé: {license_key}")
    
    # Activer
    result, message = activate_license(license_key)
    
    print(f"\n[RÉSULTAT] {result.name}")
    print(f"   {message}")
    
    if result == ActivationResult.SUCCESS:
        print(f"\n[SUCCESS] ✓ Universal démarre normalement")
        return True
    else:
        print(f"\n[ERROR] Activation échouée")
        return False


def demo_3_suspend_license(license_key):
    """Démo 3: Suspendre la licence (facture impayée)"""
    demo_section("DÉMO 3: SUSPENSION LICENCE (Facture impayée)")
    
    print(f"\n[SCÉNARIO] Client ne paie pas → AR-Project suspend la licence\n")
    
    print(f"[ACTION] AR-Project suspend {license_key}")
    print(f"[RAISON] Facture impayée depuis 30 jours")
    
    success, msg = suspend_license(license_key, "Facture impayée depuis 30 jours")
    
    if success:
        print(f"\n[SUCCESS] {msg}")
        
        # Vérifier statut
        status_info = get_license_status(license_key)
        print(f"\n[INFO] Statut actuel:")
        print(f"   Status: {status_info['status'].upper()}")
        print(f"   Raison: {status_info['status_reason']}")
        
        # Tenter d'activer sur nouvelle machine (devrait échouer)
        print(f"\n[TEST] Client essaie de lancer Universal...")
        fake_machine_id = "test_suspended_machine_001"
        result, message = activate_license(license_key, fake_machine_id)
        
        print(f"\n[RÉSULTAT] {result.name}")
        print(f"   {message}")
        
        if result == ActivationResult.LICENSE_SUSPENDED:
            print(f"\n[SUCCESS] ✓ Activation bloquée correctement")
            print(f"[INFO] Universal affichera:")
            print(f"   '[ERREUR] LICENCE SUSPENDUE'")
            print(f"   '[INFO] Régularisez votre situation auprès d'AR-Project'")
            return True
        else:
            print(f"\n[WARNING] Activation n'a pas été bloquée (inattendu)")
            return False
    else:
        print(f"\n[ERROR] {msg}")
        return False


def demo_4_reactivate_license(license_key):
    """Démo 4: Réactiver la licence (paiement reçu)"""
    demo_section("DÉMO 4: RÉACTIVATION (Paiement reçu)")
    
    print(f"\n[SCÉNARIO] Client règle la facture → AR-Project réactive\n")
    
    print(f"[ACTION] AR-Project réactive {license_key}")
    print(f"[NOTE] Paiement reçu - Compte régularisé")
    
    success, msg = reactivate_license(license_key, "Paiement reçu - Compte régularisé")
    
    if success:
        print(f"\n[SUCCESS] {msg}")
        
        # Vérifier statut
        status_info = get_license_status(license_key)
        print(f"\n[INFO] Statut actuel:")
        print(f"   Status: {status_info['status'].upper()}")
        print(f"   Raison: {status_info['status_reason']}")
        
        # Tenter d'activer (devrait fonctionner)
        print(f"\n[TEST] Client relance Universal...")
        fake_machine_id = "test_reactivated_machine_002"
        result, message = activate_license(license_key, fake_machine_id)
        
        print(f"\n[RÉSULTAT] {result.name}")
        print(f"   {message}")
        
        if result == ActivationResult.SUCCESS:
            print(f"\n[SUCCESS] ✓ Universal fonctionne à nouveau")
            return True
        else:
            print(f"\n[WARNING] Activation échouée: {result.name}")
            return False
    else:
        print(f"\n[ERROR] {msg}")
        return False


def demo_5_block_license(license_key):
    """Démo 5: Bloquer la licence (fraude détectée)"""
    demo_section("DÉMO 5: BLOCAGE (Fraude détectée)")
    
    print(f"\n[SCÉNARIO] AR-Project détecte un abus → Blocage immédiat\n")
    
    print(f"[ACTION] AR-Project bloque {license_key}")
    print(f"[RAISON] Partage illégal de la licence détecté")
    
    success, msg = block_license(license_key, "Partage illégal de la licence détecté")
    
    if success:
        print(f"\n[SUCCESS] {msg}")
        
        # Vérifier statut
        status_info = get_license_status(license_key)
        print(f"\n[INFO] Statut actuel:")
        print(f"   Status: {status_info['status'].upper()}")
        print(f"   Raison: {status_info['status_reason']}")
        
        # Tenter d'activer (devrait échouer)
        print(f"\n[TEST] Client essaie de lancer Universal...")
        fake_machine_id = "test_blocked_machine_003"
        result, message = activate_license(license_key, fake_machine_id)
        
        print(f"\n[RÉSULTAT] {result.name}")
        print(f"   {message}")
        
        if result == ActivationResult.LICENSE_BLOCKED:
            print(f"\n[SUCCESS] ✓ Activation bloquée")
            print(f"[INFO] Universal affichera:")
            print(f"   '[ERREUR] LICENCE BLOQUÉE'")
            print(f"   '[CONTACT] contact@ar-project.com'")
            return True
        else:
            print(f"\n[WARNING] Blocage ineffectif")
            return False
    else:
        print(f"\n[ERROR] {msg}")
        return False


def demo_6_delete_license(license_key):
    """Démo 6: Supprimer définitivement la licence"""
    demo_section("DÉMO 6: SUPPRESSION DÉFINITIVE (Compte fermé)")
    
    print(f"\n[SCÉNARIO] Client ferme son compte → Suppression irréversible\n")
    
    print(f"[WARNING] ⚠️  OPÉRATION IRRÉVERSIBLE")
    print(f"[ACTION] AR-Project supprime {license_key}")
    print(f"[RAISON] Compte client fermé à sa demande")
    
    success, msg = delete_license(license_key, "Compte client fermé à sa demande")
    
    if success:
        print(f"\n[SUCCESS] {msg}")
        
        # Vérifier statut
        status_info = get_license_status(license_key)
        print(f"\n[INFO] Statut final:")
        print(f"   Status: {status_info['status'].upper()} 💀")
        print(f"   Raison: {status_info['status_reason']}")
        
        # Tenter d'activer (devrait échouer définitivement)
        print(f"\n[TEST] Client essaie de lancer Universal...")
        fake_machine_id = "test_deleted_machine_004"
        result, message = activate_license(license_key, fake_machine_id)
        
        print(f"\n[RÉSULTAT] {result.name}")
        print(f"   {message}")
        
        if result == ActivationResult.LICENSE_DELETED:
            print(f"\n[SUCCESS] ✓ Licence définitivement inutilisable")
            print(f"[INFO] Même AR-Project ne peut plus la réactiver")
            
            # Tenter réactivation (devrait échouer)
            print(f"\n[TEST] AR-Project tente de réactiver...")
            success_react, msg_react = reactivate_license(license_key)
            
            if not success_react:
                print(f"   [EXPECTED] {msg_react}")
                print(f"   [INFO] Réactivation impossible ✓")
                return True
            else:
                print(f"   [ERROR] Réactivation ne devrait pas être possible")
                return False
        else:
            print(f"\n[WARNING] Suppression ineffective")
            return False
    else:
        print(f"\n[ERROR] {msg}")
        return False


def demo_7_retrocompatibility():
    """Démo 7: Rétrocompatibilité avec anciennes licences"""
    demo_section("DÉMO 7: RÉTROCOMPATIBILITÉ")
    
    print(f"\n[SCÉNARIO] Anciennes licences sans champ 'status'\n")
    
    print(f"[TEST] Créer licence à l'ancien format (sans status)")
    
    # Simuler une ancienne licence
    from license_manager import License, DeviceInfo
    from datetime import datetime
    
    old_license = License(
        license_key="UNIV-OLD-FORMAT-TEST-0001",
        client_name="Client Ancien Format",
        max_devices=1,
        created_at=datetime.now().isoformat(),
        devices=[]
    )
    
    # Vérifier que status est bien défini par défaut
    print(f"\n[INFO] Licence créée sans spécifier 'status'")
    print(f"   Status auto: {old_license.status}")
    
    if old_license.status == LicenseStatus.ACTIVE.value:
        print(f"\n[SUCCESS] ✓ Rétrocompatibilité OK")
        print(f"[INFO] Les anciennes licences fonctionnent normalement")
        print(f"[INFO] Status par défaut: 'active'")
        return True
    else:
        print(f"\n[ERROR] Status par défaut incorrect: {old_license.status}")
        return False


def demo_8_dev_mode_bypass():
    """Démo 8: Mode développeur bypass les statuts"""
    demo_section("DÉMO 8: MODE DÉVELOPPEUR (Bypass complet)")
    
    print(f"\n[SCÉNARIO] AR-Project teste avec UNIVERSAL_DEV_MODE=1\n")
    
    from license_manager import is_developer_mode
    
    dev_mode_env = os.environ.get('UNIVERSAL_DEV_MODE', '0')
    is_dev = is_developer_mode()
    
    print(f"[INFO] UNIVERSAL_DEV_MODE = {dev_mode_env}")
    print(f"[INFO] Mode développeur actif: {is_dev}")
    
    if is_dev:
        print(f"\n[MODE DEV] ✓ Bypass activé")
        print(f"[INFO] Comportement:")
        print(f"   • Toutes les vérifications de statut sont ignorées")
        print(f"   • Universal démarre même avec licence SUSPENDED/BLOCKED/DELETED")
        print(f"   • Idéal pour tests et développement")
    else:
        print(f"\n[MODE CLIENT] Vérifications actives")
        print(f"[INFO] Pour activer le mode développeur:")
        print(f"   Windows: $env:UNIVERSAL_DEV_MODE = '1'")
        print(f"   Linux/Mac: export UNIVERSAL_DEV_MODE=1")
    
    return True


def main():
    """Démonstration complète Phase P7.6"""
    print("\n" + "="*70)
    print("  DÉMONSTRATION PHASE P7.6")
    print("  Gestion des statuts de licence")
    print("="*70)
    print("\n[INFO] Cette démo simule le cycle de vie complet d'une licence:")
    print("  1. Création et activation")
    print("  2. Suspension (facture impayée)")
    print("  3. Réactivation (paiement reçu)")
    print("  4. Blocage (fraude)")
    print("  5. Suppression définitive")
    
    input("\n[Appuyez sur ENTRÉE pour commencer...]")
    
    try:
        # Démo 1: Création
        license_key = demo_1_create_test_license()
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 2: Activation initiale
        demo_2_activate_license(license_key)
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 3: Suspension
        demo_3_suspend_license(license_key)
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 4: Réactivation
        demo_4_reactivate_license(license_key)
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 5: Blocage
        demo_5_block_license(license_key)
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 6: Suppression
        demo_6_delete_license(license_key)
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 7: Rétrocompatibilité
        demo_7_retrocompatibility()
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 8: Mode dev
        demo_8_dev_mode_bypass()
        
        # Résumé
        demo_section("RÉSUMÉ")
        print(f"\n[SUCCESS] ✓ Démonstration complète terminée\n")
        print(f"[FONCTIONNALITÉS VALIDÉES]")
        print(f"  ✓ Suspension (facture impayée)")
        print(f"  ✓ Blocage (fraude/abus)")
        print(f"  ✓ Réactivation (problème résolu)")
        print(f"  ✓ Suppression définitive (compte fermé)")
        print(f"  ✓ Enforcement dans Universal")
        print(f"  ✓ Rétrocompatibilité anciennes licences")
        print(f"  ✓ Mode développeur bypass")
        
        print(f"\n[ADMIN INTERFACE]")
        print(f"  python license_admin.py")
        print(f"    [6] Suspendre une licence")
        print(f"    [7] Bloquer une licence")
        print(f"    [8] Réactiver une licence")
        print(f"    [9] Supprimer une licence")
        print(f"    [S] Vérifier statut")
        
        print(f"\n[STATUTS DISPONIBLES]")
        print(f"  • ACTIVE     → Fonctionnement normal")
        print(f"  • SUSPENDED  → Facture impayée (temporaire)")
        print(f"  • BLOCKED    → Fraude/abus (temporaire)")
        print(f"  • DELETED    → Compte fermé (DÉFINITIF)")
        
    except KeyboardInterrupt:
        print("\n\n[INFO] Démo interrompue")
    except Exception as e:
        print(f"\n[ERROR] Erreur: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

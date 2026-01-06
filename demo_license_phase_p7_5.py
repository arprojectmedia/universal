"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    DÉMONSTRATION PHASE P7.5                                ║
║              Système de licences multi-postes                              ║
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
    is_license_active,
    get_active_license_info,
    get_machine_id,
    load_license_store,
    save_license_store,
    ActivationResult
)

def demo_section(title):
    """Affiche une section"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def demo_1_create_licenses():
    """Démo 1: Création de licences pour différents profils"""
    demo_section("DÉMO 1: CRÉATION DE LICENCES")
    
    print("\n[SCÉNARIO] AR-Project crée des licences pour 3 clients:\n")
    
    # Client 1: Freelance (1 poste)
    print("1. Freelance 'Jean Dupont' - Pack Solo")
    license_freelance = generate_license(
        client_name="Jean Dupont - Freelance",
        max_devices=1,
        notes="Pack Solo - Contrat 1 an"
    )
    print(f"   ✓ Clé générée: {license_freelance.license_key}")
    print(f"   ✓ Max postes: {license_freelance.max_devices}")
    
    # Client 2: Petite agence (5 postes)
    print("\n2. Agence 'SMMA Paris' - Pack Agency")
    license_agency = generate_license(
        client_name="SMMA Paris",
        max_devices=5,
        notes="Pack Agency - 5 postes"
    )
    print(f"   ✓ Clé générée: {license_agency.license_key}")
    print(f"   ✓ Max postes: {license_agency.max_devices}")
    
    # Client 3: Grande agence (40 postes)
    print("\n3. Groupe 'MediaCorp International' - Pack Enterprise")
    license_enterprise = generate_license(
        client_name="MediaCorp International",
        max_devices=40,
        notes="Pack Enterprise - 40 postes"
    )
    print(f"   ✓ Clé générée: {license_enterprise.license_key}")
    print(f"   ✓ Max postes: {license_enterprise.max_devices}")
    
    # Sauvegarder
    store = load_license_store()
    store.licenses[license_freelance.license_key] = license_freelance
    store.licenses[license_agency.license_key] = license_agency
    store.licenses[license_enterprise.license_key] = license_enterprise
    save_license_store(store)
    
    print(f"\n[SUCCESS] 3 licences créées et sauvegardées")
    
    return {
        'freelance': license_freelance.license_key,
        'agency': license_agency.license_key,
        'enterprise': license_enterprise.license_key
    }


def demo_2_first_activation(license_key):
    """Démo 2: Première activation"""
    demo_section("DÉMO 2: PREMIÈRE ACTIVATION CLIENT")
    
    print(f"\n[SCÉNARIO] Client reçoit sa clé et l'active sur son PC\n")
    
    # Afficher machine actuelle
    machine_id = get_machine_id()
    print(f"[INFO] Ordinateur client:")
    import platform
    print(f"   Hostname: {platform.node()}")
    print(f"   OS: {platform.system()} {platform.release()}")
    print(f"   Machine ID: {machine_id[:16]}...")
    
    print(f"\n[ACTION] Client entre la clé de licence...")
    print(f"   Clé: {license_key}")
    
    # Activer
    result, message = activate_license(license_key, machine_id)
    
    print(f"\n[RÉSULTAT] {result.name}")
    print(f"   {message}")
    
    if result == ActivationResult.SUCCESS:
        print(f"\n[SUCCESS] ✓ Universal peut démarrer sur cette machine")
        
        # Afficher info
        info = get_active_license_info(machine_id)
        if info:
            print(f"\n[INFO] Détails licence:")
            print(f"   Client: {info['client_name']}")
            print(f"   Postes utilisés: {info['devices_used']}/{info['max_devices']}")
            remaining = info['max_devices'] - info['devices_used']
            print(f"   Postes restants: {remaining}")
    
    return result == ActivationResult.SUCCESS


def demo_3_multi_device_activation(license_key):
    """Démo 3: Activation sur plusieurs machines"""
    demo_section("DÉMO 3: ACTIVATION MULTI-POSTES")
    
    print(f"\n[SCÉNARIO] Agence active Universal sur plusieurs PC\n")
    
    # Charger la licence
    store = load_license_store()
    if license_key not in store.licenses:
        print(f"[ERROR] Licence introuvable")
        return False
    
    license_obj = store.licenses[license_key]
    print(f"[INFO] Licence: {license_obj.client_name}")
    print(f"[INFO] Max postes autorisés: {license_obj.max_devices}")
    print(f"[INFO] Postes actuellement actifs: {len(license_obj.devices)}\n")
    
    # Simuler activations
    print(f"[ACTION] Activation sur plusieurs machines...\n")
    
    # Machines simulées
    simulated_machines = [
        ("PC-BUREAU-01", "Windows 11"),
        ("PC-BUREAU-02", "Windows 11"),
        ("LAPTOP-CHEF", "Windows 10"),
        ("MAC-STUDIO", "macOS 14"),
    ]
    
    success_count = 0
    blocked_count = 0
    
    for i, (hostname, os_name) in enumerate(simulated_machines, 1):
        # Générer un machine_id unique simulé
        fake_machine_id = f"sim_{license_key}_{i:03d}_" + "x" * 16
        
        print(f"[{i}] Activation sur '{hostname}' ({os_name})...")
        result, message = activate_license(license_key, fake_machine_id)
        
        if result == ActivationResult.SUCCESS:
            success_count += 1
            print(f"    ✓ SUCCESS - Poste {success_count}/{license_obj.max_devices} activé")
        elif result == ActivationResult.ALREADY_ACTIVATED:
            print(f"    ⚠ Déjà activé sur cette machine")
        elif result == ActivationResult.MAX_DEVICES_REACHED:
            blocked_count += 1
            print(f"    ✗ BLOQUÉ - Limite de {license_obj.max_devices} postes atteinte")
        else:
            print(f"    ? {result.name}: {message}")
        
        print()
    
    print(f"[RÉSULTAT]")
    print(f"   Activations réussies: {success_count}")
    print(f"   Activations bloquées: {blocked_count}")
    
    if blocked_count > 0:
        print(f"\n[SUCCESS] ✓ Limite max_devices correctement appliquée")
        return True
    else:
        print(f"\n[INFO] Toutes les machines ont pu être activées (limite non atteinte)")
        return True


def demo_4_license_exceeded(license_key):
    """Démo 4: Tentative de dépassement"""
    demo_section("DÉMO 4: PROTECTION CONTRE LE DÉPASSEMENT")
    
    print(f"\n[SCÉNARIO] Client tente d'activer sur plus de machines qu'autorisé\n")
    
    # Charger licence
    store = load_license_store()
    if license_key not in store.licenses:
        print(f"[ERROR] Licence introuvable")
        return False
    
    license_obj = store.licenses[license_key]
    
    print(f"[INFO] Licence: {license_obj.client_name}")
    print(f"[INFO] Limite: {license_obj.max_devices} postes")
    print(f"[INFO] Actuellement: {len(license_obj.devices)} postes activés\n")
    
    # Tenter activation sur une nouvelle machine
    print(f"[ACTION] Client essaie d'activer sur un nouveau PC...")
    
    fake_machine_id = f"sim_excess_{license_key}_999_" + "z" * 16
    result, message = activate_license(license_key, fake_machine_id)
    
    print(f"\n[RÉSULTAT] {result.name}")
    print(f"   {message}")
    
    if result == ActivationResult.MAX_DEVICES_REACHED:
        print(f"\n[SUCCESS] ✓ Activation correctement bloquée")
        print(f"[INFO] Universal ne démarrera PAS sur cette machine")
        print(f"[INFO] Message au client:")
        print(f"   'Nombre maximum d'ordinateurs atteint pour votre licence.'")
        print(f"   'Contactez AR-Project pour augmenter votre quota.'")
        return True
    else:
        print(f"\n[WARNING] Activation n'a pas été bloquée (inattendu)")
        return False


def demo_5_developer_mode():
    """Démo 5: Mode développeur"""
    demo_section("DÉMO 5: MODE DÉVELOPPEUR (AR-PROJECT)")
    
    print(f"\n[SCÉNARIO] AR-Project teste Universal en mode développeur\n")
    
    print(f"[INFO] Configuration:")
    dev_mode_env = os.environ.get('UNIVERSAL_DEV_MODE', '0')
    print(f"   UNIVERSAL_DEV_MODE = {dev_mode_env}")
    
    from license_manager import is_developer_mode
    is_dev = is_developer_mode()
    
    if is_dev:
        print(f"\n[MODE DEV] ✓ Mode développeur activé")
        print(f"[INFO] Comportement:")
        print(f"   • Vérification de licence DÉSACTIVÉE")
        print(f"   • Universal démarre sans clé")
        print(f"   • Aucune limite de machines")
        print(f"   • Idéal pour tests et développement")
        print(f"\n[USAGE] Pour activer:")
        print(f"   Windows: $env:UNIVERSAL_DEV_MODE = '1'")
        print(f"   Linux/Mac: export UNIVERSAL_DEV_MODE=1")
    else:
        print(f"\n[MODE CLIENT] Mode normal")
        print(f"[INFO] Vérification de licence ACTIVE")
        print(f"[INFO] Universal nécessite une clé valide")
        print(f"\n[INFO] Pour passer en mode développeur:")
        print(f"   $env:UNIVERSAL_DEV_MODE = '1'  # puis relancer")
    
    return True


def demo_6_storage_encryption():
    """Démo 6: Stockage chiffré"""
    demo_section("DÉMO 6: SÉCURITÉ - STOCKAGE CHIFFRÉ")
    
    print(f"\n[SCÉNARIO] Vérification de la sécurité du stockage\n")
    
    store_path = Path(__file__).parent / "licenses_store.json"
    
    if not store_path.exists():
        print(f"[INFO] Fichier licenses_store.json n'existe pas encore")
        return True
    
    print(f"[INFO] Fichier: {store_path}")
    print(f"[INFO] Taille: {store_path.stat().st_size} octets")
    
    # Lire contenu brut
    with open(store_path, 'r', encoding='utf-8') as f:
        raw_content = f.read()
    
    print(f"\n[VÉRIFICATION] Contenu du fichier:")
    print(f"   Premiers 80 caractères:")
    print(f"   {raw_content[:80]}")
    
    # Vérifier encryption
    is_plain = raw_content.strip().startswith('{')
    
    if is_plain:
        print(f"\n[WARNING] ⚠ Fichier en clair (JSON visible)")
        print(f"[INFO] Chiffrement désactivé (cryptography non installé)")
        print(f"[SOLUTION] Installer: pip install cryptography")
    else:
        print(f"\n[SUCCESS] ✓ Fichier chiffré (AES-256)")
        print(f"[INFO] Données protégées contre lecture externe")
    
    # Vérifier déchiffrement
    try:
        store = load_license_store()
        print(f"\n[SUCCESS] ✓ Déchiffrement fonctionnel")
        print(f"[INFO] Nombre de licences stockées: {len(store.licenses)}")
    except Exception as e:
        print(f"\n[ERROR] Échec déchiffrement: {e}")
    
    return True


def main():
    """Démonstration complète"""
    print("\n" + "="*70)
    print("  DÉMONSTRATION PHASE P7.5")
    print("  Système de licences multi-postes par client")
    print("="*70)
    print("\n[INFO] Cette démo simule le workflow complet:")
    print("  1. AR-Project crée des licences (admin)")
    print("  2. Clients activent sur leurs machines")
    print("  3. Système limite strictement le nombre de postes")
    print("  4. Mode développeur pour AR-Project")
    
    input("\n[Appuyez sur ENTRÉE pour commencer...]")
    
    try:
        # Démo 1: Création
        licenses = demo_1_create_licenses()
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 2: Première activation (freelance = 1 poste)
        demo_2_first_activation(licenses['freelance'])
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 3: Multi-devices (agency = 5 postes)
        demo_3_multi_device_activation(licenses['agency'])
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 4: Dépassement (sur freelance = max 1)
        demo_4_license_exceeded(licenses['freelance'])
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 5: Mode dev
        demo_5_developer_mode()
        input("\n[Appuyez sur ENTRÉE pour continuer...]")
        
        # Démo 6: Encryption
        demo_6_storage_encryption()
        
        # Résumé
        demo_section("RÉSUMÉ")
        print(f"\n[SUCCESS] ✓ Démonstration complète terminée\n")
        print(f"[LICENCES CRÉÉES]")
        print(f"  • Freelance (1 poste): {licenses['freelance']}")
        print(f"  • Agency (5 postes): {licenses['agency']}")
        print(f"  • Enterprise (40 postes): {licenses['enterprise']}")
        print(f"\n[FICHIERS GÉNÉRÉS]")
        print(f"  • licenses_store.json (chiffré)")
        print(f"\n[INTÉGRATION]")
        print(f"  • Vérification automatique au démarrage de Universal")
        print(f"  • Voir script.py lignes 4049-4135")
        print(f"\n[ADMIN]")
        print(f"  • Interface: python license_admin.py")
        print(f"  • Créer, lister, révoquer licences")
        
    except KeyboardInterrupt:
        print("\n\n[INFO] Démo interrompue")
    except Exception as e:
        print(f"\n[ERROR] Erreur: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║             INTERFACE CLIENT - GÉRER MES APPAREILS (P7.7)                  ║
║              Menu client pour gestion appareils + migration                ║
║                                                                            ║
║  ACCESSIBLE PAR LE CLIENT DEPUIS UNIVERSAL                                 ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
from pathlib import Path
from datetime import datetime

# Imports
try:
    from core.license_manager import get_machine_id, is_license_active, get_active_license_info
    from core.device_manager import list_devices, revoke_device, get_device_summary
    from core.migration_manager import generate_migration_code, get_active_migration_code
except ImportError:
    print("[ERROR] Modules non disponibles")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════════════
# INTERFACE CLIENT
# ═══════════════════════════════════════════════════════════════════════════

def print_header():
    """Affiche l'en-tête"""
    print("\n" + "=" * 70)
    print("UNIVERSAL - GÉRER MES APPAREILS")
    print("=" * 70)

def print_device_status_icon(status: str) -> str:
    """Retourne l'icône selon le statut"""
    if status == "active":
        return "✓"
    elif status == "pending_migration":
        return "⟳"
    elif status == "revoked":
        return "✗"
    else:
        return "?"

def show_devices_menu():
    """Menu principal de gestion des appareils"""
    
    # Vérifier licence active
    is_active, active_key = is_license_active()
    
    if not is_active:
        print("\n[ERROR] Aucune licence active sur cet appareil")
        print("[INFO] Activez d'abord votre licence")
        return
    
    license_key = active_key
    license_info = get_active_license_info()
    
    if not license_info:
        print("\n[ERROR] Impossible de récupérer les informations de licence")
        return
    
    print_header()
    
    print(f"\n[INFO] Client: {license_info['client_name']}")
    print(f"[INFO] Licence: {license_key}")
    
    # Récupérer résumé des appareils
    devices = list_devices(license_key)
    summary = get_device_summary(license_key)
    
    if not devices:
        print(f"\n[INFO] Aucun appareil enregistré")
        return
    
    print(f"\n[INFO] Appareils autorisés: {summary['max_devices']}")
    print(f"[INFO] Appareils actifs: {summary['active_devices']}/{summary['max_devices']}")
    
    if summary['pending_migration'] > 0:
        print(f"[INFO] En attente de migration: {summary['pending_migration']}")
    
    if summary['revoked_devices'] > 0:
        print(f"[INFO] Révoqués: {summary['revoked_devices']}")
    
    # Afficher liste des appareils
    print("\n" + "-" * 70)
    print("APPAREILS ENREGISTRÉS:")
    print("-" * 70)
    
    current_machine_id = get_machine_id()
    
    for i, device in enumerate(devices, 1):
        status_icon = print_device_status_icon(device['status'])
        is_current = " (CET APPAREIL)" if device['machine_id'] == current_machine_id else ""
        
        print(f"\n[{i}] {status_icon} {device['hostname']}{is_current}")
        print(f"    Plateforme: {device['platform']}")
        print(f"    Statut: {device['status'].upper()}")
        print(f"    Activé le: {format_date(device['activated_at'])}")
        print(f"    Dernière utilisation: {format_date(device['last_seen'])}")
    
    print("\n" + "-" * 70)
    
    # Menu actions
    print("\nACTIONS DISPONIBLES:")
    print("  [R] Révoquer un appareil")
    print("  [M] Migrer vers un nouvel ordinateur")
    print("  [C] Afficher code de migration actif")
    print("  [0] Retour")
    print("-" * 70)
    
    choice = input("\nVotre choix : ").strip().upper()
    
    if choice == "R":
        revoke_device_interactive(license_key, devices, current_machine_id)
    elif choice == "M":
        migrate_device_interactive(license_key, current_machine_id)
    elif choice == "C":
        show_active_migration_code(license_key)
    elif choice == "0":
        return
    else:
        print("\n[ERROR] Choix invalide")

def revoke_device_interactive(license_key: str, devices: list, current_machine_id: str):
    """Révoque un appareil (interface interactive)"""
    print("\n" + "=" * 70)
    print("RÉVOQUER UN APPAREIL")
    print("=" * 70)
    
    print("\n[ATTENTION] Cette action libérera un slot d'activation")
    print("[INFO] Vous pourrez ensuite activer Universal sur un nouvel appareil")
    
    # Liste des appareils révocables (actifs uniquement, sauf l'appareil actuel)
    revocable_devices = []
    for i, device in enumerate(devices, 1):
        if device['status'] == 'active' and device['machine_id'] != current_machine_id:
            revocable_devices.append((i, device))
            print(f"  [{i}] {device['hostname']} - {device['platform']}")
    
    if not revocable_devices:
        print("\n[INFO] Aucun appareil révocable")
        print("[INFO] (Vous ne pouvez pas révoquer cet appareil)")
        return
    
    choice = input("\nNuméro de l'appareil à révoquer (0 pour annuler) : ").strip()
    
    if choice == "0":
        print("[INFO] Annulé")
        return
    
    try:
        device_num = int(choice)
        device_to_revoke = None
        
        for num, dev in revocable_devices:
            if num == device_num:
                device_to_revoke = dev
                break
        
        if not device_to_revoke:
            print("[ERROR] Numéro invalide")
            return
        
        confirm = input(f"\n[CONFIRMER] Révoquer '{device_to_revoke['hostname']}' ? (o/N) : ").strip().lower()
        
        if confirm == 'o':
            success, msg = revoke_device(license_key, device_to_revoke['machine_id'])
            if success:
                print(f"\n[SUCCESS] {msg}")
                print("[INFO] Un nouveau slot d'activation est maintenant disponible")
            else:
                print(f"\n[ERROR] {msg}")
        else:
            print("[INFO] Annulé")
    
    except ValueError:
        print("[ERROR] Entrée invalide")

def migrate_device_interactive(license_key: str, current_machine_id: str):
    """Génère un code de migration (interface interactive)"""
    print("\n" + "=" * 70)
    print("MIGRER VERS UN NOUVEL ORDINATEUR")
    print("=" * 70)
    
    print("\n[INFO] Cette fonction génère un code de migration pour transférer")
    print("       votre licence vers un nouvel ordinateur.")
    print()
    print("[ÉTAPES]")
    print("  1. Un code MIG-XXXX-XXXX sera généré")
    print("  2. Notez ce code précieusement")
    print("  3. Sur le nouvel ordinateur, lancez Universal")
    print("  4. Choisissez 'J'ai un code de migration'")
    print("  5. Entrez le code MIG")
    print("  6. Cet appareil sera automatiquement désactivé")
    
    # Vérifier s'il existe déjà un code
    existing_code = get_active_migration_code(license_key)
    if existing_code:
        print(f"\n[ATTENTION] Un code de migration existe déjà: {existing_code}")
        print("[INFO] Utilisez ce code ou contactez le support pour le réinitialiser")
        return
    
    confirm = input("\n[CONFIRMER] Générer un code de migration ? (o/N) : ").strip().lower()
    
    if confirm != 'o':
        print("[INFO] Annulé")
        return
    
    # Générer le code
    success, result = generate_migration_code(license_key, current_machine_id)
    
    if success:
        migration_code = result
        print("\n" + "=" * 70)
        print("CODE DE MIGRATION GÉNÉRÉ")
        print("=" * 70)
        print(f"\nVotre code: {migration_code}")
        print(f"\nValidité: 24 heures")
        print(f"Usage: Une seule fois")
        print("\n⚠️  IMPORTANT:")
        print("  • Notez ce code dans un endroit sûr")
        print("  • Ce code permet de transférer votre licence")
        print("  • Ne le partagez avec personne")
        print("  • Une fois utilisé, cet appareil sera désactivé")
        print("=" * 70)
    else:
        print(f"\n[ERROR] {result}")

def show_active_migration_code(license_key: str):
    """Affiche le code de migration actif (si existant)"""
    print("\n" + "=" * 70)
    print("CODE DE MIGRATION ACTIF")
    print("=" * 70)
    
    code = get_active_migration_code(license_key)
    
    if code:
        print(f"\nCode actif: {code}")
        print(f"Validité: 24 heures")
        print("\n[INFO] Utilisez ce code sur votre nouvel ordinateur")
    else:
        print("\n[INFO] Aucun code de migration actif")
        print("[INFO] Utilisez [M] pour générer un nouveau code")

def format_date(iso_date: str) -> str:
    """Formate une date ISO en format lisible"""
    try:
        dt = datetime.fromisoformat(iso_date)
        return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return iso_date

# ═══════════════════════════════════════════════════════════════════════════
# MAIN (pour test standalone)
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Point d'entrée principal"""
    try:
        show_devices_menu()
    except KeyboardInterrupt:
        print("\n\n[INFO] Annulé par l'utilisateur")
    except Exception as e:
        print(f"\n[ERROR] Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

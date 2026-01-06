"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                  LICENSE ADMIN - AR-PROJECT ONLY                           ║
║              Interface admin pour gestion des licences                     ║
║                                                                            ║
║  RÉSERVÉ À AR-PROJECT - Ne pas distribuer aux clients                     ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
from datetime import datetime
from pathlib import Path

# Import du gestionnaire de licences
try:
    from core.license_manager import (
        generate_license,
        add_license_to_store,
        list_all_licenses,
        revoke_device,
        get_machine_id,
        STORAGE_FILE,
        # Phase P7.6: Gestion statuts
        suspend_license,
        block_license,
        reactivate_license,
        delete_license,
        get_license_status,
        LicenseStatus,
        # Phase P8.2: Suivi client / paiement
        update_billing_status,
        get_billing_info,
        list_licenses_by_billing_status,
        find_license_by_client_name
    )
except ImportError:
    print("[ERROR] Impossible d'importer core.license_manager")
    print("Assurez-vous que le fichier existe : core/license_manager.py")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════════════
# VALIDATION DES CHAMPS OBLIGATOIRES (UX Enhancement)
# ═══════════════════════════════════════════════════════════════════════════

def validate_client_data(data: dict, is_modification: bool = False) -> tuple:
    """
    Valide que tous les champs obligatoires sont présents dans les données client/licence.
    
    Args:
        data: Dictionnaire contenant les données à valider
        is_modification: True si on modifie une licence existante (licenseKey obligatoire)
        
    Returns:
        tuple: (bool succès, list champs_manquants)
        
    Exemple:
        >>> data = {"clientName": "ACME", "email": "", "maxDevices": 5}
        >>> valid, missing = validate_client_data(data)
        >>> print(valid, missing)
        False ['email', 'billingPlan', 'billingStatus']
    """
    # Définition des champs obligatoires
    required_fields = {
        "clientName": "Nom du client",
        "email": "Email",
        "billingPlan": "Plan de facturation",
        "billingStatus": "Statut de paiement",
        "maxDevices": "Nombre maximum d'appareils"
    }
    
    # Si modification, la clé de licence est aussi obligatoire
    if is_modification:
        required_fields["licenseKey"] = "Clé de licence"
    
    missing_fields = []
    
    # Vérifier chaque champ obligatoire
    for field_key, field_name in required_fields.items():
        value = data.get(field_key, "").strip() if isinstance(data.get(field_key), str) else data.get(field_key)
        
        # Vérifier si vide ou None
        if not value:
            missing_fields.append(field_name)
    
    # Validation supplémentaire: email doit contenir @
    if data.get("email") and "@" not in data.get("email", ""):
        if "Email" not in missing_fields:
            missing_fields.append("Email (format invalide)")
    
    # Validation: maxDevices doit être >= 1
    if data.get("maxDevices") is not None:
        try:
            max_dev = int(data.get("maxDevices"))
            if max_dev < 1:
                missing_fields.append("Nombre maximum d'appareils (doit être >= 1)")
        except (ValueError, TypeError):
            if "Nombre maximum d'appareils" not in missing_fields:
                missing_fields.append("Nombre maximum d'appareils (valeur invalide)")
    
    is_valid = len(missing_fields) == 0
    return is_valid, missing_fields


def display_validation_error(missing_fields: list):
    """
    Affiche un message d'erreur clair pour les champs manquants.
    
    Args:
        missing_fields: Liste des noms de champs manquants
    """
    print("\n" + "=" * 70)
    print("⚠ IMPOSSIBLE D'ENREGISTRER")
    print("=" * 70)
    print(f"\n{len(missing_fields)} champ(s) obligatoire(s) manquant(s) ou invalide(s):\n")
    
    for idx, field in enumerate(missing_fields, 1):
        print(f"  {idx}. {field}")
    
    print("\n" + "=" * 70)
    print("Veuillez compléter ces informations avant d'enregistrer.")
    print("=" * 70 + "\n")


def prompt_missing_fields(data: dict, missing_fields: list) -> dict:
    """
    Redemande à l'admin de remplir uniquement les champs manquants.
    
    Args:
        data: Dictionnaire de données existant
        missing_fields: Liste des champs manquants
        
    Returns:
        dict: Données mises à jour
    """
    print("\n[INFO] Veuillez compléter les champs manquants:\n")
    
    # Mapping des noms de champs affichés vers les clés dict
    field_mapping = {
        "Nom du client": ("clientName", "string"),
        "Email": ("email", "email"),
        "Plan de facturation": ("billingPlan", "string"),
        "Statut de paiement": ("billingStatus", "billing_status"),
        "Nombre maximum d'appareils": ("maxDevices", "int"),
        "Clé de licence": ("licenseKey", "string")
    }
    
    for field_name in missing_fields:
        # Nettoyer le nom du champ (enlever les notes entre parenthèses)
        clean_field_name = field_name.split(" (")[0]
        
        if clean_field_name not in field_mapping:
            continue
            
        field_key, field_type = field_mapping[clean_field_name]
        
        # Propositions spécifiques selon le type
        if field_type == "billing_status":
            print(f"\n{clean_field_name}:")
            print("  [1] paid (payé)")
            print("  [2] pending (en attente)")
            print("  [3] late (en retard)")
            print("  [4] trial (essai)")
            print("  [5] canceled (annulé)")
            choice = input("Votre choix [1-5] : ").strip()
            status_map = {"1": "paid", "2": "pending", "3": "late", "4": "trial", "5": "canceled"}
            data[field_key] = status_map.get(choice, "paid")
            
        elif field_type == "int":
            while True:
                value = input(f"{clean_field_name} : ").strip()
                try:
                    data[field_key] = int(value)
                    if data[field_key] >= 1:
                        break
                    print("  [ERROR] Doit être >= 1")
                except ValueError:
                    print("  [ERROR] Veuillez entrer un nombre valide")
                    
        elif field_type == "email":
            while True:
                value = input(f"{clean_field_name} : ").strip()
                if "@" in value:
                    data[field_key] = value
                    break
                print("  [ERROR] Email invalide (doit contenir @)")
                
        else:
            value = input(f"{clean_field_name} : ").strip()
            data[field_key] = value
    
    return data


# ═══════════════════════════════════════════════════════════════════════════
# INTERFACE ADMIN
# ═══════════════════════════════════════════════════════════════════════════

def print_header():
    """Affiche l'en-tête admin"""
    print("\n" + "=" * 70)
    print("UNIVERSAL - GESTIONNAIRE DE LICENCES")
    print("AR-Project - Admin Only")
    print("=" * 70)

def print_menu():
    """Affiche le menu principal"""
    print("\n" + "-" * 70)
    print("MENU:")
    print("  [1] Créer une nouvelle licence")
    print("  [2] Lister toutes les licences")
    print("  [3] Voir détails d'une licence")
    print("  [4] Révoquer un ordinateur")
    print("  [5] Afficher le stockage")
    print("\n  === PHASE P7.6: GESTION STATUTS ===")
    print("  [6] Suspendre une licence (facture impayée)")
    print("  [7] Bloquer une licence (fraude/abus)")
    print("  [8] Réactiver une licence (paiement reçu)")
    print("  [9] Supprimer une licence (compte fermé)")
    print("  [S] Vérifier statut d'une licence")
    print("\n  === PHASE P8.2: SUIVI CLIENT / PAIEMENT ===")
    print("  [B] Gestion facturation (Billing)")
    print("\n  [0] Quitter")
    print("-" * 70)
    print("  [8] Réactiver une licence (paiement reçu)")
    print("  [9] Supprimer une licence (compte fermé)")
    print("  [S] Vérifier statut d'une licence")
    print("\n  [0] Quitter")
    print("-" * 70)

def create_license_interactive():
    """
    Création interactive d'une licence avec validation des champs obligatoires.
    Redemande les champs manquants jusqu'à ce que tout soit valide.
    """
    print("\n" + "=" * 70)
    print("CRÉATION NOUVELLE LICENCE")
    print("=" * 70)
    
    # Collecter les données dans un dictionnaire
    client_data = {}
    
    # Demander nom client
    client_data["clientName"] = input("\nNom du client (entreprise/personne) : ").strip()
    
    # Demander email
    client_data["email"] = input("Email du client : ").strip()
    
    # Demander nombre de postes
    max_devices_input = input("Nombre maximum d'ordinateurs autorisés (1, 5, 10, 40...) : ").strip()
    try:
        client_data["maxDevices"] = int(max_devices_input) if max_devices_input else None
    except ValueError:
        client_data["maxDevices"] = None
    
    # Demander plan de facturation
    print("\nPlan de facturation:")
    print("  Exemples: 'Mensuel 149€', 'Annuel 2200€', 'Sur-mesure', 'Gratuit'")
    client_data["billingPlan"] = input("Plan : ").strip()
    
    # Demander statut de paiement
    print("\nStatut de paiement:")
    print("  [1] paid (payé)")
    print("  [2] pending (en attente)")
    print("  [3] late (en retard)")
    print("  [4] trial (essai)")
    print("  [5] canceled (annulé)")
    status_choice = input("Votre choix [1-5] : ").strip()
    status_map = {"1": "paid", "2": "pending", "3": "late", "4": "trial", "5": "canceled"}
    client_data["billingStatus"] = status_map.get(status_choice, "")
    
    # Demander durée (optionnel)
    expires_days = None
    expires_input = input("\nDurée de validité en jours (vide = illimitée) : ").strip()
    if expires_input:
        try:
            expires_days = int(expires_input)
        except ValueError:
            print("[WARN] Durée invalide - licence illimitée créée")
    
    # Notes optionnelles
    notes = input("Notes optionnelles (type de client, date signature...) : ").strip()
    
    # === VALIDATION DES CHAMPS OBLIGATOIRES ===
    is_valid, missing_fields = validate_client_data(client_data, is_modification=False)
    
    if not is_valid:
        # Afficher l'erreur
        display_validation_error(missing_fields)
        
        # Redemander les champs manquants
        retry = input("Voulez-vous compléter les champs manquants ? [O/n] : ").strip().lower()
        if retry == "n":
            print("\n[INFO] Création annulée")
            return
        
        # Compléter les champs manquants
        client_data = prompt_missing_fields(client_data, missing_fields)
        
        # Re-valider
        is_valid, missing_fields = validate_client_data(client_data, is_modification=False)
        if not is_valid:
            display_validation_error(missing_fields)
            print("\n[ERROR] Impossible de créer la licence - données incomplètes")
            return
    
    # === GÉNÉRATION DE LA LICENCE ===
    print("\n[INFO] Génération de la licence...")
    license_obj = generate_license(
        client_name=client_data["clientName"],
        max_devices=client_data["maxDevices"],
        notes=notes,
        expires_days=expires_days
    )
    
    # Ajouter les informations de facturation (P8.2)
    success, msg = update_billing_status(
        license_key=license_obj.license_key,
        billing_status=client_data["billingStatus"],
        billing_plan=client_data["billingPlan"],
        billing_notes=f"Email: {client_data['email']}"
    )
    
    if not success:
        print(f"\n[WARN] Impossible d'ajouter les infos de facturation: {msg}")
    
    # Sauvegarder
    if add_license_to_store(license_obj):
        print("\n" + "=" * 70)
        print("✓ LICENCE CRÉÉE AVEC SUCCÈS")
        print("=" * 70)
        print(f"\nClé de licence : {license_obj.license_key}")
        print(f"Client         : {license_obj.client_name}")
        print(f"Email          : {client_data['email']}")
        print(f"Plan facturation: {client_data['billingPlan']}")
        print(f"Statut paiement: {client_data['billingStatus']}")
        print(f"Max ordinateurs: {license_obj.max_devices}")
        print(f"Créée le       : {datetime.fromisoformat(license_obj.created_at).strftime('%d/%m/%Y %H:%M')}")
        
        if license_obj.expires_at:
            expire_date = datetime.fromisoformat(license_obj.expires_at)
            print(f"Expire le      : {expire_date.strftime('%d/%m/%Y')}")
        else:
            print(f"Expire le      : Jamais (illimitée)")
        
        if notes:
            print(f"Notes          : {notes}")
        
        print("\n" + "=" * 70)
        print("IMPORTANT: Communiquez cette clé au client de façon sécurisée")
        print("=" * 70)
        
        # Copier dans le presse-papier (optionnel)
        try:
            import pyperclip
            pyperclip.copy(license_obj.license_key)
            print("[INFO] Clé copiée dans le presse-papier")
        except:
            pass
    else:
        print("\n[ERROR] Échec de la sauvegarde de la licence")

def list_licenses_interactive():
    """
    Liste toutes les licences avec distinction ÉDITEUR vs CLIENTS.
    
    Affiche en premier la licence MASTER (Alexandre Rubicondo / AR-Project),
    puis les licences clients, puis les licences de démonstration.
    """
    print("\n" + "=" * 70)
    print("LISTE DES LICENCES")
    print("=" * 70)
    
    licenses = list_all_licenses()
    
    if not licenses:
        print("\n[INFO] Aucune licence créée pour le moment")
        return
    
    # Séparer les licences par type
    editor_licenses = []
    client_licenses = []
    demo_licenses = []
    
    for lic in licenses:
        client_name = lic['client_name']
        
        # Identifier la licence éditeur
        if "Alexandre Rubicondo" in client_name or ("AR-Project" in client_name and "L'intelligence créative" in client_name):
            editor_licenses.append(lic)
        # Identifier les licences de démo
        elif any(kw in client_name for kw in ["Jean Dupont", "Freelance", "Test", "Demo", "ACME"]) and "DEMO" in lic.get('notes', ''):
            demo_licenses.append(lic)
        # Licences clients normales
        else:
            client_licenses.append(lic)
    
    # === AFFICHER LICENCE ÉDITEUR ===
    if editor_licenses:
        print("\n" + "=" * 70)
        print("🏢 LICENCE ÉDITEUR (PROPRIÉTAIRE UNIVERSAL)")
        print("=" * 70)
        for lic in editor_licenses:
            print(f"\n  Clé de licence : {lic['license_key']}")
            print(f"  Propriétaire   : {lic['client_name']}")
            print(f"  Appareils      : {lic['devices_used']}/{lic['max_devices']} utilisé(s)")
            print(f"  Créée le       : {datetime.fromisoformat(lic['created_at']).strftime('%d/%m/%Y %H:%M')}")
            print(f"  Expiration     : Jamais (illimitée)")
            print(f"  Type           : MASTER / DÉVELOPPEUR")
            
            if lic['notes']:
                print(f"  Notes          : {lic['notes']}")
            
            print("\n  ⚠ LICENCE RÉSERVÉE - Ne jamais distribuer aux clients")
        print("=" * 70)
    
    # === AFFICHER LICENCES CLIENTS ===
    if client_licenses:
        print(f"\n👥 LICENCES CLIENTS ({len(client_licenses)})")
        print("-" * 70 + "\n")
        
        for idx, lic in enumerate(client_licenses, 1):
            print(f"[{idx}] {lic['license_key']}")
            print(f"    Client      : {lic['client_name']}")
            print(f"    Ordinateurs : {lic['devices_used']}/{lic['max_devices']} utilisé(s)")
            print(f"    Créée le    : {datetime.fromisoformat(lic['created_at']).strftime('%d/%m/%Y')}")
            
            if lic['expires_at']:
                expire_date = datetime.fromisoformat(lic['expires_at'])
                days_left = (expire_date - datetime.now()).days
                if days_left < 0:
                    print(f"    Statut      : EXPIRÉE depuis {abs(days_left)} jour(s)")
                elif days_left < 30:
                    print(f"    Statut      : Expire dans {days_left} jour(s)")
                else:
                    print(f"    Statut      : Active (expire le {expire_date.strftime('%d/%m/%Y')})")
            else:
                print(f"    Statut      : Active (illimitée)")
            
            if lic['notes']:
                print(f"    Notes       : {lic['notes']}")
            
            print()
    
    # === AFFICHER LICENCES DÉMO ===
    if demo_licenses:
        print("🧪 LICENCES DE DÉMONSTRATION")
        print("-" * 70 + "\n")
        
        for lic in demo_licenses:
            print(f"  • {lic['client_name']}")
            print(f"    Clé: {lic['license_key'][:20]}...")
            print(f"    Appareils: {lic['devices_used']}/{lic['max_devices']}")
            print()
    
    # === RÉSUMÉ ===
    print("=" * 70)
    print(f"Total: {len(licenses)} licence(s) | Éditeur: {len(editor_licenses)} | Clients: {len(client_licenses)} | Démo: {len(demo_licenses)}")
    print("=" * 70)


def view_license_details():
    """Affiche les détails d'une licence"""
    print("\n" + "=" * 70)
    print("DÉTAILS LICENCE")
    print("=" * 70)
    
    license_key = input("\nClé de licence (ou numéro dans la liste) : ").strip()
    
    licenses = list_all_licenses()
    
    # Chercher par clé ou par index
    license_data = None
    if license_key.isdigit():
        idx = int(license_key) - 1
        if 0 <= idx < len(licenses):
            license_data = licenses[idx]
    else:
        license_data = next((lic for lic in licenses if lic['license_key'] == license_key), None)
    
    if not license_data:
        print("\n[ERROR] Licence introuvable")
        return
    
    # Afficher détails
    print("\n" + "-" * 70)
    print(f"Clé            : {license_data['license_key']}")
    print(f"Client         : {license_data['client_name']}")
    print(f"Max ordinateurs: {license_data['max_devices']}")
    print(f"Utilisés       : {license_data['devices_used']}/{license_data['max_devices']}")
    print(f"Créée le       : {datetime.fromisoformat(license_data['created_at']).strftime('%d/%m/%Y %H:%M')}")
    
    if license_data['expires_at']:
        expire_date = datetime.fromisoformat(license_data['expires_at'])
        print(f"Expire le      : {expire_date.strftime('%d/%m/%Y')}")
    else:
        print(f"Expire le      : Jamais (illimitée)")
    
    if license_data['notes']:
        print(f"Notes          : {license_data['notes']}")
    
    # Liste des ordinateurs
    if license_data['devices']:
        print(f"\nOrdinateurs activés ({len(license_data['devices'])}):")
        print("-" * 70)
        
        for idx, device in enumerate(license_data['devices'], 1):
            activated = datetime.fromisoformat(device['activated_at'])
            last_seen = datetime.fromisoformat(device['last_seen'])
            
            print(f"\n  [{idx}] {device['hostname']}")
            print(f"      Plateforme  : {device['platform']}")
            print(f"      Activé le   : {activated.strftime('%d/%m/%Y %H:%M')}")
            print(f"      Vu le       : {last_seen.strftime('%d/%m/%Y %H:%M')}")
    else:
        print("\n[INFO] Aucun ordinateur activé pour cette licence")
    
    print("-" * 70)

def revoke_device_interactive():
    """Révoque un ordinateur d'une licence"""
    print("\n" + "=" * 70)
    print("RÉVOQUER UN ORDINATEUR")
    print("=" * 70)
    
    license_key = input("\nClé de licence : ").strip()
    
    licenses = list_all_licenses()
    license_data = next((lic for lic in licenses if lic['license_key'] == license_key), None)
    
    if not license_data:
        print("\n[ERROR] Licence introuvable")
        return
    
    if not license_data['devices']:
        print("\n[INFO] Aucun ordinateur activé pour cette licence")
        return
    
    # Afficher liste des devices
    print(f"\nOrdinateurs activés ({len(license_data['devices'])}):")
    for idx, device in enumerate(license_data['devices'], 1):
        print(f"  [{idx}] {device['hostname']} ({device['platform']})")
    
    device_idx = input("\nNuméro de l'ordinateur à révoquer (0 = annuler) : ").strip()
    
    try:
        idx = int(device_idx) - 1
        if idx == -1:
            print("[INFO] Opération annulée")
            return
        
        if 0 <= idx < len(license_data['devices']):
            device = license_data['devices'][idx]
            
            # Confirmation
            confirm = input(f"\nConfirmer la révocation de '{device['hostname']}' ? (O/N) : ").strip().upper()
            
            if confirm in ['O', 'Y', 'OUI', 'YES']:
                # Récupérer machine_id depuis le device (pas exposé dans l'API publique)
                # On va recharger la licence complète
                from core.license_manager import load_license_store
                store = load_license_store()
                full_license = store.licenses.get(license_key)
                
                if full_license:
                    machine_id = full_license.devices[idx].machine_id
                    
                    if revoke_device(license_key, machine_id):
                        print(f"\n[SUCCESS] Ordinateur '{device['hostname']}' révoqué avec succès")
                        print(f"[INFO] La licence peut maintenant être activée sur un autre ordinateur")
                    else:
                        print("\n[ERROR] Échec de la révocation")
                else:
                    print("\n[ERROR] Licence introuvable")
            else:
                print("[INFO] Révocation annulée")
        else:
            print("[ERROR] Numéro invalide")
    except ValueError:
        print("[ERROR] Numéro invalide")

def show_storage_info():
    """Affiche les infos sur le fichier de stockage"""
    print("\n" + "=" * 70)
    print("INFORMATIONS STOCKAGE")
    print("=" * 70)
    
    print(f"\nFichier de stockage : {STORAGE_FILE}")
    
    if STORAGE_FILE.exists():
        size = STORAGE_FILE.stat().st_size
        modified = datetime.fromtimestamp(STORAGE_FILE.stat().st_mtime)
        
        print(f"Taille              : {size} bytes")
        print(f"Dernière modification: {modified.strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"Statut              : Chiffré (AES-256 ou XOR)")
        
        licenses = list_all_licenses()
        total_devices = sum(lic['devices_used'] for lic in licenses)
        
        print(f"\nStatistiques:")
        print(f"  Licences créées   : {len(licenses)}")
        print(f"  Ordinateurs actifs: {total_devices}")
    else:
        print(f"Statut              : Fichier non créé (aucune licence)")
    
    print("-" * 70)

# ═══════════════════════════════════════════════════════════════════════════
# GESTION STATUTS - PHASE P7.6
# ═══════════════════════════════════════════════════════════════════════════

def suspend_license_interactive():
    """Interface interactive pour suspendre une licence"""
    print("\n" + "=" * 70)
    print("SUSPENDRE UNE LICENCE (Facture impayée / Problème temporaire)")
    print("=" * 70)
    
    license_key = input("\nClé de licence : ").strip().upper()
    if not license_key:
        print("[INFO] Annulé")
        return
    
    reason = input("Raison de la suspension (défaut: Facture impayée) : ").strip()
    if not reason:
        reason = "Facture impayée"
    
    print(f"\n[ATTENTION] Suspendre la licence {license_key}?")
    print(f"[INFO] Universal ne démarrera plus sur les machines activées")
    print(f"[INFO] Raison: {reason}")
    confirm = input("[CONFIRMER] (o/N) : ").strip().lower()
    
    if confirm == 'o':
        success, message = suspend_license(license_key, reason)
        if success:
            print(f"\n[SUCCESS] {message}")
        else:
            print(f"\n[ERROR] {message}")
    else:
        print("[INFO] Annulé")

def block_license_interactive():
    """Interface interactive pour bloquer une licence"""
    print("\n" + "=" * 70)
    print("BLOQUER UNE LICENCE (Fraude / Abus / Violation CGU)")
    print("=" * 70)
    
    license_key = input("\nClé de licence : ").strip().upper()
    if not license_key:
        print("[INFO] Annulé")
        return
    
    reason = input("Raison du blocage (défaut: Fraude détectée) : ").strip()
    if not reason:
        reason = "Fraude détectée"
    
    print(f"\n[ATTENTION] Bloquer la licence {license_key}?")
    print(f"[INFO] Universal ne démarrera plus sur les machines activées")
    print(f"[INFO] Raison: {reason}")
    confirm = input("[CONFIRMER] (o/N) : ").strip().lower()
    
    if confirm == 'o':
        success, message = block_license(license_key, reason)
        if success:
            print(f"\n[SUCCESS] {message}")
        else:
            print(f"\n[ERROR] {message}")
    else:
        print("[INFO] Annulé")

def reactivate_license_interactive():
    """Interface interactive pour réactiver une licence"""
    print("\n" + "=" * 70)
    print("RÉACTIVER UNE LICENCE (Paiement reçu / Problème résolu)")
    print("=" * 70)
    
    license_key = input("\nClé de licence : ").strip().upper()
    if not license_key:
        print("[INFO] Annulé")
        return
    
    # Afficher statut actuel
    status_info = get_license_status(license_key)
    if not status_info:
        print(f"[ERROR] Licence {license_key} introuvable")
        return
    
    print(f"\n[INFO] Statut actuel: {status_info['status'].upper()}")
    if status_info['status_reason']:
        print(f"[INFO] Raison: {status_info['status_reason']}")
    
    if status_info['status'] == LicenseStatus.ACTIVE.value:
        print(f"[WARNING] Cette licence est déjà ACTIVE")
        return
    
    note = input("\nNote de réactivation (défaut: Compte régularisé) : ").strip()
    if not note:
        note = "Compte régularisé"
    
    confirm = input(f"\n[CONFIRMER] Réactiver {license_key}? (o/N) : ").strip().lower()
    
    if confirm == 'o':
        success, message = reactivate_license(license_key, note)
        if success:
            print(f"\n[SUCCESS] {message}")
            print(f"[INFO] Universal redeviendra fonctionnel pour ce client")
        else:
            print(f"\n[ERROR] {message}")
    else:
        print("[INFO] Annulé")

def delete_license_interactive():
    """
    Interface interactive pour supprimer définitivement une licence.
    
    PROTECTION SPÉCIALE: Empêche la suppression de la licence ÉDITEUR (Alexandre Rubicondo / AR-Project).
    """
    print("\n" + "=" * 70)
    print("SUPPRIMER DÉFINITIVEMENT UNE LICENCE (Compte client fermé)")
    print("=" * 70)
    print("[WARNING] ⚠️  OPÉRATION IRRÉVERSIBLE")
    print("=" * 70)
    
    license_key = input("\nClé de licence : ").strip().upper()
    if not license_key:
        print("[INFO] Annulé")
        return
    
    # Afficher info licence
    status_info = get_license_status(license_key)
    if not status_info:
        print(f"[ERROR] Licence {license_key} introuvable")
        return
    
    # === PROTECTION LICENCE ÉDITEUR ===
    client_name = status_info['client_name']
    is_editor = "Alexandre Rubicondo" in client_name or ("AR-Project" in client_name and "L'intelligence créative" in client_name)
    
    if is_editor:
        print("\n" + "=" * 70)
        print("🏢 LICENCE ÉDITEUR DÉTECTÉE - SUPPRESSION IMPOSSIBLE")
        print("=" * 70)
        print(f"Client : {client_name}")
        print(f"Type   : MASTER / DÉVELOPPEUR")
        print("\n[ERROR] ⛔ Cette licence est la LICENCE PROPRIÉTAIRE d'Universal.")
        print("[ERROR] ⛔ Elle ne peut PAS être supprimée.")
        print("\n[INFO] Si vous devez modifier cette licence, utilisez:")
        print("  • Option 10 (Modifier une licence)")
        print("  • Ou modifiez directement le script init_editor_license.py")
        print("=" * 70)
        input("\n[Appuyez sur Entrée pour continuer]")
        return
    
    # === SUPPRESSION NORMALE (licences clients) ===
    print(f"\n[INFO] Client: {status_info['client_name']}")
    print(f"[INFO] Ordinateurs activés: {status_info['devices_count']}/{status_info['max_devices']}")
    print(f"[INFO] Statut actuel: {status_info['status'].upper()}")
    
    reason = input("\nRaison de la suppression (défaut: Compte supprimé) : ").strip()
    if not reason:
        reason = "Compte supprimé"
    
    print(f"\n[ATTENTION] ⚠️  SUPPRIMER DÉFINITIVEMENT {license_key}?")
    print(f"[WARNING] Universal ne pourra PLUS JAMAIS démarrer avec cette licence")
    print(f"[WARNING] Opération IRRÉVERSIBLE")
    confirm1 = input("[CONFIRMER 1/2] Êtes-vous SÛR? (o/N) : ").strip().lower()
    
    if confirm1 != 'o':
        print("[INFO] Annulé")
        return
    
    confirm2 = input("[CONFIRMER 2/2] Tapez 'DELETE' pour confirmer : ").strip()
    
    if confirm2 == 'DELETE':
        success, message = delete_license(license_key, reason)
        if success:
            print(f"\n[SUCCESS] {message}")
            print(f"[INFO] La licence est marquée DELETED dans le système")
        else:
            print(f"\n[ERROR] {message}")
    else:
        print("[INFO] Annulé")

def check_license_status_interactive():
    """Interface interactive pour vérifier le statut d'une licence"""
    print("\n" + "=" * 70)
    print("VÉRIFIER STATUT D'UNE LICENCE")
    print("=" * 70)
    
    license_key = input("\nClé de licence : ").strip().upper()
    if not license_key:
        print("[INFO] Annulé")
        return
    
    status_info = get_license_status(license_key)
    if not status_info:
        print(f"\n[ERROR] Licence {license_key} introuvable")
        return
    
    print(f"\n" + "-" * 70)
    print(f"STATUT LICENCE: {license_key}")
    print("-" * 70)
    
    status = status_info['status']
    
    # Couleur selon statut
    if status == LicenseStatus.ACTIVE.value:
        status_display = "✓ ACTIVE"
    elif status == LicenseStatus.SUSPENDED.value:
        status_display = "⚠ SUSPENDUE"
    elif status == LicenseStatus.BLOCKED.value:
        status_display = "✗ BLOQUÉE"
    elif status == LicenseStatus.DELETED.value:
        status_display = "💀 SUPPRIMÉE"
    else:
        status_display = status.upper()
    
    print(f"Statut         : {status_display}")
    print(f"Client         : {status_info['client_name']}")
    print(f"Ordinateurs    : {status_info['devices_count']}/{status_info['max_devices']}")
    
    if status_info['status_reason']:
        print(f"Raison         : {status_info['status_reason']}")
    
    if status_info['status_changed_at']:
        changed_date = datetime.fromisoformat(status_info['status_changed_at'])
        print(f"Modifié le     : {changed_date.strftime('%d/%m/%Y %H:%M')}")
    
    print("-" * 70)
    
    # Recommandations
    if status == LicenseStatus.SUSPENDED.value:
        print("\n[ACTION] Pour réactiver → [8] Réactiver une licence")
    elif status == LicenseStatus.BLOCKED.value:
        print("\n[ACTION] Pour réactiver → [8] Réactiver une licence")
    elif status == LicenseStatus.DELETED.value:
        print("\n[INFO] Licence SUPPRIMÉE - Impossible de réactiver")

# ═══════════════════════════════════════════════════════════════════════════
# SUIVI CLIENT / PAIEMENT - PHASE P8.2
# ═══════════════════════════════════════════════════════════════════════════

def print_billing_menu():
    """Affiche le menu de gestion facturation"""
    print("\n" + "=" * 70)
    print("SUIVI CLIENT / PAIEMENT")
    print("=" * 70)
    print("\n[1] Voir toutes les licences avec statut paiement")
    print("[2] Voir clients 'pending' (en attente de paiement)")
    print("[3] Voir clients 'late' (retard de paiement)")
    print("[4] Mettre à jour statut paiement et plan")
    print("[5] Mettre à jour date d'échéance")
    print("\n[0] Retour au menu principal")
    print("-" * 70)


def view_all_billing():
    """Affiche toutes les licences avec leur statut de paiement"""
    print("\n" + "=" * 70)
    print("TOUTES LES LICENCES - STATUT PAIEMENT")
    print("=" * 70)
    
    licenses = list_licenses_by_billing_status()
    
    if not licenses:
        print("\n[INFO] Aucune licence créée")
        return
    
    print(f"\n{len(licenses)} licence(s) trouvée(s):\n")
    
    for idx, lic in enumerate(licenses, 1):
        # Icône selon statut paiement
        if lic['billing_status'] == 'paid':
            status_icon = "✓"
        elif lic['billing_status'] == 'pending':
            status_icon = "⏳"
        elif lic['billing_status'] == 'late':
            status_icon = "⚠"
        elif lic['billing_status'] == 'trial':
            status_icon = "🔓"
        elif lic['billing_status'] == 'canceled':
            status_icon = "✗"
        else:
            status_icon = "?"
        
        print(f"[{idx}] {lic['client_name']}")
        print(f"    Clé            : {lic['license_key']}")
        print(f"    Statut paiement: {status_icon} {lic['billing_status'].upper()}")
        
        if lic['billing_plan']:
            print(f"    Plan           : {lic['billing_plan']}")
        
        if lic['next_due_date']:
            try:
                due_date = datetime.fromisoformat(lic['next_due_date'])
                days_until = (due_date - datetime.now()).days
                
                if days_until < 0:
                    print(f"    Échéance       : {due_date.strftime('%d/%m/%Y')} (⚠ DÉPASSÉE de {abs(days_until)} jours)")
                elif days_until <= 7:
                    print(f"    Échéance       : {due_date.strftime('%d/%m/%Y')} (⚠ Dans {days_until} jours)")
                else:
                    print(f"    Échéance       : {due_date.strftime('%d/%m/%Y')} (Dans {days_until} jours)")
            except:
                print(f"    Échéance       : {lic['next_due_date']}")
        
        if lic['billing_notes']:
            print(f"    Notes          : {lic['billing_notes']}")
        
        print(f"    Licence        : {lic['license_status']}")
        print(f"    Appareils      : {lic['devices_count']}/{lic['max_devices']}")
        print()


def view_pending_clients():
    """Affiche les clients en attente de paiement"""
    print("\n" + "=" * 70)
    print("CLIENTS EN ATTENTE DE PAIEMENT (PENDING)")
    print("=" * 70)
    
    licenses = list_licenses_by_billing_status('pending')
    
    if not licenses:
        print("\n✓ Aucun client en attente de paiement")
        return
    
    print(f"\n⚠ {len(licenses)} client(s) en attente:\n")
    
    for idx, lic in enumerate(licenses, 1):
        print(f"[{idx}] {lic['client_name']}")
        print(f"    Clé      : {lic['license_key']}")
        
        if lic['billing_plan']:
            print(f"    Plan     : {lic['billing_plan']}")
        
        if lic['next_due_date']:
            try:
                due_date = datetime.fromisoformat(lic['next_due_date'])
                print(f"    Échéance : {due_date.strftime('%d/%m/%Y')}")
            except:
                print(f"    Échéance : {lic['next_due_date']}")
        
        if lic['billing_notes']:
            print(f"    Notes    : {lic['billing_notes']}")
        
        print()


def view_late_clients():
    """Affiche les clients en retard de paiement"""
    print("\n" + "=" * 70)
    print("CLIENTS EN RETARD DE PAIEMENT (LATE)")
    print("=" * 70)
    
    licenses = list_licenses_by_billing_status('late')
    
    if not licenses:
        print("\n✓ Aucun client en retard de paiement")
        return
    
    print(f"\n⚠ {len(licenses)} client(s) en retard:\n")
    
    for idx, lic in enumerate(licenses, 1):
        print(f"[{idx}] {lic['client_name']}")
        print(f"    Clé      : {lic['license_key']}")
        
        if lic['billing_plan']:
            print(f"    Plan     : {lic['billing_plan']}")
        
        if lic['next_due_date']:
            try:
                due_date = datetime.fromisoformat(lic['next_due_date'])
                days_late = (datetime.now() - due_date).days
                print(f"    Échéance : {due_date.strftime('%d/%m/%Y')} (⚠ RETARD de {days_late} jours)")
            except:
                print(f"    Échéance : {lic['next_due_date']}")
        
        if lic['billing_notes']:
            print(f"    Notes    : {lic['billing_notes']}")
        
        print()


def update_billing_interactive():
    """Met à jour le statut de paiement et le plan d'un client"""
    print("\n" + "=" * 70)
    print("METTRE À JOUR STATUT PAIEMENT & PLAN")
    print("=" * 70)
    
    # Recherche licence
    search = input("\nNom du client ou clé de licence : ").strip()
    
    if not search:
        print("[INFO] Annulé")
        return
    
    # Chercher par nom d'abord
    license_key = find_license_by_client_name(search)
    
    # Si pas trouvé par nom, utiliser comme clé
    if not license_key:
        license_key = search.upper()
    
    # Récupérer infos actuelles
    billing_info = get_billing_info(license_key)
    
    if not billing_info:
        print(f"\n[ERROR] Licence introuvable: {search}")
        return
    
    # Afficher infos actuelles
    print(f"\n" + "-" * 70)
    print(f"Client         : {billing_info['client_name']}")
    print(f"Clé            : {billing_info['license_key']}")
    print(f"Statut paiement: {billing_info['billing_status'].upper()}")
    print(f"Plan actuel    : {billing_info['billing_plan'] or '(non défini)'}")
    print(f"Échéance       : {billing_info['next_due_date'] or '(non définie)'}")
    print(f"Notes          : {billing_info['billing_notes'] or '(aucune)'}")
    print("-" * 70)
    
    # Nouveau statut
    print("\nStatuts disponibles:")
    print("  [1] paid     - Payé (à jour)")
    print("  [2] pending  - En attente de paiement")
    print("  [3] late     - Retard de paiement")
    print("  [4] trial    - Période d'essai")
    print("  [5] canceled - Abonnement annulé")
    
    status_choice = input("\nNouveau statut [1-5] (vide = pas de changement) : ").strip()
    
    status_map = {'1': 'paid', '2': 'pending', '3': 'late', '4': 'trial', '5': 'canceled'}
    new_status = status_map.get(status_choice) if status_choice else billing_info['billing_status']
    
    # Nouveau plan
    new_plan = input(f"Nouveau plan [ex: Mensuel 149€, Annuel 2200€] (vide = pas de changement) : ").strip()
    if not new_plan:
        new_plan = billing_info['billing_plan']
    
    # Notes
    new_notes = input(f"Notes internes (vide = pas de changement) : ").strip()
    if not new_notes:
        new_notes = billing_info['billing_notes']
    
    # Confirmation
    print(f"\n" + "=" * 70)
    print("RÉSUMÉ DES MODIFICATIONS:")
    print(f"  Client        : {billing_info['client_name']}")
    print(f"  Nouveau statut: {new_status.upper()}")
    print(f"  Nouveau plan  : {new_plan or '(aucun)'}")
    print(f"  Notes         : {new_notes or '(aucune)'}")
    print("=" * 70)
    
    confirm = input("\nConfirmer les modifications ? (o/N) : ").strip().lower()
    
    if confirm == 'o':
        success, message = update_billing_status(
            license_key=license_key,
            billing_status=new_status,
            billing_plan=new_plan,
            billing_notes=new_notes
        )
        
        if success:
            print(f"\n[SUCCESS] {message}")
        else:
            print(f"\n[ERROR] {message}")
    else:
        print("[INFO] Modifications annulées")


def update_due_date_interactive():
    """Met à jour la date d'échéance d'un client"""
    print("\n" + "=" * 70)
    print("METTRE À JOUR DATE D'ÉCHÉANCE")
    print("=" * 70)
    
    # Recherche licence
    search = input("\nNom du client ou clé de licence : ").strip()
    
    if not search:
        print("[INFO] Annulé")
        return
    
    # Chercher par nom d'abord
    license_key = find_license_by_client_name(search)
    
    # Si pas trouvé par nom, utiliser comme clé
    if not license_key:
        license_key = search.upper()
    
    # Récupérer infos actuelles
    billing_info = get_billing_info(license_key)
    
    if not billing_info:
        print(f"\n[ERROR] Licence introuvable: {search}")
        return
    
    # Afficher infos actuelles
    print(f"\n" + "-" * 70)
    print(f"Client      : {billing_info['client_name']}")
    print(f"Clé         : {billing_info['license_key']}")
    print(f"Plan        : {billing_info['billing_plan'] or '(non défini)'}")
    print(f"Échéance    : {billing_info['next_due_date'] or '(non définie)'}")
    print("-" * 70)
    
    # Nouvelle date
    print("\nFormat de date: AAAA-MM-JJ (ex: 2025-12-31)")
    print("Ou laissez vide pour retirer la date d'échéance")
    
    new_date = input("\nNouvelle date d'échéance : ").strip()
    
    # Validation de la date si fournie
    if new_date:
        try:
            # Vérifier format ISO
            datetime.fromisoformat(new_date)
        except:
            print("\n[ERROR] Format de date invalide. Utilisez AAAA-MM-JJ")
            return
    
    # Confirmation
    print(f"\n" + "=" * 70)
    print("RÉSUMÉ DES MODIFICATIONS:")
    print(f"  Client         : {billing_info['client_name']}")
    print(f"  Échéance actuelle: {billing_info['next_due_date'] or '(aucune)'}")
    print(f"  Nouvelle échéance: {new_date or '(aucune)'}")
    print("=" * 70)
    
    confirm = input("\nConfirmer la modification ? (o/N) : ").strip().lower()
    
    if confirm == 'o':
        success, message = update_billing_status(
            license_key=license_key,
            billing_status=billing_info['billing_status'],  # Garder le statut actuel
            next_due_date=new_date
        )
        
        if success:
            print(f"\n[SUCCESS] Date d'échéance mise à jour")
        else:
            print(f"\n[ERROR] {message}")
    else:
        print("[INFO] Modification annulée")


def billing_management_menu():
    """Menu principal de gestion de la facturation"""
    while True:
        print_billing_menu()
        choice = input("\nVotre choix : ").strip()
        
        if choice == "1":
            view_all_billing()
        elif choice == "2":
            view_pending_clients()
        elif choice == "3":
            view_late_clients()
        elif choice == "4":
            update_billing_interactive()
        elif choice == "5":
            update_due_date_interactive()
        elif choice == "0":
            break
        else:
            print("\n[ERROR] Choix invalide")


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Point d'entrée principal"""
    print_header()
    
    while True:
        print_menu()
        choice = input("\nVotre choix : ").strip().upper()
        
        if choice == "1":
            create_license_interactive()
        elif choice == "2":
            list_licenses_interactive()
        elif choice == "3":
            view_license_details()
        elif choice == "4":
            revoke_device_interactive()
        elif choice == "5":
            show_storage_info()
        # Phase P7.6: Gestion statuts
        elif choice == "6":
            suspend_license_interactive()
        elif choice == "7":
            block_license_interactive()
        elif choice == "8":
            reactivate_license_interactive()
        elif choice == "9":
            delete_license_interactive()
        elif choice == "S":
            check_license_status_interactive()
        # Phase P8.2: Suivi client / paiement
        elif choice == "B":
            billing_management_menu()
        elif choice == "0":
            print("\n[INFO] Au revoir !")
            break
        else:
            print("\n[ERROR] Choix invalide")

if __name__ == "__main__":
    main()

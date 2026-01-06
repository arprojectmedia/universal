"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║              INITIALISATION LICENCE ÉDITEUR - UNIVERSAL                    ║
║                  Alexandre Rubicondo / AR-Project                          ║
║                                                                            ║
║  Crée la licence MASTER pour le propriétaire d'Universal                  ║
║  Cette licence est utilisée en mode développeur                           ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
from pathlib import Path
from datetime import datetime

# Import du gestionnaire de licences
sys.path.insert(0, str(Path(__file__).parent))
from core.license_manager import (
    generate_license,
    add_license_to_store,
    list_all_licenses,
    LicenseStore,
    STORAGE_FILE
)

def create_editor_license():
    """
    Crée la licence MASTER pour Alexandre Rubicondo / AR-Project.
    
    Cette licence est destinée:
    - Au développeur/propriétaire d'Universal
    - À être utilisée en mode développeur (UNIVERSAL_DEV_MODE=1)
    - À ne JAMAIS être distribuée aux clients
    """
    print("\n" + "=" * 70)
    print("CRÉATION LICENCE ÉDITEUR - AR-PROJECT")
    print("=" * 70 + "\n")
    
    # === CONFIGURATION LICENCE ÉDITEUR ===
    EDITOR_CONFIG = {
        "client_name": "Alexandre Rubicondo – AR-Project – L'intelligence créative",
        "max_devices": 3,
        "notes": "LICENCE MASTER - Éditeur Universal / Mode développeur uniquement / NE PAS DISTRIBUER",
        "expires_days": None  # Illimitée
    }
    
    print("Configuration de la licence MASTER:")
    print(f"  Propriétaire : {EDITOR_CONFIG['client_name']}")
    print(f"  Max appareils: {EDITOR_CONFIG['max_devices']}")
    print(f"  Expiration   : Illimitée")
    print(f"  Type         : ÉDITEUR / DÉVELOPPEUR")
    print()
    
    # Vérifier si une licence existe déjà
    existing_licenses = list_all_licenses()
    
    # Chercher une licence Alexandre Rubicondo existante
    existing_editor = None
    for lic in existing_licenses:
        if "Alexandre Rubicondo" in lic['client_name'] or "AR-Project" in lic['client_name']:
            existing_editor = lic
            break
    
    if existing_editor:
        print(f"⚠ Une licence éditeur existe déjà:")
        print(f"   Clé    : {existing_editor['license_key']}")
        print(f"   Client : {existing_editor['client_name']}")
        print(f"   Créée  : {existing_editor['created_at']}")
        print()
        
        choice = input("Voulez-vous la remplacer ? [o/N] : ").strip().lower()
        if choice != "o":
            print("\n[INFO] Opération annulée - licence existante conservée")
            return existing_editor['license_key']
    
    # Générer la nouvelle licence
    print("[INFO] Génération de la licence MASTER...")
    editor_license = generate_license(
        client_name=EDITOR_CONFIG['client_name'],
        max_devices=EDITOR_CONFIG['max_devices'],
        notes=EDITOR_CONFIG['notes'],
        expires_days=EDITOR_CONFIG['expires_days']
    )
    
    # Sauvegarder
    print("[INFO] Enregistrement de la licence...")
    if add_license_to_store(editor_license):
        print("\n" + "=" * 70)
        print("✓ LICENCE ÉDITEUR CRÉÉE AVEC SUCCÈS")
        print("=" * 70)
        print(f"\nClé de licence : {editor_license.license_key}")
        print(f"Propriétaire   : {editor_license.client_name}")
        print(f"Max appareils  : {editor_license.max_devices}")
        print(f"Créée le       : {datetime.fromisoformat(editor_license.created_at).strftime('%d/%m/%Y %H:%M')}")
        print(f"Expiration     : Jamais (illimitée)")
        print()
        print("=" * 70)
        print("⚠ IMPORTANT - LICENCE RÉSERVÉE")
        print("=" * 70)
        print("Cette licence est exclusivement réservée à:")
        print("  • Alexandre Rubicondo (propriétaire d'Universal)")
        print("  • Mode développeur (UNIVERSAL_DEV_MODE=1)")
        print("  • Machines de développement/test uniquement")
        print()
        print("NE JAMAIS distribuer cette clé aux clients.")
        print("Pour les clients, utilisez l'admin licence (license_admin.py)")
        print("=" * 70 + "\n")
        
        # Enregistrer la clé dans un fichier .env.editor pour référence
        env_editor_file = Path(__file__).parent / ".env.editor"
        with open(env_editor_file, 'w', encoding='utf-8') as f:
            f.write(f"# LICENCE ÉDITEUR UNIVERSAL - AR-PROJECT\n")
            f.write(f"# Créée le {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            f.write(f"# NE PAS DISTRIBUER - DÉVELOPPEUR UNIQUEMENT\n\n")
            f.write(f"UNIVERSAL_EDITOR_LICENSE_KEY={editor_license.license_key}\n")
            f.write(f"UNIVERSAL_EDITOR_NAME=Alexandre Rubicondo\n")
            f.write(f"UNIVERSAL_EDITOR_COMPANY=AR-Project – L'intelligence créative\n")
            f.write(f"UNIVERSAL_DEV_MODE=1\n")
        
        print(f"[INFO] Clé sauvegardée dans {env_editor_file}")
        print("[INFO] Ajoutez UNIVERSAL_DEV_MODE=1 à vos variables d'environnement")
        
        return editor_license.license_key
    else:
        print("\n[ERROR] Échec de la sauvegarde de la licence")
        return None


def mark_demo_licenses():
    """
    Marque les licences de démonstration existantes.
    
    Identifie "Jean Dupont" et autres licences de test et les marque
    comme DEMO_ONLY dans les notes.
    """
    print("\n" + "=" * 70)
    print("IDENTIFICATION DES LICENCES DE DÉMONSTRATION")
    print("=" * 70 + "\n")
    
    licenses = list_all_licenses()
    demo_keywords = ["Jean Dupont", "Freelance", "Test", "Demo", "ACME"]
    
    demo_count = 0
    for lic in licenses:
        client_name = lic['client_name']
        
        # Vérifier si c'est une licence de démo
        is_demo = any(keyword.lower() in client_name.lower() for keyword in demo_keywords)
        
        # Ne pas marquer la licence Alexandre Rubicondo comme demo
        if "Alexandre Rubicondo" in client_name or "AR-Project" in client_name:
            is_demo = False
        
        if is_demo:
            print(f"✓ Licence DEMO identifiée: {client_name}")
            print(f"  Clé: {lic['license_key']}")
            demo_count += 1
    
    print(f"\n{demo_count} licence(s) de démonstration identifiée(s)")
    
    if demo_count > 0:
        print("\n[INFO] Ces licences sont marquées pour référence uniquement")
        print("[INFO] Elles peuvent être utilisées pour les tests")
    
    print("=" * 70 + "\n")


def display_license_summary():
    """
    Affiche un résumé de toutes les licences.
    """
    print("\n" + "=" * 70)
    print("RÉSUMÉ DES LICENCES UNIVERSAL")
    print("=" * 70 + "\n")
    
    licenses = list_all_licenses()
    
    if not licenses:
        print("[INFO] Aucune licence dans le système")
        return
    
    # Séparer éditeur et clients
    editor_licenses = []
    demo_licenses = []
    client_licenses = []
    
    for lic in licenses:
        client_name = lic['client_name']
        
        if "Alexandre Rubicondo" in client_name or "AR-Project" in client_name:
            editor_licenses.append(lic)
        elif any(kw in client_name for kw in ["Jean Dupont", "Freelance", "Test", "Demo", "ACME"]):
            demo_licenses.append(lic)
        else:
            client_licenses.append(lic)
    
    # Afficher licence éditeur
    if editor_licenses:
        print("🏢 LICENCE ÉDITEUR (AR-PROJECT)")
        print("-" * 70)
        for lic in editor_licenses:
            print(f"  Propriétaire : {lic['client_name']}")
            print(f"  Clé          : {lic['license_key']}")
            print(f"  Appareils    : {lic['devices_used']}/{lic['max_devices']}")
            print(f"  Statut       : {'Active (illimitée)' if not lic['expires_at'] else 'Active'}")
            print(f"  Type         : MASTER / DÉVELOPPEUR")
        print()
    
    # Afficher licences clients
    if client_licenses:
        print("👥 LICENCES CLIENTS")
        print("-" * 70)
        for idx, lic in enumerate(client_licenses, 1):
            print(f"[{idx}] {lic['client_name']}")
            print(f"    Clé      : {lic['license_key']}")
            print(f"    Appareils: {lic['devices_used']}/{lic['max_devices']}")
            if lic['expires_at']:
                exp_date = datetime.fromisoformat(lic['expires_at'])
                days_left = (exp_date - datetime.now()).days
                print(f"    Expire   : {exp_date.strftime('%d/%m/%Y')} ({days_left} jours)")
        print()
    
    # Afficher licences démo
    if demo_licenses:
        print("🧪 LICENCES DE DÉMONSTRATION")
        print("-" * 70)
        for lic in demo_licenses:
            print(f"  • {lic['client_name']} ({lic['license_key'][:16]}...)")
        print()
    
    print("=" * 70)
    print(f"Total: {len(licenses)} licence(s) - Éditeur: {len(editor_licenses)} | Clients: {len(client_licenses)} | Démo: {len(demo_licenses)}")
    print("=" * 70 + "\n")


def main():
    """Point d'entrée principal"""
    print("""
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║              CONFIGURATION LICENCE ÉDITEUR - UNIVERSAL                   ║
║                     Alexandre Rubicondo / AR-Project                     ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
""")
    
    print("Ce script va:")
    print("  1. Créer votre licence MASTER (éditeur/développeur)")
    print("  2. Identifier les licences de démonstration existantes")
    print("  3. Afficher un résumé de toutes les licences")
    print()
    
    choice = input("Continuer ? [O/n] : ").strip().lower()
    if choice == "n":
        print("\n[INFO] Opération annulée")
        return
    
    # Étape 1: Créer licence éditeur
    editor_key = create_editor_license()
    
    if not editor_key:
        print("\n[ERROR] Impossible de créer la licence éditeur")
        return
    
    # Étape 2: Marquer licences démo
    mark_demo_licenses()
    
    # Étape 3: Résumé
    display_license_summary()
    
    print("✓ Configuration terminée avec succès!")
    print()
    print("PROCHAINES ÉTAPES:")
    print("  1. Définissez UNIVERSAL_DEV_MODE=1 dans vos variables d'environnement")
    print("  2. Utilisez license_admin.py pour créer des licences clients")
    print("  3. Votre licence MASTER ne sera jamais distribuée aux clients")
    print()


if __name__ == "__main__":
    main()

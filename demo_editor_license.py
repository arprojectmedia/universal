#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Demo - Licence Éditeur AR-Project
================================

Ce script démontre la licence MASTER créée pour Alexandre Rubicondo.
Il simule l'affichage de la liste des licences via license_admin.py
pour montrer la distinction visuelle entre licences éditeur et clients.

Author: Alexandre Rubicondo / AR-Project
Date: 22/11/2025
"""

import sys
from pathlib import Path
from datetime import datetime

# Ajouter le répertoire courant au path
sys.path.insert(0, str(Path(__file__).parent))

from core.license_manager import list_all_licenses


def display_licenses_with_categories():
    """
    Affiche toutes les licences avec distinction ÉDITEUR vs CLIENTS vs DÉMO.
    Simule l'affichage de license_admin.py option 1.
    """
    print("\n" + "=" * 70)
    print("DÉMONSTRATION - NOUVELLE INTERFACE LICENCE ÉDITEUR")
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
        elif "DEMO" in lic.get('notes', ''):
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
                print(f"  Notes          : {lic['notes'][:80]}...")
            
            print("\n  ⚠ LICENCE RÉSERVÉE - Ne jamais distribuer aux clients")
            print("  ⚠ PROTÉGÉE - Impossible à supprimer via l'admin")
        print("=" * 70)
    
    # === AFFICHER LICENCES CLIENTS (Top 5) ===
    if client_licenses:
        print(f"\n👥 LICENCES CLIENTS ({len(client_licenses)})")
        print("-" * 70 + "\n")
        
        # Afficher les 5 premières seulement pour la démo
        for idx, lic in enumerate(client_licenses[:5], 1):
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
            
            print()
        
        if len(client_licenses) > 5:
            print(f"    ... et {len(client_licenses) - 5} autre(s) licence(s) client\n")
    
    # === AFFICHER LICENCES DÉMO (Top 5) ===
    if demo_licenses:
        print("🧪 LICENCES DE DÉMONSTRATION")
        print("-" * 70 + "\n")
        
        for lic in demo_licenses[:5]:
            print(f"  • {lic['client_name']}")
            print(f"    Clé: {lic['license_key'][:20]}...")
            print(f"    Appareils: {lic['devices_used']}/{lic['max_devices']}")
            print()
        
        if len(demo_licenses) > 5:
            print(f"    ... et {len(demo_licenses) - 5} autre(s) licence(s) démo\n")
    
    # === RÉSUMÉ ===
    print("=" * 70)
    print(f"Total: {len(licenses)} licence(s) | Éditeur: {len(editor_licenses)} | Clients: {len(client_licenses)} | Démo: {len(demo_licenses)}")
    print("=" * 70)


def demo_editor_license_protection():
    """
    Démontre la protection de la licence éditeur contre la suppression.
    """
    print("\n\n" + "=" * 70)
    print("DÉMONSTRATION - PROTECTION LICENCE ÉDITEUR")
    print("=" * 70)
    
    licenses = list_all_licenses()
    editor_license = None
    
    for lic in licenses:
        client_name = lic['client_name']
        if "Alexandre Rubicondo" in client_name or ("AR-Project" in client_name and "L'intelligence créative" in client_name):
            editor_license = lic
            break
    
    if not editor_license:
        print("\n[ERROR] Licence éditeur introuvable")
        return
    
    print("\n[INFO] Si vous tentez de supprimer la licence éditeur via license_admin.py:")
    print(f"\n  • Clé: {editor_license['license_key']}")
    print(f"  • Client: {editor_license['client_name']}")
    
    print("\n" + "=" * 70)
    print("🏢 LICENCE ÉDITEUR DÉTECTÉE - SUPPRESSION IMPOSSIBLE")
    print("=" * 70)
    print(f"Client : {editor_license['client_name']}")
    print(f"Type   : MASTER / DÉVELOPPEUR")
    print("\n[ERROR] ⛔ Cette licence est la LICENCE PROPRIÉTAIRE d'Universal.")
    print("[ERROR] ⛔ Elle ne peut PAS être supprimée.")
    print("\n[INFO] Si vous devez modifier cette licence, utilisez:")
    print("  • Option 10 (Modifier une licence)")
    print("  • Ou modifiez directement le script init_editor_license.py")
    print("=" * 70)


def demo_dev_mode_info():
    """
    Affiche les informations sur le mode développeur.
    """
    print("\n\n" + "=" * 70)
    print("UTILISATION DU MODE DÉVELOPPEUR")
    print("=" * 70)
    
    print("\n[INFO] Fichier créé: .env.editor")
    print("[INFO] Contenu:")
    
    env_file = Path(__file__).parent / ".env.editor"
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
        print("\n" + "-" * 70)
        print(content)
        print("-" * 70)
    
    print("\n[INFO] Pour activer le mode développeur sur votre machine:")
    print("\n  Option 1 - PowerShell (Session):")
    print("    $env:UNIVERSAL_DEV_MODE = \"1\"")
    
    print("\n  Option 2 - PowerShell (Permanent):")
    print("    [Environment]::SetEnvironmentVariable(")
    print("        'UNIVERSAL_DEV_MODE', '1', 'User')")
    
    print("\n  Option 3 - Système Windows:")
    print("    1. Panneau de configuration > Système")
    print("    2. Paramètres système avancés")
    print("    3. Variables d'environnement")
    print("    4. Nouvelle variable utilisateur:")
    print("       Nom   : UNIVERSAL_DEV_MODE")
    print("       Valeur: 1")
    
    print("\n[INFO] Avec le mode développeur:")
    print("  • Licence vérifiée mais bypass si nécessaire")
    print("  • Outils debug activés")
    print("  • Logs plus détaillés")
    print("  • Réservé à Alexandre Rubicondo uniquement")


if __name__ == "__main__":
    print("\n")
    print("╔══════════════════════════════════════════════════════════════════════════╗")
    print("║                                                                          ║")
    print("║              DÉMONSTRATION LICENCE ÉDITEUR - AR-PROJECT                  ║")
    print("║                     Configuration du 22/11/2025                          ║")
    print("║                                                                          ║")
    print("╚══════════════════════════════════════════════════════════════════════════╝")
    
    # 1. Afficher les licences avec catégorisation
    display_licenses_with_categories()
    
    # 2. Démontrer la protection contre suppression
    demo_editor_license_protection()
    
    # 3. Informations sur le mode développeur
    demo_dev_mode_info()
    
    print("\n\n" + "=" * 70)
    print("✓ DÉMONSTRATION TERMINÉE")
    print("=" * 70)
    print("\n[INFO] Modifications effectuées:")
    print("  • license_admin.py: Ajout catégorisation et protection éditeur")
    print("  • init_editor_license.py: Script de configuration MASTER")
    print("  • licenses_store.json: Licence éditeur créée et stockée (cryptée)")
    print("  • .env.editor: Variable d'environnement dev mode")
    
    print("\n[INFO] La licence 'Jean Dupont - Freelance' est maintenant marquée DEMO")
    print("[INFO] Utilisez license_admin.py pour gérer les licences clients")
    print("\n")

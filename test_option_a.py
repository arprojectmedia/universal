#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test Option A - Mode LOCAL
Vérifie que le système auto-update fonctionne en mode local pur
"""

import sys
from pathlib import Path

# Ajouter le répertoire courant au path
sys.path.insert(0, str(Path(__file__).parent))

from core.update.auto_update import (
    get_server_version,
    get_current_version,
    check_for_update,
    UpdateStatus
)


def test_option_a_local():
    """Test complet du mode LOCAL (Option A)"""
    
    print("\n" + "=" * 70)
    print("TEST OPTION A - MODE LOCAL")
    print("=" * 70)
    
    # Test 1: Version locale
    print("\n[TEST 1] Lecture version locale (version.json)")
    current = get_current_version()
    print(f"  ✓ Version locale: {current['version']}")
    print(f"  ✓ Build: {current.get('build', 'N/A')}")
    print(f"  ✓ Phase: {current.get('phase', 'N/A')}")
    
    # Test 2: Version serveur (mode LOCAL)
    print("\n[TEST 2] Lecture version serveur (universal-update-server/server_version.json)")
    server = get_server_version()
    
    if server:
        print(f"  ✓ Version serveur: {server['version']}")
        print(f"  ✓ Fichier trouvé: universal-update-server/server_version.json")
        print(f"  ✓ Download URL: {server.get('download_url', 'N/A')}")
        print(f"  ✓ Signature URL: {server.get('signature_url', 'N/A')}")
    else:
        print("  ✗ ERREUR: Fichier server_version.json introuvable")
        print("  ⚠  Vérifiez que universal-update-server/server_version.json existe")
        return False
    
    # Test 3: Vérification mise à jour
    print("\n[TEST 3] Vérification mise à jour disponible")
    status, update_info = check_for_update(silent=True)
    
    print(f"  Status: {status.value}")
    
    if status == UpdateStatus.UPDATE_AVAILABLE:
        print(f"  ✓ Mise à jour disponible: {update_info['latest_version']}")
        print(f"  ✓ Version actuelle: {current['version']}")
    elif status == UpdateStatus.UP_TO_DATE:
        print(f"  ✓ Version actuelle à jour: {current['version']}")
    elif status == UpdateStatus.DISABLED:
        print(f"  ℹ Mode développeur activé - Vérification désactivée")
    elif status == UpdateStatus.NO_CONNECTION:
        print(f"  ⚠ Pas de connexion (normal en mode local pur)")
    else:
        print(f"  ⚠ Status: {status.value}")
    
    # Test 4: Vérifier structure dossier serveur
    print("\n[TEST 4] Vérification structure universal-update-server/")
    server_dir = Path(__file__).parent / "universal-update-server"
    
    required_files = [
        "server_version.json",
        "updates/update_8_1_0.zip",
        "signatures/update_8_1_0.sha256"
    ]
    
    all_ok = True
    for file_path in required_files:
        full_path = server_dir / file_path
        if full_path.exists():
            size = full_path.stat().st_size
            print(f"  ✓ {file_path} ({size} bytes)")
        else:
            print(f"  ✗ {file_path} MANQUANT")
            all_ok = False
    
    # Résumé
    print("\n" + "=" * 70)
    if all_ok and server:
        print("✓ OPTION A - MODE LOCAL OPÉRATIONNEL")
        print("=" * 70)
        print("\nRésumé:")
        print("  • Fichiers locaux trouvés et valides")
        print("  • Système auto-update configuré en mode LOCAL")
        print("  • Prêt pour déploiement (100% local ou hébergement statique)")
        print("\nProchaines étapes:")
        print("  1. Tester mise à jour complète (voir OPTION_A_SETUP.md)")
        print("  2. Déployer sur GitHub Pages/Netlify (optionnel)")
        print("  3. Distribuer aux clients")
    else:
        print("⚠ VÉRIFICATIONS REQUISES")
        print("=" * 70)
        print("\nProblèmes détectés:")
        if not server:
            print("  • Fichier server_version.json manquant ou invalide")
        if not all_ok:
            print("  • Fichiers update manquants dans universal-update-server/")
        print("\nAction requise:")
        print("  python universal-update-server/build_update_package.py")
    
    print("\n")
    return all_ok and server is not None


if __name__ == "__main__":
    success = test_option_a_local()
    sys.exit(0 if success else 1)

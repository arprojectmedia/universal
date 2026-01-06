#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║              LANCEUR RAPIDE - DASHBOARD ADMIN UNIVERSAL                    ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝

Ce script lance le serveur admin et ouvre automatiquement le navigateur.

Usage:
    python start_admin.py
"""

import sys
from pathlib import Path

# Ajouter le répertoire courant au path
sys.path.insert(0, str(Path(__file__).parent))

# Importer et lancer le serveur
from admin_server import start_admin_server

if __name__ == "__main__":
    print("\n🚀 Lancement du tableau de bord admin Universal Pro...")
    print("⚙️  Architecture : Option A (Local-First, Zéro Coût)")
    print("🔒 Données : 100% locales, aucune transmission externe\n")
    
    try:
        start_admin_server(auto_open_browser=True)
    except KeyboardInterrupt:
        print("\n\n[SERVER] Arrêt du serveur admin...")
        print("[SERVER] Au revoir ! 👋\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERREUR] {e}")
        print("\n[AIDE] Vérifiez que les dépendances sont installées :")
        print("       pip install -r requirements.txt\n")
        sys.exit(1)

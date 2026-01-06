#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
BUILD UPDATE PACKAGE - Universal 8.1.0
=============================================================================
Script de génération du package de mise à jour pour le serveur distant.

FONCTIONNALITÉS :
- Collecte des fichiers modifiés/ajoutés dans la phase P8.1
- Création du ZIP d'update (update_8_1_0.zip)
- Calcul du hash SHA-256 pour sécurité
- Génération du fichier signature (.sha256)

USAGE :
    python build_update_package.py

STRUCTURE GÉNÉRÉE :
    updates/update_8_1_0.zip
    signatures/update_8_1_0.sha256

=============================================================================
"""

import os
import sys
import json
import hashlib
import zipfile
from pathlib import Path
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

VERSION = "8.1.0"
PROJECT_ROOT = Path(__file__).parent.parent  # Remonte au dossier racine du projet
SERVER_ROOT = Path(__file__).parent          # Dossier universal-update-server
UPDATES_DIR = SERVER_ROOT / "updates"
SIGNATURES_DIR = SERVER_ROOT / "signatures"

# Fichiers à inclure dans la mise à jour 8.1.0
UPDATE_FILES = [
    "core/update/auto_update.py",
    "core/update/__init__.py",
    "version.json",
    "demo_auto_update_workflow.py",
]

# Nom du package
ZIP_NAME = f"update_{VERSION.replace('.', '_')}.zip"
SIGNATURE_NAME = f"update_{VERSION.replace('.', '_')}.sha256"


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def print_header(title):
    """Affiche un en-tête formaté."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def print_success(message):
    """Affiche un message de succès."""
    print(f"✓ {message}")


def print_error(message):
    """Affiche un message d'erreur."""
    print(f"✗ ERREUR: {message}")


def print_info(message):
    """Affiche un message d'information."""
    print(f"ℹ {message}")


def calculate_sha256(file_path):
    """
    Calcule le hash SHA-256 d'un fichier.
    
    Args:
        file_path: Chemin vers le fichier
        
    Returns:
        str: Hash SHA-256 en hexadécimal
    """
    sha256_hash = hashlib.sha256()
    
    with open(file_path, "rb") as f:
        # Lecture par blocs de 4K pour optimiser la mémoire
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    
    return sha256_hash.hexdigest()


def format_size(size_bytes):
    """
    Formate une taille en bytes vers une unité lisible.
    
    Args:
        size_bytes: Taille en bytes
        
    Returns:
        str: Taille formatée (ex: "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


# ============================================================================
# CRÉATION DU PACKAGE
# ============================================================================

def verify_files_exist():
    """
    Vérifie que tous les fichiers à inclure existent.
    
    Returns:
        tuple: (bool succès, list fichiers manquants)
    """
    print_info("Vérification de l'existence des fichiers...")
    
    missing_files = []
    existing_files = []
    
    for file_rel_path in UPDATE_FILES:
        file_path = PROJECT_ROOT / file_rel_path
        
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"  ✓ {file_rel_path} ({format_size(size)})")
            existing_files.append(file_rel_path)
        else:
            print(f"  ✗ {file_rel_path} (MANQUANT)")
            missing_files.append(file_rel_path)
    
    print()
    
    if missing_files:
        print_error(f"{len(missing_files)} fichier(s) manquant(s)")
        return False, missing_files
    
    print_success(f"Tous les {len(existing_files)} fichiers sont présents")
    return True, []


def create_update_zip():
    """
    Crée le fichier ZIP contenant tous les fichiers de mise à jour.
    
    Returns:
        Path: Chemin vers le ZIP créé, ou None en cas d'erreur
    """
    print_info(f"Création du package {ZIP_NAME}...")
    
    # Crée le dossier updates/ si nécessaire
    UPDATES_DIR.mkdir(parents=True, exist_ok=True)
    
    zip_path = UPDATES_DIR / ZIP_NAME
    
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_rel_path in UPDATE_FILES:
                file_path = PROJECT_ROOT / file_rel_path
                
                # Ajoute le fichier au ZIP en conservant sa structure
                arcname = file_rel_path  # Chemin dans le ZIP
                zipf.write(file_path, arcname=arcname)
                
                print(f"  ✓ Ajouté: {file_rel_path}")
        
        print()
        zip_size = zip_path.stat().st_size
        print_success(f"Package créé: {zip_path.name} ({format_size(zip_size)})")
        
        return zip_path
        
    except Exception as e:
        print_error(f"Échec de la création du ZIP: {e}")
        return None


def create_signature_file(zip_path):
    """
    Calcule le hash SHA-256 du ZIP et crée le fichier signature.
    
    Args:
        zip_path: Chemin vers le fichier ZIP
        
    Returns:
        bool: True si succès, False sinon
    """
    print_info("Calcul du hash SHA-256...")
    
    try:
        # Calcule le hash
        sha256_hash = calculate_sha256(zip_path)
        print(f"  SHA-256: {sha256_hash}")
        
        # Crée le dossier signatures/ si nécessaire
        SIGNATURES_DIR.mkdir(parents=True, exist_ok=True)
        
        # Écrit le fichier signature au format standard
        signature_path = SIGNATURES_DIR / SIGNATURE_NAME
        relative_zip_path = f"updates/{ZIP_NAME}"
        
        with open(signature_path, 'w', encoding='utf-8') as f:
            f.write(f"{sha256_hash}  {relative_zip_path}\n")
        
        print()
        print_success(f"Signature créée: {signature_path.name}")
        
        return True
        
    except Exception as e:
        print_error(f"Échec de la création de la signature: {e}")
        return False


def generate_deployment_summary():
    """
    Génère un résumé du déploiement pour référence.
    """
    print_header("RÉSUMÉ DU DÉPLOIEMENT")
    
    zip_path = UPDATES_DIR / ZIP_NAME
    signature_path = SIGNATURES_DIR / SIGNATURE_NAME
    
    print(f"📦 Package : {zip_path}")
    print(f"   Taille  : {format_size(zip_path.stat().st_size)}")
    print(f"   Fichiers: {len(UPDATE_FILES)}")
    print()
    
    print(f"🔐 Signature: {signature_path}")
    with open(signature_path, 'r', encoding='utf-8') as f:
        hash_line = f.read().strip()
        print(f"   Hash    : {hash_line.split()[0]}")
    print()
    
    print("📋 Fichiers inclus:")
    for file_path in UPDATE_FILES:
        print(f"   - {file_path}")
    print()
    
    print("🚀 DÉPLOIEMENT:")
    print("   1. Uploadez le contenu du dossier 'universal-update-server/' sur votre serveur")
    print("   2. Assurez-vous que les URLs sont accessibles:")
    print(f"      - server_version.json")
    print(f"      - {ZIP_NAME}")
    print(f"      - {SIGNATURE_NAME}")
    print("   3. Testez la mise à jour avec demo_auto_update_workflow.py")
    print()


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Point d'entrée principal du script."""
    print_header(f"BUILD UPDATE PACKAGE - Universal {VERSION}")
    
    print(f"📂 Dossier projet : {PROJECT_ROOT}")
    print(f"📂 Dossier serveur: {SERVER_ROOT}")
    print()
    
    # Étape 1: Vérification des fichiers
    success, missing = verify_files_exist()
    if not success:
        print_error("Certains fichiers sont manquants. Vérifiez la configuration.")
        return 1
    
    # Étape 2: Création du ZIP
    zip_path = create_update_zip()
    if not zip_path:
        print_error("Échec de la création du package ZIP")
        return 1
    
    # Étape 3: Création de la signature
    if not create_signature_file(zip_path):
        print_error("Échec de la création de la signature")
        return 1
    
    # Étape 4: Résumé
    generate_deployment_summary()
    
    print_success("Build terminé avec succès!")
    return 0


if __name__ == "__main__":
    sys.exit(main())

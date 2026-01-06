#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
===============================================
UNIVERSAL - LANGUAGE SETUP HELPER
===============================================

Helper pour initialisation multilingue de script.py.
Gère menu sélection langue + sauvegarde .env + configuration.

Auteur : AR-Project / Universal
Version : 1.0.0 (Phase P1)
"""

import os
from pathlib import Path


def get_env_path():
    """Retourne le chemin du fichier .env"""
    return Path(__file__).parent / ".env"


def load_language_from_env():
    """
    Charge la langue depuis .env.
    
    Returns:
        str: Code langue (fr/en/zh/ru) ou None si non trouvé
    """
    env_file = get_env_path()
    
    if not env_file.exists():
        return None
    
    try:
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("LANG=") or line.startswith("UNIVERSAL_LANG="):
                    lang = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if lang in ["fr", "en", "zh", "ru"]:
                        return lang
    except Exception:
        pass
    
    return None


def save_language_to_env(lang_code):
    """
    Sauvegarde la langue dans .env.
    
    Args:
        lang_code: Code langue (fr/en/zh/ru)
    
    Returns:
        bool: True si succès
    """
    env_file = get_env_path()
    
    try:
        # Lire contenu existant
        lines = []
        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                lines = f.readlines()
        
        # Remplacer ou ajouter UNIVERSAL_LANG
        lang_found = False
        new_lines = []
        
        for line in lines:
            if line.strip().startswith("UNIVERSAL_LANG=") or line.strip().startswith("LANG="):
                new_lines.append(f"UNIVERSAL_LANG={lang_code}\n")
                lang_found = True
            else:
                new_lines.append(line)
        
        if not lang_found:
            new_lines.append(f"\n# Universal interface language\nUNIVERSAL_LANG={lang_code}\n")
        
        # Écrire fichier
        with open(env_file, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
        
        return True
        
    except Exception as e:
        print(f"[WARN] Could not save language to .env: {e}")
        return False


def show_language_menu(i18n_available=True):
    """
    Affiche menu sélection langue et retourne choix utilisateur.
    
    Args:
        i18n_available: Si i18n_manager est disponible
    
    Returns:
        str: Code langue choisi (fr/en/zh/ru)
    """
    # Couleurs ANSI
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    YELLOW = '\033[93m'
    GREEN = '\033[92m'
    BOLD = '\033[1m'
    RESET = '\033[0m'
    
    print()
    print(f"{CYAN}{BOLD}{'='*70}{RESET}")
    print(f"{MAGENTA}{BOLD}   UNIVERSAL - SÉLECTION DE LA LANGUE / LANGUAGE SELECTION{RESET}")
    print(f"{CYAN}{BOLD}{'='*70}{RESET}")
    print()
    
    # Menu avec drapeaux emoji (compatible Windows Terminal)
    print(f"  {BOLD}Choisissez votre langue / Choose your language :{RESET}")
    print()
    print(f"    {YELLOW}[1]{RESET}  {BOLD}Français{RESET}      (FR)")
    print(f"    {YELLOW}[2]{RESET}  {BOLD}English{RESET}       (EN)")
    print(f"    {YELLOW}[3]{RESET}  {BOLD}中文{RESET}          (ZH)")
    print(f"    {YELLOW}[4]{RESET}  {BOLD}Русский{RESET}       (RU)")
    print()
    
    # Charger langue précédente depuis .env
    previous_lang = load_language_from_env()
    if previous_lang:
        lang_names = {"fr": "Français", "en": "English", "zh": "中文", "ru": "Русский"}
        print(f"  {GREEN}✓ Langue précédente / Previous language: {BOLD}{lang_names.get(previous_lang, previous_lang).upper()}{RESET}")
        print(f"    {RESET}(Appuyez sur Entrée pour conserver / Press Enter to keep)")
        print()
    
    # Demander choix
    choice = input(f"  {BOLD}Votre choix / Your choice [1-4]: {RESET}").strip()
    
    # Mapping choix → code langue
    lang_map = {
        "1": "fr",
        "2": "en",
        "3": "zh",
        "4": "ru",
        "fr": "fr",
        "en": "en",
        "zh": "zh",
        "ru": "ru",
        "français": "fr",
        "francais": "fr",
        "english": "en",
        "中文": "zh",
        "chinese": "zh",
        "русский": "ru",
        "russian": "ru"
    }
    
    # Si vide et langue précédente existe, la conserver
    if not choice and previous_lang:
        selected_lang = previous_lang
    else:
        selected_lang = lang_map.get(choice.lower(), "fr")
    
    # Confirmer choix
    lang_names = {"fr": "Français", "en": "English", "zh": "中文", "ru": "Русский"}
    print()
    print(f"  {GREEN}{BOLD}✓ Langue sélectionnée / Language selected: {lang_names.get(selected_lang, selected_lang).upper()}{RESET}")
    
    # Sauvegarder dans .env
    if save_language_to_env(selected_lang):
        print(f"  {GREEN}✓ Configuration sauvegardée dans .env{RESET}")
    
    print(f"{CYAN}{BOLD}{'='*70}{RESET}")
    print()
    
    return selected_lang


def initialize_universal_language():
    """
    Initialise la langue d'Universal.
    À appeler au début de script.py.
    
    Returns:
        str: Code langue configuré
    """
    try:
        # Import i18n
        from i18n_manager import set_language, get_language
        
        # Afficher menu et récupérer choix
        selected_lang = show_language_menu(i18n_available=True)
        
        # Configurer i18n
        set_language(selected_lang)
        
        return selected_lang
        
    except ImportError:
        # Si i18n non disponible, fallback simple
        print("[WARN] i18n_manager not available - using French")
        return "fr"


if __name__ == "__main__":
    # Test du menu
    print("Test du menu de sélection de langue:")
    lang = show_language_menu()
    print(f"\nLangue choisie: {lang}")

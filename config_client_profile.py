#!/usr/bin/env python3
"""
config_client_profile.py

Script de configuration interactive pour la gestion des profils clients.
Permet de créer, modifier, supprimer et lister les profils facilement.

Usage:
    python config_client_profile.py
"""

import json
from pathlib import Path
from typing import Optional, List
from client_profiles import (
    load_client_profile,
    save_client_profile,
    delete_client_profile,
    list_all_clients,
    BUSINESS_TYPES,
    MODES,
    DEFAULT_PROFILE
)


# ============================================================================
# INTERFACE UTILISATEUR
# ============================================================================

def print_header(title: str):
    """Affiche un en-tête formaté."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def print_menu():
    """Affiche le menu principal."""
    print_header("🎯 GESTION DES PROFILS CLIENTS")
    print("1. Lister tous les profils")
    print("2. Créer un nouveau profil")
    print("3. Modifier un profil existant")
    print("4. Supprimer un profil")
    print("5. Afficher les détails d'un profil")
    print("6. Valider un profil")
    print("0. Quitter")
    print()


def input_with_default(prompt: str, default: str = "") -> str:
    """Input avec valeur par défaut."""
    if default:
        value = input(f"{prompt} [{default}]: ").strip()
        return value if value else default
    return input(f"{prompt}: ").strip()


def input_list(prompt: str, separator: str = ",") -> List[str]:
    """Input pour une liste d'éléments (séparés par virgule)."""
    value = input(f"{prompt} (séparés par {separator}): ").strip()
    if not value:
        return []
    return [item.strip() for item in value.split(separator) if item.strip()]


def choose_from_list(items: List[str], prompt: str) -> Optional[str]:
    """Permet de choisir un élément dans une liste."""
    if not items:
        print("Aucun élément disponible.")
        return None
    
    print(f"\n{prompt}")
    for i, item in enumerate(items, 1):
        print(f"{i}. {item}")
    print("0. Annuler")
    
    while True:
        try:
            choice = int(input("\nVotre choix: ").strip())
            if choice == 0:
                return None
            if 1 <= choice <= len(items):
                return items[choice - 1]
            print(f"Choix invalide. Veuillez choisir entre 0 et {len(items)}.")
        except ValueError:
            print("Veuillez entrer un nombre.")


# ============================================================================
# OPÉRATIONS SUR LES PROFILS
# ============================================================================

def list_profiles():
    """Liste tous les profils existants."""
    print_header("📋 PROFILS EXISTANTS")
    clients = list_all_clients()
    
    if not clients:
        print("Aucun profil configuré.")
        return
    
    print(f"{'Client ID':<30} {'Type entreprise':<20} {'Slogan':<30}")
    print("-" * 80)
    
    for client_id in clients:
        profile = load_client_profile(client_id)
        business_type = profile.get("business_type", "N/A")
        slogan = profile.get("slogan", "Aucun slogan")
        print(f"{client_id:<30} {business_type:<20} {slogan}")
    
    print()


def create_profile():
    """Crée un nouveau profil."""
    print_header("➕ CRÉER UN NOUVEAU PROFIL")
    
    # Client ID
    client_id = input("ID du client (ex: palace_ritz): ").strip()
    if not client_id:
        print("✗ ID client requis.")
        return
    
    # Vérifier si existe déjà
    existing_clients = list_all_clients()
    if client_id in existing_clients:
        print(f"⚠ Le profil '{client_id}' existe déjà. Utilisez l'option 'Modifier' pour le changer.")
        return
    
    # Type d'entreprise
    print(f"\nTypes d'entreprise disponibles: {', '.join(BUSINESS_TYPES)}")
    business_type = input_with_default("Type d'entreprise", "hotel")
    if business_type not in BUSINESS_TYPES:
        print(f"⚠ Type invalide, utilisation de 'autre'")
        business_type = "autre"
    
    # Slogan
    slogan = input_with_default("Slogan de l'établissement", "L'Excellence au Quotidien")
    
    # Hooks favoris
    print("\nHooks favoris (laissez vide si aucun):")
    favorite_hooks = input_list("Hooks")
    
    # Hashtags favoris
    print("\nHashtags favoris (laissez vide si aucun):")
    favorite_hashtags = input_list("Hashtags")
    
    # Mode hooks
    print(f"\nModes disponibles: {', '.join(MODES)}")
    print("  - auto: Utilise uniquement l'IA")
    print("  - mix: Favoris en priorité + complétion IA")
    print("  - manual_only: Uniquement favoris (fallback IA si vide)")
    hooks_mode = choose_from_list(MODES, "Mode de génération des hooks:")
    if not hooks_mode:
        hooks_mode = "auto"
    
    # Mode hashtags
    hashtags_mode = choose_from_list(MODES, "Mode de génération des hashtags:")
    if not hashtags_mode:
        hashtags_mode = "auto"
    
    # Préférences musicales
    print("\n🎵 Préférences musicales:")
    print("Styles préférés (laissez vide si aucun):")
    preferred_styles = input_list("Styles préférés")
    
    print("\nStyles interdits (laissez vide si aucun):")
    forbidden_styles = input_list("Styles interdits")
    
    print("\nIntensité de la musique:")
    intensity = choose_from_list(["low", "medium", "high"], "Intensité:")
    if not intensity:
        intensity = "medium"
    
    # Construire le profil
    profile = {
        "client_id": client_id,
        "business_type": business_type,
        "slogan": slogan,
        "favorite_hooks": favorite_hooks,
        "favorite_hashtags": favorite_hashtags,
        "hooks_mode": hooks_mode,
        "hashtags_mode": hashtags_mode,
        "music_preferences": {
            "preferred_styles": preferred_styles,
            "forbidden_styles": forbidden_styles,
            "intensity": intensity
        }
    }
    
    # Sauvegarder
    if save_client_profile(profile):
        print(f"\n✓ Profil '{client_id}' créé avec succès!")
        display_profile_details(client_id)
    else:
        print(f"\n✗ Erreur lors de la création du profil")


def modify_profile():
    """Modifie un profil existant."""
    print_header("✏ MODIFIER UN PROFIL")
    
    clients = list_all_clients()
    if not clients:
        print("Aucun profil à modifier.")
        return
    
    client_id = choose_from_list(clients, "Sélectionnez un profil à modifier:")
    if not client_id:
        return
    
    profile = load_client_profile(client_id)
    
    print(f"\nModification du profil: {client_id}")
    print("(Laissez vide pour conserver la valeur actuelle)\n")
    
    # Business type
    current_business = profile.get("business_type", "hotel")
    print(f"Type d'entreprise actuel: {current_business}")
    print(f"Types disponibles: {', '.join(BUSINESS_TYPES)}")
    new_business = input_with_default("Nouveau type", current_business)
    if new_business in BUSINESS_TYPES:
        profile["business_type"] = new_business
    
    # Slogan
    current_slogan = profile.get("slogan", "")
    new_slogan = input_with_default("Nouveau slogan", current_slogan)
    if new_slogan:
        profile["slogan"] = new_slogan
    
    # Hooks favoris
    current_hooks = profile.get("favorite_hooks", [])
    print(f"\nHooks actuels: {', '.join(current_hooks) if current_hooks else 'Aucun'}")
    update_hooks = input("Mettre à jour les hooks? (o/n): ").strip().lower()
    if update_hooks == 'o':
        profile["favorite_hooks"] = input_list("Nouveaux hooks")
    
    # Hashtags favoris
    current_tags = profile.get("favorite_hashtags", [])
    print(f"\nHashtags actuels: {', '.join(current_tags) if current_tags else 'Aucun'}")
    update_tags = input("Mettre à jour les hashtags? (o/n): ").strip().lower()
    if update_tags == 'o':
        profile["favorite_hashtags"] = input_list("Nouveaux hashtags")
    
    # Modes
    print(f"\nMode hooks actuel: {profile.get('hooks_mode', 'auto')}")
    update_hooks_mode = input("Changer le mode hooks? (o/n): ").strip().lower()
    if update_hooks_mode == 'o':
        new_mode = choose_from_list(MODES, "Nouveau mode hooks:")
        if new_mode:
            profile["hooks_mode"] = new_mode
    
    print(f"\nMode hashtags actuel: {profile.get('hashtags_mode', 'auto')}")
    update_hashtags_mode = input("Changer le mode hashtags? (o/n): ").strip().lower()
    if update_hashtags_mode == 'o':
        new_mode = choose_from_list(MODES, "Nouveau mode hashtags:")
        if new_mode:
            profile["hashtags_mode"] = new_mode
    
    # Préférences musicales
    music_prefs = profile.get("music_preferences", {})
    print(f"\n🎵 Styles préférés actuels: {', '.join(music_prefs.get('preferred_styles', [])) or 'Aucun'}")
    update_preferred = input("Mettre à jour les styles préférés? (o/n): ").strip().lower()
    if update_preferred == 'o':
        music_prefs["preferred_styles"] = input_list("Nouveaux styles préférés")
    
    print(f"\nStyles interdits actuels: {', '.join(music_prefs.get('forbidden_styles', [])) or 'Aucun'}")
    update_forbidden = input("Mettre à jour les styles interdits? (o/n): ").strip().lower()
    if update_forbidden == 'o':
        music_prefs["forbidden_styles"] = input_list("Nouveaux styles interdits")
    
    print(f"\nIntensité actuelle: {music_prefs.get('intensity', 'medium')}")
    update_intensity = input("Changer l'intensité? (o/n): ").strip().lower()
    if update_intensity == 'o':
        new_intensity = choose_from_list(["low", "medium", "high"], "Nouvelle intensité:")
        if new_intensity:
            music_prefs["intensity"] = new_intensity
    
    profile["music_preferences"] = music_prefs
    
    # Configuration réseaux sociaux (PHASE P5 - SOCIALBRIDGE)
    print("\n" + "=" * 70)
    print("CONFIGURATION PUBLICATION AUTOMATIQUE (PHASE P5)")
    print("=" * 70)
    
    configure_social = input("\nConfigurer la publication automatique ? (o/n) [n]: ").strip().lower()
    
    if configure_social == 'o':
        social_networks = profile.get("social_networks", {})
        networks_list = ["instagram", "facebook", "tiktok", "youtube"]
        
        for network in networks_list:
            print(f"\n--- {network.upper()} ---")
            enabled = input(f"Activer {network.capitalize()} ? (o/n) [n]: ").strip().lower() == 'o'
            
            if enabled:
                mode = choose_from_list(["manual", "auto"], f"Mode publication {network}:")
                username = input(f"Nom d'utilisateur {network} (ex: @mon_compte): ").strip()
                
                social_networks[network] = {
                    "enabled": True,
                    "mode": mode or "manual",
                    "username": username
                }
                print(f"✓ {network.capitalize()} configuré en mode {(mode or 'manual').upper()}")
            else:
                social_networks[network] = {"enabled": False}
        
        profile["social_networks"] = social_networks
        
        # Mode publication par défaut
        print("\nMode publication par défaut :")
        print("  - manual : Demander confirmation avant chaque publication")
        print("  - auto   : Publier automatiquement sans demander")
        default_mode = choose_from_list(["manual", "auto"], "Mode par défaut:")
        profile["defaultPublicationMode"] = default_mode or "manual"
        
        # Validation requise
        validation_required = input("\nValidation humaine requise avant publication ? (o/n) [o]: ").strip().lower() != 'n'
        profile["validationRequired"] = validation_required
        
        print("\n✓ Configuration publication automatique terminée")
    
    # Sauvegarder
    if save_client_profile(profile):
        print(f"\n✓ Profil '{client_id}' modifié avec succès!")
        display_profile_details(client_id)
    else:
        print(f"\n✗ Erreur lors de la modification du profil")


def delete_profile_interactive():
    """Supprime un profil."""
    print_header("🗑 SUPPRIMER UN PROFIL")
    
    clients = list_all_clients()
    if not clients:
        print("Aucun profil à supprimer.")
        return
    
    client_id = choose_from_list(clients, "Sélectionnez un profil à supprimer:")
    if not client_id:
        return
    
    # Confirmation
    confirm = input(f"\n⚠ Êtes-vous sûr de vouloir supprimer '{client_id}'? (oui/non): ").strip().lower()
    if confirm == "oui":
        if delete_client_profile(client_id):
            print(f"\n✓ Profil '{client_id}' supprimé avec succès!")
        else:
            print(f"\n✗ Erreur lors de la suppression du profil")
    else:
        print("Suppression annulée.")


def display_profile_details(client_id: str):
    """Affiche les détails d'un profil."""
    print_header(f"📄 DÉTAILS DU PROFIL: {client_id}")
    
    profile = load_client_profile(client_id)
    
    print(f"ID Client:          {profile.get('client_id', 'N/A')}")
    print(f"Type d'entreprise:  {profile.get('business_type', 'N/A')}")
    print(f"Slogan:             {profile.get('slogan', 'N/A')}")
    print(f"\nHooks favoris ({len(profile.get('favorite_hooks', []))}):")
    for hook in profile.get("favorite_hooks", []):
        print(f"  - {hook}")
    
    print(f"\nHashtags favoris ({len(profile.get('favorite_hashtags', []))}):")
    for tag in profile.get("favorite_hashtags", []):
        print(f"  - {tag}")
    
    print(f"\nMode hooks:         {profile.get('hooks_mode', 'N/A')}")
    print(f"Mode hashtags:      {profile.get('hashtags_mode', 'N/A')}")
    
    music_prefs = profile.get("music_preferences", {})
    print(f"\n🎵 Préférences musicales:")
    print(f"  Styles préférés:  {', '.join(music_prefs.get('preferred_styles', [])) or 'Aucun'}")
    print(f"  Styles interdits: {', '.join(music_prefs.get('forbidden_styles', [])) or 'Aucun'}")
    print(f"  Intensité:        {music_prefs.get('intensity', 'medium')}")
    print()


def view_profile():
    """Affiche les détails d'un profil."""
    clients = list_all_clients()
    if not clients:
        print("Aucun profil disponible.")
        return
    
    client_id = choose_from_list(clients, "Sélectionnez un profil à afficher:")
    if client_id:
        display_profile_details(client_id)


def validate_profile_interactive():
    """Valide la structure d'un profil."""
    print_header("✓ VALIDER UN PROFIL")
    
    clients = list_all_clients()
    if not clients:
        print("Aucun profil à valider.")
        return
    
    client_id = choose_from_list(clients, "Sélectionnez un profil à valider:")
    if not client_id:
        return
    
    from client_profiles import validate_profile
    
    profile = load_client_profile(client_id)
    is_valid, errors = validate_profile(profile)
    
    if is_valid:
        print(f"\n✓ Le profil '{client_id}' est valide!")
    else:
        print(f"\n✗ Le profil '{client_id}' contient des erreurs:")
        for error in errors:
            print(f"  - {error}")


# ============================================================================
# MAIN LOOP
# ============================================================================

def main():
    """Boucle principale du programme."""
    while True:
        print_menu()
        
        try:
            choice = input("Votre choix: ").strip()
            
            if choice == "0":
                print("\nAu revoir!")
                break
            elif choice == "1":
                list_profiles()
            elif choice == "2":
                create_profile()
            elif choice == "3":
                modify_profile()
            elif choice == "4":
                delete_profile_interactive()
            elif choice == "5":
                view_profile()
            elif choice == "6":
                validate_profile_interactive()
            else:
                print("\n✗ Choix invalide. Veuillez choisir entre 0 et 6.")
        
        except KeyboardInterrupt:
            print("\n\nInterruption détectée. Au revoir!")
            break
        except Exception as e:
            print(f"\n✗ Erreur: {e}")
        
        input("\nAppuyez sur Entrée pour continuer...")


if __name__ == "__main__":
    main()

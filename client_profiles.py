# -*- coding: utf-8 -*-
"""
Module PROFILS CLIENT - Gestion des préférences et favoris
==========================================================

Ce module gère les profils clients persistants avec leurs préférences :
- Slogan personnalisé
- Hooks favoris
- Hashtags favoris
- Préférences musicales

Compatible MODE PRESTIGE et MODE SUPÉRIEUR.

Auteur: Assistant
Date: 2025-11-17
Version: 1.0
"""

import os
import json
from typing import Dict, List, Optional, Any
from pathlib import Path


# ============================================================================
# CONFIGURATION
# ============================================================================

# Chemin du fichier de configuration
CONFIG_DIR = Path(__file__).parent / "config"
PROFILES_FILE = CONFIG_DIR / "client_profiles.json"

# Structure par défaut d'un profil
DEFAULT_PROFILE = {
    "client_id": "",
    "business_type": "autre",
    "slogan": "",
    "favorite_hooks": [],
    "favorite_hashtags": [],
    "hooks_mode": "auto",  # auto | mix | manual_only
    "hashtags_mode": "auto",  # auto | mix | manual_only
    "preferred_language": "fr",  # fr | en | zh | ru (MULTILANGUE)
    "music_preferences": {
        "preferred_styles": [],
        "forbidden_styles": [],
        "intensity": "soft"  # soft | medium | strong
    }
}

# Types de business supportés
BUSINESS_TYPES = [
    "palace", "hotel", "spa", "luxe",
    "resto_gastro", "fast_food",
    "salon_coiffure", "coiffeur",
    "salle_sport", "gym",
    "tattoo", "streetwear", "garage_auto",
    "boutique", "commerce",
    "autre"
]

# Modes disponibles
MODES = ["auto", "mix", "manual_only"]

# Intensités musicales
INTENSITIES = ["soft", "medium", "strong"]


# ============================================================================
# GESTION FICHIER
# ============================================================================

def _ensure_config_dir():
    """Crée le dossier config si inexistant."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def _load_all_profiles() -> Dict[str, Dict]:
    """
    Charge tous les profils depuis le fichier JSON.
    
    Returns:
        Dictionnaire {client_id: profile}
    """
    _ensure_config_dir()
    
    if not PROFILES_FILE.exists():
        return {}
    
    try:
        with open(PROFILES_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            return {}
    except Exception as e:
        print(f"⚠ Erreur chargement profils: {e}")
        return {}


def _save_all_profiles(profiles: Dict[str, Dict]):
    """
    Sauvegarde tous les profils dans le fichier JSON.
    
    Args:
        profiles: Dictionnaire {client_id: profile}
    """
    _ensure_config_dir()
    
    try:
        with open(PROFILES_FILE, 'w', encoding='utf-8') as f:
            json.dump(profiles, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"⚠ Erreur sauvegarde profils: {e}")


# ============================================================================
# GESTION PROFILS
# ============================================================================

def load_client_profile(client_id: str) -> Dict[str, Any]:
    """
    Charge le profil d'un client.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Dictionnaire du profil (structure par défaut si non trouvé)
    
    Example:
        >>> profile = load_client_profile("palace_ritz_paris")
        >>> print(profile["slogan"])
        "L'Excellence à la Française"
    """
    if not client_id:
        return DEFAULT_PROFILE.copy()
    
    profiles = _load_all_profiles()
    
    if client_id in profiles:
        # Merge avec défaut pour assurer tous les champs
        profile = DEFAULT_PROFILE.copy()
        profile.update(profiles[client_id])
        profile["client_id"] = client_id
        return profile
    
    # Retourne profil par défaut
    profile = DEFAULT_PROFILE.copy()
    profile["client_id"] = client_id
    return profile


def save_client_profile(client_id: str, profile: Dict[str, Any]) -> None:
    """
    Sauvegarde le profil d'un client.
    
    Args:
        client_id: Identifiant du client
        profile: Dictionnaire du profil
    
    Example:
        >>> profile = load_client_profile("palace_ritz_paris")
        >>> profile["slogan"] = "L'Excellence à la Française"
        >>> save_client_profile("palace_ritz_paris", profile)
    """
    if not client_id:
        print("⚠ client_id vide, profil non sauvegardé")
        return
    
    profiles = _load_all_profiles()
    
    # Assurer que client_id est dans le profil
    profile["client_id"] = client_id
    
    # Sauvegarder
    profiles[client_id] = profile
    _save_all_profiles(profiles)
    
    print(f"✓ Profil sauvegardé pour: {client_id}")


def delete_client_profile(client_id: str) -> bool:
    """
    Supprime le profil d'un client.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        True si supprimé, False sinon
    """
    if not client_id:
        return False
    
    profiles = _load_all_profiles()
    
    if client_id in profiles:
        del profiles[client_id]
        _save_all_profiles(profiles)
        print(f"✓ Profil supprimé: {client_id}")
        return True
    
    print(f"⚠ Profil non trouvé: {client_id}")
    return False


def list_all_clients() -> List[str]:
    """
    Liste tous les client_id ayant un profil.
    
    Returns:
        Liste des client_id
    """
    profiles = _load_all_profiles()
    return list(profiles.keys())


# ============================================================================
# ACCESSEURS SPÉCIFIQUES
# ============================================================================

def get_client_slogan(client_id: str) -> Optional[str]:
    """
    Récupère le slogan d'un client.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Slogan ou None si vide
    """
    profile = load_client_profile(client_id)
    slogan = profile.get("slogan", "").strip()
    return slogan if slogan else None


def get_favorite_hooks(client_id: str) -> List[str]:
    """
    Récupère les hooks favoris d'un client.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Liste de hooks
    """
    profile = load_client_profile(client_id)
    return profile.get("favorite_hooks", [])


def get_favorite_hashtags(client_id: str) -> List[str]:
    """
    Récupère les hashtags favoris d'un client.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Liste de hashtags
    """
    profile = load_client_profile(client_id)
    return profile.get("favorite_hashtags", [])


def get_music_preferences(client_id: str) -> Dict[str, Any]:
    """
    Récupère les préférences musicales d'un client.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Dictionnaire des préférences musicales
    """
    profile = load_client_profile(client_id)
    return profile.get("music_preferences", DEFAULT_PROFILE["music_preferences"].copy())


def get_hooks_mode(client_id: str) -> str:
    """
    Récupère le mode de gestion des hooks.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Mode ("auto", "mix", "manual_only")
    """
    profile = load_client_profile(client_id)
    mode = profile.get("hooks_mode", "auto")
    return mode if mode in MODES else "auto"


def get_hashtags_mode(client_id: str) -> str:
    """
    Récupère le mode de gestion des hashtags.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Mode ("auto", "mix", "manual_only")
    """
    profile = load_client_profile(client_id)
    mode = profile.get("hashtags_mode", "auto")
    return mode if mode in MODES else "auto"


def get_business_type(client_id: str) -> str:
    """
    Récupère le type de business d'un client.
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Type de business
    """
    profile = load_client_profile(client_id)
    return profile.get("business_type", "autre")


# ============================================================================
# HELPERS POUR INTÉGRATION
# ============================================================================

def merge_hooks_with_profile(client_id: str, ai_hooks: List[str], max_hooks: int = 10) -> List[str]:
    """
    Fusionne les hooks IA avec les hooks favoris selon le mode du profil.
    
    Args:
        client_id: Identifiant du client
        ai_hooks: Hooks générés par IA
        max_hooks: Nombre maximum de hooks à retourner
    
    Returns:
        Liste de hooks fusionnés et dédupliqués
    
    Comportement:
        - auto: Utilise uniquement les hooks IA
        - mix: Commence par les hooks favoris, complète avec IA
        - manual_only: Utilise uniquement les favoris (fallback IA si vide)
    """
    mode = get_hooks_mode(client_id)
    favorite_hooks = get_favorite_hooks(client_id)
    
    if mode == "auto":
        # Uniquement IA
        return ai_hooks[:max_hooks]
    
    elif mode == "mix":
        # Favoris en premier, puis IA
        result = []
        seen = set()
        
        # Ajouter favoris
        for hook in favorite_hooks:
            hook_clean = hook.strip()
            if hook_clean and hook_clean.lower() not in seen:
                result.append(hook_clean)
                seen.add(hook_clean.lower())
                if len(result) >= max_hooks:
                    return result
        
        # Compléter avec IA
        for hook in ai_hooks:
            hook_clean = hook.strip()
            if hook_clean and hook_clean.lower() not in seen:
                result.append(hook_clean)
                seen.add(hook_clean.lower())
                if len(result) >= max_hooks:
                    return result
        
        return result
    
    elif mode == "manual_only":
        # Uniquement favoris, fallback IA si vide
        if favorite_hooks:
            return favorite_hooks[:max_hooks]
        else:
            print(f"⚠ Mode manual_only mais aucun hook favori pour {client_id}, utilisation IA")
            return ai_hooks[:max_hooks]
    
    # Fallback
    return ai_hooks[:max_hooks]


def merge_hashtags_with_profile(client_id: str, ai_tags: List[str], max_tags: int = 30) -> List[str]:
    """
    Fusionne les hashtags IA avec les hashtags favoris selon le mode du profil.
    
    Args:
        client_id: Identifiant du client
        ai_tags: Hashtags générés par IA
        max_tags: Nombre maximum de hashtags à retourner
    
    Returns:
        Liste de hashtags fusionnés et dédupliqués
    
    Comportement:
        - auto: Utilise uniquement les hashtags IA
        - mix: Commence par les hashtags favoris, complète avec IA
        - manual_only: Utilise uniquement les favoris (fallback IA si vide)
    """
    mode = get_hashtags_mode(client_id)
    favorite_tags = get_favorite_hashtags(client_id)
    
    # Normaliser les hashtags (ajouter # si manquant)
    def normalize_tag(tag: str) -> str:
        tag = tag.strip()
        if not tag.startswith('#'):
            tag = '#' + tag
        return tag
    
    if mode == "auto":
        # Uniquement IA
        return [normalize_tag(t) for t in ai_tags[:max_tags]]
    
    elif mode == "mix":
        # Favoris en premier, puis IA
        result = []
        seen = set()
        
        # Ajouter favoris
        for tag in favorite_tags:
            tag_norm = normalize_tag(tag)
            tag_lower = tag_norm.lower()
            if tag_lower not in seen:
                result.append(tag_norm)
                seen.add(tag_lower)
                if len(result) >= max_tags:
                    return result
        
        # Compléter avec IA
        for tag in ai_tags:
            tag_norm = normalize_tag(tag)
            tag_lower = tag_norm.lower()
            if tag_lower not in seen:
                result.append(tag_norm)
                seen.add(tag_lower)
                if len(result) >= max_tags:
                    return result
        
        return result
    
    elif mode == "manual_only":
        # Uniquement favoris, fallback IA si vide
        if favorite_tags:
            return [normalize_tag(t) for t in favorite_tags[:max_tags]]
        else:
            print(f"⚠ Mode manual_only mais aucun hashtag favori pour {client_id}, utilisation IA")
            return [normalize_tag(t) for t in ai_tags[:max_tags]]
    
    # Fallback
    return [normalize_tag(t) for t in ai_tags[:max_tags]]


def inject_slogan_into_caption(text: str, client_id: str, separator: str = "\n\n") -> str:
    """
    Injecte le slogan du client dans une légende/caption.
    
    Args:
        text: Texte original
        client_id: Identifiant du client
        separator: Séparateur avant le slogan
    
    Returns:
        Texte avec slogan ajouté (ou texte original si pas de slogan)
    
    Example:
        >>> caption = "Découvrez notre spa exclusif..."
        >>> result = inject_slogan_into_caption(caption, "spa_nuxe_paris")
        >>> print(result)
        Découvrez notre spa exclusif...
        
        — "Votre bien-être, notre passion"
    """
    slogan = get_client_slogan(client_id)
    
    if not slogan:
        return text
    
    # Ajouter le slogan en signature
    return f"{text}{separator}— \"{slogan}\""


# ============================================================================
# VALIDATION
# ============================================================================

def validate_profile(profile: Dict[str, Any]) -> bool:
    """
    Valide la structure d'un profil.
    
    Args:
        profile: Dictionnaire du profil
    
    Returns:
        True si valide
    """
    required_fields = ["client_id", "business_type", "hooks_mode", "hashtags_mode"]
    
    for field in required_fields:
        if field not in profile:
            print(f"⚠ Champ manquant: {field}")
            return False
    
    if profile["business_type"] not in BUSINESS_TYPES:
        print(f"⚠ business_type invalide: {profile['business_type']}")
        return False
    
    if profile["hooks_mode"] not in MODES:
        print(f"⚠ hooks_mode invalide: {profile['hooks_mode']}")
        return False
    
    if profile["hashtags_mode"] not in MODES:
        print(f"⚠ hashtags_mode invalide: {profile['hashtags_mode']}")
        return False
    
    return True


# ============================================================================
# TESTS
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("TEST MODULE PROFILS CLIENT")
    print("="*70)
    
    # Test 1: Créer profil
    print("\n1. Création profil test...")
    test_profile = {
        "client_id": "test_palace_ritz",
        "business_type": "palace",
        "slogan": "L'Excellence à la Française",
        "favorite_hooks": [
            "Découvrez le luxe absolu",
            "Un art de vivre unique",
            "L'élégance incarnée"
        ],
        "favorite_hashtags": [
            "#PalaceRitz", "#LuxeParis", "#HauteCouture"
        ],
        "hooks_mode": "mix",
        "hashtags_mode": "mix",
        "music_preferences": {
            "preferred_styles": ["cinematic_soft", "piano_luxury"],
            "forbidden_styles": ["rap", "trap", "metal"],
            "intensity": "soft"
        }
    }
    
    if validate_profile(test_profile):
        save_client_profile("test_palace_ritz", test_profile)
        print("✓ Profil créé")
    
    # Test 2: Charger profil
    print("\n2. Chargement profil...")
    loaded = load_client_profile("test_palace_ritz")
    print(f"Slogan: {loaded['slogan']}")
    print(f"Hooks mode: {loaded['hooks_mode']}")
    
    # Test 3: Merge hooks
    print("\n3. Test fusion hooks (mode mix)...")
    ai_hooks = ["Hook IA 1", "Hook IA 2", "Hook IA 3"]
    merged = merge_hooks_with_profile("test_palace_ritz", ai_hooks, max_hooks=5)
    print(f"Hooks fusionnés: {merged}")
    
    # Test 4: Merge hashtags
    print("\n4. Test fusion hashtags (mode mix)...")
    ai_tags = ["luxury", "paris", "travel", "lifestyle"]
    merged_tags = merge_hashtags_with_profile("test_palace_ritz", ai_tags, max_tags=10)
    print(f"Hashtags fusionnés: {' '.join(merged_tags)}")
    
    # Test 5: Injection slogan
    print("\n5. Test injection slogan...")
    caption = "Découvrez notre établissement d'exception au cœur de Paris."
    with_slogan = inject_slogan_into_caption(caption, "test_palace_ritz")
    print(f"Caption avec slogan:\n{with_slogan}")
    
    # Test 6: Liste clients
    print("\n6. Liste des clients:")
    clients = list_all_clients()
    for client in clients:
        print(f"  - {client}")
    
    print("\n" + "="*70)
    print("✓ TESTS TERMINÉS")
    print("="*70)

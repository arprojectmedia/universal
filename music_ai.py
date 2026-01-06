# -*- coding: utf-8 -*-
"""
Module MUSIQUE INTELLIGENTE - Sélection musicale adaptée à TOUS les business
=============================================================================

Ce module détecte automatiquement le style d'établissement et sélectionne
une musique d'ambiance adaptée selon le type de business.

Caractéristiques:
- Détection automatique du type d'établissement
- Support de TOUS les types de business (palace, fast_food, gym, tattoo, etc.)
- Listes "avoid" spécifiques par business (palace évite rap, gym évite zen, etc.)
- Musiques libres ou générées IA uniquement
- Volume adaptatif selon contexte
- Support MODE SUPÉRIEUR (stories) et MODE PRESTIGE (vidéos drone 4K/8K)

Utilisation MODE SUPÉRIEUR:
    from music_ai import auto_apply_music_to_story
    
    success, output = auto_apply_music_to_story(
        video_path="story.mp4",
        client_name="Burger King Paris",
        volume=0.65
    )

Utilisation MODE PRESTIGE:
    from music_ai import apply_music_to_prestige_video
    
    success, output = apply_music_to_prestige_video(
        video_path="drone_4k.mp4",
        client_name="Fitness Club Premium",
        enable_prestige_music=True
    )

Business supportés:
- palace, spa, resto_gastro: Musique raffinée (piano, jazz, zen)
- fast_food, streetwear: Musique dynamique/urbaine
- salle_sport: Musique énergique (workout, edm, rock motivational)
- garage_auto, tattoo: Rock/alternative
- salon_coiffure, boutique: Modern soft/indie
- hotel, luxe: Lounge/ambiance premium

Auteur: Assistant
Date: 2025-11-17
Version: 2.0
"""

import os
import json
import re
import subprocess
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path


# ============================================================================
# CONFIGURATION
# ============================================================================

# Chemins
MUSIC_AI_DIR = Path(__file__).parent / "assets" / "music_ai"
MUSIC_TAGS_FILE = MUSIC_AI_DIR / "music_tags.json"
MUSIC_LIBRARY_DIR = MUSIC_AI_DIR / "library"
SELECTED_MUSIC_FILE = MUSIC_AI_DIR / "selected_music.mp3"

# Volume par défaut
DEFAULT_VOLUME = 0.65

# Mots-clés pour détection de style (ordre de priorité)
STYLE_KEYWORDS = {
    "palace": ["palace", "palais", "château", "royal", "ritz", "plaza"],
    "hotel": ["hotel", "hôtel", "resort", "lodge", "auberge", "grand hotel"],
    "spa": ["spa", "thalasso", "bien-être", "wellness", "massage", "balnéo"],
    "resto_gastro": ["gastronomique", "gastro", "étoilé", "michelin", "fine dining", "restaurant"],
    "fast_food": ["fast", "burger", "kebab", "tacos", "sandwicherie", "snack"],
    "salon_coiffure": ["coiffeur", "salon", "hair", "coiffure", "barbier", "barber"],
    "salle_sport": ["fitness", "gym", "sport", "musculation", "crossfit", "salle"],
    "garage_auto": ["garage", "auto", "mécanique", "carrosserie", "automobile"],
    "tattoo": ["tattoo", "tatouage", "ink", "piercing", "studio"],
    "streetwear": ["streetwear", "urban", "sneakers", "hype", "street"],
    "boutique": ["boutique", "shop", "magasin", "store", "concept store"],
    "luxe": ["luxe", "luxury", "prestige", "haute", "premium", "exclusive", "vip"]
}


# ============================================================================
# CHARGEMENT CONFIGURATION
# ============================================================================

def load_music_tags() -> Dict:
    """
    Charge la configuration des tags musicaux depuis JSON.
    
    Returns:
        Dictionnaire avec tags par catégorie
    """
    try:
        if MUSIC_TAGS_FILE.exists():
            with open(MUSIC_TAGS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            print(f"⚠ Fichier tags non trouvé: {MUSIC_TAGS_FILE}")
            return _get_default_tags()
    except Exception as e:
        print(f"⚠ Erreur chargement tags: {e}")
        return _get_default_tags()


def _get_default_tags() -> Dict:
    """Retourne configuration par défaut si fichier absent."""
    return {
        "default": {
            "tags": ["ambient", "soft_instrumental", "calm"],
            "mood": "neutral",
            "tone": "calme",
            "description": "Ambiance neutre et professionnelle",
            "avoid": ["explicit", "aggressive", "extreme"]
        }
    }


# ============================================================================
# DÉTECTION DE STYLE
# ============================================================================

def detect_style_from_client(
    client_name: str,
    category: Optional[str] = None
) -> str:
    """
    Détecte automatiquement le style d'établissement à partir du nom client.
    
    Args:
        client_name: Nom de l'établissement (ex: "Le Grand Hotel Paris")
        category: Catégorie fournie manuellement (optionnel)
    
    Returns:
        Style détecté ("palace", "spa", "restaurant", etc.)
    
    Example:
        >>> detect_style_from_client("Spa Nuxe Paris")
        "spa"
        >>> detect_style_from_client("Bistrot Le Louis", "restaurant")
        "restaurant"
    """
    if not client_name:
        return "default"
    
    # Normalise le nom (minuscules, sans accents)
    name_lower = client_name.lower()
    
    # Si catégorie fournie et valide, utilise-la directement
    if category:
        category_lower = category.lower()
        if category_lower in STYLE_KEYWORDS:
            print(f"✓ Style détecté via catégorie: {category_lower}")
            return category_lower
    
    # Détection par mots-clés dans le nom
    scores = {}
    for style, keywords in STYLE_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            if keyword in name_lower:
                score += 1
        if score > 0:
            scores[style] = score
    
    # Retourne le style avec le meilleur score
    if scores:
        best_style = max(scores, key=scores.get)
        print(f"✓ Style détecté: {best_style} (score: {scores[best_style]})")
        return best_style
    
    print(f"⚠ Aucun style détecté, utilisation de 'default'")
    return "default"


def select_music_tags(style: str) -> List[str]:
    """
    Sélectionne les tags musicaux appropriés pour un style.
    
    Args:
        style: Style d'établissement ("palace", "spa", etc.)
    
    Returns:
        Liste de tags musicaux
    
    Example:
        >>> select_music_tags("palace")
        ["luxury", "piano", "strings", "ambient", "soft_chill"]
    """
    tags_config = load_music_tags()
    
    # Récupère les tags du style ou default
    if style in tags_config:
        style_data = tags_config[style]
        if isinstance(style_data, dict) and "tags" in style_data:
            tags = style_data["tags"]
            print(f"✓ Tags sélectionnés pour '{style}': {', '.join(tags)}")
            return tags
    
    # Fallback sur default
    if "default" in tags_config:
        default_data = tags_config["default"]
        if isinstance(default_data, dict) and "tags" in default_data:
            tags = default_data["tags"]
            print(f"⚠ Style '{style}' non trouvé, utilisation tags default: {', '.join(tags)}")
            return tags
    
    # Fallback ultime
    print(f"⚠ Configuration introuvable, utilisation tags génériques")
    return ["ambient", "soft", "calm"]


def is_music_blacklisted(music_name: str, business_type: str = "default", profile: Optional[Dict[str, Any]] = None) -> bool:
    """
    Vérifie si une musique contient des tags à éviter pour ce business.
    
    Args:
        music_name: Nom ou chemin du fichier musique
        business_type: Type de business (palace, spa, fast_food, etc.)
        profile: Profil client optionnel avec forbidden_styles
    
    Returns:
        True si musique à éviter pour ce business
    """
    tags_config = load_music_tags()
    
    # Récupère la liste "avoid" du business_type
    avoid_list = []
    if business_type in tags_config:
        business_data = tags_config[business_type]
        if isinstance(business_data, dict):
            avoid_list = business_data.get("avoid", [])
    
    # Ajouter les styles interdits du profil (priorité)
    if profile and "music_preferences" in profile:
        forbidden = profile["music_preferences"].get("forbidden_styles", [])
        avoid_list.extend(forbidden)
    
    # Fallback: vérifie aussi blacklist globale si présente (rétro-compatibilité)
    global_blacklist = tags_config.get("blacklist", [])
    avoid_list.extend(global_blacklist)
    
    music_name_lower = music_name.lower()
    
    for banned_tag in avoid_list:
        if banned_tag in music_name_lower:
            print(f"⚠ Musique à éviter pour {business_type} (tag: {banned_tag}): {music_name}")
            return True
    
    return False


# ============================================================================
# SÉLECTION DE MUSIQUE
# ============================================================================

def pick_music_from_library(
    tags: List[str],
    mood: str = "soft",
    business_type: str = "default",
    library_dir: Optional[Path] = None,
    profile: Optional[Dict[str, Any]] = None
) -> Optional[Path]:
    """
    Sélectionne une musique dans la bibliothèque selon les tags.
    
    Args:
        tags: Liste de tags recherchés
        mood: Ambiance désirée ("soft", "elegant", "zen", etc.)
        business_type: Type de business pour filtrer les musiques à éviter
        library_dir: Dossier de la bibliothèque musicale
        profile: Profil client optionnel avec préférences musicales
    
    Returns:
        Chemin vers la musique sélectionnée, ou None si aucune
    
    Note:
        Cette fonction cherche dans assets/music_ai/library/
        Si aucune musique n'est trouvée, retourne None
    """
    if library_dir is None:
        library_dir = MUSIC_LIBRARY_DIR
    
    # Crée le dossier si inexistant
    library_dir.mkdir(parents=True, exist_ok=True)
    
    # Liste les fichiers audio
    audio_extensions = [".mp3", ".wav", ".m4a", ".ogg"]
    music_files = []
    
    for ext in audio_extensions:
        music_files.extend(list(library_dir.glob(f"*{ext}")))
    
    if not music_files:
        print(f"⚠ Aucune musique trouvée dans: {library_dir}")
        return None
    
    # Récupérer styles préférés du profil
    preferred_styles = []
    if profile and "music_preferences" in profile:
        preferred_styles = profile["music_preferences"].get("preferred_styles", [])
    
    # Score chaque fichier selon les tags
    scored_files = []
    for music_file in music_files:
        # Vérifie blacklist spécifique au business + profil
        if is_music_blacklisted(music_file.name, business_type, profile):
            continue
        
        # Calcule score
        score = 0
        filename_lower = music_file.stem.lower()
        
        # Bonus pour styles préférés du profil
        for pref_style in preferred_styles:
            if pref_style.lower() in filename_lower:
                score += 5  # Bonus important
        
        for tag in tags:
            if tag.lower() in filename_lower:
                score += 2
        
        if mood.lower() in filename_lower:
            score += 3
        
        if score > 0:
            scored_files.append((music_file, score))
    
    # Retourne la musique avec le meilleur score
    if scored_files:
        scored_files.sort(key=lambda x: x[1], reverse=True)
        selected = scored_files[0][0]
        print(f"✓ Musique sélectionnée: {selected.name} (score: {scored_files[0][1]})")
        return selected
    
    # Aucune musique ne match, prend la première non-blacklistée pour ce business
    for music_file in music_files:
        if not is_music_blacklisted(music_file.name, business_type, profile):
            print(f"⚠ Aucun match parfait, sélection par défaut: {music_file.name}")
            return music_file
    
    print(f"⚠ Toutes les musiques sont à éviter pour business_type={business_type}")
    return None


def generate_placeholder_music(
    output_path: Path,
    duration: float = 30.0,
    tags: Optional[List[str]] = None
) -> bool:
    """
    Génère une musique placeholder silencieuse si aucune musique disponible.
    
    Args:
        output_path: Chemin de sortie
        duration: Durée en secondes
        tags: Tags pour le nom de fichier
    
    Returns:
        True si succès
    """
    try:
        # Génère audio silencieux avec FFmpeg
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"anullsrc=r=44100:cl=stereo",
            "-t", str(duration),
            "-c:a", "libmp3lame",
            "-b:a", "128k",
            str(output_path)
        ]
        
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode == 0 and output_path.exists():
            print(f"✓ Musique placeholder générée: {output_path}")
            return True
        else:
            print(f"⚠ Erreur génération placeholder: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"⚠ Erreur génération placeholder: {e}")
        return False


# ============================================================================
# APPLICATION MUSIQUE À LA VIDÉO
# ============================================================================

def apply_music_to_story(
    video_path: str,
    music_path: Optional[str] = None,
    volume: float = DEFAULT_VOLUME,
    output_path: Optional[str] = None,
    fade_in: float = 2.0,
    fade_out: float = 2.0
) -> Tuple[bool, str]:
    """
    Applique une musique de fond à une vidéo story.
    
    Args:
        video_path: Chemin de la vidéo source
        music_path: Chemin de la musique (None = auto-sélection)
        volume: Volume de la musique (0.0-1.0, défaut: 0.65)
        output_path: Chemin de sortie (None = remplace l'original)
        fade_in: Durée fade-in en secondes
        fade_out: Durée fade-out en secondes
    
    Returns:
        (success: bool, output_path: str)
    
    Example:
        success, output = apply_music_to_story(
            video_path="story.mp4",
            music_path="music.mp3",
            volume=0.65
        )
    """
    if not os.path.exists(video_path):
        print(f"✗ Vidéo introuvable: {video_path}")
        return False, video_path
    
    # Si pas de musique fournie, cherche selected_music.mp3
    if music_path is None:
        if SELECTED_MUSIC_FILE.exists():
            music_path = str(SELECTED_MUSIC_FILE)
        else:
            print(f"⚠ Aucune musique fournie et selected_music.mp3 introuvable")
            return False, video_path
    
    if not os.path.exists(music_path):
        print(f"✗ Musique introuvable: {music_path}")
        return False, video_path
    
    # Chemin de sortie
    if output_path is None:
        video_dir = os.path.dirname(video_path)
        video_name = os.path.basename(video_path)
        video_stem = os.path.splitext(video_name)[0]
        output_path = os.path.join(video_dir, f"{video_stem}_with_music.mp4")
    
    print(f"\n🎵 Application musique à la story...")
    print(f"  Vidéo: {video_path}")
    print(f"  Musique: {music_path}")
    print(f"  Volume: {volume:.0%}")
    
    try:
        # Construit commande FFmpeg
        # Mix audio vidéo + musique avec fade in/out
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", music_path,
            "-filter_complex",
            f"[1:a]volume={volume},"
            f"afade=t=in:st=0:d={fade_in},"
            f"afade=t=out:st={fade_out}:d={fade_out}[music];"
            f"[0:a][music]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode == 0 and os.path.exists(output_path):
            file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"✓ Story avec musique: {output_path}")
            print(f"  Taille: {file_size_mb:.1f} MB")
            return True, output_path
        else:
            print(f"✗ Erreur FFmpeg: {result.stderr}")
            return False, video_path
    
    except Exception as e:
        print(f"✗ Erreur application musique: {e}")
        return False, video_path


# ============================================================================
# PIPELINE COMPLET
# ============================================================================

def auto_apply_music_to_story(
    video_path: str,
    client_name: str,
    category: Optional[str] = None,
    mood: str = "soft",
    volume: float = DEFAULT_VOLUME,
    output_path: Optional[str] = None,
    client_id: Optional[str] = None
) -> Tuple[bool, str]:
    """
    Pipeline complet: détection style + sélection musique + application.
    
    Args:
        video_path: Chemin de la vidéo story
        client_name: Nom de l'établissement
        category: Catégorie (optionnel)
        mood: Ambiance désirée
        volume: Volume musique
        output_path: Chemin de sortie (None = auto)
        client_id: ID du profil client (optionnel)
    
    Returns:
        (success: bool, output_path: str)
    """
    print(f"\n{'='*70}")
    print(f"🎵 MUSIQUE INTELLIGENTE - Mode Supérieur")
    print(f"{'='*70}")
    
    # Charger profil client si fourni
    profile = None
    if client_id:
        try:
            from client_profiles import load_client_profile
            profile = load_client_profile(client_id)
            print(f"✓ Profil client chargé: {client_id}")
        except ImportError:
            print(f"⚠ Module client_profiles non disponible")
    
    # ÉTAPE 1: Détection du style
    print(f"\n1. Détection du style d'établissement...")
    print(f"   Client: {client_name}")
    if category:
        print(f"   Catégorie: {category}")
    
    style = detect_style_from_client(client_name, category)
    
    # ÉTAPE 2: Sélection des tags
    print(f"\n2. Sélection des tags musicaux...")
    tags = select_music_tags(style)
    
    # ÉTAPE 3: Sélection de la musique
    print(f"\n3. Recherche musique dans la bibliothèque...")
    music_file = pick_music_from_library(tags, mood, business_type=style, profile=profile)
    
    if music_file is None:
        print(f"\n⚠ Aucune musique disponible dans la bibliothèque")
        print(f"   Génération d'une musique placeholder...")
        
        # Génère placeholder
        placeholder_path = MUSIC_AI_DIR / "placeholder_silence.mp3"
        if generate_placeholder_music(placeholder_path, duration=30.0, tags=tags):
            music_file = placeholder_path
        else:
            print(f"✗ Impossible de générer placeholder")
            return False, video_path
    
    # Copie la musique sélectionnée vers selected_music.mp3
    import shutil
    try:
        shutil.copy(str(music_file), str(SELECTED_MUSIC_FILE))
        print(f"✓ Musique copiée vers: {SELECTED_MUSIC_FILE}")
    except Exception as e:
        print(f"⚠ Erreur copie musique: {e}")
    
    # ÉTAPE 4: Application à la vidéo
    print(f"\n4. Application de la musique à la story...")
    success, final_path = apply_music_to_story(
        video_path=video_path,
        music_path=str(music_file),
        volume=volume,
        output_path=output_path,
        fade_in=2.0,
        fade_out=2.0
    )
    
    if success:
        print(f"\n{'='*70}")
        print(f"✓ MUSIQUE APPLIQUÉE AVEC SUCCÈS")
        print(f"{'='*70}")
    else:
        print(f"\n{'='*70}")
        print(f"✗ ERREUR APPLICATION MUSIQUE")
        print(f"{'='*70}")
    
    return success, final_path


# ============================================================================
# MODE PRESTIGE - VIDÉOS DRONE 4K/8K
# ============================================================================

def apply_music_to_prestige_video(
    video_path: str,
    client_name: str,
    category: Optional[str] = None,
    enable_prestige_music: bool = True,
    mood: str = "cinematic",
    volume: float = 0.55,
    output_path: Optional[str] = None,
    client_id: Optional[str] = None
) -> Tuple[bool, str]:
    """
    Applique une musique à une vidéo drone MODE PRESTIGE (4K/8K).
    
    Args:
        video_path: Chemin de la vidéo drone
        client_name: Nom de l'établissement
        category: Catégorie (optionnel)
        enable_prestige_music: Active/désactive la musique (défaut: True)
        mood: Ambiance désirée ("cinematic", "soft", "energetic")
        volume: Volume musique (défaut: 0.55 pour vidéos longues)
        output_path: Chemin de sortie (None = auto)
        client_id: ID du profil client (optionnel)
    
    Returns:
        (success: bool, output_path: str)
    
    Example:
        success, output = apply_music_to_prestige_video(
            video_path="drone_4k.mp4",
            client_name="Fitness Club Premium",
            enable_prestige_music=True,
            mood="energetic",
            volume=0.60,
            client_id="fitness_club_premium"
        )
    """
    # Si musique désactivée, retourne la vidéo originale
    if not enable_prestige_music:
        print(f"⊘ Musique PRESTIGE désactivée (enable_prestige_music=False)")
        return True, video_path
    
    print(f"\n{'='*70}")
    print(f"🎵 MUSIQUE INTELLIGENTE - Mode Prestige (Drone 4K/8K)")
    print(f"{'='*70}")
    
    # Charger profil client si fourni
    profile = None
    if client_id:
        try:
            from client_profiles import load_client_profile
            profile = load_client_profile(client_id)
            print(f"✓ Profil client chargé: {client_id}")
        except ImportError:
            print(f"⚠ Module client_profiles non disponible")
    
    # ÉTAPE 1: Détection du style
    print(f"\n1. Détection du style d'établissement...")
    print(f"   Client: {client_name}")
    if category:
        print(f"   Catégorie: {category}")
    
    style = detect_style_from_client(client_name, category)
    
    # ÉTAPE 2: Sélection des tags
    print(f"\n2. Sélection des tags musicaux...")
    tags = select_music_tags(style)
    
    # ÉTAPE 3: Sélection de la musique
    print(f"\n3. Recherche musique dans la bibliothèque...")
    music_file = pick_music_from_library(tags, mood, business_type=style, profile=profile)
    
    if music_file is None:
        print(f"\n⚠ Aucune musique disponible dans la bibliothèque")
        print(f"   Génération d'une musique placeholder...")
        
        # Génère placeholder
        placeholder_path = MUSIC_AI_DIR / "placeholder_prestige.mp3"
        if generate_placeholder_music(placeholder_path, duration=60.0, tags=tags):
            music_file = placeholder_path
        else:
            print(f"✗ Impossible de générer placeholder")
            return False, video_path
    
    # ÉTAPE 4: Application à la vidéo
    print(f"\n4. Application de la musique à la vidéo drone...")
    success, final_path = apply_music_to_story(
        video_path=video_path,
        music_path=str(music_file),
        volume=volume,
        output_path=output_path,
        fade_in=3.0,  # Fade plus long pour vidéos prestige
        fade_out=3.0
    )
    
    if success:
        print(f"\n{'='*70}")
        print(f"✓ MUSIQUE PRESTIGE APPLIQUÉE AVEC SUCCÈS")
        print(f"{'='*70}")
    else:
        print(f"\n{'='*70}")
        print(f"✗ ERREUR APPLICATION MUSIQUE PRESTIGE")
        print(f"{'='*70}")
    
    return success, final_path


# ============================================================================
# UTILITAIRES
# ============================================================================

def list_available_styles() -> List[str]:
    """Liste les styles disponibles."""
    tags_config = load_music_tags()
    styles = [k for k in tags_config.keys() if k not in ["blacklist", "default"]]
    styles.append("default")
    return styles


def get_style_description(style: str) -> str:
    """Retourne la description d'un style."""
    tags_config = load_music_tags()
    if style in tags_config:
        style_data = tags_config[style]
        if isinstance(style_data, dict):
            return style_data.get("description", "Aucune description")
    return "Style inconnu"


# ============================================================================
# TEST ET DÉMONSTRATION
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("TEST MODULE MUSIQUE INTELLIGENTE")
    print("=" * 70)
    
    # Test 1: Détection de style
    print("\n1. Test détection de style...")
    test_clients = [
        ("Le Grand Hotel Paris", "hotel"),
        ("Spa Nuxe Montpellier", None),
        ("Bistrot Le Louis", "restaurant"),
        ("Coiffeur Tendance", None),
        ("Boutique Luxe Avenue", "boutique")
    ]
    
    for client_name, category in test_clients:
        style = detect_style_from_client(client_name, category)
        print(f"  '{client_name}' → {style}")
    
    # Test 2: Sélection tags
    print("\n2. Test sélection tags...")
    for style in ["palace", "spa", "restaurant", "default"]:
        tags = select_music_tags(style)
        print(f"  {style}: {tags}")
    
    # Test 3: Blacklist
    print("\n3. Test blacklist...")
    test_music_names = [
        "ambient_piano_soft.mp3",
        "rnb_beats_2024.mp3",
        "lounge_chill_deep.mp3",
        "hard_rock_metal.mp3"
    ]
    
    for music_name in test_music_names:
        is_banned = is_music_blacklisted(music_name)
        status = "❌ BLACKLISTÉ" if is_banned else "✓ OK"
        print(f"  {music_name}: {status}")
    
    # Test 4: Liste styles disponibles
    print("\n4. Styles disponibles:")
    styles = list_available_styles()
    for style in styles:
        desc = get_style_description(style)
        print(f"  - {style}: {desc}")
    
    print("\n" + "=" * 70)
    print("✓ TESTS TERMINÉS")
    print("=" * 70)

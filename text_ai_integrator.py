#!/usr/bin/env python3
"""
text_ai_integrator.py

Couche d'intégration SAFE pour le module TEXTE IA PREMIUM.
Permet d'injecter du texte généré dans les workflows MODE SUPÉRIEUR et MODE PRESTIGE
SANS casser le système existant.

Ce module fait le pont entre text_ai.py et les pipelines existants.
"""

import os
from typing import Optional, Dict, Any, Tuple


# ============================================================================
# IMPORTS CONDITIONNELS (NO CRASH)
# ============================================================================

try:
    from text_ai import generate_complete_text, generate_hooks, generate_hashtags, generate_slogan, compose_caption
    TEXT_AI_MODULE_AVAILABLE = True
except ImportError:
    TEXT_AI_MODULE_AVAILABLE = False
    print("⚠ Module text_ai non disponible")

try:
    from client_profiles import load_client_profile
    CLIENT_PROFILES_AVAILABLE = True
except ImportError:
    CLIENT_PROFILES_AVAILABLE = False
    print("⚠ Module client_profiles non disponible")


# ============================================================================
# FONCTION PRINCIPALE : RÉCUPÉRER LE CAPTION FINAL
# ============================================================================

def get_final_caption(
    client_id: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None
) -> Tuple[bool, str]:
    """
    Génère un caption complet pour MODE SUPÉRIEUR ou MODE PRESTIGE.
    
    Args:
        client_id: ID du profil client (optionnel)
        context: Contexte de génération:
            - business_type: Type d'entreprise
            - content_type: "prestige" ou "superieur"
            - mood: Ambiance
            - theme: Thème (optionnel)
    
    Returns:
        (success: bool, caption: str)
    
    Example:
        >>> success, caption = get_final_caption(
        ...     client_id="palace_ritz",
        ...     context={"business_type": "palace", "content_type": "prestige"}
        ... )
    """
    # Si module text_ai non disponible, retourner caption par défaut
    if not TEXT_AI_MODULE_AVAILABLE:
        return False, "Découvrez notre univers.\n\n#Excellence #Quality #Service"
    
    # Charger profil client si fourni
    client_profile = None
    if client_id and CLIENT_PROFILES_AVAILABLE:
        try:
            client_profile = load_client_profile(client_id)
            print(f"✓ Profil client chargé: {client_id}")
        except Exception as e:
            print(f"⚠ Erreur chargement profil: {e}")
    
    # Contexte par défaut si non fourni
    if not context:
        context = {
            "business_type": "autre",
            "content_type": "superieur",
            "mood": "professional"
        }
    
    # Si profil chargé, synchroniser business_type
    if client_profile and "business_type" in client_profile:
        context["business_type"] = client_profile["business_type"]
    
    # Générer le package complet
    try:
        result = generate_complete_text(context, client_profile)
        caption = result["caption"]
        print(f"✓ Caption IA généré ({len(caption)} caractères)")
        return True, caption
    except Exception as e:
        print(f"✗ Erreur génération caption: {e}")
        return False, "Découvrez notre univers.\n\n#Excellence #Quality #Service"


# ============================================================================
# INJECTION DANS MODE SUPÉRIEUR (STORIES)
# ============================================================================

def inject_text_to_story(
    story_path: str,
    client_id: Optional[str] = None,
    business_type: str = "autre",
    save_caption: bool = True
) -> Tuple[bool, str, Optional[str]]:
    """
    Génère et sauvegarde un caption pour une story (MODE SUPÉRIEUR).
    
    Args:
        story_path: Chemin de la vidéo story
        client_id: ID du profil client (optionnel)
        business_type: Type d'entreprise (fallback si pas de profil)
        save_caption: Si True, sauvegarde caption dans .txt
    
    Returns:
        (success: bool, caption: str, caption_file: Optional[str])
    
    Example:
        >>> success, caption, file = inject_text_to_story(
        ...     story_path="output/story_fitness.mp4",
        ...     client_id="fitness_club",
        ...     business_type="salle_sport"
        ... )
    """
    print("\n" + "="*70)
    print("📝 GÉNÉRATION TEXTE IA - MODE SUPÉRIEUR")
    print("="*70)
    
    # Contexte pour story
    context = {
        "business_type": business_type,
        "content_type": "superieur",
        "mood": "engaging"
    }
    
    # Générer caption
    success, caption = get_final_caption(client_id, context)
    
    if not success:
        print("⚠ Caption par défaut utilisé")
    
    # Sauvegarder dans fichier .txt
    caption_file = None
    if save_caption and story_path:
        try:
            # Créer nom fichier caption
            base_name = os.path.splitext(story_path)[0]
            caption_file = f"{base_name}_caption.txt"
            
            with open(caption_file, "w", encoding="utf-8") as f:
                f.write(caption)
            
            print(f"✓ Caption sauvegardé: {caption_file}")
        except Exception as e:
            print(f"⚠ Erreur sauvegarde caption: {e}")
            caption_file = None
    
    print("="*70)
    return success, caption, caption_file


# ============================================================================
# INJECTION DANS MODE PRESTIGE (DRONE 4K/8K)
# ============================================================================

def inject_text_to_prestige(
    video_path: str,
    client_id: Optional[str] = None,
    business_type: str = "autre",
    save_caption: bool = True
) -> Tuple[bool, str, Optional[str]]:
    """
    Génère et sauvegarde un caption pour une vidéo drone (MODE PRESTIGE).
    
    Args:
        video_path: Chemin de la vidéo drone
        client_id: ID du profil client (optionnel)
        business_type: Type d'entreprise (fallback si pas de profil)
        save_caption: Si True, sauvegarde caption dans .txt
    
    Returns:
        (success: bool, caption: str, caption_file: Optional[str])
    
    Example:
        >>> success, caption, file = inject_text_to_prestige(
        ...     video_path="output/palace_4k.mp4",
        ...     client_id="palace_ritz",
        ...     business_type="palace"
        ... )
    """
    print("\n" + "="*70)
    print("📝 GÉNÉRATION TEXTE IA - MODE PRESTIGE")
    print("="*70)
    
    # Contexte pour prestige
    context = {
        "business_type": business_type,
        "content_type": "prestige",
        "mood": "cinematic"
    }
    
    # Générer caption
    success, caption = get_final_caption(client_id, context)
    
    if not success:
        print("⚠ Caption par défaut utilisé")
    
    # Sauvegarder dans fichier .txt
    caption_file = None
    if save_caption and video_path:
        try:
            # Créer nom fichier caption
            base_name = os.path.splitext(video_path)[0]
            caption_file = f"{base_name}_caption.txt"
            
            with open(caption_file, "w", encoding="utf-8") as f:
                f.write(caption)
            
            print(f"✓ Caption sauvegardé: {caption_file}")
        except Exception as e:
            print(f"⚠ Erreur sauvegarde caption: {e}")
            caption_file = None
    
    print("="*70)
    return success, caption, caption_file


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def is_text_ai_available() -> bool:
    """Vérifie si le module text_ai est disponible."""
    return TEXT_AI_MODULE_AVAILABLE


def get_quick_caption(business_type: str, content_type: str = "superieur") -> str:
    """
    Génère rapidement un caption sans profil client.
    
    Args:
        business_type: Type d'entreprise
        content_type: "prestige" ou "superieur"
    
    Returns:
        Caption généré
    """
    context = {
        "business_type": business_type,
        "content_type": content_type,
        "mood": "professional"
    }
    success, caption = get_final_caption(None, context)
    return caption


def preview_caption(client_id: Optional[str] = None, business_type: str = "autre") -> None:
    """
    Affiche un aperçu du caption qui serait généré.
    
    Args:
        client_id: ID du profil client (optionnel)
        business_type: Type d'entreprise
    """
    print("\n" + "="*70)
    print("👁 APERÇU CAPTION")
    print("="*70)
    
    context = {
        "business_type": business_type,
        "content_type": "prestige",
        "mood": "elegant"
    }
    
    success, caption = get_final_caption(client_id, context)
    
    print("\nCaption généré:")
    print("-" * 70)
    print(caption)
    print("-" * 70)
    print(f"\nLongueur: {len(caption)} caractères")
    print("="*70)


# ============================================================================
# TESTS
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("TEST MODULE TEXT_AI_INTEGRATOR")
    print("="*70)
    
    # Test 1: Vérifier disponibilité
    print("\n1. Vérification modules...")
    print(f"   text_ai disponible: {TEXT_AI_MODULE_AVAILABLE}")
    print(f"   client_profiles disponible: {CLIENT_PROFILES_AVAILABLE}")
    
    # Test 2: Caption simple sans profil
    print("\n2. Test caption simple (hotel)...")
    caption = get_quick_caption("hotel", "superieur")
    print(f"   Longueur: {len(caption)} caractères")
    print(f"   Aperçu: {caption[:50]}...")
    
    # Test 3: Caption avec contexte
    print("\n3. Test get_final_caption (salle_sport)...")
    context = {"business_type": "salle_sport", "content_type": "superieur", "mood": "energetic"}
    success, caption = get_final_caption(None, context)
    print(f"   Succès: {success}")
    print(f"   Longueur: {len(caption)} caractères")
    
    # Test 4: Simulation story
    print("\n4. Test inject_text_to_story (simulation)...")
    success, caption, file = inject_text_to_story(
        story_path="test_story.mp4",
        business_type="tattoo",
        save_caption=False  # Ne pas créer de fichier en test
    )
    print(f"   Succès: {success}")
    print(f"   Caption preview: {caption[:80]}...")
    
    # Test 5: Simulation prestige
    print("\n5. Test inject_text_to_prestige (simulation)...")
    success, caption, file = inject_text_to_prestige(
        video_path="test_drone.mp4",
        business_type="palace",
        save_caption=False  # Ne pas créer de fichier en test
    )
    print(f"   Succès: {success}")
    print(f"   Caption preview: {caption[:80]}...")
    
    # Test 6: Preview
    print("\n6. Test preview_caption (resto_gastro)...")
    preview_caption(None, "resto_gastro")
    
    print("\n" + "="*70)
    print("✓ TESTS TERMINÉS")
    print("="*70)

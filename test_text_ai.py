#!/usr/bin/env python3
"""
test_text_ai.py

Tests unitaires pour le module TEXTE IA PREMIUM.
Vérifie toutes les fonctions sans impacter le système existant.
"""

from text_ai import (
    generate_hooks, generate_hashtags, generate_slogan,
    compose_caption, generate_complete_text,
    _normalize_hashtags, _is_hashtag_allowed
)


def test_hooks_generation():
    """Test génération de hooks."""
    print("\n" + "="*70)
    print("TEST 1: GÉNÉRATION HOOKS")
    print("="*70)
    
    # Test sans profil
    context = {"business_type": "palace", "content_type": "prestige", "mood": "elegant"}
    hooks = generate_hooks(context)
    
    assert len(hooks) == 5, f"Attendu 5 hooks, reçu {len(hooks)}"
    assert all(isinstance(h, str) for h in hooks), "Tous les hooks doivent être des strings"
    assert all(len(h) > 10 for h in hooks), "Hooks trop courts"
    
    print(f"✓ {len(hooks)} hooks générés")
    for i, hook in enumerate(hooks, 1):
        print(f"  {i}. {hook}")
    
    # Test avec profil (mode mix)
    profile = {
        "favorite_hooks": ["Hook favori 1", "Hook favori 2"],
        "hooks_mode": "mix"
    }
    hooks_mix = generate_hooks(context, profile)
    
    assert "Hook favori 1" in hooks_mix, "Favoris non inclus en mode mix"
    assert "Hook favori 2" in hooks_mix, "Favoris non inclus en mode mix"
    print(f"\n✓ Mode MIX: {len(hooks_mix)} hooks (favoris inclus)")
    
    # Test mode manual_only
    profile["hooks_mode"] = "manual_only"
    hooks_manual = generate_hooks(context, profile)
    
    assert len(hooks_manual) == 2, "Mode manual_only doit retourner uniquement les favoris"
    print(f"✓ Mode MANUAL_ONLY: {len(hooks_manual)} hooks (favoris seulement)")


def test_hashtags_generation():
    """Test génération de hashtags."""
    print("\n" + "="*70)
    print("TEST 2: GÉNÉRATION HASHTAGS")
    print("="*70)
    
    # Test sans profil
    context = {"business_type": "salle_sport", "content_type": "superieur"}
    tags = generate_hashtags(context)
    
    assert 12 <= len(tags) <= 20, f"Attendu 12-20 tags, reçu {len(tags)}"
    assert all(t.startswith("#") for t in tags), "Tous les tags doivent commencer par #"
    assert "#Fitness" in tags or "#Gym" in tags, "Tags sectoriels manquants"
    
    print(f"✓ {len(tags)} hashtags générés")
    print(f"  {' '.join(tags[:8])}")
    
    # Vérifier banlist
    for tag in tags:
        tag_clean = tag.lstrip("#").lower()
        assert tag_clean not in ["fyp", "foryou", "follow"], "Banlist non respectée"
    
    print("✓ Banlist respectée (pas de #fyp, #follow, etc.)")
    
    # Test avec profil (mode mix)
    profile = {
        "favorite_hashtags": ["#MonTag", "#Premium"],
        "hashtags_mode": "mix"
    }
    tags_mix = generate_hashtags(context, profile)
    
    assert "#MonTag" in tags_mix, "Favoris non inclus en mode mix"
    print(f"✓ Mode MIX: favoris inclus")


def test_slogan_generation():
    """Test génération de slogan."""
    print("\n" + "="*70)
    print("TEST 3: GÉNÉRATION SLOGAN")
    print("="*70)
    
    # Test sans profil
    slogan = generate_slogan({"business_type": "palace"})
    
    assert isinstance(slogan, str), "Slogan doit être une string"
    assert len(slogan) > 5, "Slogan trop court"
    assert len(slogan) < 80, "Slogan trop long"
    
    print(f"✓ Slogan généré: \"{slogan}\"")
    
    # Test avec slogan fixe dans profil
    profile = {"slogan": "Mon Slogan Personnalisé"}
    slogan_fixed = generate_slogan(profile)
    
    assert slogan_fixed == "Mon Slogan Personnalisé", "Slogan fixe non retourné"
    print(f"✓ Slogan fixe respecté: \"{slogan_fixed}\"")


def test_caption_composition():
    """Test composition de caption."""
    print("\n" + "="*70)
    print("TEST 4: COMPOSITION CAPTION")
    print("="*70)
    
    hooks = ["Hook principal test"]
    hashtags = ["#Test1", "#Test2", "#Test3"]
    slogan = "Slogan Test"
    context = {"content_type": "prestige"}
    
    caption = compose_caption(hooks, hashtags, slogan, context)
    
    assert "Hook principal test" in caption, "Hook principal manquant"
    assert "#Test1" in caption, "Hashtags manquants"
    assert "Slogan Test" in caption, "Slogan manquant"
    assert len(caption.split("\n")) >= 3, "Caption mal formaté"
    
    print("✓ Caption composé correctement:")
    print("-" * 70)
    print(caption)
    print("-" * 70)


def test_complete_package():
    """Test génération package complet."""
    print("\n" + "="*70)
    print("TEST 5: PACKAGE COMPLET")
    print("="*70)
    
    context = {"business_type": "resto_gastro", "content_type": "prestige", "mood": "elegant"}
    profile = {
        "business_type": "resto_gastro",
        "slogan": "L'Art Culinaire",
        "favorite_hooks": ["Notre spécialité"],
        "favorite_hashtags": ["#MonResto"],
        "hooks_mode": "mix",
        "hashtags_mode": "mix"
    }
    
    result = generate_complete_text(context, profile)
    
    assert "hooks" in result, "Clé hooks manquante"
    assert "hashtags" in result, "Clé hashtags manquante"
    assert "slogan" in result, "Clé slogan manquante"
    assert "caption" in result, "Clé caption manquante"
    
    assert len(result["hooks"]) == 5, "Nombre de hooks incorrect"
    assert 12 <= len(result["hashtags"]) <= 20, "Nombre de hashtags incorrect"
    assert result["slogan"] == "L'Art Culinaire", "Slogan incorrect"
    
    print(f"✓ Package généré:")
    print(f"  - Hooks: {len(result['hooks'])}")
    print(f"  - Hashtags: {len(result['hashtags'])}")
    print(f"  - Slogan: {result['slogan']}")
    print(f"  - Caption: {len(result['caption'])} caractères")


def test_hashtag_normalization():
    """Test normalisation hashtags."""
    print("\n" + "="*70)
    print("TEST 6: NORMALISATION HASHTAGS")
    print("="*70)
    
    # Tags sans #
    tags = ["test", "luxury", "hotel"]
    normalized = _normalize_hashtags(tags)
    
    assert all(t.startswith("#") for t in normalized), "# non ajouté"
    print(f"✓ Tags normalisés: {' '.join(normalized)}")
    
    # Tags avec espaces
    tags_spaces = ["# test space", "#hotel paris"]
    normalized_spaces = _normalize_hashtags(tags_spaces)
    
    assert all(" " not in t for t in normalized_spaces), "Espaces non supprimés"
    print(f"✓ Espaces supprimés: {' '.join(normalized_spaces)}")


def test_banlist():
    """Test banlist hashtags."""
    print("\n" + "="*70)
    print("TEST 7: BANLIST HASHTAGS")
    print("="*70)
    
    banned_tags = ["#fyp", "#foryou", "#follow", "#like"]
    
    for tag in banned_tags:
        assert not _is_hashtag_allowed(tag), f"{tag} devrait être banni"
    
    print("✓ Banlist fonctionnelle:")
    print(f"  Tags interdits: {', '.join(banned_tags)}")
    
    # Tags autorisés
    allowed_tags = ["#Luxury", "#Hotel", "#Quality"]
    
    for tag in allowed_tags:
        assert _is_hashtag_allowed(tag), f"{tag} devrait être autorisé"
    
    print(f"✓ Tags autorisés: {', '.join(allowed_tags)}")


def test_business_types_coverage():
    """Test couverture de tous les types d'entreprises."""
    print("\n" + "="*70)
    print("TEST 8: COUVERTURE TYPES D'ENTREPRISES")
    print("="*70)
    
    business_types = [
        "palace", "hotel", "spa", "luxe", "resto_gastro", "fast_food",
        "salon_coiffure", "coiffeur", "salle_sport", "gym", "tattoo",
        "streetwear", "garage_auto", "boutique", "commerce", "autre"
    ]
    
    for biz_type in business_types:
        context = {"business_type": biz_type, "content_type": "superieur"}
        
        hooks = generate_hooks(context)
        tags = generate_hashtags(context)
        slogan = generate_slogan({"business_type": biz_type})
        
        assert len(hooks) == 5, f"Hooks manquants pour {biz_type}"
        assert len(tags) >= 12, f"Hashtags manquants pour {biz_type}"
        assert len(slogan) > 0, f"Slogan manquant pour {biz_type}"
    
    print(f"✓ {len(business_types)} types d'entreprises testés")
    print("✓ Hooks, hashtags et slogans générés pour tous")


def run_all_tests():
    """Exécute tous les tests."""
    print("\n" + "="*70)
    print("🧪 TESTS UNITAIRES - TEXTE IA PREMIUM")
    print("="*70)
    
    try:
        test_hooks_generation()
        test_hashtags_generation()
        test_slogan_generation()
        test_caption_composition()
        test_complete_package()
        test_hashtag_normalization()
        test_banlist()
        test_business_types_coverage()
        
        print("\n" + "="*70)
        print("✅ TOUS LES TESTS RÉUSSIS (8/8)")
        print("="*70)
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST ÉCHOUÉ: {e}")
        return False
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)

#!/usr/bin/env python3
"""
test_caption_without_profile.py

Tests de génération de captions SANS profils clients.
Vérifie que la génération IA pure fonctionne correctement
et que les fallbacks sont robustes.
"""

import sys
import os

# Import des modules
try:
    from text_ai import generate_complete_text, generate_hooks, generate_hashtags, generate_slogan, compose_caption
    TEXT_AI_OK = True
except ImportError as e:
    print(f"[ERREUR] Import impossible: {e}")
    TEXT_AI_OK = False
    sys.exit(1)


def test_caption_ia_pure():
    """Test génération caption 100% IA sans aucun profil"""
    print("\n" + "="*70)
    print("TEST 1: Caption 100% IA (aucun profil)")
    print("="*70)
    
    context = {
        "business_type": "palace",
        "content_type": "prestige",
        "mood": "elegant"
    }
    
    # Générer sans profil
    result = generate_complete_text(context, None)
    
    # Vérifications
    print(f"\n[CHECK] Hooks: {len(result['hooks'])}")
    assert len(result['hooks']) == 5, "5 hooks attendus"
    print(f"  [OK] 5 hooks générés")
    
    print(f"\n[CHECK] Hashtags: {len(result['hashtags'])}")
    assert 12 <= len(result['hashtags']) <= 20, "12-20 hashtags attendus"
    print(f"  [OK] {len(result['hashtags'])} hashtags générés")
    
    print(f"\n[CHECK] Slogan: {result['slogan']}")
    assert result['slogan'] != "", "Slogan ne doit pas être vide"
    print(f"  [OK] Slogan généré: '{result['slogan']}'")
    
    print(f"\n[CHECK] Caption: {len(result['caption'])} caractères")
    assert len(result['caption']) > 100, "Caption doit être substancielle"
    print(f"  [OK] Caption générée")
    
    print("\n[CAPTION FINALE]")
    print("-" * 70)
    print(result['caption'])
    print("-" * 70)
    
    print("\n[OK] TEST 1 PASSED\n")
    return True


def test_caption_minimal_context():
    """Test génération caption avec contexte minimal"""
    print("\n" + "="*70)
    print("TEST 2: Caption avec contexte minimal")
    print("="*70)
    
    # Contexte très basique
    context = {
        "business_type": "autre"
    }
    
    result = generate_complete_text(context, None)
    
    # Vérifications
    assert len(result['hooks']) == 5, "5 hooks attendus même avec contexte minimal"
    assert len(result['hashtags']) >= 12, "Au moins 12 hashtags attendus"
    assert result['slogan'] != "", "Slogan attendu même avec contexte minimal"
    
    print(f"\n[OK] Hooks: {len(result['hooks'])}")
    print(f"[OK] Hashtags: {len(result['hashtags'])}")
    print(f"[OK] Slogan: {result['slogan']}")
    
    print("\n[CAPTION FINALE]")
    print("-" * 70)
    print(result['caption'])
    print("-" * 70)
    
    print("\n[OK] TEST 2 PASSED\n")
    return True


def test_caption_all_business_types():
    """Test génération caption pour TOUS les types d'entreprises"""
    print("\n" + "="*70)
    print("TEST 3: Caption pour tous les types d'entreprises (16)")
    print("="*70)
    
    business_types = [
        "palace", "hotel", "spa", "luxe",
        "resto_gastro", "fast_food",
        "salon_coiffure", "coiffeur",
        "salle_sport", "gym",
        "tattoo", "streetwear",
        "garage_auto", "boutique", "commerce",
        "autre"
    ]
    
    for btype in business_types:
        context = {
            "business_type": btype,
            "content_type": "superieur"
        }
        
        result = generate_complete_text(context, None)
        
        # Vérifications basiques
        assert len(result['hooks']) == 5, f"{btype}: 5 hooks attendus"
        assert len(result['hashtags']) >= 12, f"{btype}: Au moins 12 hashtags attendus"
        assert result['slogan'] != "", f"{btype}: Slogan attendu"
        assert len(result['caption']) > 50, f"{btype}: Caption substancielle attendue"
        
        print(f"  [OK] {btype:20} - {len(result['hooks'])} hooks, {len(result['hashtags'])} hashtags")
    
    print("\n[OK] TEST 3 PASSED - Tous types supportés\n")
    return True


def test_caption_banlist_respected():
    """Test que la banlist hashtags est respectée"""
    print("\n" + "="*70)
    print("TEST 4: Vérification banlist hashtags")
    print("="*70)
    
    from text_ai import HASHTAGS_BANLIST
    
    # Générer plusieurs captions
    contexts = [
        {"business_type": "palace"},
        {"business_type": "fast_food"},
        {"business_type": "salle_sport"},
        {"business_type": "tattoo"}
    ]
    
    banned_found = []
    
    for context in contexts:
        result = generate_complete_text(context, None)
        
        # Vérifier que AUCUN hashtag banni n'est présent
        for tag in result['hashtags']:
            # Normaliser (enlever #)
            clean_tag = tag.replace('#', '').lower()
            if clean_tag in HASHTAGS_BANLIST:
                banned_found.append((context['business_type'], tag))
    
    if banned_found:
        print(f"\n[ERREUR] Hashtags bannis trouvés:")
        for btype, tag in banned_found:
            print(f"  - {btype}: {tag}")
        assert False, "Banlist non respectée"
    else:
        print(f"\n[OK] Aucun hashtag banni trouvé")
        print(f"  Banlist ({len(HASHTAGS_BANLIST)} tags): {', '.join(HASHTAGS_BANLIST[:5])}...")
    
    print("\n[OK] TEST 4 PASSED\n")
    return True


def test_caption_hashtags_normalized():
    """Test que tous les hashtags sont normalisés (avec #)"""
    print("\n" + "="*70)
    print("TEST 5: Normalisation hashtags")
    print("="*70)
    
    context = {
        "business_type": "hotel"
    }
    
    result = generate_complete_text(context, None)
    
    # Tous les hashtags doivent commencer par #
    invalid = [tag for tag in result['hashtags'] if not tag.startswith('#')]
    
    if invalid:
        print(f"\n[ERREUR] Hashtags non normalisés: {invalid}")
        assert False, "Tous les hashtags doivent commencer par #"
    else:
        print(f"\n[OK] Tous les hashtags normalisés ({len(result['hashtags'])} tags)")
        print(f"  Exemples: {' '.join(result['hashtags'][:5])}")
    
    print("\n[OK] TEST 5 PASSED\n")
    return True


def test_caption_content_types():
    """Test génération caption pour les 2 content_types (prestige/superieur)"""
    print("\n" + "="*70)
    print("TEST 6: Caption MODE PRESTIGE vs MODE SUPÉRIEUR")
    print("="*70)
    
    # MODE PRESTIGE
    print("\n--- MODE PRESTIGE ---")
    context_prestige = {
        "business_type": "palace",
        "content_type": "prestige",
        "mood": "elegant"
    }
    
    result_prestige = generate_complete_text(context_prestige, None)
    print(f"[OK] Caption PRESTIGE générée ({len(result_prestige['caption'])} caractères)")
    
    # MODE SUPÉRIEUR
    print("\n--- MODE SUPÉRIEUR ---")
    context_superieur = {
        "business_type": "palace",
        "content_type": "superieur",
        "mood": "engaging"
    }
    
    result_superieur = generate_complete_text(context_superieur, None)
    print(f"[OK] Caption SUPÉRIEUR générée ({len(result_superieur['caption'])} caractères)")
    
    # Les deux doivent être valides
    assert len(result_prestige['hooks']) == 5
    assert len(result_superieur['hooks']) == 5
    assert len(result_prestige['hashtags']) >= 12
    assert len(result_superieur['hashtags']) >= 12
    
    print("\n[OK] Les 2 modes génèrent des captions valides")
    print("\n[OK] TEST 6 PASSED\n")
    return True


def test_caption_composition():
    """Test composition manuelle d'une caption"""
    print("\n" + "="*70)
    print("TEST 7: Composition manuelle caption")
    print("="*70)
    
    hooks = [
        "Découvrez notre univers unique",
        "L'excellence au service de vos besoins"
    ]
    
    hashtags = [
        "#Quality", "#Service", "#Excellence", "#Innovation",
        "#Professional", "#Premium", "#Experience"
    ]
    
    slogan = "Votre Satisfaction, Notre Priorité"
    
    context = {"content_type": "prestige"}
    
    caption = compose_caption(hooks, hashtags, slogan, context)
    
    # Vérifications
    assert hooks[0] in caption, "Premier hook doit être dans caption"
    assert slogan in caption, "Slogan doit être dans caption"
    assert hashtags[0] in caption, "Au moins 1 hashtag doit être dans caption"
    
    print("\n[CAPTION COMPOSÉE]")
    print("-" * 70)
    print(caption)
    print("-" * 70)
    
    print("\n[OK] TEST 7 PASSED\n")
    return True


def test_caption_fallback_robustness():
    """Test robustesse avec contextes étranges/vides"""
    print("\n" + "="*70)
    print("TEST 8: Robustesse fallback (contextes limites)")
    print("="*70)
    
    # Test 1: Contexte vide
    print("\n--- Contexte vide ---")
    try:
        result = generate_complete_text({}, None)
        print(f"[OK] Contexte vide géré: {len(result['caption'])} caractères")
    except Exception as e:
        print(f"[ERREUR] Échec avec contexte vide: {e}")
        assert False, "Doit gérer contexte vide"
    
    # Test 2: Business type invalide
    print("\n--- Business type invalide ---")
    try:
        result = generate_complete_text({"business_type": "INVALID_TYPE_9999"}, None)
        print(f"[OK] Type invalide géré (fallback 'autre'): {len(result['caption'])} caractères")
    except Exception as e:
        print(f"[ERREUR] Échec avec type invalide: {e}")
        assert False, "Doit gérer type invalide avec fallback"
    
    # Test 3: Profil None explicite
    print("\n--- Profil None ---")
    try:
        result = generate_complete_text({"business_type": "hotel"}, None)
        print(f"[OK] Profil None géré: {len(result['caption'])} caractères")
    except Exception as e:
        print(f"[ERREUR] Échec avec profil None: {e}")
        assert False, "Doit gérer profil None"
    
    print("\n[OK] TEST 8 PASSED - Fallbacks robustes\n")
    return True


def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "="*70)
    print("TESTS CAPTION SANS PROFILS CLIENT")
    print("="*70)
    
    if not TEXT_AI_OK:
        print("\n[ERREUR] Modules requis non disponibles")
        return False
    
    tests = [
        ("Caption IA pure", test_caption_ia_pure),
        ("Caption contexte minimal", test_caption_minimal_context),
        ("Caption tous types entreprises", test_caption_all_business_types),
        ("Caption banlist respectée", test_caption_banlist_respected),
        ("Caption hashtags normalisés", test_caption_hashtags_normalized),
        ("Caption content types", test_caption_content_types),
        ("Caption composition manuelle", test_caption_composition),
        ("Caption fallback robustesse", test_caption_fallback_robustness)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
                print(f"\n[FAILED] {name}")
        except Exception as e:
            failed += 1
            print(f"\n[FAILED] {name}")
            print(f"[ERREUR] {e}")
            import traceback
            traceback.print_exc()
    
    # Résumé
    print("\n" + "="*70)
    print("RÉSUMÉ DES TESTS")
    print("="*70)
    print(f"Total: {passed + failed}")
    print(f"[OK] Passés: {passed}")
    if failed > 0:
        print(f"[ERREUR] Échoués: {failed}")
    print("="*70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

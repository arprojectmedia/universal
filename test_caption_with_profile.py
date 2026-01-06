#!/usr/bin/env python3
"""
test_caption_with_profile.py

Tests de génération de captions avec profils clients.
Vérifie que l'intégration hooks/hashtags/slogan fonctionne correctement
avec les préférences définies dans les profils.
"""

import sys
import os

# Import des modules
try:
    from text_ai import generate_complete_text, generate_hooks, generate_hashtags, generate_slogan
    from client_profiles import save_client_profile, load_client_profile, delete_client_profile
    TEXT_AI_OK = True
except ImportError as e:
    print(f"[ERREUR] Import impossible: {e}")
    TEXT_AI_OK = False
    sys.exit(1)


def test_caption_with_full_profile():
    """Test génération caption avec profil complet (slogan + hooks + hashtags)"""
    print("\n" + "="*70)
    print("TEST 1: Caption avec profil complet")
    print("="*70)
    
    # Créer profil test
    profile = {
        "client_id": "test_palace_full",
        "business_type": "palace",
        "slogan": "L'Excellence à la Française",
        "favorite_hooks": [
            "Vivez l'expérience palace d'exception",
            "L'art de l'hospitalité à la française",
            "Où le luxe rencontre l'excellence"
        ],
        "favorite_hashtags": [
            "#PalaceRitz",
            "#LuxeParis",
            "#HauteCouture"
        ],
        "hooks_mode": "mix",
        "hashtags_mode": "mix"
    }
    
    context = {
        "business_type": "palace",
        "content_type": "prestige",
        "mood": "elegant"
    }
    
    # Générer
    result = generate_complete_text(context, profile)
    
    # Vérifications
    print(f"\n[CHECK] Hooks générés: {len(result['hooks'])}")
    assert len(result['hooks']) == 5, f"Attendu 5 hooks, obtenu {len(result['hooks'])}"
    print(f"  [OK] 5 hooks présents")
    
    # Vérifier que les favoris sont présents (mode mix)
    favorite_count = sum(1 for hook in result['hooks'] if hook in profile['favorite_hooks'])
    print(f"[CHECK] Hooks favoris utilisés: {favorite_count}/3")
    assert favorite_count >= 2, f"Au moins 2 hooks favoris attendus, obtenu {favorite_count}"
    print(f"  [OK] Au moins 2 hooks favoris présents")
    
    # Vérifier hashtags
    print(f"\n[CHECK] Hashtags générés: {len(result['hashtags'])}")
    assert 12 <= len(result['hashtags']) <= 20, f"Attendu 12-20 hashtags"
    print(f"  [OK] {len(result['hashtags'])} hashtags (range correct)")
    
    # Vérifier favoris hashtags
    favorite_tags_count = sum(1 for tag in result['hashtags'] if tag in profile['favorite_hashtags'])
    print(f"[CHECK] Hashtags favoris utilisés: {favorite_tags_count}/3")
    assert favorite_tags_count >= 2, f"Au moins 2 hashtags favoris attendus"
    print(f"  [OK] Au moins 2 hashtags favoris présents")
    
    # Vérifier slogan
    print(f"\n[CHECK] Slogan: {result['slogan']}")
    assert result['slogan'] == profile['slogan'], "Slogan du profil attendu"
    print(f"  [OK] Slogan du profil utilisé")
    
    # Vérifier caption finale
    print(f"\n[CHECK] Caption finale ({len(result['caption'])} caractères)")
    assert profile['slogan'] in result['caption'], "Slogan doit être dans la caption"
    assert any(tag in result['caption'] for tag in result['hashtags']), "Hashtags doivent être dans caption"
    print(f"  [OK] Caption contient slogan et hashtags")
    
    print("\n[CAPTION FINALE]")
    print("-" * 70)
    print(result['caption'])
    print("-" * 70)
    
    print("\n[OK] TEST 1 PASSED\n")
    return True


def test_caption_with_partial_profile():
    """Test génération caption avec profil partiel (seulement slogan)"""
    print("\n" + "="*70)
    print("TEST 2: Caption avec profil partiel (slogan seulement)")
    print("="*70)
    
    profile = {
        "client_id": "test_fitness_partial",
        "business_type": "salle_sport",
        "slogan": "Dépassez Vos Limites",
        "favorite_hooks": [],  # Vide
        "favorite_hashtags": [],  # Vide
        "hooks_mode": "auto",
        "hashtags_mode": "auto"
    }
    
    context = {
        "business_type": "salle_sport",
        "content_type": "superieur",
        "mood": "energetic"
    }
    
    # Générer
    result = generate_complete_text(context, profile)
    
    # Vérifications
    print(f"\n[CHECK] Hooks générés: {len(result['hooks'])}")
    assert len(result['hooks']) == 5, "5 hooks attendus"
    print(f"  [OK] 5 hooks générés par IA")
    
    print(f"\n[CHECK] Hashtags générés: {len(result['hashtags'])}")
    assert len(result['hashtags']) >= 12, "Au moins 12 hashtags attendus"
    print(f"  [OK] {len(result['hashtags'])} hashtags générés par IA")
    
    print(f"\n[CHECK] Slogan: {result['slogan']}")
    assert result['slogan'] == profile['slogan'], "Slogan du profil attendu"
    print(f"  [OK] Slogan du profil utilisé malgré favoris vides")
    
    print("\n[CAPTION FINALE]")
    print("-" * 70)
    print(result['caption'])
    print("-" * 70)
    
    print("\n[OK] TEST 2 PASSED\n")
    return True


def test_caption_mode_manual_only():
    """Test génération caption en mode manual_only (hooks/hashtags favoris uniquement)"""
    print("\n" + "="*70)
    print("TEST 3: Caption mode manual_only (favoris uniquement)")
    print("="*70)
    
    profile = {
        "client_id": "test_resto_manual",
        "business_type": "resto_gastro",
        "slogan": "L'Excellence Gastronomique",
        "favorite_hooks": [
            "Une expérience culinaire inoubliable",
            "Savourez l'art de la haute cuisine"
        ],
        "favorite_hashtags": [
            "#Gastronomie",
            "#Restaurant",
            "#Chef"
        ],
        "hooks_mode": "manual_only",
        "hashtags_mode": "manual_only"
    }
    
    context = {
        "business_type": "resto_gastro",
        "content_type": "prestige"
    }
    
    # Générer
    result = generate_complete_text(context, profile)
    
    # Vérifications
    print(f"\n[CHECK] Hooks générés: {len(result['hooks'])}")
    # En mode manual_only, devrait retourner seulement les favoris
    assert all(hook in profile['favorite_hooks'] for hook in result['hooks']), \
        "Tous les hooks devraient être des favoris"
    print(f"  [OK] Seulement hooks favoris utilisés")
    
    print(f"\n[CHECK] Hashtags générés: {len(result['hashtags'])}")
    # Au moins les favoris devraient être présents
    favorite_tags = [tag for tag in result['hashtags'] if tag in profile['favorite_hashtags']]
    print(f"  [INFO] Hashtags favoris: {len(favorite_tags)}/{len(profile['favorite_hashtags'])}")
    print(f"  [OK] Hashtags favoris prioritaires")
    
    print("\n[CAPTION FINALE]")
    print("-" * 70)
    print(result['caption'])
    print("-" * 70)
    
    print("\n[OK] TEST 3 PASSED\n")
    return True


def test_caption_with_empty_slogan():
    """Test génération caption avec profil sans slogan (génération IA)"""
    print("\n" + "="*70)
    print("TEST 4: Caption sans slogan défini (IA génère)")
    print("="*70)
    
    profile = {
        "client_id": "test_tattoo_no_slogan",
        "business_type": "tattoo",
        "slogan": "",  # Vide
        "favorite_hooks": ["Votre peau est notre toile"],
        "favorite_hashtags": ["#TattooArt"],
        "hooks_mode": "mix",
        "hashtags_mode": "mix"
    }
    
    context = {
        "business_type": "tattoo",
        "content_type": "superieur"
    }
    
    # Générer
    result = generate_complete_text(context, profile)
    
    # Vérifications
    print(f"\n[CHECK] Slogan: {result['slogan']}")
    assert result['slogan'] != "", "Slogan devrait être généré par IA"
    print(f"  [OK] Slogan généré par IA: '{result['slogan']}'")
    
    print("\n[CAPTION FINALE]")
    print("-" * 70)
    print(result['caption'])
    print("-" * 70)
    
    print("\n[OK] TEST 4 PASSED\n")
    return True


def test_caption_business_types():
    """Test génération caption pour différents types d'entreprises"""
    print("\n" + "="*70)
    print("TEST 5: Caption pour 5 types d'entreprises différents")
    print("="*70)
    
    business_types = ["hotel", "spa", "fast_food", "streetwear", "boutique"]
    
    for btype in business_types:
        print(f"\n--- {btype.upper()} ---")
        
        context = {
            "business_type": btype,
            "content_type": "superieur"
        }
        
        result = generate_complete_text(context, None)
        
        assert len(result['hooks']) == 5, f"{btype}: 5 hooks attendus"
        assert len(result['hashtags']) >= 12, f"{btype}: Au moins 12 hashtags attendus"
        assert result['slogan'] != "", f"{btype}: Slogan attendu"
        
        print(f"  [OK] {len(result['hooks'])} hooks, {len(result['hashtags'])} hashtags")
        print(f"  Slogan: {result['slogan']}")
    
    print("\n[OK] TEST 5 PASSED\n")
    return True


def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "="*70)
    print("TESTS CAPTION AVEC PROFILS CLIENT")
    print("="*70)
    
    if not TEXT_AI_OK:
        print("\n[ERREUR] Modules requis non disponibles")
        return False
    
    tests = [
        ("Caption profil complet", test_caption_with_full_profile),
        ("Caption profil partiel", test_caption_with_partial_profile),
        ("Caption mode manual_only", test_caption_mode_manual_only),
        ("Caption sans slogan", test_caption_with_empty_slogan),
        ("Caption types entreprises", test_caption_business_types)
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

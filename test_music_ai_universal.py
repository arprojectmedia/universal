# -*- coding: utf-8 -*-
"""
Tests du module MUSIQUE INTELLIGENTE - Version Universelle
===========================================================

Tests pour tous les types de business avec leurs profils musicaux adaptés.

Auteur: Assistant
Date: 2025-11-17
"""

import sys
from music_ai import (
    detect_style_from_client,
    select_music_tags,
    is_music_blacklisted,
    load_music_tags,
    list_available_styles
)


def test_phase1_detection_style_universal():
    """Test détection de style pour TOUS les types de business."""
    print("\n" + "="*70)
    print("PHASE 1: Détection de style UNIVERSELLE")
    print("="*70)
    
    test_cases = [
        # Luxe et hospitalité
        ("Le Grand Palace Paris", None, "palace"),
        ("Hotel Marriott", "hotel", "hotel"),
        ("Spa Nuxe Montpellier", None, "spa"),
        
        # Restauration
        ("Restaurant Le Jules Verne", None, "resto_gastro"),
        ("Burger King Toulouse", None, "fast_food"),
        ("Quick Kebab", None, "fast_food"),
        
        # Beauté et bien-être
        ("Salon de Coiffure Tendance", None, "salon_coiffure"),
        ("Barbershop Urban", None, "salon_coiffure"),
        
        # Sport et fitness
        ("Fitness Park Premium", None, "salle_sport"),
        ("CrossFit Box Elite", None, "salle_sport"),
        
        # Automobile
        ("Garage Peugeot Center", None, "garage_auto"),
        ("Carrosserie Express", None, "garage_auto"),
        
        # Lifestyle
        ("Tattoo Studio Ink", None, "tattoo"),
        ("Streetwear Hypebeast Store", None, "streetwear"),
        
        # Commerce
        ("Boutique Mode Luxe", None, "boutique"),
        ("Prestige Gallery", None, "luxe"),
    ]
    
    success = 0
    total = len(test_cases)
    
    for client_name, category, expected in test_cases:
        result = detect_style_from_client(client_name, category)
        status = "✓" if result == expected else "✗"
        
        if result == expected:
            success += 1
            print(f"{status} '{client_name}' → {result}")
        else:
            print(f"{status} '{client_name}' → {result} (attendu: {expected})")
    
    print(f"\n→ Résultat: {success}/{total} détections correctes")
    
    if success == total:
        print("✓ PHASE 1 RÉUSSIE")
        return True
    else:
        print(f"✗ PHASE 1 ÉCHOUÉE ({total - success} erreurs)")
        return False


def test_phase2_tags_par_business():
    """Test sélection de tags pour chaque type de business."""
    print("\n" + "="*70)
    print("PHASE 2: Tags musicaux par business")
    print("="*70)
    
    business_types = [
        "palace", "spa", "resto_gastro", "fast_food",
        "salon_coiffure", "salle_sport", "garage_auto",
        "tattoo", "streetwear", "hotel", "boutique", "luxe"
    ]
    
    success = 0
    total = len(business_types)
    
    for business in business_types:
        tags = select_music_tags(business)
        if tags and len(tags) > 0:
            success += 1
            print(f"✓ {business}: {', '.join(tags[:3])}...")
        else:
            print(f"✗ {business}: Aucun tag trouvé")
    
    print(f"\n→ Résultat: {success}/{total} business avec tags")
    
    if success == total:
        print("✓ PHASE 2 RÉUSSIE")
        return True
    else:
        print(f"✗ PHASE 2 ÉCHOUÉE ({total - success} erreurs)")
        return False


def test_phase3_avoid_lists_specifiques():
    """Test que les listes 'avoid' sont spécifiques à chaque business."""
    print("\n" + "="*70)
    print("PHASE 3: Listes 'avoid' spécifiques par business")
    print("="*70)
    
    test_cases = [
        # Palace doit éviter rap/trap/rock
        ("palace", "rap_beats_2024.mp3", True, "Palace doit éviter rap"),
        ("palace", "trap_urban_mix.mp3", True, "Palace doit éviter trap"),
        ("palace", "hard_rock_metal.mp3", True, "Palace doit éviter hard rock"),
        ("palace", "piano_luxury_elegant.mp3", False, "Palace accepte piano luxury"),
        
        # Streetwear ACCEPTE urban/rap instrumental
        ("streetwear", "hip_hop_instrumental.mp3", False, "Streetwear accepte hip hop instrumental"),
        ("streetwear", "trap_soft_instrumental.mp3", False, "Streetwear accepte trap soft"),
        ("streetwear", "classical_piano.mp3", True, "Streetwear évite classique"),
        
        # Salle sport ACCEPTE rock motivational
        ("salle_sport", "rock_motivational.mp3", False, "Gym accepte rock motivational"),
        ("salle_sport", "edm_workout.mp3", False, "Gym accepte EDM"),
        ("salle_sport", "zen_meditation.mp3", True, "Gym évite zen/meditation"),
        
        # Fast food accepte musique commerciale
        ("fast_food", "pop_upbeat.mp3", False, "Fast food accepte pop upbeat"),
        ("fast_food", "commercial_friendly.mp3", False, "Fast food accepte commercial"),
        
        # Spa évite énergique
        ("spa", "energetic_workout.mp3", True, "Spa évite énergique"),
        ("spa", "zen_water_relax.mp3", False, "Spa accepte zen"),
    ]
    
    success = 0
    total = len(test_cases)
    
    for business, music_name, should_avoid, description in test_cases:
        result = is_music_blacklisted(music_name, business)
        status = "✓" if result == should_avoid else "✗"
        
        if result == should_avoid:
            success += 1
            print(f"{status} {description}")
        else:
            print(f"{status} {description} - ERREUR: result={result}, attendu={should_avoid}")
    
    print(f"\n→ Résultat: {success}/{total} règles correctes")
    
    if success == total:
        print("✓ PHASE 3 RÉUSSIE")
        return True
    else:
        print(f"✗ PHASE 3 ÉCHOUÉE ({total - success} erreurs)")
        return False


def test_phase4_palace_vs_fast_food():
    """Test différences entre palace (luxe) et fast_food (commercial)."""
    print("\n" + "="*70)
    print("PHASE 4: Palace vs Fast Food - Styles opposés")
    print("="*70)
    
    print("\n🏰 PALACE:")
    palace_tags = select_music_tags("palace")
    print(f"   Tags: {', '.join(palace_tags)}")
    
    palace_accepts_rap = not is_music_blacklisted("rap_beats.mp3", "palace")
    palace_accepts_piano = not is_music_blacklisted("piano_luxury.mp3", "palace")
    
    print(f"   Accepte rap: {palace_accepts_rap} (doit être False)")
    print(f"   Accepte piano luxury: {palace_accepts_piano} (doit être True)")
    
    print("\n🍔 FAST FOOD:")
    fast_food_tags = select_music_tags("fast_food")
    print(f"   Tags: {', '.join(fast_food_tags)}")
    
    fast_food_accepts_pop = not is_music_blacklisted("pop_upbeat.mp3", "fast_food")
    fast_food_accepts_commercial = not is_music_blacklisted("commercial_friendly.mp3", "fast_food")
    
    print(f"   Accepte pop upbeat: {fast_food_accepts_pop} (doit être True)")
    print(f"   Accepte commercial: {fast_food_accepts_commercial} (doit être True)")
    
    # Vérifications
    palace_ok = (not palace_accepts_rap) and palace_accepts_piano
    fast_food_ok = fast_food_accepts_pop and fast_food_accepts_commercial
    
    if palace_ok and fast_food_ok:
        print("\n✓ PHASE 4 RÉUSSIE - Profils différenciés correctement")
        return True
    else:
        print("\n✗ PHASE 4 ÉCHOUÉE - Profils pas assez différenciés")
        return False


def test_phase5_gym_vs_spa():
    """Test différences entre gym (énergique) et spa (zen)."""
    print("\n" + "="*70)
    print("PHASE 5: Gym vs Spa - Énergique vs Calme")
    print("="*70)
    
    print("\n💪 SALLE DE SPORT:")
    gym_tags = select_music_tags("salle_sport")
    print(f"   Tags: {', '.join(gym_tags)}")
    
    gym_accepts_workout = not is_music_blacklisted("energetic_workout.mp3", "salle_sport")
    gym_accepts_zen = not is_music_blacklisted("zen_meditation.mp3", "salle_sport")
    
    print(f"   Accepte workout énergique: {gym_accepts_workout} (doit être True)")
    print(f"   Accepte zen meditation: {gym_accepts_zen} (doit être False)")
    
    print("\n🧘 SPA:")
    spa_tags = select_music_tags("spa")
    print(f"   Tags: {', '.join(spa_tags)}")
    
    spa_accepts_zen = not is_music_blacklisted("zen_water_relax.mp3", "spa")
    spa_accepts_energetic = not is_music_blacklisted("energetic_workout.mp3", "spa")
    
    print(f"   Accepte zen relax: {spa_accepts_zen} (doit être True)")
    print(f"   Accepte énergique: {spa_accepts_energetic} (doit être False)")
    
    # Vérifications
    gym_ok = gym_accepts_workout and (not gym_accepts_zen)
    spa_ok = spa_accepts_zen and (not spa_accepts_energetic)
    
    if gym_ok and spa_ok:
        print("\n✓ PHASE 5 RÉUSSIE - Profils opposés corrects")
        return True
    else:
        print("\n✗ PHASE 5 ÉCHOUÉE - Profils pas assez opposés")
        return False


def test_phase6_tattoo_accepts_rock():
    """Test que tattoo/garage acceptent rock/alternative."""
    print("\n" + "="*70)
    print("PHASE 6: Tattoo/Garage - Rock/Alternative autorisés")
    print("="*70)
    
    print("\n🎸 TATTOO STUDIO:")
    tattoo_tags = select_music_tags("tattoo")
    print(f"   Tags: {', '.join(tattoo_tags)}")
    
    tattoo_accepts_rock = not is_music_blacklisted("rock_alternative.mp3", "tattoo")
    tattoo_accepts_indie = not is_music_blacklisted("indie_punk.mp3", "tattoo")
    tattoo_accepts_classical = not is_music_blacklisted("classical_piano.mp3", "tattoo")
    
    print(f"   Accepte rock alternative: {tattoo_accepts_rock} (doit être True)")
    print(f"   Accepte indie punk: {tattoo_accepts_indie} (doit être True)")
    print(f"   Accepte classical: {tattoo_accepts_classical} (doit être False)")
    
    print("\n🔧 GARAGE AUTO:")
    garage_tags = select_music_tags("garage_auto")
    print(f"   Tags: {', '.join(garage_tags)}")
    
    garage_accepts_rock = not is_music_blacklisted("rock_soft.mp3", "garage_auto")
    garage_accepts_blues = not is_music_blacklisted("blues_modern.mp3", "garage_auto")
    
    print(f"   Accepte rock soft: {garage_accepts_rock} (doit être True)")
    print(f"   Accepte blues: {garage_accepts_blues} (doit être True)")
    
    # Vérifications
    tattoo_ok = tattoo_accepts_rock and tattoo_accepts_indie and (not tattoo_accepts_classical)
    garage_ok = garage_accepts_rock and garage_accepts_blues
    
    if tattoo_ok and garage_ok:
        print("\n✓ PHASE 6 RÉUSSIE - Rock/Alternative acceptés pour tattoo/garage")
        return True
    else:
        print("\n✗ PHASE 6 ÉCHOUÉE - Rock/Alternative devraient être acceptés")
        return False


def test_phase7_all_businesses_have_config():
    """Test que tous les business ont une configuration complète."""
    print("\n" + "="*70)
    print("PHASE 7: Configuration complète pour tous les business")
    print("="*70)
    
    expected_businesses = [
        "palace", "spa", "resto_gastro", "fast_food",
        "salon_coiffure", "salle_sport", "garage_auto",
        "tattoo", "streetwear", "hotel", "boutique", "luxe"
    ]
    
    tags_config = load_music_tags()
    
    success = 0
    total = len(expected_businesses)
    
    for business in expected_businesses:
        if business in tags_config:
            config = tags_config[business]
            has_tags = "tags" in config and len(config["tags"]) > 0
            has_mood = "mood" in config
            has_tone = "tone" in config
            has_avoid = "avoid" in config and len(config["avoid"]) > 0
            
            if has_tags and has_mood and has_tone and has_avoid:
                success += 1
                print(f"✓ {business}: Configuration complète")
            else:
                missing = []
                if not has_tags: missing.append("tags")
                if not has_mood: missing.append("mood")
                if not has_tone: missing.append("tone")
                if not has_avoid: missing.append("avoid")
                print(f"✗ {business}: Manque {', '.join(missing)}")
        else:
            print(f"✗ {business}: Non trouvé dans config")
    
    print(f"\n→ Résultat: {success}/{total} business configurés complètement")
    
    if success == total:
        print("✓ PHASE 7 RÉUSSIE")
        return True
    else:
        print(f"✗ PHASE 7 ÉCHOUÉE ({total - success} erreurs)")
        return False


def test_phase8_no_global_blacklist():
    """Test qu'il n'y a plus de blacklist globale (seulement avoid par business)."""
    print("\n" + "="*70)
    print("PHASE 8: Plus de blacklist globale")
    print("="*70)
    
    # Rap/trap sont acceptés pour streetwear/gym
    streetwear_accepts_rap = not is_music_blacklisted("hip_hop_instrumental.mp3", "streetwear")
    gym_accepts_edm = not is_music_blacklisted("edm_workout.mp3", "salle_sport")
    
    # Mais refusés pour palace
    palace_refuses_rap = is_music_blacklisted("rap_beats.mp3", "palace")
    
    print(f"   Streetwear accepte hip hop: {streetwear_accepts_rap} (doit être True)")
    print(f"   Gym accepte EDM: {gym_accepts_edm} (doit être True)")
    print(f"   Palace refuse rap: {palace_refuses_rap} (doit être True)")
    
    if streetwear_accepts_rap and gym_accepts_edm and palace_refuses_rap:
        print("\n✓ PHASE 8 RÉUSSIE - Listes avoid spécifiques fonctionnent")
        return True
    else:
        print("\n✗ PHASE 8 ÉCHOUÉE - Blacklist globale encore active?")
        return False


# ============================================================================
# EXÉCUTION TESTS
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("TESTS MODULE MUSIQUE INTELLIGENTE - VERSION UNIVERSELLE")
    print("=" * 70)
    print("\nTest de la prise en charge de TOUS les types de business")
    print("avec profils musicaux adaptés et listes 'avoid' spécifiques.\n")
    
    results = []
    
    # Exécution des tests
    results.append(("Détection style universelle", test_phase1_detection_style_universal()))
    results.append(("Tags par business", test_phase2_tags_par_business()))
    results.append(("Avoid lists spécifiques", test_phase3_avoid_lists_specifiques()))
    results.append(("Palace vs Fast Food", test_phase4_palace_vs_fast_food()))
    results.append(("Gym vs Spa", test_phase5_gym_vs_spa()))
    results.append(("Tattoo/Garage rock OK", test_phase6_tattoo_accepts_rock()))
    results.append(("Config complète", test_phase7_all_businesses_have_config()))
    results.append(("Plus de blacklist globale", test_phase8_no_global_blacklist()))
    
    # Rapport final
    print("\n" + "=" * 70)
    print("RAPPORT FINAL")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ RÉUSSI" if result else "✗ ÉCHOUÉ"
        print(f"{status}: {name}")
    
    print(f"\n→ Score final: {passed}/{total} phases réussies ({passed*100//total}%)")
    
    if passed == total:
        print("\n" + "🎉" * 35)
        print("✓ TOUS LES TESTS RÉUSSIS - SYSTÈME UNIVERSEL OPÉRATIONNEL")
        print("🎉" * 35)
        sys.exit(0)
    else:
        print(f"\n⚠ {total - passed} test(s) échoué(s)")
        sys.exit(1)

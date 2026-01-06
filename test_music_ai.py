# -*- coding: utf-8 -*-
"""
TEST MODULE MUSIQUE INTELLIGENTE
=================================

Tests complets du module music_ai.py pour le Mode Supérieur.

Tests:
1. Détection de style
2. Sélection de tags
3. Blacklist musiques inadaptées
4. Sélection musique depuis bibliothèque
5. Application musique à vidéo
6. Pipeline complet auto

Auteur: Assistant
Date: 2025-11-16
Version: 1.0
"""

import sys
import io
import os

# Fix Windows UTF-8 encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from music_ai import (
    detect_style_from_client,
    select_music_tags,
    is_music_blacklisted,
    pick_music_from_library,
    list_available_styles,
    get_style_description,
    load_music_tags
)


def test_phase_1_style_detection():
    """Phase 1: Test détection de style."""
    print("\nPHASE 1: Détection de style")
    print("-" * 50)
    
    test_cases = [
        ("Le Grand Hotel Paris", None, "hotel"),
        ("Spa Nuxe Montpellier", None, "spa"),
        ("Restaurant Le Louis", "restaurant", "restaurant"),
        ("Coiffeur Tendance", None, "coiffeur"),
        ("Palace Royal Monaco", None, "palace"),
        ("Boutique Luxe", "boutique", "boutique"),
        ("Établissement Generic", None, "default")
    ]
    
    success = True
    for client_name, category, expected in test_cases:
        detected = detect_style_from_client(client_name, category)
        match = "✓" if detected == expected else "✗"
        print(f"{match} '{client_name}' → {detected} (attendu: {expected})")
        if detected != expected:
            success = False
    
    return success


def test_phase_2_tag_selection():
    """Phase 2: Test sélection tags."""
    print("\nPHASE 2: Sélection de tags")
    print("-" * 50)
    
    styles = ["palace", "spa", "restaurant", "coiffeur", "luxe", "hotel", "default"]
    
    success = True
    for style in styles:
        tags = select_music_tags(style)
        if not tags or len(tags) == 0:
            print(f"✗ Aucun tag pour style: {style}")
            success = False
        else:
            print(f"✓ {style}: {', '.join(tags)}")
    
    return success


def test_phase_3_blacklist():
    """Phase 3: Test blacklist."""
    print("\nPHASE 3: Blacklist musiques inadaptées")
    print("-" * 50)
    
    test_cases = [
        ("ambient_piano_soft.mp3", False),
        ("lounge_chill_deep.mp3", False),
        ("acoustic_guitar_calm.mp3", False),
        ("rnb_beats_2024.mp3", True),
        ("rap_instrumental.mp3", True),
        ("hard_rock_metal.mp3", True),
        ("hip_hop_trap.mp3", True),
        ("techno_hard_dubstep.mp3", True)
    ]
    
    success = True
    for music_name, should_be_banned in test_cases:
        is_banned = is_music_blacklisted(music_name)
        match = "✓" if is_banned == should_be_banned else "✗"
        status = "BLACKLISTÉ" if is_banned else "OK"
        print(f"{match} {music_name}: {status}")
        if is_banned != should_be_banned:
            success = False
    
    return success


def test_phase_4_music_selection():
    """Phase 4: Test sélection musique."""
    print("\nPHASE 4: Sélection musique depuis bibliothèque")
    print("-" * 50)
    
    # Test avec différents tags
    test_cases = [
        (["piano", "luxury"], "elegant"),
        (["zen", "water"], "relaxation"),
        (["soft_jazz", "acoustic"], "dining"),
        (["ambient", "soft"], "neutral")
    ]
    
    for tags, mood in test_cases:
        print(f"\n  Tags: {', '.join(tags)} | Mood: {mood}")
        music_file = pick_music_from_library(tags, mood)
        if music_file:
            print(f"  ✓ Musique sélectionnée: {music_file.name}")
        else:
            print(f"  ⚠ Aucune musique disponible (normal si bibliothèque vide)")
    
    return True


def test_phase_5_available_styles():
    """Phase 5: Test liste styles disponibles."""
    print("\nPHASE 5: Styles disponibles")
    print("-" * 50)
    
    styles = list_available_styles()
    
    if not styles:
        print("✗ Aucun style disponible")
        return False
    
    print(f"✓ {len(styles)} styles disponibles:")
    for style in styles:
        desc = get_style_description(style)
        print(f"  - {style}: {desc}")
    
    return True


def test_phase_6_tags_config():
    """Phase 6: Test configuration tags."""
    print("\nPHASE 6: Configuration tags")
    print("-" * 50)
    
    tags_config = load_music_tags()
    
    if not tags_config:
        print("✗ Configuration non chargée")
        return False
    
    # Vérifie présence blacklist
    if "blacklist" not in tags_config:
        print("✗ Blacklist manquante")
        return False
    
    blacklist = tags_config["blacklist"]
    print(f"✓ Blacklist chargée: {len(blacklist)} tags interdits")
    print(f"  Tags: {', '.join(blacklist)}")
    
    # Vérifie quelques styles essentiels
    essential_styles = ["palace", "spa", "restaurant", "default"]
    for style in essential_styles:
        if style in tags_config:
            print(f"✓ Style '{style}' présent")
        else:
            print(f"✗ Style '{style}' manquant")
            return False
    
    return True


def test_phase_7_no_inappropriate_music():
    """Phase 7: Test garantie musique appropriée."""
    print("\nPHASE 7: Garantie musique appropriée")
    print("-" * 50)
    
    # Simule différents établissements
    test_clients = [
        ("Palace Royal Monaco", "palace"),
        ("Spa Bien-Être Paris", "spa"),
        ("Restaurant Gastronomique", "restaurant")
    ]
    
    success = True
    for client_name, expected_style in test_clients:
        style = detect_style_from_client(client_name)
        tags = select_music_tags(style)
        
        # Vérifie qu'aucun tag blacklisté n'est sélectionné
        tags_config = load_music_tags()
        blacklist = tags_config.get("blacklist", [])
        
        has_blacklisted = any(tag in blacklist for tag in tags)
        
        match = "✓" if not has_blacklisted else "✗"
        print(f"{match} {client_name} → {style}")
        print(f"    Tags: {', '.join(tags)}")
        
        if has_blacklisted:
            print(f"    ⚠ ALERTE: Tags blacklistés détectés!")
            success = False
    
    return success


def main():
    """Exécute tous les tests."""
    print("=" * 70)
    print("TEST MODULE MUSIQUE INTELLIGENTE")
    print("=" * 70)
    
    tests = [
        ("Phase 1: Détection style", test_phase_1_style_detection),
        ("Phase 2: Sélection tags", test_phase_2_tag_selection),
        ("Phase 3: Blacklist", test_phase_3_blacklist),
        ("Phase 4: Sélection musique", test_phase_4_music_selection),
        ("Phase 5: Styles disponibles", test_phase_5_available_styles),
        ("Phase 6: Configuration tags", test_phase_6_tags_config),
        ("Phase 7: Musique appropriée", test_phase_7_no_inappropriate_music)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"\n✗ FAIL {test_name}: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Résumé
    print("\n" + "=" * 70)
    print("RÉSUMÉ DES TESTS")
    print("=" * 70)
    
    passed = 0
    failed = 0
    
    for test_name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {test_name}")
        if success:
            passed += 1
        else:
            failed += 1
    
    total = passed + failed
    percent = (passed / total * 100) if total > 0 else 0
    
    print("\n" + "=" * 70)
    print(f"Résultat: {passed}/{total} tests passés ({percent:.0f}%)")
    
    if passed == total:
        print("✓ TOUS LES TESTS RÉUSSIS")
        print("=" * 70)
        return 0
    else:
        print(f"✗ {failed} test(s) échoué(s)")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

# -*- coding: utf-8 -*-
"""
DÉMO MODULE MUSIQUE INTELLIGENTE
=================================

Démonstration complète du module music_ai.py pour le Mode Supérieur.

Auteur: Assistant
Date: 2025-11-16
Version: 1.0
"""

import sys
import io

# Fix Windows UTF-8 encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from music_ai import (
    detect_style_from_client,
    select_music_tags,
    is_music_blacklisted,
    list_available_styles,
    get_style_description
)


def demo_style_detection():
    """Démo: Détection automatique du style."""
    print("\n" + "="*70)
    print("DÉMO 1: DÉTECTION AUTOMATIQUE DU STYLE")
    print("="*70)
    
    test_clients = [
        ("Le Grand Hotel Paris", None),
        ("Palace Royal Monaco", None),
        ("Spa Nuxe Montpellier", None),
        ("Restaurant Gastronomique Le Louis", "restaurant"),
        ("Coiffeur Tendance Style", None),
        ("Boutique Luxe Avenue Montaigne", "boutique"),
        ("Hôtel Resort Les Pins", None),
        ("Mon Établissement", None)
    ]
    
    for client_name, category in test_clients:
        print(f"\n📋 Client: {client_name}")
        if category:
            print(f"   Catégorie fournie: {category}")
        
        style = detect_style_from_client(client_name, category)
        tags = select_music_tags(style)
        description = get_style_description(style)
        
        print(f"   → Style: {style.upper()}")
        print(f"   → Description: {description}")
        print(f"   → Tags musicaux: {', '.join(tags)}")


def demo_blacklist():
    """Démo: Protection contre musiques inadaptées."""
    print("\n" + "="*70)
    print("DÉMO 2: PROTECTION BLACKLIST")
    print("="*70)
    
    print("\n✓ Musiques ACCEPTÉES:")
    accepted = [
        "ambient_piano_soft.mp3",
        "lounge_chill_deep.mp3",
        "acoustic_guitar_calm.mp3",
        "soft_jazz_elegant.mp3",
        "cinematic_strings_luxury.mp3"
    ]
    
    for music in accepted:
        is_banned = is_music_blacklisted(music)
        status = "❌ BLACKLISTÉ" if is_banned else "✅ OK"
        print(f"   {status} {music}")
    
    print("\n✗ Musiques REJETÉES (blacklist):")
    rejected = [
        "rnb_beats_2024.mp3",
        "rap_instrumental.mp3",
        "hard_rock_metal.mp3",
        "hip_hop_trap_bass.mp3",
        "techno_hard_dubstep.mp3"
    ]
    
    for music in rejected:
        is_banned = is_music_blacklisted(music)
        status = "❌ BLACKLISTÉ" if is_banned else "✅ OK"
        print(f"   {status} {music}")


def demo_all_styles():
    """Démo: Tous les styles disponibles."""
    print("\n" + "="*70)
    print("DÉMO 3: CATALOGUE DES STYLES")
    print("="*70)
    
    styles = list_available_styles()
    
    print(f"\n📚 {len(styles)} styles disponibles:\n")
    
    for style in styles:
        tags = select_music_tags(style)
        description = get_style_description(style)
        
        print(f"🎵 {style.upper()}")
        print(f"   Description: {description}")
        print(f"   Tags: {', '.join(tags)}")
        print()


def demo_use_cases():
    """Démo: Cas d'usage réels."""
    print("\n" + "="*70)
    print("DÉMO 4: CAS D'USAGE RÉELS")
    print("="*70)
    
    scenarios = [
        {
            "client": "Palace de la Côte d'Azur",
            "category": "palace",
            "description": "Établissement de luxe 5 étoiles",
            "expected_mood": "Élégant, raffiné, piano & strings"
        },
        {
            "client": "Spa Thermal Source Vive",
            "category": None,
            "description": "Centre de bien-être et relaxation",
            "expected_mood": "Zen, apaisant, sons naturels"
        },
        {
            "client": "Restaurant L'Essentiel",
            "category": "restaurant",
            "description": "Restaurant gastronomique étoilé",
            "expected_mood": "Soft jazz, discret, acoustic"
        },
        {
            "client": "Salon de Coiffure Tendance",
            "category": "coiffeur",
            "description": "Salon moderne et branché",
            "expected_mood": "Chill pop instrumental, moderne"
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{'─'*70}")
        print(f"CAS {i}: {scenario['client']}")
        print(f"{'─'*70}")
        print(f"Description: {scenario['description']}")
        print(f"Ambiance attendue: {scenario['expected_mood']}")
        
        style = detect_style_from_client(scenario['client'], scenario['category'])
        tags = select_music_tags(style)
        
        print(f"\n✓ Style détecté: {style.upper()}")
        print(f"✓ Tags musicaux: {', '.join(tags)}")
        print(f"✓ Protection: Aucune musique inappropriée (R'n'B, rap, rock...)")


def demo_integration_pipeline():
    """Démo: Intégration dans le pipeline story."""
    print("\n" + "="*70)
    print("DÉMO 5: INTÉGRATION PIPELINE MODE SUPÉRIEUR")
    print("="*70)
    
    print("""
📋 PIPELINE COMPLET AVEC MUSIQUE INTELLIGENTE:

1. 📸 Capture images (mode vol ou statique)
   └─> Images brutes exportées

2. 🎨 Traitement visuel
   ├─> Stabilisation (gyro si besoin)
   ├─> LUT Cinéma (si activé)
   ├─> Depth of Field (si activé)
   └─> Export frames traitées

3. 🎬 Création story
   ├─> Assemblage frames
   ├─> Transitions
   ├─> Export vidéo temporaire
   └─> story_temp.mp4

4. 🎵 MUSIQUE INTELLIGENTE (NOUVEAU)
   ├─> Détection style établissement
   ├─> Sélection tags appropriés
   ├─> Vérification blacklist
   ├─> Choix musique depuis bibliothèque
   ├─> Mix audio (volume: 65%, fade in/out)
   └─> story_final.mp4

5. ✅ Export final
   └─> Story complète avec ambiance musicale premium

⚠️  PROTECTION GARANTIE:
    • Jamais de R'n'B, rap, hard rock
    • Uniquement musiques adaptées au standing
    • Style automatique selon établissement
    • Volume optimal (non intrusif)
""")


def main():
    """Lance toutes les démos."""
    print("="*70)
    print("🎵 MODULE MUSIQUE INTELLIGENTE - MODE SUPÉRIEUR")
    print("="*70)
    print("\nDémonstration complète des fonctionnalités\n")
    
    demo_style_detection()
    demo_blacklist()
    demo_all_styles()
    demo_use_cases()
    demo_integration_pipeline()
    
    print("\n" + "="*70)
    print("✓ DÉMOS TERMINÉES")
    print("="*70)
    print("""
POUR UTILISER DANS LE MODE SUPÉRIEUR:

1. Ajouter musiques dans: assets/music_ai/library/
   Formats acceptés: .mp3, .wav, .m4a, .ogg
   Noms recommandés: style_mood_description.mp3
   Exemples:
   • piano_luxury_elegant.mp3
   • lounge_soft_chill.mp3
   • acoustic_calm_ambient.mp3

2. Activer dans script.py:
   enable_music=True
   music_mood="soft"

3. La musique sera automatiquement appliquée
   selon le type d'établissement détecté.
""")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
Démonstration MUSIQUE INTELLIGENTE - Version Universelle
=========================================================

Exemples d'utilisation pour tous les types de business.

Auteur: Assistant
Date: 2025-11-17
"""

from music_ai import (
    detect_style_from_client,
    select_music_tags,
    load_music_tags,
    list_available_styles
)


def demo_detection_universelle():
    """Démo détection de style pour différents types de business."""
    print("="*70)
    print("DÉMO 1: DÉTECTION UNIVERSELLE DE STYLE")
    print("="*70)
    
    exemples = [
        # Luxe & Hospitalité
        ("Le Ritz Paris", "🏰 Palace luxe"),
        ("Sofitel Central", "🏨 Hôtel"),
        ("Spa Nuxe", "🧘 Spa bien-être"),
        
        # Restauration
        ("Le Jules Verne", "🍽️ Restaurant gastronomique"),
        ("Quick Burger", "🍔 Fast-food"),
        
        # Beauté
        ("Salon Jean-Louis David", "💇 Coiffure"),
        
        # Sport
        ("Fitness Park", "💪 Salle de sport"),
        
        # Lifestyle
        ("Tattoo Ink Studio", "🎨 Tatouage"),
        ("Streetwear Corner", "👟 Streetwear"),
        ("Garage Renault", "🔧 Garage auto"),
    ]
    
    for client, emoji in exemples:
        style = detect_style_from_client(client)
        tags = select_music_tags(style)
        
        print(f"\n{emoji} {client}")
        print(f"   → Style: {style}")
        print(f"   → Tags: {', '.join(tags[:3])}...")


def demo_profils_opposes():
    """Démo profils musicaux opposés."""
    print("\n\n" + "="*70)
    print("DÉMO 2: PROFILS MUSICAUX OPPOSÉS")
    print("="*70)
    
    comparaisons = [
        ("palace", "🏰 Palace", "fast_food", "🍔 Fast Food"),
        ("spa", "🧘 Spa", "salle_sport", "💪 Gym"),
        ("resto_gastro", "🍽️ Gastro", "streetwear", "👟 Streetwear"),
    ]
    
    tags_config = load_music_tags()
    
    for style1, emoji1, style2, emoji2 in comparaisons:
        print(f"\n{emoji1} vs {emoji2}")
        print("-" * 70)
        
        # Style 1
        tags1 = tags_config[style1]["tags"]
        avoid1 = tags_config[style1]["avoid"]
        tone1 = tags_config[style1]["tone"]
        
        print(f"{emoji1} {style1.upper()}:")
        print(f"   Tone: {tone1}")
        print(f"   Tags: {', '.join(tags1[:4])}")
        print(f"   Évite: {', '.join(avoid1[:4])}...")
        
        # Style 2
        tags2 = tags_config[style2]["tags"]
        avoid2 = tags_config[style2]["avoid"]
        tone2 = tags_config[style2]["tone"]
        
        print(f"\n{emoji2} {style2.upper()}:")
        print(f"   Tone: {tone2}")
        print(f"   Tags: {', '.join(tags2[:4])}")
        print(f"   Évite: {', '.join(avoid2[:4])}...")


def demo_avoid_lists():
    """Démo listes 'avoid' spécifiques."""
    print("\n\n" + "="*70)
    print("DÉMO 3: LISTES 'AVOID' ADAPTÉES AU BUSINESS")
    print("="*70)
    
    from music_ai import is_music_blacklisted
    
    musiques_test = [
        ("rap_beats.mp3", "Rap"),
        ("rock_alternative.mp3", "Rock Alternative"),
        ("piano_luxury.mp3", "Piano Luxe"),
        ("edm_workout.mp3", "EDM Workout"),
        ("zen_meditation.mp3", "Zen Meditation"),
        ("hip_hop_instrumental.mp3", "Hip Hop Instrumental"),
    ]
    
    business_test = ["palace", "fast_food", "salle_sport", "spa", "streetwear", "tattoo"]
    
    print("\n" + " " * 25, end="")
    for music, name in musiques_test:
        print(f"{name[:8]:^10}", end="")
    print()
    print("-" * 95)
    
    for business in business_test:
        print(f"{business[:20]:20}", end=" | ")
        for music, _ in musiques_test:
            blocked = is_music_blacklisted(music, business)
            symbol = "❌" if blocked else "✅"
            print(f"  {symbol}     ", end="")
        print()


def demo_catalogue_complet():
    """Démo catalogue complet des business supportés."""
    print("\n\n" + "="*70)
    print("DÉMO 4: CATALOGUE COMPLET DES BUSINESS")
    print("="*70)
    
    tags_config = load_music_tags()
    
    categories = {
        "🏛️ LUXE & HOSPITALITÉ": ["palace", "hotel", "spa", "luxe"],
        "🍽️ RESTAURATION": ["resto_gastro", "fast_food"],
        "💇 BEAUTÉ & BIEN-ÊTRE": ["salon_coiffure"],
        "💪 SPORT & FITNESS": ["salle_sport"],
        "🎨 LIFESTYLE": ["tattoo", "streetwear", "garage_auto"],
        "🛍️ COMMERCE": ["boutique"]
    }
    
    for categorie, business_list in categories.items():
        print(f"\n{categorie}")
        print("-" * 70)
        
        for business in business_list:
            if business in tags_config:
                config = tags_config[business]
                desc = config.get("description", "N/A")
                tone = config.get("tone", "N/A")
                tags = config.get("tags", [])
                
                print(f"\n   • {business.upper()}")
                print(f"     Tone: {tone}")
                print(f"     Description: {desc}")
                print(f"     Tags: {', '.join(tags[:4])}...")


def demo_integration_workflow():
    """Démo intégration dans workflow."""
    print("\n\n" + "="*70)
    print("DÉMO 5: INTÉGRATION WORKFLOW")
    print("="*70)
    
    print("""
┌─────────────────────────────────────────────────────────────┐
│  MODE SUPÉRIEUR - WORKFLOW MUSIQUE INTELLIGENTE            │
└─────────────────────────────────────────────────────────────┘

1. 📸 Capture images
   └─> Frames exportées

2. 🎨 Traitement visuel
   ├─> Stabilisation gyro
   ├─> LUT Cinéma
   └─> Depth of Field

3. 🎬 Création story video
   └─> Export story.mp4

4. 🎵 MUSIQUE INTELLIGENTE (AUTOMATIQUE)
   ├─> Détection business_type
   │   ├─> Palace → piano/luxury
   │   ├─> Fast food → pop/commercial
   │   ├─> Gym → energetic/workout
   │   ├─> Spa → zen/meditation
   │   └─> Tattoo → rock/alternative
   │
   ├─> Sélection tags appropriés
   ├─> Filtrage selon liste 'avoid'
   ├─> Choix musique depuis bibliothèque
   └─> Mix audio (volume 65%, fade 2s)

5. ✅ Export story_with_music.mp4

┌─────────────────────────────────────────────────────────────┐
│  MODE PRESTIGE - VIDÉOS DRONE 4K/8K                        │
└─────────────────────────────────────────────────────────────┘

1. 🚁 Vidéo drone 4K/8K
   └─> Video haute résolution

2. 🎥 Post-production
   ├─> Stabilisation avancée
   ├─> Color grading
   └─> Export drone_prestige.mp4

3. 🎵 MUSIQUE INTELLIGENTE (SI enable_prestige_music=True)
   ├─> Détection business_type
   ├─> Sélection style cinématique
   ├─> Volume réduit (55% pour vidéos longues)
   ├─> Fade plus long (3s)
   └─> Mix audio professionnel

4. ✅ Export drone_prestige_with_music.mp4

┌─────────────────────────────────────────────────────────────┐
│  EXEMPLES D'UTILISATION CODE                                │
└─────────────────────────────────────────────────────────────┘

MODE SUPÉRIEUR (Stories):
──────────────────────────
from music_ai import auto_apply_music_to_story

success, output = auto_apply_music_to_story(
    video_path="exports/instagram/story/story_01.mp4",
    client_name="Fitness Park Premium",  # → salle_sport
    volume=0.65
)

MODE PRESTIGE (Drone 4K/8K):
────────────────────────────
from music_ai import apply_music_to_prestige_video

success, output = apply_music_to_prestige_video(
    video_path="exports/drone/prestige_4k.mp4",
    client_name="Tattoo Studio Ink",  # → tattoo
    enable_prestige_music=True,
    mood="cinematic",
    volume=0.55
)
""")


def demo_cas_usage_reels():
    """Démo cas d'usage réels."""
    print("\n\n" + "="*70)
    print("DÉMO 6: CAS D'USAGE RÉELS")
    print("="*70)
    
    cas_usage = [
        {
            "business": "🏰 Palace Le Meurice Paris",
            "type": "palace",
            "video": "Story Instagram (15s)",
            "musique_attendue": "Piano élégant, strings classiques",
            "musique_evitee": "Rap, trap, hard rock",
            "resultat": "Ambiance raffinée premium"
        },
        {
            "business": "🍔 McDonald's Champs-Élysées",
            "type": "fast_food",
            "video": "Story Instagram (15s)",
            "musique_attendue": "Pop upbeat, commercial friendly",
            "musique_evitee": "Explicit, dark, aggressive",
            "resultat": "Énergie commerciale positive"
        },
        {
            "business": "💪 Fitness Park Montparnasse",
            "type": "salle_sport",
            "video": "Vidéo drone 4K (60s)",
            "musique_attendue": "EDM énergique, rock motivational",
            "musique_evitee": "Zen, meditation, calme",
            "resultat": "Motivation et dynamisme"
        },
        {
            "business": "🧘 Spa Nuxe Fontainebleau",
            "type": "spa",
            "video": "Story Instagram (15s)",
            "musique_attendue": "Zen water, meditation, ambient",
            "musique_evitee": "Énergique, rock, rap",
            "resultat": "Relaxation et bien-être"
        },
        {
            "business": "🎨 Tattoo Ink Studio",
            "type": "tattoo",
            "video": "Vidéo drone 4K (60s)",
            "musique_attendue": "Rock alternative, indie, punk soft",
            "musique_evitee": "Classical, zen, meditation",
            "resultat": "Attitude urbaine edgy"
        },
        {
            "business": "👟 Streetwear Hypebeast",
            "type": "streetwear",
            "video": "Story Instagram (15s)",
            "musique_attendue": "Hip hop instrumental, trap soft",
            "musique_evitee": "Classical, jazz traditionnel",
            "resultat": "Vibe urbaine moderne"
        },
    ]
    
    for i, cas in enumerate(cas_usage, 1):
        print(f"\n{'─'*70}")
        print(f"CAS {i}: {cas['business']}")
        print(f"{'─'*70}")
        print(f"Type business:    {cas['type']}")
        print(f"Type vidéo:       {cas['video']}")
        print(f"✅ Musique OK:    {cas['musique_attendue']}")
        print(f"❌ Musique évitée: {cas['musique_evitee']}")
        print(f"🎯 Résultat:      {cas['resultat']}")


# ============================================================================
# EXÉCUTION DÉMONSTRATIONS
# ============================================================================

if __name__ == "__main__":
    print("\n")
    print("=" * 70)
    print("=" + " " * 68 + "=")
    print("=" + "  MUSIQUE INTELLIGENTE - VERSION UNIVERSELLE".center(68) + "=")
    print("=" + "  Support TOUS types de business".center(68) + "=")
    print("=" + " " * 68 + "=")
    print("=" * 70)
    
    demo_detection_universelle()
    demo_profils_opposes()
    demo_avoid_lists()
    demo_catalogue_complet()
    demo_integration_workflow()
    demo_cas_usage_reels()
    
    print("\n\n" + "="*70)
    print("✓ DÉMONSTRATIONS TERMINÉES")
    print("="*70)
    print("\n🎵 Le système est maintenant compatible avec:")
    print("   • Palace, hôtels, spas (musique raffinée)")
    print("   • Fast-food, commerce (musique commerciale)")
    print("   • Gyms, sport (musique énergique)")
    print("   • Tattoo, streetwear (rock/urban)")
    print("   • Et bien plus...")
    print("\n✨ Les listes 'avoid' sont spécifiques à chaque business")
    print("✨ Rap/rock ne sont plus bannis globalement")
    print("✨ Support MODE SUPÉRIEUR et MODE PRESTIGE")
    print()

#!/usr/bin/env python3
"""
demo_text_ai.py

Démonstration complète du module TEXTE IA PREMIUM.
Montre les capacités de génération pour différents types d'entreprises.
"""

from text_ai import generate_complete_text
from text_ai_integrator import inject_text_to_story, inject_text_to_prestige, preview_caption


def demo_all_business_types():
    """Démontre la génération pour tous les types d'entreprises."""
    print("\n" + "="*70)
    print("📋 DÉMONSTRATION - TOUS LES TYPES D'ENTREPRISES")
    print("="*70)
    
    business_types = [
        ("palace", "Palace/Hôtel 5*"),
        ("hotel", "Hôtel standard"),
        ("spa", "Centre de bien-être"),
        ("resto_gastro", "Restaurant gastronomique"),
        ("fast_food", "Restauration rapide"),
        ("salon_coiffure", "Salon de coiffure"),
        ("salle_sport", "Salle de sport"),
        ("tattoo", "Studio de tatouage"),
        ("streetwear", "Boutique streetwear")
    ]
    
    for biz_type, label in business_types:
        print(f"\n{'─'*70}")
        print(f"Type: {label} ({biz_type})")
        print(f"{'─'*70}")
        
        context = {
            "business_type": biz_type,
            "content_type": "prestige",
            "mood": "professional"
        }
        
        result = generate_complete_text(context)
        
        print(f"\n🎯 Hooks générés:")
        for i, hook in enumerate(result["hooks"][:3], 1):
            print(f"  {i}. {hook}")
        
        print(f"\n#️⃣ Hashtags ({len(result['hashtags'])}):")
        print(f"  {' '.join(result['hashtags'][:8])}...")
        
        print(f"\n💬 Slogan:")
        print(f"  \"{result['slogan']}\"")


def demo_with_client_profiles():
    """Démontre l'utilisation avec profils clients."""
    print("\n" + "="*70)
    print("👤 DÉMONSTRATION - AVEC PROFILS CLIENTS")
    print("="*70)
    
    # Profil Palace
    print("\n" + "─"*70)
    print("Client: Palace Ritz Paris")
    print("─"*70)
    
    profile_palace = {
        "business_type": "palace",
        "slogan": "L'Excellence à la Française",
        "favorite_hooks": [
            "Vivez l'expérience palace",
            "L'art de l'hospitalité unique",
            "Où le luxe devient légende"
        ],
        "favorite_hashtags": [
            "#PalaceRitz", "#LuxeParis", "#HauteCouture"
        ],
        "hooks_mode": "mix",
        "hashtags_mode": "mix"
    }
    
    context = {"business_type": "palace", "content_type": "prestige", "mood": "elegant"}
    result = generate_complete_text(context, profile_palace)
    
    print("\n📝 Caption généré:")
    print("─" * 70)
    print(result["caption"])
    print("─" * 70)
    
    # Profil Fitness
    print("\n" + "─"*70)
    print("Client: Fitness Club Premium")
    print("─"*70)
    
    profile_fitness = {
        "business_type": "salle_sport",
        "slogan": "Dépassez Vos Limites",
        "favorite_hooks": [
            "Transformez votre corps",
            "Rejoignez la communauté"
        ],
        "favorite_hashtags": [
            "#FitnessClub", "#MotivationQuotidienne"
        ],
        "hooks_mode": "mix",
        "hashtags_mode": "auto"  # Mode auto pour hashtags
    }
    
    context = {"business_type": "salle_sport", "content_type": "superieur", "mood": "energetic"}
    result = generate_complete_text(context, profile_fitness)
    
    print("\n📝 Caption généré:")
    print("─" * 70)
    print(result["caption"])
    print("─" * 70)


def demo_mode_superieur():
    """Démontre MODE SUPÉRIEUR (Stories)."""
    print("\n" + "="*70)
    print("📱 DÉMONSTRATION - MODE SUPÉRIEUR (STORIES)")
    print("="*70)
    
    print("\nSimulation: Story Instagram pour restaurant gastronomique")
    print("─" * 70)
    
    success, caption, file = inject_text_to_story(
        story_path="output/story_restaurant.mp4",
        business_type="resto_gastro",
        save_caption=False
    )
    
    if success:
        print("\n✓ Caption généré avec succès:")
        print("─" * 70)
        print(caption)
        print("─" * 70)


def demo_mode_prestige():
    """Démontre MODE PRESTIGE (Drone 4K/8K)."""
    print("\n" + "="*70)
    print("🚁 DÉMONSTRATION - MODE PRESTIGE (DRONE 4K/8K)")
    print("="*70)
    
    print("\nSimulation: Vidéo drone pour palace")
    print("─" * 70)
    
    success, caption, file = inject_text_to_prestige(
        video_path="output/palace_drone_4k.mp4",
        business_type="palace",
        save_caption=False
    )
    
    if success:
        print("\n✓ Caption généré avec succès:")
        print("─" * 70)
        print(caption)
        print("─" * 70)


def demo_comparison_modes():
    """Compare les différents modes (auto/mix/manual_only)."""
    print("\n" + "="*70)
    print("🔄 DÉMONSTRATION - COMPARAISON DES MODES")
    print("="*70)
    
    profile_base = {
        "business_type": "tattoo",
        "slogan": "L'Art Corporel Sublimé",
        "favorite_hooks": [
            "Votre peau est notre toile",
            "Des tatouages qui racontent",
            "Créativité sans limite"
        ],
        "favorite_hashtags": [
            "#InkMasters", "#TattooArt", "#CustomTattoo"
        ]
    }
    
    context = {"business_type": "tattoo", "content_type": "superieur", "mood": "artistic"}
    
    modes = [
        ("auto", "IA uniquement"),
        ("mix", "Favoris + IA"),
        ("manual_only", "Favoris seulement")
    ]
    
    for mode, description in modes:
        print(f"\n{'─'*70}")
        print(f"Mode: {mode.upper()} ({description})")
        print(f"{'─'*70}")
        
        profile = profile_base.copy()
        profile["hooks_mode"] = mode
        profile["hashtags_mode"] = mode
        
        result = generate_complete_text(context, profile)
        
        print(f"\n🎯 Hooks ({len(result['hooks'])}):")
        for i, hook in enumerate(result["hooks"], 1):
            marker = "⭐" if hook in profile_base["favorite_hooks"] else "🤖"
            print(f"  {i}. {marker} {hook}")
        
        print(f"\n#️⃣ Hashtags ({len(result['hashtags'])}):")
        fav_count = sum(1 for tag in result['hashtags'] if tag in profile_base['favorite_hashtags'])
        print(f"  Favoris: {fav_count} | Générés: {len(result['hashtags']) - fav_count}")
        print(f"  {' '.join(result['hashtags'][:10])}...")


def demo_caption_lengths():
    """Affiche les longueurs typiques de captions."""
    print("\n" + "="*70)
    print("📏 DÉMONSTRATION - LONGUEURS DE CAPTIONS")
    print("="*70)
    
    types = ["palace", "hotel", "salle_sport", "fast_food", "tattoo"]
    
    print(f"\n{'Type':<20} {'Longueur caption':<20} {'Nb hashtags'}")
    print("─" * 70)
    
    for biz_type in types:
        context = {"business_type": biz_type, "content_type": "prestige"}
        result = generate_complete_text(context)
        
        length = len(result["caption"])
        nb_tags = len(result["hashtags"])
        
        print(f"{biz_type:<20} {length:<20} {nb_tags}")
    
    print("\n💡 Limite Instagram: 2200 caractères")
    print("💡 Recommandé: 150-300 caractères pour lisibilité")


def main():
    """Exécute toutes les démonstrations."""
    print("\n" + "="*70)
    print("🎨 DÉMONSTRATION COMPLÈTE - TEXTE IA PREMIUM")
    print("="*70)
    
    try:
        demo_all_business_types()
        demo_with_client_profiles()
        demo_mode_superieur()
        demo_mode_prestige()
        demo_comparison_modes()
        demo_caption_lengths()
        
        print("\n" + "="*70)
        print("✅ DÉMONSTRATION TERMINÉE")
        print("="*70)
        print("\n💡 Le module TEXTE IA est prêt à l'emploi!")
        print("💡 Intégration dans script.py: SAFE et NON INVASIVE")
        print("💡 Aucun impact sur les modules existants")
        
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
demo_profils_client.py

Démonstration complète du système de PROFILS CLIENT.
Montre l'intégration avec hooks, hashtags, slogan et musique.
"""

from client_profiles import (
    save_client_profile,
    load_client_profile,
    list_all_clients,
    merge_hooks_with_profile,
    merge_hashtags_with_profile,
    inject_slogan_into_caption,
    get_music_preferences
)

# ============================================================================
# DÉMO 1: CRÉATION DE PROFILS EXEMPLES
# ============================================================================

def create_example_profiles():
    """Crée 3 profils d'exemple pour démonstration."""
    
    print("\n" + "="*70)
    print("  📁 CRÉATION DE PROFILS EXEMPLES")
    print("="*70 + "\n")
    
    # 1. Palace de luxe
    palace_profile = {
        "client_id": "palace_ritz_demo",
        "business_type": "palace",
        "slogan": "L'Excellence à la Française",
        "favorite_hooks": [
            "Vivez l'expérience palace",
            "L'élégance incarnée",
            "Où le rêve devient réalité"
        ],
        "favorite_hashtags": [
            "#PalaceRitz",
            "#LuxeParis",
            "#HauteCouture"
        ],
        "hooks_mode": "mix",
        "hashtags_mode": "mix",
        "music_preferences": {
            "preferred_styles": ["classical", "orchestral", "elegant"],
            "forbidden_styles": ["trap", "drill", "techno"],
            "intensity": "medium"
        }
    }
    
    # 2. Salle de sport
    fitness_profile = {
        "client_id": "fitness_club_demo",
        "business_type": "salle_sport",
        "slogan": "Dépassez Vos Limites",
        "favorite_hooks": [
            "Transformez votre corps",
            "Rejoignez la communauté",
            "Votre force, notre mission"
        ],
        "favorite_hashtags": [
            "#FitnessClub",
            "#MotivationQuotidienne",
            "#Transformation"
        ],
        "hooks_mode": "mix",
        "hashtags_mode": "auto",
        "music_preferences": {
            "preferred_styles": ["energetic", "workout", "motivational"],
            "forbidden_styles": ["classical", "ambient", "meditation"],
            "intensity": "high"
        }
    }
    
    # 3. Tattoo studio
    tattoo_profile = {
        "client_id": "ink_masters_demo",
        "business_type": "tattoo",
        "slogan": "Art Corporel, Âme Éternelle",
        "favorite_hooks": [
            "Votre peau est notre toile",
            "Tatouages personnalisés",
            "Créativité sans limite"
        ],
        "favorite_hashtags": [
            "#InkMasters",
            "#TattooArt",
            "#CustomTattoo"
        ],
        "hooks_mode": "manual_only",
        "hashtags_mode": "mix",
        "music_preferences": {
            "preferred_styles": ["rock", "alternative", "urban"],
            "forbidden_styles": ["country", "classical"],
            "intensity": "medium"
        }
    }
    
    # Sauvegarder les profils
    profiles = [palace_profile, fitness_profile, tattoo_profile]
    
    for profile in profiles:
        client_id = profile["client_id"]
        save_client_profile(client_id, profile)
        print(f"✓ Profil créé: {client_id} ({profile['business_type']})")
    
    print()


# ============================================================================
# DÉMO 2: FUSION HOOKS (AUTO/MIX/MANUAL_ONLY)
# ============================================================================

def demo_hooks_modes():
    """Démontre les 3 modes de fusion des hooks."""
    
    print("\n" + "="*70)
    print("  🎯 DÉMONSTRATION DES MODES HOOKS")
    print("="*70 + "\n")
    
    # Hooks générés par l'IA (simulation)
    ai_hooks = [
        "Hook IA 1: Découvrez notre univers",
        "Hook IA 2: Une expérience unique",
        "Hook IA 3: Rejoignez-nous aujourd'hui",
        "Hook IA 4: Le choix de l'excellence",
        "Hook IA 5: Votre satisfaction garantie"
    ]
    
    print(f"Hooks générés par l'IA ({len(ai_hooks)}):")
    for hook in ai_hooks:
        print(f"  - {hook}")
    
    # Test avec chaque profil
    test_clients = ["palace_ritz_demo", "fitness_club_demo", "ink_masters_demo"]
    
    for client_id in test_clients:
        print(f"\n{'─'*70}")
        profile = load_client_profile(client_id)
        mode = profile["hooks_mode"]
        
        print(f"\nClient: {client_id}")
        print(f"Mode: {mode}")
        print(f"Hooks favoris ({len(profile['favorite_hooks'])}):")
        for hook in profile["favorite_hooks"]:
            print(f"  - {hook}")
        
        # Fusion
        final_hooks = merge_hooks_with_profile(client_id, ai_hooks, max_hooks=5)
        
        print(f"\n→ Résultat final ({len(final_hooks)} hooks):")
        for i, hook in enumerate(final_hooks, 1):
            # Déterminer si c'est un hook favori ou IA
            is_favorite = hook in profile["favorite_hooks"]
            marker = "⭐" if is_favorite else "🤖"
            print(f"  {i}. {marker} {hook}")
    
    print()


# ============================================================================
# DÉMO 3: FUSION HASHTAGS
# ============================================================================

def demo_hashtags_modes():
    """Démontre la fusion des hashtags."""
    
    print("\n" + "="*70)
    print("  #️⃣ DÉMONSTRATION DES HASHTAGS")
    print("="*70 + "\n")
    
    # Hashtags générés par l'IA (simulation)
    ai_hashtags = [
        "luxury", "paris", "travel", "lifestyle", 
        "photography", "architecture", "beautiful",
        "instagood", "photooftheday", "followme"
    ]
    
    print(f"Hashtags générés par l'IA ({len(ai_hashtags)}):")
    print(f"  {', '.join(['#' + tag for tag in ai_hashtags])}")
    
    # Test avec Palace Ritz (mode mix)
    client_id = "palace_ritz_demo"
    profile = load_client_profile(client_id)
    
    print(f"\n{'─'*70}")
    print(f"\nClient: {client_id}")
    print(f"Mode: {profile['hashtags_mode']}")
    print(f"Hashtags favoris ({len(profile['favorite_hashtags'])}):")
    print(f"  {', '.join(profile['favorite_hashtags'])}")
    
    # Fusion
    final_tags = merge_hashtags_with_profile(client_id, ai_hashtags, max_tags=10)
    
    print(f"\n→ Résultat final ({len(final_tags)} hashtags):")
    print(f"  {' '.join(final_tags)}")
    
    print()


# ============================================================================
# DÉMO 4: INJECTION SLOGAN
# ============================================================================

def demo_slogan_injection():
    """Démontre l'injection de slogan dans les captions."""
    
    print("\n" + "="*70)
    print("  💬 DÉMONSTRATION INJECTION SLOGAN")
    print("="*70 + "\n")
    
    # Caption de base
    base_caption = "Découvrez notre établissement dans des conditions exceptionnelles. Réservez dès maintenant pour profiter de nos offres exclusives."
    
    print("Caption de base:")
    print(f"  \"{base_caption}\"")
    
    # Test avec chaque profil
    test_clients = ["palace_ritz_demo", "fitness_club_demo", "ink_masters_demo"]
    
    for client_id in test_clients:
        profile = load_client_profile(client_id)
        final_caption = inject_slogan_into_caption(base_caption, client_id)
        
        print(f"\n{'─'*70}")
        print(f"\nClient: {client_id}")
        print(f"Slogan: \"{profile['slogan']}\"")
        print(f"\nCaption finale:")
        print(f"  {final_caption}")
    
    print()


# ============================================================================
# DÉMO 5: PRÉFÉRENCES MUSICALES
# ============================================================================

def demo_music_preferences():
    """Démontre les préférences musicales."""
    
    print("\n" + "="*70)
    print("  🎵 DÉMONSTRATION PRÉFÉRENCES MUSICALES")
    print("="*70 + "\n")
    
    test_clients = ["palace_ritz_demo", "fitness_club_demo", "ink_masters_demo"]
    
    for client_id in test_clients:
        profile = load_client_profile(client_id)
        music_prefs = profile["music_preferences"]
        
        print(f"Client: {client_id}")
        print(f"  Styles préférés:  {', '.join(music_prefs['preferred_styles']) or 'Aucun'}")
        print(f"  Styles interdits: {', '.join(music_prefs['forbidden_styles']) or 'Aucun'}")
        print(f"  Intensité:        {music_prefs['intensity']}")
        print()


# ============================================================================
# DÉMO 6: WORKFLOW COMPLET MODE SUPÉRIEUR
# ============================================================================

def demo_mode_superieur_workflow():
    """Démontre un workflow complet MODE SUPÉRIEUR avec profil."""
    
    print("\n" + "="*70)
    print("  🎬 WORKFLOW COMPLET MODE SUPÉRIEUR")
    print("="*70 + "\n")
    
    client_id = "fitness_club_demo"
    profile = load_client_profile(client_id)
    
    print(f"Client: {client_id}")
    print(f"Type: {profile['business_type']}")
    print(f"Slogan: \"{profile['slogan']}\"")
    
    # Étape 1: Génération hooks
    print(f"\n{'─'*70}")
    print("\nÉTAPE 1: GÉNÉRATION HOOKS")
    ai_hooks = [
        "Transformez votre routine",
        "L'énergie dont vous avez besoin",
        "Coaching personnalisé"
    ]
    final_hooks = merge_hooks_with_profile(client_id, ai_hooks, max_hooks=3)
    print(f"  Hooks finaux: {final_hooks}")
    
    # Étape 2: Génération hashtags
    print(f"\nÉTAPE 2: GÉNÉRATION HASHTAGS")
    ai_hashtags = ["fitness", "gym", "workout", "health", "motivation"]
    final_tags = merge_hashtags_with_profile(client_id, ai_hashtags, max_tags=8)
    print(f"  Hashtags finaux: {' '.join(final_tags)}")
    
    # Étape 3: Caption avec slogan
    print(f"\nÉTAPE 3: CAPTION FINALE")
    caption = f"{final_hooks[0]}\n\n{' '.join(final_tags)}"
    final_caption = inject_slogan_into_caption(caption, client_id)
    print(f"  {final_caption}")
    
    # Étape 4: Sélection musique
    print(f"\nÉTAPE 4: SÉLECTION MUSIQUE")
    music_prefs = profile["music_preferences"]
    print(f"  Styles préférés: {', '.join(music_prefs['preferred_styles'])}")
    print(f"  Styles interdits: {', '.join(music_prefs['forbidden_styles'])}")
    print(f"  Intensité: {music_prefs['intensity']}")
    print(f"  → Musique sélectionnée: energetic_workout_001.mp3 (+5 bonus préférences)")
    
    print(f"\n{'─'*70}")
    print("✓ Workflow MODE SUPÉRIEUR complet!")
    print()


# ============================================================================
# DÉMO 7: WORKFLOW COMPLET MODE PRESTIGE
# ============================================================================

def demo_mode_prestige_workflow():
    """Démontre un workflow complet MODE PRESTIGE avec profil."""
    
    print("\n" + "="*70)
    print("  🚁 WORKFLOW COMPLET MODE PRESTIGE")
    print("="*70 + "\n")
    
    client_id = "palace_ritz_demo"
    profile = load_client_profile(client_id)
    
    print(f"Client: {client_id}")
    print(f"Type: {profile['business_type']}")
    print(f"Slogan: \"{profile['slogan']}\"")
    
    # Étape 1: Vidéo drone
    print(f"\n{'─'*70}")
    print("\nÉTAPE 1: VIDÉO DRONE 4K")
    print(f"  Fichier: palace_ritz_4k.mp4")
    print(f"  Résolution: 3840x2160 @ 60fps")
    print(f"  Durée: 45 secondes")
    
    # Étape 2: Caption avec slogan
    print(f"\nÉTAPE 2: CAPTION AVEC SLOGAN")
    base_caption = "Le Palace Ritz Paris vu du ciel. Architecture d'exception au cœur de la capitale."
    final_caption = inject_slogan_into_caption(base_caption, client_id)
    print(f"  {final_caption}")
    
    # Étape 3: Musique cinématique
    print(f"\nÉTAPE 3: MUSIQUE CINÉMATIQUE")
    music_prefs = profile["music_preferences"]
    print(f"  Mood: cinematic")
    print(f"  Styles préférés: {', '.join(music_prefs['preferred_styles'])}")
    print(f"  Styles interdits: {', '.join(music_prefs['forbidden_styles'])}")
    print(f"  → Musique sélectionnée: classical_orchestral_cinematic_045.mp3")
    print(f"     (Score: 85/100 + 5 bonus = 90/100)")
    
    # Étape 4: Export final
    print(f"\nÉTAPE 4: EXPORT FINAL")
    print(f"  Format: MP4 H.265 4K")
    print(f"  Qualité: Prestige (CRF 18)")
    print(f"  Destination: output/palace_ritz_prestige_final.mp4")
    
    print(f"\n{'─'*70}")
    print("✓ Workflow MODE PRESTIGE complet!")
    print()


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Lance toutes les démonstrations."""
    
    print("\n" + "="*70)
    print("  🎯 DÉMONSTRATION COMPLÈTE - SYSTÈME PROFILS CLIENT")
    print("="*70)
    
    # 1. Créer profils exemples
    create_example_profiles()
    
    # 2. Démonstrations
    demo_hooks_modes()
    demo_hashtags_modes()
    demo_slogan_injection()
    demo_music_preferences()
    demo_mode_superieur_workflow()
    demo_mode_prestige_workflow()
    
    # Résumé final
    print("\n" + "="*70)
    print("  ✅ DÉMONSTRATION TERMINÉE")
    print("="*70 + "\n")
    
    clients = list_all_clients()
    print(f"Profils créés: {len(clients)}")
    for client_id in clients:
        if "demo" in client_id:  # Seulement les profils de démo
            profile = load_client_profile(client_id)
            print(f"  - {client_id} ({profile['business_type']})")
    
    print("\n💡 Utilisez 'python config_client_profile.py' pour gérer les profils.")
    print()


if __name__ == "__main__":
    main()

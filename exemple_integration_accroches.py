#!/usr/bin/env python3
"""
Exemple d'intégration export_accroches_client() dans le workflow principal

Ce script montre comment intégrer automatiquement l'export des phrases IA
après chaque export de visuels (photos/vidéos).
"""

import os
from export_accroches import export_accroches_client, export_accroches_client_from_session


# ========================================
# EXEMPLE 1: Intégration Simple
# ========================================

def exemple_integration_simple():
    """Exemple basique d'ajout après export visuels"""
    
    print("=" * 60)
    print("EXEMPLE 1: Intégration Simple")
    print("=" * 60)
    
    # Variables client (normalement extraites du workflow)
    client_name = "Restaurant Vitalisoire"
    mode = "supérieur"
    tonalite = "emotionnel"
    reseau = "Instagram"
    format_type = "Post"
    
    # Phrase IA générée (normalement par GPT/Claude)
    phrase_ia = "Découvrez une cuisine d'exception dans un cadre unique 🍽️✨"
    hashtags_ia = ["gastronomie", "restaurant", "thonon", "hautesavoie", "lacleman"]
    
    # Dossier d'export (où sont déjà les photos/vidéos)
    export_dir = f"C:/AR-Project/{client_name}/exports/{reseau}/{format_type}"
    
    print(f"\n📁 Dossier d'export: {export_dir}")
    print(f"📸 Photos/vidéos déjà exportées...")
    
    # AJOUT: Export phrases IA
    print(f"\n💡 Ajout fichier phrases_IA.txt...")
    result = export_accroches_client(
        client_name=client_name,
        mode=mode,
        tonalite=tonalite,
        reseau=reseau,
        format_type=format_type,
        phrase_accroche=phrase_ia,
        hashtags=hashtags_ia,
        export_dir=export_dir
    )
    
    if result:
        print(f"\n✅ Export complet:")
        print(f"   - Photos/vidéos: {export_dir}/")
        print(f"   - Phrases IA: {result}")


# ========================================
# EXEMPLE 2: Boucle Multi-Réseaux
# ========================================

def exemple_boucle_multi_reseaux():
    """Exemple avec boucle pour plusieurs réseaux/formats"""
    
    print("\n" + "=" * 60)
    print("EXEMPLE 2: Boucle Multi-Réseaux/Formats")
    print("=" * 60)
    
    # Configuration client
    client_name = "Restaurant Vitalisoire"
    mode = "prestige"
    tonalite = "inspirationnel"
    
    # Réseaux et formats choisis
    reseaux_formats = {
        'Instagram': ['Post', 'Story', 'Reel'],
        'TikTok': ['Reel'],
        'Facebook': ['Post']
    }
    
    # Phrases IA générées par réseau/format (exemple)
    phrases_ia = {
        'Instagram': {
            'Post': "Une expérience culinaire qui éveille vos sens 🌟",
            'Story': "Coulisses de notre cuisine d'exception ✨",
            'Reel': "Découvrez l'art de la gastronomie française 🍷"
        },
        'TikTok': {
            'Reel': "Quand la passion rencontre la tradition 🔥"
        },
        'Facebook': {
            'Post': "Bienvenue dans notre univers gastronomique 🍽️"
        }
    }
    
    # Hashtags par réseau
    hashtags_ia = {
        'Instagram': ['gastronomie', 'foodlover', 'restaurant', 'thonon'],
        'TikTok': ['tiktokfood', 'cooking', 'chef'],
        'Facebook': ['restaurant', 'cuisine', 'hautesavoie']
    }
    
    print(f"\n📦 Client: {client_name}")
    print(f"🎨 Mode: {mode}")
    print(f"🎯 Tonalité: {tonalite}")
    
    # Boucle sur tous les réseaux/formats
    exports_count = 0
    for reseau, formats in reseaux_formats.items():
        print(f"\n📱 Réseau: {reseau}")
        
        for format_type in formats:
            print(f"  📄 Format: {format_type}")
            
            # Dossier d'export
            export_dir = f"C:/AR-Project/{client_name}/exports/{reseau}/{format_type}"
            
            # Export visuels (simulation)
            print(f"     [1] Export photos/vidéos → {export_dir}/")
            
            # Export phrases IA
            print(f"     [2] Export phrases IA...")
            result = export_accroches_client(
                client_name=client_name,
                mode=mode,
                tonalite=tonalite,
                reseau=reseau,
                format_type=format_type,
                phrase_accroche=phrases_ia[reseau][format_type],
                hashtags=hashtags_ia[reseau],
                export_dir=export_dir
            )
            
            if result:
                exports_count += 1
                print(f"     ✅ Complet")
    
    print(f"\n🎉 Tous exports terminés: {exports_count} dossiers créés")


# ========================================
# EXEMPLE 3: Depuis Session JSON
# ========================================

def exemple_session_json():
    """Exemple avec chargement depuis log JSON"""
    
    print("\n" + "=" * 60)
    print("EXEMPLE 3: Export depuis Session JSON")
    print("=" * 60)
    
    # Simulation d'un log de session
    # (normalement chargé depuis logs/session_YYYYMMDD_HHMMSS.json)
    session_log = {
        'exports': [
            {
                'client': 'Restaurant Vitalisoire',
                'mode': 'prestige',
                'tonalite': 'emotionnel',
                'reseau': 'Instagram',
                'format': 'Post',
                'phrase_ia': 'Une cuisine qui raconte une histoire unique 📖✨',
                'hashtags': ['storytelling', 'gastronomie', 'restaurant'],
                'export_dir': 'C:/AR-Project/vitalisoire/exports/instagram/post'
            },
            {
                'client': 'Restaurant Vitalisoire',
                'mode': 'prestige',
                'tonalite': 'inspirationnel',
                'reseau': 'TikTok',
                'format': 'Reel',
                'phrase_ia': 'Quand tradition et modernité se rencontrent 🔥',
                'hashtags': ['tiktokfood', 'chef', 'cooking'],
                'export_dir': 'C:/AR-Project/vitalisoire/exports/tiktok/reel'
            }
        ]
    }
    
    print(f"\n📋 Chargement session log...")
    print(f"📊 {len(session_log['exports'])} exports trouvés")
    
    # Traiter chaque export
    for idx, export_data in enumerate(session_log['exports'], 1):
        print(f"\n🔄 Export {idx}/{len(session_log['exports'])}")
        print(f"   Réseau: {export_data['reseau']}")
        print(f"   Format: {export_data['format']}")
        
        result = export_accroches_client_from_session(
            session_data=export_data,
            export_dir=export_data['export_dir']
        )
        
        if result:
            print(f"   ✅ phrases_IA.txt créé")
    
    print(f"\n✅ Traitement session complet")


# ========================================
# EXEMPLE 4: Intégration dans Fonction Dispatch
# ========================================

def dispatch_final_avec_accroches(client_path, client_name, mode, tonalite, 
                                  reseau, format_type, phrase_ia, hashtags_ia):
    """
    Exemple de fonction dispatch_final() améliorée
    Inclut automatiquement l'export des phrases IA
    """
    
    print(f"\n[INFO] Dispatch final pour {client_name}")
    print(f"[INFO] Réseau: {reseau}, Format: {format_type}")
    
    # 1. Créer dossier d'export
    export_dir = os.path.join(client_path, "exports", reseau.lower(), format_type.lower())
    os.makedirs(export_dir, exist_ok=True)
    
    # 2. Copier photos/vidéos (simulation)
    print(f"[EXPORT] Photos/vidéos → {export_dir}/")
    # ... code existant pour copier fichiers ...
    
    # 3. NOUVEAU: Export phrases IA
    print(f"[EXPORT] Phrases IA...")
    result = export_accroches_client(
        client_name=client_name,
        mode=mode,
        tonalite=tonalite,
        reseau=reseau,
        format_type=format_type,
        phrase_accroche=phrase_ia,
        hashtags=hashtags_ia,
        export_dir=export_dir
    )
    
    if result:
        print(f"[OK] Dispatch complet pour {reseau}/{format_type}")
        return True
    else:
        print(f"[WARN] Dispatch partiel (phrases IA manquantes)")
        return False


def exemple_fonction_dispatch():
    """Démonstration dispatch amélioré"""
    
    print("\n" + "=" * 60)
    print("EXEMPLE 4: Fonction Dispatch Améliorée")
    print("=" * 60)
    
    # Appel exemple
    dispatch_final_avec_accroches(
        client_path="C:/AR-Project/vitalisoire",
        client_name="Restaurant Vitalisoire",
        mode="prestige",
        tonalite="emotionnel",
        reseau="Instagram",
        format_type="Story",
        phrase_ia="Plongez dans l'univers de la haute gastronomie française ⭐",
        hashtags_ia=["hautecuisine", "michelin", "gastronomie", "france"]
    )


# ========================================
# MAIN
# ========================================

if __name__ == "__main__":
    print("\n🚀 EXEMPLES D'INTÉGRATION export_accroches_client()")
    print("=" * 60)
    
    # Lancer tous les exemples
    exemple_integration_simple()
    exemple_boucle_multi_reseaux()
    exemple_session_json()
    exemple_fonction_dispatch()
    
    print("\n" + "=" * 60)
    print("✅ Tous les exemples exécutés avec succès !")
    print("=" * 60)
    print("\n💡 Ces exemples montrent comment intégrer l'export automatique")
    print("   des phrases IA dans votre workflow existant.")

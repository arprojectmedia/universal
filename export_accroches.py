#!/usr/bin/env python3
"""
export_accroches.py
Module pour exporter automatiquement les phrases IA et hashtags
dans le dossier d'export final des visuels.
"""

import os
import datetime


def export_accroches_client(client_name, mode, tonalite, reseau, format_type, 
                            phrase_accroche, hashtags, export_dir):
    """
    Exporte automatiquement un fichier texte avec les phrases IA et hashtags
    dans le même dossier que les exports photos/vidéos.
    
    Args:
        client_name: Nom du client
        mode: Mode de prestation ('supérieur' ou 'prestige')
        tonalite: Tonalité IA utilisée
        reseau: Réseau social (Instagram, TikTok, etc.)
        format_type: Type de format (Post, Story, Reel, etc.)
        phrase_accroche: Phrase d'accroche générée par IA
        hashtags: Liste ou string des hashtags IA
        export_dir: Chemin du dossier d'export final
    
    Returns:
        str: Chemin du fichier créé, ou None si erreur
    """
    try:
        # Créer le dossier si nécessaire
        os.makedirs(export_dir, exist_ok=True)
        
        # Chemin du fichier phrases_IA.txt
        fichier_path = os.path.join(export_dir, "phrases_IA.txt")
        
        # Date et heure actuelles
        maintenant = datetime.datetime.now()
        date_str = maintenant.strftime("%Y-%m-%d %H:%M:%S")
        
        # Formater les hashtags
        if isinstance(hashtags, list):
            hashtags_str = " ".join(f"#{tag}" if not tag.startswith("#") else tag for tag in hashtags)
        else:
            hashtags_str = str(hashtags) if hashtags else ""
        
        # Formater la phrase d'accroche
        phrase_str = str(phrase_accroche) if phrase_accroche else "(Aucune phrase générée)"
        
        # Contenu du fichier
        contenu = f"""Client : {client_name}
Mode : {mode}
Tonalité : {tonalite}
Réseau : {reseau}
Format : {format_type}
Date : {date_str}

Phrase d'accroche : "{phrase_str}"

Hashtags : {hashtags_str}

---
Généré automatiquement par le système IA
"""
        
        # Écrire le fichier
        with open(fichier_path, 'w', encoding='utf-8') as f:
            f.write(contenu)
        
        print(f"[EXPORT CLIENT] Fichier phrases_IA.txt ajouté dans le dossier d'export final.")
        print(f"[EXPORT CLIENT] Emplacement : {fichier_path}")
        
        return fichier_path
        
    except Exception as e:
        print(f"[ERREUR] Impossible de créer phrases_IA.txt : {e}")
        return None


def export_accroches_client_from_session(session_data, export_dir):
    """
    Variante qui extrait les données depuis un dictionnaire de session/log JSON.
    
    Args:
        session_data: Dictionnaire contenant les données de session
            Exemple: {
                'client': 'mon_client',
                'mode': 'supérieur',
                'tonalite': 'emotionnel',
                'reseau': 'Instagram',
                'format': 'Post',
                'phrase_ia': 'Découvrez notre nouveau...',
                'hashtags': ['cuisine', 'gastronomie', 'restaurant']
            }
        export_dir: Chemin du dossier d'export final
    
    Returns:
        str: Chemin du fichier créé, ou None si erreur
    """
    try:
        # Extraire les données de la session
        client_name = session_data.get('client', 'Client inconnu')
        mode = session_data.get('mode', 'standard')
        tonalite = session_data.get('tonalite', 'neutre')
        reseau = session_data.get('reseau', 'Réseau non spécifié')
        format_type = session_data.get('format', 'Format non spécifié')
        phrase_accroche = session_data.get('phrase_ia', session_data.get('accroche', ''))
        hashtags = session_data.get('hashtags', [])
        
        # Appeler la fonction principale
        return export_accroches_client(
            client_name=client_name,
            mode=mode,
            tonalite=tonalite,
            reseau=reseau,
            format_type=format_type,
            phrase_accroche=phrase_accroche,
            hashtags=hashtags,
            export_dir=export_dir
        )
        
    except Exception as e:
        print(f"[ERREUR] Impossible d'extraire les données de session : {e}")
        return None


if __name__ == "__main__":
    # Exemples d'utilisation
    print("📝 Exemples d'utilisation export_accroches_client()")
    print("=" * 60)
    
    # Exemple 1 : Appel direct avec paramètres
    print("\n1️⃣ Appel direct :")
    export_accroches_client(
        client_name="Restaurant Vitalisoire",
        mode="supérieur",
        tonalite="emotionnel",
        reseau="Instagram",
        format_type="Post",
        phrase_accroche="Découvrez une expérience culinaire unique dans un cadre exceptionnel",
        hashtags=["cuisine", "gastronomie", "restaurant", "foodlover"],
        export_dir="./temp/example_export1"
    )
    
    # Exemple 2 : Depuis données de session/log JSON
    print("\n2️⃣ Depuis session data :")
    session_data = {
        'client': 'Restaurant Vitalisoire',
        'mode': 'prestige',
        'tonalite': 'inspirationnel',
        'reseau': 'TikTok',
        'format': 'Reel',
        'phrase_ia': 'Une cuisine qui raconte une histoire...',
        'hashtags': ['tiktokfood', 'restaurant', 'gastronomie']
    }
    
    export_accroches_client_from_session(
        session_data=session_data,
        export_dir="./temp/example_export2"
    )

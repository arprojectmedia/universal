"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    CONTEXTUAL HELP SYSTEM - UNIVERSAL                      ║
║                  Système d'aide contextuelle pour l'UX                     ║
║                                                                            ║
║  Fournit une aide contextuelle à chaque étape du workflow client          ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

# ═══════════════════════════════════════════════════════════════════════════
# TOPICS D'AIDE CONTEXTUELLE
# ═══════════════════════════════════════════════════════════════════════════

HELP_TOPICS = {
    "client_name": {
        "title": "NOM DU CLIENT",
        "content": """
Le nom du client sert à:
  • Identifier le projet dans vos fichiers
  • Créer un dossier dédié dans 'clients/'
  • Nommer automatiquement les exports (ex: clients/RestoPro/)

EXEMPLES:
  • RestoPro (restaurant)
  • BatimentPro (entreprise BTP)
  • agenceimmo (agence immobilière)

CONSEILS:
  • Utilisez un nom court, sans espaces ni caractères spéciaux
  • Évitez les accents (préférez 'batiment' à 'bâtiment')
  • Le nom sera utilisé dans tous les fichiers générés
"""
    },
    
    "client_language": {
        "title": "LANGUE DU CLIENT",
        "content": """
Sélectionnez la langue principale de votre client.

LANGUES DISPONIBLES:
  • fr     : Français (France)
  • fr-ch  : Français (Suisse)
  • fr-be  : Français (Belgique)
  • fr-ca  : Français (Canada)
  • en     : Anglais
  • es     : Espagnol
  • it     : Italien
  • de     : Allemand
  • pt     : Portugais
  • ru     : Russe
  • zh     : Chinois

La langue détermine:
  • Les textes générés dans les vidéos
  • Les accroches marketing
  • Les sous-titres automatiques
"""
    },
    
    "publish_mode": {
        "title": "MODE DE PUBLICATION",
        "content": """
Choisissez comment publier vos vidéos:

[1] AUTO - Publication automatique
  ✓ Envoi direct sur les réseaux sociaux
  ✓ Horaires optimisés par IA
  ✓ Hashtags générés automatiquement
  ⚠ Nécessite la configuration des API (Facebook, Instagram, TikTok)

[2] MANUEL - Préparation pour publication manuelle
  ✓ Fichiers optimisés par plateforme
  ✓ Dossiers séparés (facebook/, instagram/, tiktok/)
  ✓ Pas besoin de clés API
  → Vous uploadez manuellement ensuite

CONSEIL: Débutez en mode MANUEL pour tester
"""
    },
    
    "service_level": {
        "title": "NIVEAU DE PRESTATION",
        "content": """
UNIVERSAL propose deux niveaux de service:

[1] SUPÉRIEUR - Pipeline standard (recommandé)
  • Optimisation IA des vidéos
  • Exports 4K/8K
  • Musique intelligente
  • Stabilisation gyroscopique
  ⚡ Temps de traitement: RAPIDE
  💾 Utilisation RAM: MODÉRÉE

[2] PRESTIGE - Pipeline premium cinématique
  • Tout du mode Supérieur +
  • Cinema Rig (caméra cinématique avancée)
  • HDR dynamique + Golden Hour
  • Drone virtuel 3D géolocalisé
  • Dashboard de contrôle en temps réel
  ⚡ Temps de traitement: PLUS LONG
  💾 Utilisation RAM: ÉLEVÉE

CHOISIR PRESTIGE SI:
  • Client haut de gamme (luxe, immobilier premium)
  • Budget confortable
  • Recherche de qualité cinéma maximale
"""
    },
    
    "cinema_rig_presets": {
        "title": "PRESETS CINEMA RIG",
        "content": """
Les presets définissent la qualité du rendu cinématique:

LITE (Rapide, 6 GB RAM)
  → Développement/test rapide

STANDARD (Recommandé, 12 GB RAM)
  → Qualité professionnelle, temps raisonnable

PRO (Premium, 16 GB RAM)
  → Haute qualité pour clients exigeants

ULTRA (Maximum, 24 GB RAM)
  → Qualité cinéma absolue (projets exceptionnels)

CONSEIL: Commencez avec STANDARD, passez à PRO si nécessaire
"""
    },
    
    "license_missing": {
        "title": "LICENCE NON TROUVÉE",
        "content": """
Universal nécessite une licence valide pour fonctionner.

QUE FAIRE?
1. Si vous avez déjà une clé de licence:
   → Placez-la dans le fichier 'license.key'
   → Relancez Universal

2. Si vous n'avez pas de licence:
   → Contactez AR-Project pour obtenir une clé
   → Email: commercial@ar-project.com
   → Site: https://universal.ar-project.com

3. Si vous êtes en démonstration:
   → Demandez une licence d'essai (14 jours)

FORMATS DE LICENCE:
  • 1 poste   : Indépendant
  • 5 postes  : Petite agence
  • 10 postes : Agence moyenne
  • 40 postes : Grande agence
"""
    },
    
    "license_suspended": {
        "title": "LICENCE SUSPENDUE",
        "content": """
Votre licence a été temporairement suspendue.

RAISONS POSSIBLES:
  • Facture impayée
  • Renouvellement en cours
  • Problème administratif

ACTION:
  → Contactez AR-Project: support@ar-project.com
  → Vérifiez vos paiements
  → Votre licence sera réactivée après régularisation

NOTE: Aucune donnée n'est perdue pendant la suspension
"""
    },
    
    "max_devices_reached": {
        "title": "LIMITE D'APPAREILS ATTEINTE",
        "content": """
Votre licence a atteint le nombre maximum d'ordinateurs autorisés.

SOLUTIONS:
1. Révoquer un ancien appareil:
   → Contactez votre administrateur
   → Demandez la révocation d'un PC non utilisé

2. Upgrader votre licence:
   → Passez à un plan avec plus de postes
   → Contact: commercial@ar-project.com

3. Acheter une licence supplémentaire:
   → Pour un nouveau poste/équipe

VÉRIFIER VOS APPAREILS:
  → Menu admin: voir les PC actifs
  → Identifier les PC à révoquer
"""
    },
    
    "video_input": {
        "title": "VIDÉOS SOURCE",
        "content": """
Universal optimise vos vidéos brutes pour les réseaux sociaux.

FORMATS ACCEPTÉS:
  • MP4, MOV, AVI, MKV
  • Résolution: 720p à 8K
  • Durée: 10 secondes à 30 minutes

OÙ PLACER VOS VIDÉOS?
1. Créez un dossier dans 'videos_input/'
   Exemple: videos_input/RestoPro/

2. Copiez vos vidéos dedans

3. Lancez Universal et choisissez ce client

CONSEIL:
  • Nommez vos fichiers clairement (ex: terrasse_01.mp4)
  • Groupez par projet/thème
  • Évitez les noms avec espaces ou accents
"""
    },
    
    "export_formats": {
        "title": "FORMATS D'EXPORT",
        "content": """
Universal optimise automatiquement pour chaque plateforme:

FACEBOOK:
  • Format: 1:1 (carré) ou 16:9 (paysage)
  • Résolution: 1080p
  • Hashtags: Générés par IA

INSTAGRAM:
  • Feed: 1:1 (carré)
  • Stories/Reels: 9:16 (vertical)
  • Résolution: 1080p

TIKTOK:
  • Format: 9:16 (vertical)
  • Résolution: 1080p
  • Accroches: Optimisées jeune public

YOUTUBE:
  • Format: 16:9 (paysage)
  • Résolution: 4K ou 8K (selon preset)
  • Descriptions SEO générées

OÙ TROUVER VOS EXPORTS?
  → Dans clients/<nom_client>/exports/
"""
    },
    
    "ai_threshold": {
        "title": "SEUIL IA",
        "content": """
Le seuil IA (0-100) détermine l'intensité des optimisations:

0-30: CONSERVATEUR
  • Modifications légères
  • Respecte l'original
  • Pour vidéos déjà bien exposées

40-60: ÉQUILIBRÉ (recommandé)
  • Améliorations visibles mais naturelles
  • Bon compromis qualité/temps
  • Convient à 90% des cas

70-100: AGRESSIF
  • Transformations importantes
  • Pour vidéos très sombres/ternes
  • Attention aux artefacts

CONSEIL: Démarrez à 50, ajustez selon résultats
"""
    },
    
    "general_help": {
        "title": "AIDE GÉNÉRALE - UNIVERSAL",
        "content": """
UNIVERSAL - SYSTÈME DE PRODUCTION VIDÉO IA

WORKFLOW STANDARD:
1. Créez un dossier client dans videos_input/
2. Placez vos vidéos brutes dedans
3. Lancez Universal
4. Choisissez votre niveau (Supérieur/Prestige)
5. Configurez les options (langue, ville, mode pub)
6. Laissez l'IA optimiser vos vidéos
7. Récupérez vos exports dans clients/<nom>/exports/

COMMANDES D'AIDE:
  • Tapez 'HELP' ou 'AIDE' à tout moment
  • Tapez '?' pour l'aide contextuelle
  • Tapez 'QUIT' pour quitter proprement

SUPPORT:
  • Documentation: docs.universal.ar-project.com
  • Email: support@ar-project.com
  • Discord: discord.gg/universal-support

RACCOURCIS CLAVIER:
  • Ctrl+C : Annuler l'opération en cours
  • Entrée : Valider/Continuer
"""
    }
}


# ═══════════════════════════════════════════════════════════════════════════
# FONCTIONS D'AIDE CONTEXTUELLE
# ═══════════════════════════════════════════════════════════════════════════

def show_help(topic_key: str):
    """
    Affiche l'aide contextuelle pour un sujet donné.
    
    Args:
        topic_key: Clé du sujet (ex: 'client_name', 'publish_mode')
    """
    if topic_key not in HELP_TOPICS:
        # Afficher l'aide générale si sujet inconnu
        topic_key = "general_help"
    
    topic = HELP_TOPICS[topic_key]
    
    print("\n" + "=" * 70)
    print(f"📖 AIDE: {topic['title']}")
    print("=" * 70)
    print(topic['content'])
    print("=" * 70)
    print("Appuyez sur Entrée pour continuer...")
    input()


def check_for_help_request(user_input: str, current_context: str = "general_help") -> bool:
    """
    Vérifie si l'utilisateur demande de l'aide.
    
    Args:
        user_input: Entrée utilisateur
        current_context: Contexte actuel (clé du topic d'aide)
        
    Returns:
        bool: True si aide affichée, False sinon
    """
    help_keywords = ["help", "aide", "?", "h"]
    
    if user_input.strip().lower() in help_keywords:
        show_help(current_context)
        return True
    
    return False


def get_input_with_help(prompt: str, help_context: str = "general_help") -> str:
    """
    Demande une entrée utilisateur avec support de l'aide contextuelle.
    
    Args:
        prompt: Message à afficher
        help_context: Contexte d'aide à afficher si demandé
        
    Returns:
        str: Entrée utilisateur (ou nouvelle demande si aide affichée)
        
    Exemple:
        >>> name = get_input_with_help("Nom du client : ", "client_name")
        >>> # Si l'utilisateur tape "HELP", affiche l'aide puis redemande
    """
    while True:
        user_input = input(f"{prompt} (tapez HELP pour aide) : ").strip()
        
        # Vérifier si demande d'aide
        if check_for_help_request(user_input, help_context):
            # Redemander après avoir affiché l'aide
            continue
        
        # Retourner l'entrée valide
        return user_input


def list_available_help_topics():
    """
    Liste tous les sujets d'aide disponibles.
    """
    print("\n" + "=" * 70)
    print("📚 SUJETS D'AIDE DISPONIBLES")
    print("=" * 70)
    
    for idx, (key, topic) in enumerate(HELP_TOPICS.items(), 1):
        print(f"{idx:2}. {topic['title']}")
    
    print("\n" + "=" * 70)
    print("Tapez HELP <numéro> pour afficher un sujet")
    print("=" * 70 + "\n")


# ═══════════════════════════════════════════════════════════════════════════
# EXPORT POUR SCRIPT.PY
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    'show_help',
    'check_for_help_request',
    'get_input_with_help',
    'list_available_help_topics',
    'HELP_TOPICS'
]

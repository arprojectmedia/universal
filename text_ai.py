#!/usr/bin/env python3
"""
text_ai.py

Module TEXTE IA PREMIUM pour génération intelligente de :
- Hooks percutants adaptés au contexte
- Hashtags pertinents avec banlist et intelligence sectorielle
- Slogans professionnels cohérents
- Captions finales composées et optimisées

Compatible avec les profils clients et les modes Prestige/Supérieur.
"""

import random
from typing import List, Dict, Optional, Any


# ============================================================================
# CONFIGURATION GÉNÉRALE
# ============================================================================

# Banlist hashtags (jamais utilisés, même générés par IA)
HASHTAGS_BANLIST = [
    "fyp", "foryou", "foryoupage", "follow", "followme", "like", "likes",
    "likeforlikes", "followforfollow", "f4f", "l4l", "instagood",
    "photooftheday", "picoftheday", "instadaily", "instalike"
]

# Hashtags premium par secteur
HASHTAGS_PREMIUM = {
    "palace": [
        "#LuxuryHotel", "#FiveStarHotel", "#PalaceHotel", "#LuxuryTravel",
        "#LuxuryLifestyle", "#HauteCouture", "#FrenchElegance", "#Prestige"
    ],
    "hotel": [
        "#Hotel", "#HotelLife", "#Hospitality", "#TravelGram", "#Hotels",
        "#HotelDesign", "#BoutiqueHotel", "#HotelStay"
    ],
    "spa": [
        "#Spa", "#Wellness", "#SpaDay", "#Relaxation", "#WellnessCenter",
        "#SpaLife", "#SelfCare", "#MassageTherapy"
    ],
    "luxe": [
        "#Luxury", "#LuxuryLifestyle", "#LuxuryBrand", "#HighEnd",
        "#Exclusive", "#Premium", "#LuxuryGoods", "#Sophistication"
    ],
    "resto_gastro": [
        "#Gastronomie", "#Finedining", "#GourmetFood", "#ChefLife",
        "#GastronomicExperience", "#MichelinStar", "#Foodie", "#CulinaryArt"
    ],
    "fast_food": [
        "#FastFood", "#FoodDelivery", "#QuickBite", "#FoodLover",
        "#Burger", "#Pizza", "#TakeOut", "#FoodOrder"
    ],
    "salon_coiffure": [
        "#Coiffure", "#HairSalon", "#Hairstyle", "#HairCut", "#HairColor",
        "#Coiffeur", "#BeautyBar", "#HairTransformation"
    ],
    "coiffeur": [
        "#Coiffeur", "#Hairstylist", "#HairArtist", "#HairMagic",
        "#HairGoals", "#Barbershop", "#HairDesign", "#Stylist"
    ],
    "salle_sport": [
        "#Fitness", "#Gym", "#GymLife", "#Workout", "#FitnessMotivation",
        "#GymTime", "#FitnessGoals", "#TrainHard"
    ],
    "gym": [
        "#Gym", "#GymMotivation", "#GymWorkout", "#GymAddict",
        "#GymFlow", "#FitFam", "#GymGoals", "#Training"
    ],
    "tattoo": [
        "#Tattoo", "#TattooArt", "#TattooArtist", "#Inked", "#TattooDesign",
        "#TattooLife", "#InkMaster", "#BodyArt"
    ],
    "streetwear": [
        "#Streetwear", "#UrbanStyle", "#StreetStyle", "#StreetFashion",
        "#HypeBeast", "#Sneakers", "#UrbanWear", "#FashionStreet"
    ],
    "garage_auto": [
        "#Garage", "#AutoRepair", "#CarService", "#Mechanic", "#CarCare",
        "#AutoShop", "#CarMaintenance", "#VehicleRepair"
    ],
    "boutique": [
        "#Boutique", "#Shopping", "#Fashion", "#Style", "#BoutiqueShop",
        "#FashionBoutique", "#ShopLocal", "#Retail"
    ],
    "commerce": [
        "#Business", "#Commerce", "#Retail", "#ShopSmall", "#LocalBusiness",
        "#Entrepreneur", "#SmallBusiness", "#Store"
    ],
    "autre": [
        "#Business", "#Service", "#Quality", "#Professional", "#Excellence",
        "#Innovation", "#Premium", "#Experience"
    ]
}

# Hashtags généraux intelligents (toujours pertinents)
HASHTAGS_GENERAL_SMART = [
    "#Quality", "#Service", "#Excellence", "#Professional", "#Experience",
    "#Innovation", "#Modern", "#Beautiful", "#Unique", "#Authentic"
]


# ============================================================================
# GÉNÉRATION DE HOOKS
# ============================================================================

def generate_hooks(context: Dict[str, Any], client_profile: Optional[Dict[str, Any]] = None) -> List[str]:
    """
    Génère 5 hooks percutants adaptés au contexte et au profil client.
    
    Args:
        context: Dictionnaire avec:
            - business_type: Type d'entreprise
            - content_type: "prestige" ou "superieur"
            - mood: Ambiance ("elegant", "energetic", etc.)
            - theme: Thème général (optionnel)
        client_profile: Profil client (optionnel) avec favorite_hooks
    
    Returns:
        Liste de 5 hooks
    
    Example:
        >>> context = {"business_type": "palace", "content_type": "prestige", "mood": "elegant"}
        >>> hooks = generate_hooks(context)
    """
    business_type = context.get("business_type", "autre")
    content_type = context.get("content_type", "superieur")
    mood = context.get("mood", "professional")
    
    # Si profil client fourni avec favoris ET mode != auto
    if client_profile:
        favorite_hooks = client_profile.get("favorite_hooks", [])
        hooks_mode = client_profile.get("hooks_mode", "auto")
        
        # Mode manual_only : utiliser uniquement les favoris
        if hooks_mode == "manual_only" and favorite_hooks:
            return favorite_hooks[:5]
        
        # Mode mix : commencer par les favoris
        if hooks_mode == "mix" and favorite_hooks:
            hooks = favorite_hooks[:3]  # Max 3 favoris
            ai_hooks = _generate_ai_hooks(business_type, content_type, mood, count=5-len(hooks))
            return hooks + ai_hooks
    
    # Mode auto ou pas de favoris : générer avec IA
    return _generate_ai_hooks(business_type, content_type, mood, count=5)


def _generate_ai_hooks(business_type: str, content_type: str, mood: str, count: int = 5) -> List[str]:
    """Génère des hooks IA basés sur le secteur et l'ambiance."""
    
    # Templates de hooks par secteur
    hooks_templates = {
        "palace": [
            "Vivez l'expérience palace d'exception",
            "L'art de l'hospitalité à la française",
            "Où le luxe rencontre l'excellence",
            "Un séjour inoubliable vous attend",
            "L'élégance incarnée au cœur de Paris",
            "Découvrez le raffinement absolu",
            "Une adresse légendaire, une expérience unique",
            "Le luxe à son plus haut niveau"
        ],
        "hotel": [
            "Votre séjour commence ici",
            "Confort et élégance réunis",
            "L'hospitalité réinventée",
            "Découvrez notre univers unique",
            "Votre havre de paix en ville",
            "Des moments inoubliables vous attendent",
            "L'excellence hôtelière au quotidien"
        ],
        "spa": [
            "Évadez-vous dans notre sanctuaire de bien-être",
            "Relaxation absolue garantie",
            "Prenez soin de vous, vous le méritez",
            "Votre moment de détente parfait",
            "Ressourcez-vous corps et esprit",
            "L'art du bien-être à la française",
            "Une expérience spa exceptionnelle"
        ],
        "resto_gastro": [
            "Une expérience culinaire inoubliable",
            "L'excellence gastronomique à chaque bouchée",
            "Savourez l'art de la haute cuisine",
            "Des saveurs qui racontent une histoire",
            "La gastronomie française sublimée",
            "Venez découvrir nos créations d'exception",
            "Une table d'excellence vous attend"
        ],
        "fast_food": [
            "Le goût qui fait la différence",
            "Rapide, délicieux, accessible",
            "Votre restaurant préféré à deux pas",
            "Des burgers qui ont du caractère",
            "Qualité et rapidité garanties",
            "Commandez maintenant, régalez-vous plus tard",
            "Le fast-food nouvelle génération"
        ],
        "salon_coiffure": [
            "Transformez votre style",
            "L'art de sublimer votre beauté",
            "Votre coiffure, notre passion",
            "Révélez votre personnalité",
            "Des coupes qui font la différence",
            "Confiez-nous vos cheveux, partez rayonnant(e)",
            "L'excellence capillaire au quotidien"
        ],
        "salle_sport": [
            "Dépassez vos limites avec nous",
            "Votre transformation commence ici",
            "Rejoignez notre communauté fitness",
            "Sculptez le corps de vos rêves",
            "L'énergie, la motivation, les résultats",
            "Ensemble, allons plus loin",
            "Votre salle, votre force, votre succès"
        ],
        "tattoo": [
            "Votre peau est notre toile",
            "L'art corporel sublimé",
            "Des tatouages qui racontent votre histoire",
            "Créativité et hygiène irréprochable",
            "Transformez vos idées en œuvres d'art",
            "L'encre qui vous ressemble",
            "Des artistes tatoueurs passionnés"
        ],
        "streetwear": [
            "Le style qui fait la différence",
            "Express your tribe",
            "Nouvelle collection exclusive",
            "Édition limitée, style illimité",
            "La mode urbaine qui vous ressemble",
            "Osez le streetwear premium",
            "Votre identité, votre style"
        ],
        "autre": [
            "Découvrez notre univers unique",
            "L'excellence au service de vos besoins",
            "Une expérience client exceptionnelle",
            "Votre satisfaction, notre priorité",
            "Innovation et qualité réunies",
            "Faites-nous confiance",
            "Des services qui font la différence"
        ]
    }
    
    # Récupérer les hooks du secteur (fallback sur "autre")
    sector_hooks = hooks_templates.get(business_type, hooks_templates["autre"])
    
    # Sélectionner aléatoirement
    selected = random.sample(sector_hooks, min(count, len(sector_hooks)))
    
    # Si besoin de plus, compléter avec hooks génériques
    if len(selected) < count:
        generic = [
            "Découvrez l'excellence",
            "Une expérience unique vous attend",
            "La qualité au service de vos ambitions",
            "Rejoignez-nous dès maintenant",
            "Innovation et passion réunies"
        ]
        selected.extend(random.sample(generic, count - len(selected)))
    
    return selected[:count]


# ============================================================================
# GÉNÉRATION DE HASHTAGS
# ============================================================================

def generate_hashtags(context: Dict[str, Any], client_profile: Optional[Dict[str, Any]] = None) -> List[str]:
    """
    Génère 12 à 20 hashtags pertinents avec banlist et intelligence sectorielle.
    
    Args:
        context: Dictionnaire avec:
            - business_type: Type d'entreprise
            - content_type: "prestige" ou "superieur"
            - niche: Tags niche spécifiques (optionnel)
        client_profile: Profil client (optionnel) avec favorite_hashtags
    
    Returns:
        Liste de 12-20 hashtags normalisés (avec #)
    
    Example:
        >>> context = {"business_type": "palace", "content_type": "prestige"}
        >>> tags = generate_hashtags(context)
    """
    business_type = context.get("business_type", "autre")
    content_type = context.get("content_type", "superieur")
    niche_tags = context.get("niche", [])
    
    all_tags = []
    
    # Si profil client fourni avec favoris
    if client_profile:
        favorite_tags = client_profile.get("favorite_hashtags", [])
        hashtags_mode = client_profile.get("hashtags_mode", "auto")
        
        # Mode manual_only : utiliser uniquement les favoris
        if hashtags_mode == "manual_only" and favorite_tags:
            return _normalize_hashtags(favorite_tags)[:20]
        
        # Mode mix : commencer par les favoris
        if hashtags_mode == "mix" and favorite_tags:
            all_tags.extend(favorite_tags)
    
    # Ajouter tags premium du secteur
    premium_tags = HASHTAGS_PREMIUM.get(business_type, HASHTAGS_PREMIUM["autre"])
    all_tags.extend(premium_tags)
    
    # Ajouter tags généraux intelligents
    all_tags.extend(random.sample(HASHTAGS_GENERAL_SMART, min(5, len(HASHTAGS_GENERAL_SMART))))
    
    # Ajouter tags niche si fournis
    if niche_tags:
        all_tags.extend(niche_tags)
    
    # Ajouter tags contextuels selon le type de contenu
    if content_type == "prestige":
        all_tags.extend(["#DroneVideo", "#AerialView", "#4K", "#CinematicVideo"])
    else:
        all_tags.extend(["#Story", "#Video", "#Content", "#Digital"])
    
    # Nettoyer et normaliser
    all_tags = _normalize_hashtags(all_tags)
    
    # Filtrer la banlist
    all_tags = [tag for tag in all_tags if _is_hashtag_allowed(tag)]
    
    # Dédupliquer (case-insensitive)
    seen = set()
    unique_tags = []
    for tag in all_tags:
        tag_lower = tag.lower()
        if tag_lower not in seen:
            seen.add(tag_lower)
            unique_tags.append(tag)
    
    # Limiter entre 12 et 20 tags
    if len(unique_tags) < 12:
        # Compléter avec tags génériques
        generic = ["#Quality", "#Service", "#Professional", "#Modern", "#Innovation"]
        for tag in generic:
            if tag.lower() not in seen and len(unique_tags) < 12:
                unique_tags.append(tag)
                seen.add(tag.lower())
    
    return unique_tags[:20]


def _normalize_hashtags(tags: List[str]) -> List[str]:
    """Normalise les hashtags (ajoute # si manquant, supprime espaces)."""
    normalized = []
    for tag in tags:
        tag = tag.strip()
        if not tag:
            continue
        if not tag.startswith("#"):
            tag = "#" + tag
        # Supprimer espaces
        tag = tag.replace(" ", "")
        normalized.append(tag)
    return normalized


def _is_hashtag_allowed(hashtag: str) -> bool:
    """Vérifie si un hashtag n'est pas dans la banlist."""
    # Enlever le # pour comparaison
    tag_clean = hashtag.lstrip("#").lower()
    return tag_clean not in HASHTAGS_BANLIST


# ============================================================================
# GÉNÉRATION DE SLOGAN
# ============================================================================

def generate_slogan(client_profile: Optional[Dict[str, Any]] = None) -> str:
    """
    Génère ou retourne un slogan professionnel.
    
    Args:
        client_profile: Profil client (optionnel) avec slogan fixe
    
    Returns:
        Slogan (fixe depuis profil ou généré par IA)
    
    Example:
        >>> slogan = generate_slogan({"slogan": "L'Excellence à la Française"})
        >>> print(slogan)  # "L'Excellence à la Française"
    """
    # Si profil avec slogan défini
    if client_profile and client_profile.get("slogan"):
        return client_profile["slogan"]
    
    # Sinon, générer un slogan IA selon le secteur
    business_type = client_profile.get("business_type", "autre") if client_profile else "autre"
    
    slogans_by_sector = {
        "palace": [
            "L'Excellence à la Française",
            "L'Art de Vivre au Plus Haut Niveau",
            "Où le Luxe Devient Légende",
            "Une Adresse d'Exception"
        ],
        "hotel": [
            "Votre Confort, Notre Priorité",
            "L'Hospitalité Réinventée",
            "Bienvenue Chez Vous",
            "Des Séjours Inoubliables"
        ],
        "spa": [
            "L'Art du Bien-Être",
            "Votre Sanctuaire de Relaxation",
            "Prenez Soin de Vous",
            "Bien-Être et Sérénité"
        ],
        "resto_gastro": [
            "L'Excellence Gastronomique",
            "Des Saveurs d'Exception",
            "L'Art Culinaire Sublimé",
            "Une Table d'Excellence"
        ],
        "fast_food": [
            "Le Goût qui Fait Revenir",
            "Rapide, Délicieux, Accessible",
            "Votre Restaurant Préféré",
            "La Qualité à Chaque Bouchée"
        ],
        "salon_coiffure": [
            "Révélez Votre Beauté",
            "L'Art de la Coiffure",
            "Votre Style, Notre Passion",
            "Sublimez Votre Look"
        ],
        "salle_sport": [
            "Dépassez Vos Limites",
            "Votre Force, Notre Mission",
            "Ensemble Vers l'Excellence",
            "Transformez-Vous Avec Nous"
        ],
        "tattoo": [
            "L'Art Corporel Sublimé",
            "Votre Peau, Notre Toile",
            "Créativité et Hygiène",
            "Des Tatouages Qui Racontent"
        ],
        "streetwear": [
            "Express Your Style",
            "Le Style Qui Fait la Différence",
            "Urban Culture, Premium Quality",
            "Votre Identité, Votre Tribe"
        ],
        "autre": [
            "L'Excellence au Quotidien",
            "Votre Satisfaction, Notre Priorité",
            "Innovation et Qualité",
            "Des Services d'Exception"
        ]
    }
    
    sector_slogans = slogans_by_sector.get(business_type, slogans_by_sector["autre"])
    return random.choice(sector_slogans)


# ============================================================================
# COMPOSITION DE CAPTION
# ============================================================================

def compose_caption(
    hooks: List[str],
    hashtags: List[str],
    slogan: str,
    context: Optional[Dict[str, Any]] = None
) -> str:
    """
    Compose une caption finale propre et optimisée.
    
    Args:
        hooks: Liste de hooks (utilise le premier)
        hashtags: Liste de hashtags
        slogan: Slogan à inclure
        context: Contexte optionnel pour phrase IA
    
    Returns:
        Caption complète formatée
    
    Example:
        >>> caption = compose_caption(
        ...     hooks=["Vivez l'expérience palace"],
        ...     hashtags=["#Luxury", "#Hotel", "#Paris"],
        ...     slogan="L'Excellence à la Française"
        ... )
    """
    # Hook principal
    main_hook = hooks[0] if hooks else "Découvrez notre univers unique"
    
    # Phrase contextuelle IA (optionnelle, courte)
    contextual_line = ""
    if context:
        content_type = context.get("content_type", "")
        if content_type == "prestige":
            contextual_line = "Une perspective exceptionnelle sur notre établissement."
        elif content_type == "superieur":
            contextual_line = "Découvrez nos dernières actualités."
    
    # Composition
    parts = [main_hook]
    
    if contextual_line:
        parts.append(contextual_line)
    
    # Hashtags sur ligne séparée
    if hashtags:
        hashtags_line = " ".join(hashtags)
        parts.append("")  # Ligne vide
        parts.append(hashtags_line)
    
    # Slogan en signature
    if slogan:
        parts.append("")  # Ligne vide
        parts.append(f"— \"{slogan}\"")
    
    return "\n".join(parts)


# ============================================================================
# FONCTION DE COMMODITÉ
# ============================================================================

def generate_complete_text(
    context: Dict[str, Any],
    client_profile: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Génère un package complet de texte (hooks, hashtags, slogan, caption).
    
    Args:
        context: Contexte de génération
        client_profile: Profil client optionnel
    
    Returns:
        Dictionnaire avec hooks, hashtags, slogan, caption
    
    Example:
        >>> result = generate_complete_text(
        ...     context={"business_type": "palace", "content_type": "prestige"},
        ...     client_profile={"slogan": "L'Excellence"}
        ... )
        >>> print(result["caption"])
    """
    hooks = generate_hooks(context, client_profile)
    hashtags = generate_hashtags(context, client_profile)
    slogan = generate_slogan(client_profile)
    caption = compose_caption(hooks, hashtags, slogan, context)
    
    return {
        "hooks": hooks,
        "hashtags": hashtags,
        "slogan": slogan,
        "caption": caption
    }


# ============================================================================
# TESTS
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("TEST MODULE TEXTE IA PREMIUM")
    print("="*70)
    
    # Test 1: Hooks sans profil
    print("\n1. Test génération hooks (palace, prestige)...")
    context = {"business_type": "palace", "content_type": "prestige", "mood": "elegant"}
    hooks = generate_hooks(context)
    print(f"Hooks générés ({len(hooks)}):")
    for i, hook in enumerate(hooks, 1):
        print(f"  {i}. {hook}")
    
    # Test 2: Hashtags sans profil
    print("\n2. Test génération hashtags (salle_sport)...")
    context = {"business_type": "salle_sport", "content_type": "superieur"}
    tags = generate_hashtags(context)
    print(f"Hashtags générés ({len(tags)}):")
    print(f"  {' '.join(tags)}")
    
    # Test 3: Slogan
    print("\n3. Test génération slogan (resto_gastro)...")
    slogan = generate_slogan({"business_type": "resto_gastro"})
    print(f"Slogan: {slogan}")
    
    # Test 4: Caption complète
    print("\n4. Test composition caption...")
    caption = compose_caption(
        hooks=["Découvrez l'excellence gastronomique"],
        hashtags=["#Gastronomie", "#Restaurant", "#Chef", "#Foodie"],
        slogan="L'Art Culinaire Sublimé",
        context={"content_type": "prestige"}
    )
    print("Caption finale:")
    print("-" * 70)
    print(caption)
    print("-" * 70)
    
    # Test 5: Package complet avec profil
    print("\n5. Test package complet avec profil client...")
    profile = {
        "business_type": "palace",
        "slogan": "L'Excellence à la Française",
        "favorite_hooks": ["Vivez l'expérience palace", "L'art de vivre unique"],
        "favorite_hashtags": ["#PalaceRitz", "#LuxeParis"],
        "hooks_mode": "mix",
        "hashtags_mode": "mix"
    }
    context = {"business_type": "palace", "content_type": "prestige", "mood": "elegant"}
    result = generate_complete_text(context, profile)
    
    print(f"\nHooks ({len(result['hooks'])}):")
    for hook in result['hooks']:
        print(f"  - {hook}")
    
    print(f"\nHashtags ({len(result['hashtags'])}):")
    print(f"  {' '.join(result['hashtags'][:10])}...")
    
    print(f"\nSlogan:")
    print(f"  {result['slogan']}")
    
    print(f"\nCaption finale:")
    print("-" * 70)
    print(result['caption'])
    print("-" * 70)
    
    print("\n" + "="*70)
    print("✓ TESTS TERMINÉS")
    print("="*70)

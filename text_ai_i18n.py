#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
===============================================
TEXT AI - EXTENSION MULTILINGUE
===============================================

Extension du module text_ai.py pour génération multilingue.
Supporte FR, EN, ZH, RU pour :
  - Hooks
  - Hashtags
  - Slogans

IMPORTANT : Ne modifie PAS text_ai.py existant, fonctionne en surcouche.

Auteur : AR-Project / Universal
Version : 1.0.0
"""

import random
from typing import List, Dict, Optional, Any

# Import du gestionnaire i18n
try:
    from i18n_manager import get_i18n, get_language
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False


# ============================================
# HOOKS MULTILINGUES
# ============================================

# Templates de hooks par langue et secteur
HOOKS_I18N = {
    "fr": {
        "palace": [
            "Vivez l'expérience palace d'exception",
            "L'art de l'hospitalité à la française",
            "Où le luxe rencontre l'excellence"
        ],
        "hotel": [
            "Votre séjour commence ici",
            "Confort et élégance réunis",
            "L'hospitalité réinventée"
        ],
        "spa": [
            "Évadez-vous dans notre sanctuaire de bien-être",
            "Relaxation absolue garantie",
            "Prenez soin de vous, vous le méritez"
        ],
        "resto_gastro": [
            "Une expérience culinaire inoubliable",
            "L'excellence gastronomique à chaque bouchée",
            "Savourez l'art de la haute cuisine"
        ],
        "fast_food": [
            "Le goût qui fait la différence",
            "Rapide, délicieux, accessible",
            "Votre restaurant préféré à deux pas"
        ],
        "salon_coiffure": [
            "Révélez votre beauté naturelle",
            "L'art de la coiffure à son plus haut niveau",
            "Votre style, notre passion"
        ],
        "salle_sport": [
            "Dépassez vos limites",
            "Votre transformation commence ici",
            "Fitness, bien-être, performance"
        ],
        "tattoo": [
            "Votre histoire gravée à jamais",
            "L'art corporel à son sommet",
            "Des tatouages qui racontent qui vous êtes"
        ],
        "streetwear": [
            "Le style urbain qui vous ressemble",
            "Streetwear premium, attitude unique",
            "Exprimez votre personnalité"
        ],
        "autre": [
            "Découvrez l'excellence",
            "Votre satisfaction, notre priorité",
            "Des services d'exception"
        ]
    },
    
    "en": {
        "palace": [
            "Experience exceptional palace luxury",
            "The art of French hospitality",
            "Where luxury meets excellence"
        ],
        "hotel": [
            "Your stay starts here",
            "Comfort and elegance combined",
            "Hospitality reimagined"
        ],
        "spa": [
            "Escape to our wellness sanctuary",
            "Absolute relaxation guaranteed",
            "Take care of yourself, you deserve it"
        ],
        "resto_gastro": [
            "An unforgettable culinary experience",
            "Gastronomic excellence in every bite",
            "Savor the art of fine dining"
        ],
        "fast_food": [
            "Taste the difference",
            "Fast, delicious, affordable",
            "Your favorite restaurant just steps away"
        ],
        "salon_coiffure": [
            "Reveal your natural beauty",
            "Hair artistry at its finest",
            "Your style, our passion"
        ],
        "salle_sport": [
            "Push beyond your limits",
            "Your transformation starts here",
            "Fitness, wellness, performance"
        ],
        "tattoo": [
            "Your story etched forever",
            "Body art at its peak",
            "Tattoos that tell your story"
        ],
        "streetwear": [
            "Urban style that defines you",
            "Premium streetwear, unique attitude",
            "Express your personality"
        ],
        "autre": [
            "Discover excellence",
            "Your satisfaction, our priority",
            "Exceptional services"
        ]
    },
    
    "zh": {
        "palace": [
            "体验非凡的宫殿奢华",
            "法式待客之道",
            "奢华与卓越的完美结合"
        ],
        "hotel": [
            "您的住宿从这里开始",
            "舒适与优雅的完美结合",
            "重新定义待客之道"
        ],
        "spa": [
            "逃离到我们的养生天堂",
            "保证绝对放松",
            "照顾好自己，你值得拥有"
        ],
        "resto_gastro": [
            "难忘的美食体验",
            "每一口都是美食的卓越体现",
            "品味精致餐饮的艺术"
        ],
        "fast_food": [
            "品味不同",
            "快速、美味、实惠",
            "您最喜欢的餐厅就在附近"
        ],
        "salon_coiffure": [
            "展现您的自然美",
            "最高水平的美发艺术",
            "您的风格，我们的热情"
        ],
        "salle_sport": [
            "突破极限",
            "您的蜕变从这里开始",
            "健身、健康、表现"
        ],
        "tattoo": [
            "您的故事永久铭刻",
            "身体艺术的巅峰",
            "讲述您故事的纹身"
        ],
        "streetwear": [
            "定义您的城市风格",
            "高端街头服饰，独特态度",
            "表达您的个性"
        ],
        "autre": [
            "发现卓越",
            "您的满意，我们的首要任务",
            "卓越的服务"
        ]
    },
    
    "ru": {
        "palace": [
            "Испытайте исключительную дворцовую роскошь",
            "Искусство французского гостеприимства",
            "Где роскошь встречается с превосходством"
        ],
        "hotel": [
            "Ваше пребывание начинается здесь",
            "Комфорт и элегантность вместе",
            "Гостеприимство переосмысленное"
        ],
        "spa": [
            "Побег в наш велнес-храм",
            "Гарантированное абсолютное расслабление",
            "Позаботьтесь о себе, вы это заслужили"
        ],
        "resto_gastro": [
            "Незабываемый кулинарный опыт",
            "Гастрономическое превосходство в каждом кусочке",
            "Насладитесь искусством высокой кухни"
        ],
        "fast_food": [
            "Почувствуйте разницу",
            "Быстро, вкусно, доступно",
            "Ваш любимый ресторан в двух шагах"
        ],
        "salon_coiffure": [
            "Раскройте вашу естественную красоту",
            "Парикмахерское искусство на высшем уровне",
            "Ваш стиль, наша страсть"
        ],
        "salle_sport": [
            "Преодолейте свои пределы",
            "Ваша трансформация начинается здесь",
            "Фитнес, велнес, производительность"
        ],
        "tattoo": [
            "Ваша история навечно выгравирована",
            "Боди-арт на пике",
            "Татуировки, рассказывающие вашу историю"
        ],
        "streetwear": [
            "Уличный стиль, который определяет вас",
            "Премиальная уличная одежда, уникальное отношение",
            "Выразите свою индивидуальность"
        ],
        "autre": [
            "Откройте для себя совершенство",
            "Ваше удовлетворение, наш приоритет",
            "Исключительные услуги"
        ]
    }
}


# ============================================
# SLOGANS MULTILINGUES
# ============================================

SLOGANS_I18N = {
    "fr": {
        "palace": "L'Excellence à la Française",
        "hotel": "Votre Satisfaction, Notre Priorité",
        "spa": "Votre Bien-Être, Notre Mission",
        "luxe": "Le Luxe Sans Compromis",
        "resto_gastro": "L'Excellence Gastronomique",
        "fast_food": "Des Services d'Exception",
        "salon_coiffure": "Votre Beauté, Notre Art",
        "coiffeur": "L'Art de la Coiffure",
        "salle_sport": "Dépassez Vos Limites",
        "gym": "Votre Force, Notre Fierté",
        "tattoo": "Votre Peau, Notre Toile",
        "streetwear": "L'Excellence au Quotidien",
        "garage_auto": "Votre Véhicule, Notre Expertise",
        "boutique": "L'Excellence au Quotidien",
        "commerce": "Votre Satisfaction Garantie",
        "autre": "Innovation et Qualité"
    },
    
    "en": {
        "palace": "French Excellence",
        "hotel": "Your Satisfaction, Our Priority",
        "spa": "Your Wellness, Our Mission",
        "luxe": "Luxury Without Compromise",
        "resto_gastro": "Gastronomic Excellence",
        "fast_food": "Exceptional Service",
        "salon_coiffure": "Your Beauty, Our Art",
        "coiffeur": "The Art of Hairdressing",
        "salle_sport": "Push Your Limits",
        "gym": "Your Strength, Our Pride",
        "tattoo": "Your Skin, Our Canvas",
        "streetwear": "Excellence Every Day",
        "garage_auto": "Your Vehicle, Our Expertise",
        "boutique": "Excellence Every Day",
        "commerce": "Your Satisfaction Guaranteed",
        "autre": "Innovation and Quality"
    },
    
    "zh": {
        "palace": "法式卓越",
        "hotel": "您的满意，我们的首要任务",
        "spa": "您的健康，我们的使命",
        "luxe": "毫不妥协的奢华",
        "resto_gastro": "美食卓越",
        "fast_food": "卓越服务",
        "salon_coiffure": "您的美丽，我们的艺术",
        "coiffeur": "美发艺术",
        "salle_sport": "突破极限",
        "gym": "您的力量，我们的骄傲",
        "tattoo": "您的皮肤，我们的画布",
        "streetwear": "每日卓越",
        "garage_auto": "您的车辆，我们的专长",
        "boutique": "每日卓越",
        "commerce": "保证您的满意",
        "autre": "创新与质量"
    },
    
    "ru": {
        "palace": "Французское Совершенство",
        "hotel": "Ваше Удовлетворение, Наш Приоритет",
        "spa": "Ваше Благополучие, Наша Миссия",
        "luxe": "Роскошь Без Компромиссов",
        "resto_gastro": "Гастрономическое Совершенство",
        "fast_food": "Исключительный Сервис",
        "salon_coiffure": "Ваша Красота, Наше Искусство",
        "coiffeur": "Искусство Парикмахерского Дела",
        "salle_sport": "Преодолейте Свои Пределы",
        "gym": "Ваша Сила, Наша Гордость",
        "tattoo": "Ваша Кожа, Наш Холст",
        "streetwear": "Совершенство Каждый День",
        "garage_auto": "Ваш Автомобиль, Наш Опыт",
        "boutique": "Совершенство Каждый День",
        "commerce": "Ваше Удовлетворение Гарантировано",
        "autre": "Инновации и Качество"
    }
}


# ============================================
# FONCTIONS PUBLIQUES
# ============================================

def generate_hooks_i18n(
    business_type: str,
    lang: Optional[str] = None,
    count: int = 5
) -> List[str]:
    """
    Génère des hooks dans la langue spécifiée.
    
    Args:
        business_type: Type d'entreprise
        lang: Code langue (fr/en/zh/ru) - None = langue courante
        count: Nombre de hooks à générer
    
    Returns:
        Liste de hooks traduits
    
    Example:
        >>> generate_hooks_i18n("palace", "en", 3)
        ["Experience exceptional palace luxury", ...]
    """
    # Déterminer la langue
    if lang is None:
        if I18N_AVAILABLE:
            lang = get_language()
        else:
            lang = "fr"
    
    lang = lang.lower()
    
    # Fallback FR si langue non supportée
    if lang not in HOOKS_I18N:
        lang = "fr"
    
    # Fallback "autre" si business_type non trouvé
    if business_type not in HOOKS_I18N[lang]:
        business_type = "autre"
    
    # Récupérer les hooks
    hooks = HOOKS_I18N[lang].get(business_type, HOOKS_I18N[lang]["autre"])
    
    # Mélanger et retourner le nombre demandé
    shuffled = hooks.copy()
    random.shuffle(shuffled)
    
    # Si pas assez, dupliquer
    while len(shuffled) < count:
        shuffled.extend(hooks)
        random.shuffle(shuffled)
    
    return shuffled[:count]


def generate_slogan_i18n(
    business_type: str,
    lang: Optional[str] = None
) -> str:
    """
    Génère un slogan dans la langue spécifiée.
    
    Args:
        business_type: Type d'entreprise
        lang: Code langue (fr/en/zh/ru) - None = langue courante
    
    Returns:
        Slogan traduit
    
    Example:
        >>> generate_slogan_i18n("palace", "en")
        "French Excellence"
    """
    # Déterminer la langue
    if lang is None:
        if I18N_AVAILABLE:
            lang = get_language()
        else:
            lang = "fr"
    
    lang = lang.lower()
    
    # Fallback FR si langue non supportée
    if lang not in SLOGANS_I18N:
        lang = "fr"
    
    # Récupérer le slogan
    slogan = SLOGANS_I18N[lang].get(business_type, SLOGANS_I18N[lang]["autre"])
    
    return slogan


def compose_caption_i18n(
    hooks: List[str],
    hashtags: List[str],
    slogan: str,
    context: Optional[Dict[str, Any]] = None
) -> str:
    """
    Compose un caption final avec hooks, hashtags et slogan.
    Format universel (identique toutes langues).
    
    Args:
        hooks: Liste de hooks
        hashtags: Liste de hashtags
        slogan: Slogan
        context: Contexte optionnel (location, etc.)
    
    Returns:
        Caption formaté
    
    Example:
        >>> hooks = ["Experience luxury"]
        >>> hashtags = ["#LuxuryHotel", "#Paris"]
        >>> slogan = "French Excellence"
        >>> compose_caption_i18n(hooks, hashtags, slogan)
        "Experience luxury\\nDiscover exceptional hospitality...\\n\\n#LuxuryHotel #Paris\\n\\n— \\"French Excellence\\""
    """
    lines = []
    
    # Hook principal (le premier)
    if hooks:
        lines.append(hooks[0])
    
    # Ligne contextuelle (optionnelle)
    if context:
        location = context.get("location", "")
        if location:
            if I18N_AVAILABLE:
                i18n = get_i18n()
                # Utiliser traduction selon langue
                lang = get_language()
                if lang == "fr":
                    context_line = f"Une perspective exceptionnelle sur {location}"
                elif lang == "en":
                    context_line = f"An exceptional perspective on {location}"
                elif lang == "zh":
                    context_line = f"{location}的非凡视角"
                elif lang == "ru":
                    context_line = f"Исключительный вид на {location}"
                else:
                    context_line = f"Une perspective exceptionnelle sur {location}"
            else:
                context_line = f"Une perspective exceptionnelle sur {location}"
            
            lines.append(context_line)
    
    # Ligne vide
    lines.append("")
    
    # Hashtags (sur une seule ligne)
    if hashtags:
        hashtags_line = " ".join(hashtags)
        lines.append(hashtags_line)
    
    # Ligne vide
    lines.append("")
    
    # Slogan (format universel avec guillemets)
    if slogan:
        lines.append(f"— \"{slogan}\"")
    
    return "\n".join(lines)


# ============================================
# INTÉGRATION AVEC text_ai.py
# ============================================

def enhance_text_ai_with_i18n(
    context: Dict[str, Any],
    client_profile: Optional[Dict[str, Any]] = None,
    lang: Optional[str] = None
) -> Dict[str, Any]:
    """
    Génère un texte complet multilingue (hooks + hashtags + slogan + caption).
    Compatible avec generate_complete_text() de text_ai.py.
    
    Args:
        context: Contexte avec business_type, content_type, etc.
        client_profile: Profil client avec langue préférée
        lang: Force une langue (sinon utilise profil ou détection)
    
    Returns:
        Dict avec hooks, hashtags, slogan, caption
    
    Example:
        >>> context = {"business_type": "hotel", "content_type": "prestige"}
        >>> result = enhance_text_ai_with_i18n(context, lang="en")
        >>> print(result["caption"])
    """
    # Déterminer la langue
    if lang is None:
        # Priorité 1: profil client
        if client_profile and "preferred_language" in client_profile:
            lang = client_profile["preferred_language"]
        # Priorité 2: langue courante i18n
        elif I18N_AVAILABLE:
            lang = get_language()
        # Priorité 3: FR par défaut
        else:
            lang = "fr"
    
    business_type = context.get("business_type", "autre")
    
    # Générer hooks multilingues
    hooks = generate_hooks_i18n(business_type, lang, count=5)
    
    # Hashtags: importer depuis text_ai.py si disponible
    try:
        from text_ai import generate_hashtags
        hashtags = generate_hashtags(context, client_profile)
    except ImportError:
        # Fallback simple
        hashtags = ["#Business", "#Quality", "#Service"]
    
    # Générer slogan multilingue
    # Priorité 1: slogan du profil client (si défini)
    if client_profile and client_profile.get("slogan"):
        slogan = client_profile["slogan"]
    else:
        # Priorité 2: slogan IA généré selon langue
        slogan = generate_slogan_i18n(business_type, lang)
    
    # Composer caption
    caption = compose_caption_i18n(hooks, hashtags, slogan, context)
    
    return {
        "hooks": hooks,
        "hashtags": hashtags,
        "slogan": slogan,
        "caption": caption,
        "language": lang
    }


# ============================================
# TESTS UNITAIRES
# ============================================

if __name__ == "__main__":
    print("=== TEST TEXT AI MULTILINGUE ===\n")
    
    # Test 1: Hooks FR
    print("Test 1: Hooks Français (palace)")
    hooks_fr = generate_hooks_i18n("palace", "fr", 3)
    for hook in hooks_fr:
        print(f"  - {hook}")
    
    # Test 2: Hooks EN
    print("\nTest 2: Hooks English (hotel)")
    hooks_en = generate_hooks_i18n("hotel", "en", 3)
    for hook in hooks_en:
        print(f"  - {hook}")
    
    # Test 3: Hooks ZH
    print("\nTest 3: Hooks 中文 (spa)")
    hooks_zh = generate_hooks_i18n("spa", "zh", 3)
    for hook in hooks_zh:
        print(f"  - {hook}")
    
    # Test 4: Hooks RU
    print("\nTest 4: Hooks Русский (resto_gastro)")
    hooks_ru = generate_hooks_i18n("resto_gastro", "ru", 3)
    for hook in hooks_ru:
        print(f"  - {hook}")
    
    # Test 5: Slogans
    print("\nTest 5: Slogans multilingues (palace)")
    for lang in ["fr", "en", "zh", "ru"]:
        slogan = generate_slogan_i18n("palace", lang)
        print(f"  {lang.upper()}: {slogan}")
    
    # Test 6: Caption complet EN
    print("\nTest 6: Caption complet (English - hotel)")
    context = {"business_type": "hotel", "content_type": "prestige", "location": "Paris"}
    result = enhance_text_ai_with_i18n(context, lang="en")
    print(result["caption"])
    
    # Test 7: Caption complet ZH
    print("\nTest 7: Caption complet (中文 - spa)")
    context = {"business_type": "spa", "content_type": "superieur", "location": "上海"}
    result = enhance_text_ai_with_i18n(context, lang="zh")
    print(result["caption"])
    
    print("\n=== TOUS LES TESTS TERMINÉS ===")

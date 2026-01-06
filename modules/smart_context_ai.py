"""
Module SmartContextAI - Reconnaissance automatique du contexte métier
======================================================================

Auteur: Assistant
Date: 2025-11-23
Version: 1.0

Description:
    Module d'analyse intelligente qui reconnaît automatiquement le CONTEXTE
    professionnel d'un média (photo/vidéo) pour adapter le traitement MODE SUPÉRIEUR.
    
    Principe:
    - ANALYSER: Détection visuelle avancée (objets, textures, couleurs, structures)
    - CLASSIFIER: Identification métier automatique (bâtiment, resto, fitness, etc.)
    - ENRICHIR: Fourniture tags sémantiques pour pipeline Mode Supérieur

Compatibilité:
    - MODE SUPÉRIEUR UNIQUEMENT (photos + vidéos)
    - N'affecte PAS le Mode Prestige
    - Compatible avec UserAdaptiveAI
    - Utilise ism_profiles.json pour métiers

Métiers supportés V1.0:
    - BatimentPro (chantier, rénovation, construction)
    - RestoPro (restaurant, hôtel, food)
    - EsthetiquePro (coiffure, beauté, spa)
    - LoisirsPro (fitness, sport, yoga)
    - AdminPro (bureau, administratif, services)
    - TransportPro (automobile, transport, mécanique)
    - CommercantsPro (boutique, retail, commerce)
    - MetiersBouchePro (boucherie, charcuterie, traiteur)

Fonctionnalités:
    - Analyse texture (béton, bois, métal, tissu, nourriture)
    - Détection structures (murs, lignes, équipements)
    - Analyse couleurs dominantes
    - Détection ambiance lumière (jour/nuit/golden hour)
    - Classification intérieur/extérieur
    - Détection présence humaine (portraits, groupes)

Usage:
    from modules.smart_context_ai import classify_media_context
    
    # Analyser un média
    context = classify_media_context("photo.jpg", media_type="image")
    
    # Résultat
    {
        "metier": "BatimentPro",
        "contexte": "chantier",
        "type_scene": "exterior",
        "lighting": "day",
        "tags": ["mur", "béton", "ligne_verticale"],
        "confidence": 0.85
    }

Aucune dépendance externe (utilise PIL + cv2 déjà présents dans UNIVERSAL).
"""

import json
import os
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import statistics

try:
    from PIL import Image, ImageStat, ImageFilter
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

# Configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ISM_PROFILES_PATH = PROJECT_ROOT / "ism_profiles.json"

# Métiers supportés avec leurs caractéristiques visuelles
METIERS_SIGNATURES = {
    "BatimentPro": {
        "keywords": ["chantier", "renovation", "construction", "mur", "béton", "brique"],
        "colors_dominant": ["gris", "brun", "orange", "jaune"],  # Béton, bois, sécurité
        "textures": ["rough", "geometric"],  # Surfaces rugueuses, structures géométriques
        "structures": ["vertical_lines", "horizontal_lines", "grid"],  # Murs, sols, échafaudages
        "objects": ["tool", "equipment", "material"]
    },
    "RestoPro": {
        "keywords": ["restaurant", "cuisine", "plat", "nourriture", "table", "service"],
        "colors_dominant": ["rouge", "vert", "marron", "blanc"],  # Nourriture variée
        "textures": ["smooth", "organic"],  # Surfaces lisses, formes organiques
        "structures": ["circular", "table_arrangement"],  # Assiettes, tables
        "objects": ["food", "plate", "glass", "furniture"]
    },
    "EsthetiquePro": {
        "keywords": ["coiffure", "beauté", "soin", "maquillage", "salon", "cheveux"],
        "colors_dominant": ["rose", "blanc", "beige", "pastel"],  # Ambiance salon
        "textures": ["smooth", "soft"],  # Surfaces douces, miroirs
        "structures": ["mirror", "chair", "product_display"],  # Miroirs, fauteuils
        "objects": ["person_close", "beauty_product", "mirror"]
    },
    "LoisirsPro": {
        "keywords": ["sport", "fitness", "gym", "yoga", "exercice", "training"],
        "colors_dominant": ["noir", "gris", "bleu", "rouge"],  # Équipements sportifs
        "textures": ["metallic", "padded"],  # Métal, tapis
        "structures": ["equipment_pattern", "movement"],  # Équipements alignés, mouvement
        "objects": ["person_active", "sport_equipment", "machine"]
    },
    "AdminPro": {
        "keywords": ["bureau", "ordinateur", "document", "reunion", "office"],
        "colors_dominant": ["blanc", "gris", "bleu", "noir"],  # Bureau moderne
        "textures": ["smooth", "clean"],  # Surfaces lisses, propres
        "structures": ["desk", "screen", "organized"],  # Bureau, écrans, organisation
        "objects": ["computer", "document", "furniture"]
    },
    "TransportPro": {
        "keywords": ["voiture", "transport", "vehicule", "garage", "mécanique", "automobile"],
        "colors_dominant": ["noir", "gris", "rouge", "métal"],  # Véhicules, outils
        "textures": ["metallic", "shiny"],  # Surfaces métalliques brillantes
        "structures": ["vehicle_shape", "tool_arrangement"],  # Formes véhicules, outils
        "objects": ["vehicle", "tool", "wheel", "engine"]
    },
    "CommercantsPro": {
        "keywords": ["boutique", "magasin", "produit", "vitrine", "commerce"],
        "colors_dominant": ["varié"],  # Dépend des produits
        "textures": ["varied", "display"],  # Varié selon produits
        "structures": ["shelf", "display", "organized_products"],  # Rayons, vitrines
        "objects": ["product", "shelf", "display", "packaging"]
    },
    "MetiersBouchePro": {
        "keywords": ["boucherie", "viande", "charcuterie", "traiteur", "boeuf", "porc"],
        "colors_dominant": ["rouge", "rose", "blanc", "marron"],  # Viandes variées
        "textures": ["organic", "fresh"],  # Textures organiques, fraîcheur
        "structures": ["counter", "display", "organized_cuts"],  # Comptoirs, vitrines
        "objects": ["meat", "knife", "scale", "display"]
    }
}

# Signatures visuelles pour classification
COLOR_RANGES_HSV = {
    "gris": [(0, 0, 50), (180, 50, 200)],
    "brun": [(10, 50, 50), (20, 255, 200)],
    "orange": [(5, 100, 100), (15, 255, 255)],
    "jaune": [(20, 100, 100), (30, 255, 255)],
    "rouge": [(0, 100, 100), (10, 255, 255)],
    "vert": [(40, 50, 50), (80, 255, 255)],
    "marron": [(10, 50, 20), (20, 255, 200)],
    "blanc": [(0, 0, 200), (180, 30, 255)],
    "rose": [(150, 50, 150), (170, 255, 255)],
    "beige": [(15, 20, 180), (30, 100, 255)],
    "pastel": [(0, 10, 200), (180, 50, 255)],
    "noir": [(0, 0, 0), (180, 255, 50)],
    "bleu": [(100, 100, 100), (130, 255, 255)],
    "métal": [(0, 0, 150), (180, 30, 220)]
}


def _load_ism_profiles() -> Dict[str, Any]:
    """Charge les profils métiers depuis ism_profiles.json"""
    try:
        if ISM_PROFILES_PATH.exists():
            with open(ISM_PROFILES_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print(f"[SmartContextAI] ⚠ Erreur chargement ism_profiles.json: {e}")
    return {}


def _analyze_colors(img: Image.Image) -> Dict[str, float]:
    """
    Analyse les couleurs dominantes de l'image
    
    Returns:
        Dict {nom_couleur: pourcentage} (0-1)
    """
    if not CV2_AVAILABLE:
        return {}
    
    try:
        # Convertir PIL → OpenCV
        img_rgb = img.convert('RGB')
        img_cv = cv2.cvtColor(np.array(img_rgb), cv2.COLOR_RGB2BGR)
        img_hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
        
        total_pixels = img_hsv.shape[0] * img_hsv.shape[1]
        color_percentages = {}
        
        # Analyser chaque couleur définie
        for color_name, (lower, upper) in COLOR_RANGES_HSV.items():
            mask = cv2.inRange(img_hsv, np.array(lower), np.array(upper))
            count = cv2.countNonZero(mask)
            percentage = count / total_pixels
            
            if percentage > 0.05:  # Au moins 5% de l'image
                color_percentages[color_name] = percentage
        
        return color_percentages
    
    except Exception as e:
        print(f"[SmartContextAI] ⚠ Erreur analyse couleurs: {e}")
        return {}


def _analyze_textures(img: Image.Image) -> List[str]:
    """
    Analyse les textures présentes (rugueuse, lisse, métallique, etc.)
    
    Returns:
        Liste de textures détectées
    """
    if not CV2_AVAILABLE:
        return []
    
    try:
        img_gray = img.convert('L')
        img_cv = np.array(img_gray)
        
        textures = []
        
        # Analyse variance (rugosité)
        variance = cv2.Laplacian(img_cv, cv2.CV_64F).var()
        
        if variance > 500:
            textures.append("rough")  # Surface rugueuse (béton, pierre)
        elif variance < 100:
            textures.append("smooth")  # Surface lisse (verre, métal poli)
        
        # Analyse gradient directionnel (structures géométriques)
        sobelx = cv2.Sobel(img_cv, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(img_cv, cv2.CV_64F, 0, 1, ksize=3)
        
        grad_x_mean = np.abs(sobelx).mean()
        grad_y_mean = np.abs(sobely).mean()
        
        if grad_x_mean > 50 or grad_y_mean > 50:
            textures.append("geometric")  # Structures géométriques (bâtiment)
        
        # Analyse brillance (surfaces métalliques)
        stat = ImageStat.Stat(img)
        if img.mode == 'RGB':
            brightness = sum(stat.mean) / 3
            if brightness > 180:
                textures.append("shiny")  # Surface brillante (métal, verre)
        
        return textures
    
    except Exception as e:
        print(f"[SmartContextAI] ⚠ Erreur analyse textures: {e}")
        return []


def _detect_structures(img: Image.Image) -> List[str]:
    """
    Détecte les structures principales (lignes verticales/horizontales, grilles, etc.)
    
    Returns:
        Liste de structures détectées
    """
    if not CV2_AVAILABLE:
        return []
    
    try:
        img_gray = img.convert('L')
        img_cv = np.array(img_gray)
        
        structures = []
        
        # Détection de lignes avec Hough Transform
        edges = cv2.Canny(img_cv, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=50, maxLineGap=10)
        
        if lines is not None:
            vertical_count = 0
            horizontal_count = 0
            
            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle = np.abs(np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi)
                
                # Lignes verticales (85-95°)
                if 85 <= angle <= 95:
                    vertical_count += 1
                # Lignes horizontales (0-5° ou 175-180°)
                elif angle <= 5 or angle >= 175:
                    horizontal_count += 1
            
            if vertical_count > 10:
                structures.append("vertical_lines")  # Murs, poteaux
            
            if horizontal_count > 10:
                structures.append("horizontal_lines")  # Sols, plafonds
            
            if vertical_count > 10 and horizontal_count > 10:
                structures.append("grid")  # Grille (échafaudage, fenêtres)
        
        # Détection de cercles (Hough Circle Transform)
        circles = cv2.HoughCircles(img_cv, cv2.HOUGH_GRADIENT, dp=1, minDist=50,
                                    param1=50, param2=30, minRadius=20, maxRadius=200)
        
        if circles is not None and len(circles[0]) > 3:
            structures.append("circular")  # Assiettes, roues, objets circulaires
        
        return structures
    
    except Exception as e:
        print(f"[SmartContextAI] ⚠ Erreur détection structures: {e}")
        return []


def _detect_lighting(img: Image.Image) -> str:
    """
    Détecte le type d'éclairage (jour, nuit, golden hour)
    
    Returns:
        "day" | "night" | "golden_hour"
    """
    try:
        stat = ImageStat.Stat(img.convert('RGB'))
        brightness = sum(stat.mean) / 3
        
        # Analyser température couleur (golden hour = teintes chaudes)
        r_mean, g_mean, b_mean = stat.mean
        
        # Golden hour: rouge/orange dominant + luminosité moyenne-haute
        if r_mean > g_mean * 1.15 and r_mean > b_mean * 1.3 and 100 < brightness < 200:
            return "golden_hour"
        
        # Nuit: luminosité très faible
        if brightness < 80:
            return "night"
        
        # Jour: luminosité normale/élevée
        return "day"
    
    except Exception as e:
        print(f"[SmartContextAI] ⚠ Erreur détection lumière: {e}")
        return "unknown"


def _detect_scene_type(img: Image.Image) -> str:
    """
    Détecte si scène intérieure ou extérieure
    
    Returns:
        "interior" | "exterior" | "unknown"
    """
    if not CV2_AVAILABLE:
        return "unknown"
    
    try:
        img_cv = cv2.cvtColor(np.array(img.convert('RGB')), cv2.COLOR_RGB2BGR)
        img_hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
        
        # Ciel = bleu (extérieur probable)
        sky_mask = cv2.inRange(img_hsv, np.array([100, 50, 100]), np.array([130, 255, 255]))
        sky_ratio = cv2.countNonZero(sky_mask) / (img.size[0] * img.size[1])
        
        if sky_ratio > 0.15:  # Plus de 15% de bleu = extérieur
            return "exterior"
        
        # Analyse luminosité uniforme (intérieur = éclairage artificiel uniforme)
        stat = ImageStat.Stat(img.convert('L'))
        std_dev = stat.stddev[0]
        
        if std_dev < 40:  # Faible variance = intérieur éclairé uniformément
            return "interior"
        
        # Par défaut: extérieur si lumineux, intérieur si sombre
        brightness = stat.mean[0]
        return "exterior" if brightness > 120 else "interior"
    
    except Exception as e:
        print(f"[SmartContextAI] ⚠ Erreur détection scène: {e}")
        return "unknown"


def _detect_human_presence(img: Image.Image) -> Tuple[bool, str]:
    """
    Détecte présence humaine et type (portrait, groupe, personne en action)
    
    Returns:
        (présence: bool, type: "none" | "portrait" | "group" | "action")
    """
    if not CV2_AVAILABLE:
        return False, "none"
    
    try:
        img_cv = cv2.cvtColor(np.array(img.convert('RGB')), cv2.COLOR_RGB2BGR)
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        
        # Détection visages (cascade Haar OpenCV)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        if len(faces) == 0:
            return False, "none"
        
        # Classification selon nombre de visages et taille
        if len(faces) == 1:
            # Portrait si visage occupe >20% de l'image
            face_area = faces[0][2] * faces[0][3]
            image_area = img.size[0] * img.size[1]
            
            if face_area / image_area > 0.20:
                return True, "portrait"
            else:
                return True, "action"  # Personne en action (fitness, travail)
        
        elif len(faces) >= 2:
            return True, "group"
        
        return False, "none"
    
    except Exception as e:
        print(f"[SmartContextAI] ⚠ Erreur détection humains: {e}")
        return False, "none"


def _classify_metier(
    colors: Dict[str, float],
    textures: List[str],
    structures: List[str],
    scene_type: str,
    lighting: str,
    human_presence: Tuple[bool, str]
) -> Tuple[str, float, List[str]]:
    """
    Classifie le métier en fonction des caractéristiques visuelles
    
    Returns:
        (metier: str, confidence: float, tags: List[str])
    """
    scores = {}
    
    for metier, signature in METIERS_SIGNATURES.items():
        score = 0.0
        
        # Score couleurs dominantes (30%)
        color_match = 0
        for color_name in signature["colors_dominant"]:
            if color_name in colors:
                color_match += colors[color_name]
            elif color_name == "varié":  # Commerce = varié
                color_match += 0.5
        score += min(color_match, 1.0) * 0.30
        
        # Score textures (25%)
        texture_match = len(set(textures) & set(signature["textures"])) / max(len(signature["textures"]), 1)
        score += texture_match * 0.25
        
        # Score structures (25%)
        structure_match = len(set(structures) & set(signature["structures"])) / max(len(signature["structures"]), 1)
        score += structure_match * 0.25
        
        # Score contexte (20%)
        # Bâtiment = souvent extérieur
        if metier == "BatimentPro" and scene_type == "exterior":
            score += 0.10
        # Restaurant/Esthétique = souvent intérieur
        if metier in ["RestoPro", "EsthetiquePro"] and scene_type == "interior":
            score += 0.10
        # Fitness = présence humaine en action
        if metier == "LoisirsPro" and human_presence[1] == "action":
            score += 0.10
        # Admin = intérieur + peu de personnes
        if metier == "AdminPro" and scene_type == "interior":
            score += 0.10
        # Transport = véhicules
        if metier == "TransportPro":
            score += 0.05
        # Métiers bouche = intérieur + produits
        if metier == "MetiersBouchePro" and scene_type == "interior":
            score += 0.10
        
        scores[metier] = score
    
    # Métier avec meilleur score
    best_metier = max(scores, key=scores.get)
    confidence = scores[best_metier]
    
    # Générer tags contextuels
    tags = []
    
    # Tags couleurs dominantes
    top_colors = sorted(colors.items(), key=lambda x: x[1], reverse=True)[:3]
    tags.extend([f"couleur_{color}" for color, _ in top_colors])
    
    # Tags textures
    tags.extend(textures)
    
    # Tags structures
    tags.extend(structures)
    
    # Tags métier spécifiques
    if best_metier == "BatimentPro":
        tags.extend(["chantier", "construction"])
    elif best_metier == "RestoPro":
        tags.extend(["restaurant", "nourriture"])
    elif best_metier == "EsthetiquePro":
        tags.extend(["beauté", "soin"])
    elif best_metier == "LoisirsPro":
        tags.extend(["sport", "fitness"])
    elif best_metier == "AdminPro":
        tags.extend(["bureau", "professionnel"])
    elif best_metier == "TransportPro":
        tags.extend(["transport", "véhicule"])
    elif best_metier == "CommercantsPro":
        tags.extend(["boutique", "produit"])
    elif best_metier == "MetiersBouchePro":
        tags.extend(["boucherie", "viande"])
    
    # Dédupliquer tags
    tags = list(set(tags))[:10]  # Max 10 tags
    
    return best_metier, confidence, tags


def classify_media_context(
    media_path: str,
    media_type: str = "image"
) -> Dict[str, Any]:
    """
    Classifie automatiquement le contexte professionnel d'un média
    
    Args:
        media_path: Chemin du média (photo ou vidéo)
        media_type: "image" ou "video"
    
    Returns:
        {
            "metier": str,           # Métier détecté (BatimentPro, RestoPro, etc.)
            "contexte": str,         # Contexte spécifique (chantier, restaurant, etc.)
            "type_scene": str,       # "interior" | "exterior" | "unknown"
            "lighting": str,         # "day" | "night" | "golden_hour" | "unknown"
            "tags": List[str],       # Tags sémantiques
            "confidence": float,     # Score de confiance (0-1)
            "human_presence": bool,  # Présence humaine détectée
            "human_type": str        # "none" | "portrait" | "group" | "action"
        }
    
    Exemple:
        >>> context = classify_media_context("chantier.jpg", "image")
        >>> print(context["metier"])  # "BatimentPro"
        >>> print(context["confidence"])  # 0.85
    """
    
    # Vérifications modules
    if not PIL_AVAILABLE:
        print("[SmartContextAI] ✗ PIL non disponible")
        return _get_fallback_context()
    
    if not CV2_AVAILABLE:
        print("[SmartContextAI] ⚠ OpenCV non disponible (classification basique)")
    
    try:
        # Charger image
        if media_type == "video":
            # Pour vidéo: extraire première frame
            if CV2_AVAILABLE:
                cap = cv2.VideoCapture(media_path)
                ret, frame = cap.read()
                cap.release()
                
                if not ret:
                    print(f"[SmartContextAI] ✗ Impossible lire vidéo: {media_path}")
                    return _get_fallback_context()
                
                # Convertir frame BGR → RGB → PIL
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
            else:
                print("[SmartContextAI] ⚠ OpenCV requis pour analyse vidéo")
                return _get_fallback_context()
        else:
            # Image
            img = Image.open(media_path)
        
        print(f"[SmartContextAI] Analyse contexte: {Path(media_path).name}")
        
        # === ANALYSE VISUELLE ===
        colors = _analyze_colors(img)
        textures = _analyze_textures(img)
        structures = _detect_structures(img)
        lighting = _detect_lighting(img)
        scene_type = _detect_scene_type(img)
        human_presence, human_type = _detect_human_presence(img)
        
        # === CLASSIFICATION MÉTIER ===
        metier, confidence, tags = _classify_metier(
            colors, textures, structures, scene_type, lighting, (human_presence, human_type)
        )
        
        # Déterminer contexte spécifique
        contexte = _get_contexte_from_metier(metier, tags, scene_type)
        
        result = {
            "metier": metier,
            "contexte": contexte,
            "type_scene": scene_type,
            "lighting": lighting,
            "tags": tags,
            "confidence": round(confidence, 2),
            "human_presence": human_presence,
            "human_type": human_type
        }
        
        print(f"[SmartContextAI] ✓ Métier: {metier} (confiance: {confidence:.2f})")
        print(f"[SmartContextAI]   Contexte: {contexte} | Scène: {scene_type} | Lumière: {lighting}")
        
        return result
    
    except Exception as e:
        print(f"[SmartContextAI] ✗ Erreur classification: {e}")
        import traceback
        traceback.print_exc()
        return _get_fallback_context()


def _get_contexte_from_metier(metier: str, tags: List[str], scene_type: str) -> str:
    """Détermine le contexte spécifique selon le métier et les tags"""
    
    contexte_map = {
        "BatimentPro": {
            "exterior": "chantier",
            "interior": "renovation"
        },
        "RestoPro": {
            "default": "restaurant",
            "tags_cuisine": "cuisine",
            "tags_service": "service"
        },
        "EsthetiquePro": {
            "default": "salon",
            "tags_soin": "soin",
            "tags_coiffure": "coiffure"
        },
        "LoisirsPro": {
            "default": "fitness",
            "tags_sport": "sport",
            "tags_yoga": "yoga"
        },
        "AdminPro": {
            "default": "bureau",
            "tags_reunion": "reunion"
        },
        "TransportPro": {
            "default": "garage",
            "tags_reparation": "reparation",
            "tags_transport": "transport"
        },
        "CommercantsPro": {
            "default": "boutique",
            "tags_vitrine": "vitrine"
        },
        "MetiersBouchePro": {
            "default": "boucherie",
            "tags_charcuterie": "charcuterie",
            "tags_traiteur": "traiteur"
        }
    }
    
    mapping = contexte_map.get(metier, {"default": "general"})
    
    # Logique spécifique par métier
    if metier == "BatimentPro":
        return mapping.get(scene_type, "chantier")
    
    # Recherche tags spécifiques
    for key, value in mapping.items():
        if key.startswith("tags_"):
            tag_name = key.replace("tags_", "")
            if tag_name in tags:
                return value
    
    return mapping.get("default", "general")


def _get_fallback_context() -> Dict[str, Any]:
    """Contexte par défaut en cas d'erreur"""
    return {
        "metier": "autre",
        "contexte": "general",
        "type_scene": "unknown",
        "lighting": "unknown",
        "tags": [],
        "confidence": 0.0,
        "human_presence": False,
        "human_type": "none"
    }


# === FONCTIONS UTILITAIRES ===

def get_metier_info(metier: str) -> Dict[str, Any]:
    """
    Retourne les informations détaillées d'un métier depuis ism_profiles.json
    
    Args:
        metier: ID du métier (ex: "BatimentPro")
    
    Returns:
        Dictionnaire avec infos métier ou {} si non trouvé
    """
    profiles = _load_ism_profiles()
    return profiles.get(metier, {})


def list_supported_metiers() -> List[str]:
    """Retourne la liste des métiers supportés"""
    return list(METIERS_SIGNATURES.keys())


def get_metier_keywords(metier: str) -> List[str]:
    """Retourne les mots-clés associés à un métier"""
    return METIERS_SIGNATURES.get(metier, {}).get("keywords", [])


# === TESTS ===

if __name__ == "__main__":
    print("="*70)
    print("SMARTCONTEXTAI - Tests rapides")
    print("="*70)
    
    print("\nMétiers supportés:")
    for metier in list_supported_metiers():
        print(f"  • {metier}")
    
    print("\nSignatures visuelles:")
    for metier, sig in METIERS_SIGNATURES.items():
        print(f"\n{metier}:")
        print(f"  Couleurs: {', '.join(sig['colors_dominant'])}")
        print(f"  Textures: {', '.join(sig['textures'])}")
        print(f"  Structures: {', '.join(sig['structures'])}")
    
    print("\n" + "="*70)
    print("Module prêt. Utiliser classify_media_context(path, 'image')")
    print("="*70)

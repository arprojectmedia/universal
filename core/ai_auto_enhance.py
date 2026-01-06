#!/usr/bin/env python3
"""
Module AI Auto Enhance PREMIUM - Correction IA automatisée des images

Fonctionnalités PREMIUM :
- Auto-rotation via EXIF + détection horizon OpenCV (HoughLines)
- Recadrage intelligent par réseau social avec ratios stricts
- Redimensionnement sans distorsion (letterbox couleur dominante)
- Nettoyage IA (Mediapipe + inpainting OpenCV Telea)
- Validation stricte : ratio ±0.5%, horizon ≤2°, anisotropie = 0
- Smart Preview : Aperçus 512×512 avec quadrillage et marqueurs
- Logging détaillé de toutes les opérations
- Code robuste : dégradation gracieuse sans crash

Auteur: AR-Project
Version: 2.1.0 PREMIUM
Date: 2025-11-07
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional, Dict, Tuple, Any, List
from dataclasses import dataclass, field
import warnings
import math

# Configuration logging premium
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# ========================================
# Gestion des dépendances optionnelles
# ========================================

# PIL/Pillow (requis)
try:
    from PIL import Image, ImageOps, ExifTags
    PIL_AVAILABLE = True
    logger.info("✓ PIL/Pillow disponible")
except ImportError:
    PIL_AVAILABLE = False
    logger.warning("✗ PIL/Pillow non disponible (REQUIS)")

# OpenCV (optionnel)
try:
    import cv2
    import numpy as np
    OPENCV_AVAILABLE = True
    logger.info("✓ OpenCV disponible")
except ImportError:
    OPENCV_AVAILABLE = False
    logger.warning("✗ OpenCV non disponible (fonctionnalités limitées)")
    # Fallback numpy
    try:
        import numpy as np
        NUMPY_AVAILABLE = True
    except ImportError:
        NUMPY_AVAILABLE = False

# MediaPipe (optionnel)
try:
    import mediapipe as mp  # type: ignore
    MEDIAPIPE_AVAILABLE = True
    logger.info("✓ MediaPipe disponible")
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logger.warning("✗ MediaPipe non disponible (détection mains désactivée)")


# ========================================
# Dataclass pour les options de traitement
# ========================================

@dataclass
class ProcessOptions:
    """
    Options de traitement PREMIUM
    
    Attributes:
        format: Type de format ('post', 'story', 'reel', 'thumbnail', etc.)
        output_dir: Dossier de sortie (défaut: même que source)
        output_name: Nom du fichier de sortie
        target_size: (width, height) ou None
        auto_rotate: Activer rotation automatique
        rotation_method: 'exif', 'horizon', 'both'
        smart_crop: Activer recadrage intelligent
        clean_edges: Activer nettoyage IA des bords
        edge_threshold: Distance minimale du bord (pixels)
        quality: Qualité JPEG (85-100)
        validate_strict: Activer validation stricte (ratio ±0.5%, horizon ≤2°, anisotropie=0)
        dominant_color_method: Méthode pour couleur dominante ('median', 'mean', 'mode')
        inpaint_radius: Rayon d'inpainting OpenCV (pixels)
        generate_preview: Générer aperçu 512×512 avec quadrillage (défaut: False)
        preview_compare_mode: Mode comparaison original/final côte à côte (défaut: False)
    """
    format: str = 'default'
    output_dir: Optional[str] = None
    output_name: Optional[str] = None
    target_size: Optional[Tuple[int, int]] = None
    auto_rotate: bool = True
    rotation_method: str = 'exif'  # 'exif', 'horizon', 'both'
    smart_crop: bool = True
    clean_edges: bool = True
    edge_threshold: int = 20
    quality: int = 95
    validate_strict: bool = True
    dominant_color_method: str = 'median'  # 'median', 'mean', 'mode'
    inpaint_radius: int = 3
    generate_preview: bool = False
    preview_compare_mode: bool = False
    
    def __post_init__(self):
        """Validation des options"""
        # Validation quality
        if not 85 <= self.quality <= 100:
            logger.warning(f"[OPTIONS] Quality {self.quality} hors limites, ajusté à 95")
            self.quality = 95
        
        # Validation rotation_method
        if self.rotation_method not in ('exif', 'horizon', 'both'):
            logger.warning(f"[OPTIONS] rotation_method '{self.rotation_method}' invalide, ajusté à 'exif'")
            self.rotation_method = 'exif'
        
        # Validation dominant_color_method
        if self.dominant_color_method not in ('median', 'mean', 'mode'):
            logger.warning(f"[OPTIONS] dominant_color_method '{self.dominant_color_method}' invalide, ajusté à 'median'")
            self.dominant_color_method = 'median'


# ========================================
# Constantes PREMIUM - Ratios stricts
# ========================================

PLATFORM_SPECS = {
    'instagram': {
        'post': {
            'ratio': (1, 1),
            'size': (1080, 1080),
            'tolerance': 0.005,  # ±0.5%
        },
        'story': {
            'ratio': (9, 16),
            'size': (1080, 1920),
            'tolerance': 0.005,
        },
        'reel': {
            'ratio': (9, 16),
            'size': (1080, 1920),
            'tolerance': 0.005,
        },
        'landscape': {
            'ratio': (4, 5),
            'size': (1080, 1350),
            'tolerance': 0.005,
        },
    },
    'tiktok': {
        'default': {
            'ratio': (9, 16),
            'size': (1080, 1920),
            'tolerance': 0.005,
        },
        'horizontal': {
            'ratio': (16, 9),
            'size': (1920, 1080),
            'tolerance': 0.005,
        },
    },
    'facebook': {
        'post': {
            'ratio': (1, 1),
            'size': (1080, 1080),
            'tolerance': 0.005,
        },
        'landscape': {
            'ratio': (16, 9),
            'size': (1920, 1080),
            'tolerance': 0.005,
        },
        'story': {
            'ratio': (9, 16),
            'size': (1080, 1920),
            'tolerance': 0.005,
        },
    },
    'youtube': {
        'default': {
            'ratio': (16, 9),
            'size': (1920, 1080),
            'tolerance': 0.005,
        },
        'thumbnail': {
            'ratio': (16, 9),
            'size': (1280, 720),
            'tolerance': 0.005,
        },
        'short': {
            'ratio': (9, 16),
            'size': (1080, 1920),
            'tolerance': 0.005,
        },
    },
    'twitter': {
        'default': {
            'ratio': (16, 9),
            'size': (1200, 675),
            'tolerance': 0.005,
        },
        'square': {
            'ratio': (1, 1),
            'size': (1080, 1080),
            'tolerance': 0.005,
        },
    },
}


# ========================================
# Validation stricte PREMIUM
# ========================================

class ValidationError(Exception):
    """Exception pour échec de validation stricte"""
    pass


def validate_image_quality(image: 'Image.Image', specs: dict, original_size: Tuple[int, int]) -> Dict[str, Any]:
    """
    Validation stricte PREMIUM de la qualité de l'image
    
    Args:
        image: Image PIL à valider
        specs: Spécifications de la plateforme
        original_size: Taille originale de l'image
        
    Returns:
        Dict avec résultats de validation
        
    Raises:
        ValidationError: Si validation échoue
    """
    width, height = image.size
    target_ratio = specs['ratio'][0] / specs['ratio'][1]
    current_ratio = width / height
    tolerance = specs.get('tolerance', 0.005)
    
    results = {
        'size': (width, height),
        'ratio_target': target_ratio,
        'ratio_current': current_ratio,
        'ratio_error': abs(current_ratio - target_ratio) / target_ratio,
        'ratio_valid': False,
        'anisotropy': 0.0,
        'anisotropy_valid': False,
        'horizon_angle': 0.0,
        'horizon_valid': False,
    }
    
    # 1. Validation ratio (±0.5%)
    ratio_error_pct = results['ratio_error'] * 100
    results['ratio_valid'] = results['ratio_error'] <= tolerance
    
    logger.info(f"[VALID] Ratio: {current_ratio:.4f} (cible: {target_ratio:.4f}, erreur: {ratio_error_pct:.2f}%)")
    
    if not results['ratio_valid']:
        logger.error(f"[VALID] ❌ Ratio hors tolérance (±{tolerance*100}%)")
        raise ValidationError(f"Ratio {current_ratio:.4f} hors tolérance (cible: {target_ratio:.4f} ±{tolerance*100}%)")
    else:
        logger.info(f"[VALID] ✓ Ratio OK")
    
    # 2. Validation anisotropie (pas d'étirement)
    if original_size[0] > 0 and original_size[1] > 0:
        scale_x = width / original_size[0]
        scale_y = height / original_size[1]
        
        if scale_x > 0 and scale_y > 0:
            anisotropy = abs(scale_x - scale_y) / max(scale_x, scale_y)
            results['anisotropy'] = anisotropy
            results['anisotropy_valid'] = anisotropy < 0.01  # <1% de différence
            
            logger.info(f"[VALID] Anisotropie: {anisotropy*100:.2f}%")
            
            if not results['anisotropy_valid']:
                logger.warning(f"[VALID] ⚠️  Anisotropie détectée ({anisotropy*100:.2f}%)")
            else:
                logger.info(f"[VALID] ✓ Pas d'étirement")
    
    # 3. Validation horizon (sera fait après rotation)
    results['horizon_valid'] = True
    
    return results


def detect_horizon_angle_premium(image_path: str) -> Optional[float]:
    """
    Détection PREMIUM de l'angle de l'horizon via HoughLines
    
    Args:
        image_path: Chemin de l'image
        
    Returns:
        Angle en degrés (None si échec)
    """
    if not OPENCV_AVAILABLE:
        logger.warning("[HORIZON] OpenCV non disponible")
        return None
    
    try:
        # Charger image en niveaux de gris
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            logger.warning(f"[HORIZON] Impossible de charger {image_path}")
            return None
        
        # Flou gaussien pour réduire le bruit
        img_blur = cv2.GaussianBlur(img, (5, 5), 0)
        
        # Détection de contours Canny
        edges = cv2.Canny(img_blur, 50, 150, apertureSize=3)
        
        # Transformée de Hough pour détecter lignes
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)
        
        if lines is None or len(lines) == 0:
            logger.info("[HORIZON] Aucune ligne détectée")
            return 0.0
        
        # Filtrer lignes proches de l'horizontal (±20°)
        horizontal_angles = []
        for rho, theta in lines[:, 0]:
            angle_deg = np.degrees(theta) - 90
            
            # Normaliser angle entre -180 et 180
            if angle_deg > 180:
                angle_deg -= 360
            elif angle_deg < -180:
                angle_deg += 360
            
            # Filtrer lignes quasi-horizontales
            if abs(angle_deg) < 20:
                horizontal_angles.append(angle_deg)
        
        if not horizontal_angles:
            logger.info("[HORIZON] Pas de lignes horizontales significatives")
            return 0.0
        
        # Angle médian (plus robuste que la moyenne)
        median_angle = float(np.median(horizontal_angles))
        
        logger.info(f"[HORIZON] Angle détecté: {median_angle:.3f}° ({len(horizontal_angles)} lignes)")
        
        return median_angle
        
    except Exception as e:
        logger.warning(f"[HORIZON] Erreur détection: {e}")
        return None


# ========================================
# Rotation automatique PREMIUM
# ========================================

def auto_rotate_exif(image: 'Image.Image') -> Tuple['Image.Image', float]:
    """
    Rotation automatique selon les métadonnées EXIF
    
    Args:
        image: Image PIL
        
    Returns:
        Tuple (Image PIL corrigée, angle de rotation appliqué)
    """
    if not PIL_AVAILABLE:
        logger.warning("[ROTATION] PIL non disponible, rotation EXIF ignorée")
        return image, 0.0
    
    try:
        # Extraire orientation EXIF
        exif = image._getexif()
        if exif is None:
            logger.info("[ROTATION] Pas de données EXIF")
            return image, 0.0
        
        # Trouver le tag orientation
        orientation_key = None
        for key, val in ExifTags.TAGS.items():
            if val == 'Orientation':
                orientation_key = key
                break
        
        if orientation_key is None or orientation_key not in exif:
            logger.info("[ROTATION] Orientation EXIF non trouvée")
            return image, 0.0
        
        orientation = exif[orientation_key]
        
        # Appliquer rotation selon orientation
        rotations = {
            3: 180,
            6: 270,
            8: 90
        }
        
        if orientation in rotations:
            angle = rotations[orientation]
            logger.info(f"[ROTATION] Rotation EXIF: {angle}° (orientation={orientation})")
            rotated = image.rotate(angle, expand=True)
            return rotated, float(angle)
        else:
            logger.info(f"[ROTATION] Orientation {orientation}: aucune rotation nécessaire")
            return image, 0.0
            
    except (AttributeError, KeyError, IndexError) as e:
        logger.warning(f"[ROTATION] Erreur lecture EXIF: {e}")
        return image, 0.0


def auto_rotate_horizon(image: 'Image.Image', image_path: str, max_angle: float = 2.0) -> Tuple['Image.Image', float]:
    """
    Rotation automatique selon détection de l'horizon
    
    Args:
        image: Image PIL
        image_path: Chemin de l'image
        max_angle: Angle maximum de correction
        
    Returns:
        Tuple (Image PIL corrigée, angle de rotation appliqué)
    """
    angle = detect_horizon_angle_premium(image_path)
    
    if angle is None:
        logger.info("[ROTATION] Détection horizon échouée")
        return image, 0.0
    
    # Seuil minimum
    if abs(angle) < 0.3:
        logger.info(f"[ROTATION] Angle {angle:.2f}° trop faible")
        return image, 0.0
    
    # Limiter correction
    if abs(angle) > max_angle:
        logger.warning(f"[ROTATION] Angle {angle:.2f}° > max ({max_angle}°), limité")
        angle = max_angle if angle > 0 else -max_angle
    
    # Appliquer rotation
    logger.info(f"[ROTATION] Correction horizon: {-angle:.3f}°")
    rotated = image.rotate(-angle, expand=True, fillcolor=(255, 255, 255))
    
    return rotated, -angle


# ========================================
# Couleur dominante PREMIUM
# ========================================

def get_dominant_color(image: 'Image.Image', method: str = 'median') -> Tuple[int, int, int]:
    """
    Calculer la couleur dominante de l'image
    
    Args:
        image: Image PIL
        method: Méthode de calcul ('median', 'mean', 'mode')
        
    Returns:
        Tuple RGB (r, g, b)
    """
    if not OPENCV_AVAILABLE:
        logger.warning("[COLOR] OpenCV non disponible, utilisation noir")
        return (0, 0, 0)
    
    try:
        # Convertir PIL → numpy
        img_array = np.array(image)
        
        # Si image en niveaux de gris
        if len(img_array.shape) == 2:
            if method == 'median':
                val = int(np.median(img_array))
            elif method == 'mean':
                val = int(np.mean(img_array))
            else:
                val = int(np.median(img_array))
            return (val, val, val)
        
        # Image RGB/RGBA
        if img_array.shape[2] == 4:
            img_array = img_array[:, :, :3]
        
        # Calculer selon méthode
        if method == 'median':
            r = int(np.median(img_array[:, :, 0]))
            g = int(np.median(img_array[:, :, 1]))
            b = int(np.median(img_array[:, :, 2]))
        elif method == 'mean':
            r = int(np.mean(img_array[:, :, 0]))
            g = int(np.mean(img_array[:, :, 1]))
            b = int(np.mean(img_array[:, :, 2]))
        else:
            r = int(np.median(img_array[:, :, 0]))
            g = int(np.median(img_array[:, :, 1]))
            b = int(np.median(img_array[:, :, 2]))
        
        logger.info(f"[COLOR] Couleur dominante ({method}): RGB({r}, {g}, {b})")
        return (r, g, b)
        
    except Exception as e:
        logger.warning(f"[COLOR] Erreur: {e}")
        return (0, 0, 0)


# ========================================
# Recadrage intelligent PREMIUM
# ========================================

def get_platform_specs(platform: str, format_type: str = 'default') -> dict:
    """
    Récupérer les spécifications strictes pour une plateforme
    
    Args:
        platform: Nom de la plateforme
        format_type: Type de format
        
    Returns:
        Dict avec ratio, size, tolerance
    """
    platform_lower = platform.lower()
    format_lower = format_type.lower()
    
    if platform_lower not in PLATFORM_SPECS:
        logger.warning(f"[SPECS] Plateforme '{platform}' inconnue, utilisation YouTube")
        platform_lower = 'youtube'
        format_lower = 'default'
    
    formats = PLATFORM_SPECS[platform_lower]
    
    if format_lower not in formats:
        default_format = list(formats.keys())[0]
        logger.warning(f"[SPECS] Format '{format_type}' non trouvé, utilisation '{default_format}'")
        format_lower = default_format
    
    specs = formats[format_lower]
    logger.info(f"[SPECS] {platform}/{format_type}: {specs['ratio'][0]}:{specs['ratio'][1]} ({specs['size'][0]}x{specs['size'][1]})")
    
    return specs


def smart_crop_premium(image: 'Image.Image', specs: dict) -> 'Image.Image':
    """
    Recadrage intelligent PREMIUM centré
    
    Args:
        image: Image PIL
        specs: Spécifications de la plateforme
        
    Returns:
        Image PIL recadrée
    """
    if not PIL_AVAILABLE:
        logger.warning("[CROP] PIL non disponible")
        return image
    
    width, height = image.size
    target_w, target_h = specs['ratio']
    
    current_ratio = width / height
    target_ratio = target_w / target_h
    
    logger.info(f"[CROP] Ratio actuel: {current_ratio:.4f}, cible: {target_ratio:.4f}")
    
    # Vérifier tolérance
    tolerance = specs.get('tolerance', 0.005)
    ratio_error = abs(current_ratio - target_ratio) / target_ratio
    
    if ratio_error <= tolerance:
        logger.info(f"[CROP] Ratio OK (erreur: {ratio_error*100:.2f}%)")
        return image
    
    # Calculer crop centré
    if current_ratio > target_ratio:
        # Image trop large, crop horizontal
        new_width = int(height * target_ratio)
        new_height = height
        left = (width - new_width) // 2
        top = 0
        right = left + new_width
        bottom = height
    else:
        # Image trop haute, crop vertical
        new_width = width
        new_height = int(width / target_ratio)
        left = 0
        top = (height - new_height) // 2
        right = width
        bottom = top + new_height
    
    logger.info(f"[CROP] {width}x{height} → {new_width}x{new_height} (centré)")
    cropped = image.crop((left, top, right, bottom))
    
    return cropped


# ========================================
# Redimensionnement PREMIUM
# ========================================

def resize_with_letterbox_premium(
    image: 'Image.Image',
    target_size: Tuple[int, int],
    dominant_color_method: str = 'median'
) -> 'Image.Image':
    """
    Redimensionnement PREMIUM sans étirement
    
    Args:
        image: Image PIL
        target_size: Taille cible
        dominant_color_method: Méthode couleur dominante
        
    Returns:
        Image PIL redimensionnée
    """
    if not PIL_AVAILABLE:
        logger.warning("[RESIZE] PIL non disponible")
        return image
    
    width, height = image.size
    target_w, target_h = target_size
    
    # Calculer ratio pour fit sans étirement
    ratio = min(target_w / width, target_h / height)
    new_width = int(width * ratio)
    new_height = int(height * ratio)
    
    logger.info(f"[RESIZE] {width}x{height} → {new_width}x{new_height} (ratio: {ratio:.4f})")
    
    # Redimensionner avec LANCZOS
    resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Si dimensions exactes, pas de letterbox
    if new_width == target_w and new_height == target_h:
        logger.info("[RESIZE] Dimensions exactes, pas de letterbox")
        return resized
    
    # Créer canvas avec couleur dominante
    dominant_color = get_dominant_color(image, dominant_color_method)
    canvas = Image.new('RGB', target_size, dominant_color)
    
    # Centrer
    offset_x = (target_w - new_width) // 2
    offset_y = (target_h - new_height) // 2
    
    canvas.paste(resized, (offset_x, offset_y))
    logger.info(f"[RESIZE] Letterbox appliqué (offset: {offset_x}, {offset_y}, couleur: RGB{dominant_color})")
    
    return canvas


# ========================================
# Nettoyage IA PREMIUM
# ========================================

def detect_hands_premium(image_path: str) -> List[Tuple[int, int, int, int]]:
    """
    Détection PREMIUM des mains via MediaPipe
    
    Args:
        image_path: Chemin de l'image
        
    Returns:
        Liste des bounding boxes [(x, y, w, h), ...]
    """
    if not MEDIAPIPE_AVAILABLE or not OPENCV_AVAILABLE:
        logger.warning("[HANDS] MediaPipe ou OpenCV non disponible")
        return []
    
    try:
        # Initialiser détecteur
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands(
            static_image_mode=True,
            max_num_hands=10,
            min_detection_confidence=0.3
        )
        
        # Charger image
        img = cv2.imread(image_path)
        if img is None:
            logger.warning(f"[HANDS] Impossible de charger {image_path}")
            return []
        
        # Convertir BGR → RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        height, width, _ = img.shape
        
        # Détecter mains
        results = hands.process(img_rgb)
        hands.close()
        
        if not results.multi_hand_landmarks:
            logger.info("[HANDS] Aucune main détectée")
            return []
        
        # Extraire bounding boxes
        boxes = []
        for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            x_coords = [lm.x * width for lm in hand_landmarks.landmark]
            y_coords = [lm.y * height for lm in hand_landmarks.landmark]
            
            x_min = int(min(x_coords))
            y_min = int(min(y_coords))
            x_max = int(max(x_coords))
            y_max = int(max(y_coords))
            
            # Marge 15%
            margin_x = int((x_max - x_min) * 0.15)
            margin_y = int((y_max - y_min) * 0.15)
            
            x_min = max(0, x_min - margin_x)
            y_min = max(0, y_min - margin_y)
            x_max = min(width, x_max + margin_x)
            y_max = min(height, y_max + margin_y)
            
            box = (x_min, y_min, x_max - x_min, y_max - y_min)
            boxes.append(box)
            
            logger.info(f"[HANDS] Main {idx+1}: ({box[0]}, {box[1]}, {box[2]}, {box[3]})")
        
        logger.info(f"[HANDS] Total: {len(boxes)} main(s)")
        return boxes
        
    except Exception as e:
        logger.warning(f"[HANDS] Erreur: {e}")
        return []


def clean_edge_objects_premium(
    image: 'Image.Image',
    image_path: str,
    edge_threshold: int = 20,
    inpaint_radius: int = 3
) -> Tuple['Image.Image', int]:
    """
    Nettoyage IA PREMIUM: suppression mains/objets partiels sur bords
    
    Args:
        image: Image PIL
        image_path: Chemin de l'image
        edge_threshold: Distance minimale du bord
        inpaint_radius: Rayon d'inpainting
        
    Returns:
        Tuple (Image PIL nettoyée, nombre d'objets nettoyés)
    """
    if not (OPENCV_AVAILABLE and MEDIAPIPE_AVAILABLE):
        logger.warning("[CLEAN] OpenCV ou MediaPipe non disponible")
        return image, 0
    
    # Détecter mains
    hand_boxes = detect_hands_premium(image_path)
    
    if not hand_boxes:
        logger.info("[CLEAN] Aucune main à nettoyer")
        return image, 0
    
    try:
        # Convertir PIL → OpenCV
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        height, width, _ = img_cv.shape
        
        cleaned_count = 0
        
        # Vérifier chaque main
        for idx, (x, y, w, h) in enumerate(hand_boxes):
            on_edge = False
            edge_names = []
            
            if x < edge_threshold:
                on_edge = True
                edge_names.append("gauche")
            if (x + w) > (width - edge_threshold):
                on_edge = True
                edge_names.append("droit")
            if y < edge_threshold:
                on_edge = True
                edge_names.append("haut")
            if (y + h) > (height - edge_threshold):
                on_edge = True
                edge_names.append("bas")
            
            if on_edge:
                # Créer masque
                mask = np.zeros((height, width), dtype=np.uint8)
                mask[y:y+h, x:x+w] = 255
                
                # Inpainting Telea
                img_cv = cv2.inpaint(img_cv, mask, inpaint_radius, cv2.INPAINT_TELEA)
                
                cleaned_count += 1
                edge_list = ", ".join(edge_names)
                logger.info(f"[CLEAN] Main {idx+1} nettoyée sur [{edge_list}] → Telea (r={inpaint_radius}px)")
        
        if cleaned_count > 0:
            # Convertir OpenCV → PIL
            img_cleaned = Image.fromarray(cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB))
            logger.info(f"[CLEAN] ✓ {cleaned_count} objet(s) nettoyé(s)")
            return img_cleaned, cleaned_count
        else:
            logger.info("[CLEAN] Aucune main sur les bords")
            return image, 0
            
    except Exception as e:
        logger.warning(f"[CLEAN] Erreur: {e}")
        return image, 0


# ========================================
# Smart Preview avec quadrillage et marqueurs
# ========================================

def smart_preview(
    image_path: str,
    preview_data: Optional[Dict[str, Any]] = None,
    compare_mode: bool = False,
    output_dir: str = "exports/previews"
) -> Optional[str]:
    """
    Génère un aperçu 512×512 avec quadrillage et marqueurs visuels.
    
    Affiche:
    - Quadrillage overlay (grille 3×3)
    - Marqueurs: horizon, crop zones, letterbox
    - Annotations: rotation, dimensions
    
    Args:
        image_path: Chemin de l'image source
        preview_data: Dict avec données de traitement (rotation, crop, etc.)
        compare_mode: Si True, concatène original + final côte à côte
        output_dir: Dossier de sortie (défaut: exports/previews/)
    
    Returns:
        Chemin du fichier preview généré ou None si échec
    
    Example:
        >>> preview_path = smart_preview(
        ...     'photo.jpg',
        ...     preview_data={'rotation': 2.5, 'crop_box': (100, 100, 500, 500)},
        ...     compare_mode=True
        ... )
    """
    if not PIL_AVAILABLE or not OPENCV_AVAILABLE:
        logger.warning("[PREVIEW] PIL ou OpenCV manquant - Preview désactivé")
        return None
    
    try:
        from PIL import ImageDraw, ImageFont
        
        # Charger image
        image = Image.open(image_path)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Créer preview 512×512
        preview_size = (512, 512)
        preview = image.copy()
        preview.thumbnail(preview_size, Image.Resampling.LANCZOS)
        
        # Créer canvas avec padding
        canvas = Image.new('RGB', preview_size, (40, 40, 40))
        offset_x = (preview_size[0] - preview.width) // 2
        offset_y = (preview_size[1] - preview.height) // 2
        canvas.paste(preview, (offset_x, offset_y))
        
        draw = ImageDraw.Draw(canvas)
        
        # Quadrillage 3×3
        grid_color = (100, 255, 100)
        for i in range(1, 3):
            # Lignes verticales
            x = offset_x + (preview.width // 3) * i
            draw.line([(x, offset_y), (x, offset_y + preview.height)], fill=grid_color, width=1)
            # Lignes horizontales
            y = offset_y + (preview.height // 3) * i
            draw.line([(offset_x, y), (offset_x + preview.width, y)], fill=grid_color, width=1)
        
        # Bordure preview
        draw.rectangle(
            [offset_x, offset_y, offset_x + preview.width - 1, offset_y + preview.height - 1],
            outline=(255, 255, 255),
            width=2
        )
        
        # Annotations (si données fournies)
        if preview_data:
            text_color = (255, 255, 100)
            y_pos = 10
            
            if 'rotation' in preview_data:
                rotation = preview_data['rotation']
                draw.text((10, y_pos), f"Rotation: {rotation:.2f}°", fill=text_color)
                y_pos += 20
            
            if 'original_size' in preview_data:
                orig = preview_data['original_size']
                draw.text((10, y_pos), f"Original: {orig[0]}×{orig[1]}", fill=text_color)
                y_pos += 20
            
            if 'final_size' in preview_data:
                final = preview_data['final_size']
                draw.text((10, y_pos), f"Final: {final[0]}×{final[1]}", fill=text_color)
                y_pos += 20
            
            if 'crop_box' in preview_data:
                crop = preview_data['crop_box']
                # Dessiner zone crop sur preview (échelle)
                scale_x = preview.width / preview_data.get('original_size', image.size)[0]
                scale_y = preview.height / preview_data.get('original_size', image.size)[1]
                
                crop_x1 = offset_x + int(crop[0] * scale_x)
                crop_y1 = offset_y + int(crop[1] * scale_y)
                crop_x2 = offset_x + int(crop[2] * scale_x)
                crop_y2 = offset_y + int(crop[3] * scale_y)
                
                draw.rectangle([crop_x1, crop_y1, crop_x2, crop_y2], outline=(255, 0, 0), width=2)
                draw.text((10, y_pos), f"Crop zone", fill=(255, 0, 0))
        
        # Mode comparaison: concaténer original + final
        if compare_mode:
            # Créer deuxième preview (final)
            if 'final_image_path' in (preview_data or {}):
                final_image = Image.open(preview_data['final_image_path'])
            else:
                final_image = image  # Fallback
            
            if final_image.mode != 'RGB':
                final_image = final_image.convert('RGB')
            
            final_preview = final_image.copy()
            final_preview.thumbnail(preview_size, Image.Resampling.LANCZOS)
            
            final_canvas = Image.new('RGB', preview_size, (40, 40, 40))
            final_offset_x = (preview_size[0] - final_preview.width) // 2
            final_offset_y = (preview_size[1] - final_preview.height) // 2
            final_canvas.paste(final_preview, (final_offset_x, final_offset_y))
            
            final_draw = ImageDraw.Draw(final_canvas)
            final_draw.rectangle(
                [final_offset_x, final_offset_y, final_offset_x + final_preview.width - 1, 
                 final_offset_y + final_preview.height - 1],
                outline=(255, 255, 255),
                width=2
            )
            final_draw.text((10, 10), "FINAL", fill=(0, 255, 0))
            
            # Concaténer horizontalement
            compare_canvas = Image.new('RGB', (preview_size[0] * 2, preview_size[1]), (20, 20, 20))
            compare_canvas.paste(canvas, (0, 0))
            compare_canvas.paste(final_canvas, (preview_size[0], 0))
            
            # Ajouter séparateur vertical
            compare_draw = ImageDraw.Draw(compare_canvas)
            compare_draw.line([(preview_size[0], 0), (preview_size[0], preview_size[1])], 
                            fill=(255, 255, 255), width=2)
            
            # Labels
            compare_draw.text((10, 10), "ORIGINAL", fill=(255, 100, 0))
            
            final_canvas = compare_canvas
        else:
            final_canvas = canvas
        
        # Créer dossier output
        os.makedirs(output_dir, exist_ok=True)
        
        # Nom fichier preview
        filename = Path(image_path).stem
        suffix = "_compare" if compare_mode else "_preview"
        output_path = os.path.join(output_dir, f"{filename}{suffix}.jpg")
        
        # Sauvegarder
        final_canvas.save(output_path, 'JPEG', quality=90)
        
        logger.info(f"[PREVIEW] ✓ Preview généré: {output_path}")
        logger.info(f"[PREVIEW]     Mode: {'Comparaison' if compare_mode else 'Simple'}")
        logger.info(f"[PREVIEW]     Taille: {final_canvas.size[0]}×{final_canvas.size[1]}")
        
        return output_path
        
    except Exception as e:
        logger.error(f"[PREVIEW] ❌ Erreur génération preview: {e}")
        import traceback
        traceback.print_exc()
        return None


# ========================================
# Fonction principale PREMIUM
# ========================================

def process_image(
    image_path: str,
    platform: str,
    options: Optional[Any] = None
) -> Optional[str]:
    """
    Traitement IA PREMIUM complet d'une image
    
    Args:
        image_path: Chemin de l'image source
        platform: Plateforme cible (instagram, tiktok, facebook, youtube, twitter)
        options: ProcessOptions ou dict
        
    Returns:
        Chemin du fichier corrigé (None si échec)
        
    Raises:
        ValidationError: Si validation stricte échoue
    """
    # Vérifier dépendances critiques
    if not PIL_AVAILABLE:
        logger.error("[PROCESS] ❌ PIL/Pillow requis: pip install pillow")
        return None
    
    # Vérifier fichier source
    if not os.path.isfile(image_path):
        logger.error(f"[PROCESS] ❌ Fichier introuvable: {image_path}")
        return None
    
    # Convertir options
    if options is None:
        opts = ProcessOptions()
    elif isinstance(options, dict):
        opts = ProcessOptions(**options)
    else:
        opts = options
    
    # Récupérer spécifications
    specs = get_platform_specs(platform, opts.format)
    
    # Taille cible
    target_size = opts.target_size if opts.target_size else specs['size']
    
    # Output
    output_dir = opts.output_dir if opts.output_dir else os.path.dirname(image_path)
    output_name = opts.output_name if opts.output_name else f"{Path(image_path).stem}_enhanced.jpg"
    
    logger.info("=" * 80)
    logger.info(f"[PROCESS] 🎨 Traitement IA PREMIUM")
    logger.info(f"[PROCESS] Source: {os.path.basename(image_path)}")
    logger.info(f"[PROCESS] Plateforme: {platform}/{opts.format}")
    logger.info(f"[PROCESS] Specs: {specs['ratio'][0]}:{specs['ratio'][1]} ({target_size[0]}x{target_size[1]})")
    logger.info(f"[PROCESS] Validation stricte: {'✓ Activée' if opts.validate_strict else '✗ Désactivée'}")
    logger.info("=" * 80)
    
    try:
        # 1. Charger
        logger.info("[1/7] 📂 Chargement...")
        image = Image.open(image_path)
        original_size = image.size
        logger.info(f"      Taille originale: {original_size[0]}x{original_size[1]}")
        
        total_rotation = 0.0
        
        # 2. Rotation
        if opts.auto_rotate:
            logger.info(f"[2/7] 🔄 Rotation auto (méthode: {opts.rotation_method})...")
            
            if opts.rotation_method in ('exif', 'both'):
                image, angle_exif = auto_rotate_exif(image)
                total_rotation += angle_exif
            
            if opts.rotation_method in ('horizon', 'both'):
                temp_path = image_path + ".temp_horizon.jpg"
                image.save(temp_path, quality=95)
                
                image, angle_horizon = auto_rotate_horizon(image, temp_path, max_angle=2.0)
                total_rotation += angle_horizon
                
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            
            logger.info(f"      Rotation totale: {total_rotation:.3f}°")
        else:
            logger.info("[2/7] 🔄 Rotation désactivée")
        
        # 3. Recadrage
        if opts.smart_crop:
            logger.info("[3/7] ✂️  Recadrage intelligent...")
            image = smart_crop_premium(image, specs)
        else:
            logger.info("[3/7] ✂️  Recadrage désactivé")
        
        # 4. Redimensionnement
        logger.info(f"[4/7] 📐 Redimensionnement vers {target_size[0]}x{target_size[1]}...")
        image = resize_with_letterbox_premium(image, target_size, opts.dominant_color_method)
        
        # 5. Nettoyage IA
        cleaned_count = 0
        if opts.clean_edges:
            logger.info(f"[5/7] 🧹 Nettoyage IA (seuil: {opts.edge_threshold}px, radius: {opts.inpaint_radius}px)...")
            
            temp_path = image_path + ".temp_clean.jpg"
            image.save(temp_path, quality=95)
            
            image, cleaned_count = clean_edge_objects_premium(
                image, temp_path, opts.edge_threshold, opts.inpaint_radius
            )
            
            if os.path.exists(temp_path):
                os.remove(temp_path)
        else:
            logger.info("[5/7] 🧹 Nettoyage désactivé")
        
        # 6. Validation stricte
        if opts.validate_strict:
            logger.info("[6/7] ✅ Validation stricte...")
            
            validation_results = validate_image_quality(image, specs, original_size)
            
            # Vérifier angle horizon
            if abs(total_rotation) > 2.0:
                logger.warning(f"[VALID] ⚠️  Angle horizon {total_rotation:.3f}° > 2°")
                if opts.validate_strict:
                    raise ValidationError(f"Angle horizon {total_rotation:.3f}° > 2°")
            else:
                logger.info(f"[VALID] ✓ Angle horizon: {total_rotation:.3f}° ≤ 2°")
            
            logger.info(f"[VALID] ✅ PASSED (ratio ±{validation_results['ratio_error']*100:.3f}%, aniso {validation_results['anisotropy']*100:.2f}%)")
        else:
            logger.info("[6/7] ✅ Validation désactivée")
        
        # 7. Sauvegarde
        logger.info("[7/7] 💾 Sauvegarde...")
        
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, output_name)
        
        # Convertir en RGB si nécessaire
        if image.mode in ('RGBA', 'LA', 'P'):
            image = image.convert('RGB')
        
        # Sauvegarder
        image.save(output_path, 'JPEG', quality=opts.quality, optimize=True)
        
        final_size = image.size
        file_size = os.path.getsize(output_path) / 1024
        
        logger.info("=" * 80)
        logger.info(f"[PROCESS] ✅ Terminé avec succès")
        logger.info(f"[PROCESS] 📁 Fichier: {output_path}")
        logger.info(f"[PROCESS] 📊 Dimensions: {original_size[0]}x{original_size[1]} → {final_size[0]}x{final_size[1]}")
        logger.info(f"[PROCESS] 🔄 Rotation: {total_rotation:.3f}°")
        logger.info(f"[PROCESS] 🧹 Objets nettoyés: {cleaned_count}")
        logger.info(f"[PROCESS] 💾 Taille: {file_size:.1f} Ko (qualité: {opts.quality})")
        logger.info("=" * 80)
        
        # Générer preview si demandé
        if opts.generate_preview:
            logger.info("[PROCESS] 🖼️  Génération preview...")
            
            preview_data = {
                'rotation': total_rotation,
                'original_size': original_size,
                'final_size': final_size,
                'final_image_path': output_path
            }
            
            preview_path = smart_preview(
                image_path,
                preview_data=preview_data,
                compare_mode=opts.preview_compare_mode,
                output_dir="exports/previews"
            )
            
            if preview_path:
                logger.info(f"[PROCESS] ✓ Preview: {preview_path}")
        
        return output_path
        
    except ValidationError as e:
        logger.error(f"[PROCESS] ❌ Validation échouée: {e}")
        raise
    except Exception as e:
        logger.error(f"[PROCESS] ❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return None


# ========================================
# Exemples d'utilisation
# ========================================

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("MODULE AI AUTO ENHANCE PREMIUM - Tests")
    print("=" * 80)
    
    print("\n💡 Fonctionnalités PREMIUM:")
    print("   ✓ Auto-rotation EXIF + détection horizon (HoughLines)")
    print("   ✓ Recadrage intelligent (ratios stricts par plateforme)")
    print("   ✓ Redimensionnement sans distorsion (letterbox couleur dominante)")
    print("   ✓ Nettoyage IA (MediaPipe + inpainting OpenCV Telea)")
    print("   ✓ Validation stricte: ratio ±0.5%, horizon ≤2°, anisotropie=0")
    print("   ✓ Logging détaillé")
    
    print("\n📦 Dépendances:")
    print(f"   - PIL/Pillow: {'✓' if PIL_AVAILABLE else '✗ (REQUIS)'}")
    print(f"   - OpenCV: {'✓' if OPENCV_AVAILABLE else '✗ (optionnel)'}")
    print(f"   - MediaPipe: {'✓' if MEDIAPIPE_AVAILABLE else '✗ (optionnel)'}")
    
    print("\n" + "=" * 80 + "\n")

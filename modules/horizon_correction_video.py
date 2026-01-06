"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MODULE: CORRECTION AUTOMATIQUE D'HORIZON POUR VIDÉOS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Description:
    Corrige automatiquement l'inclinaison de l'horizon dans les vidéos.
    Utilise la détection existante de core.ai_auto_enhance et l'adapte aux vidéos.

Fonctionnalités:
    - Détection angle d'inclinaison sur échantillons de frames
    - Correction progressive frame par frame
    - Recadrage intelligent post-rotation (évite bandes noires)
    - Seuil minimum: 0.8° (en dessous = pas de correction)
    - Limite maximum: 5.0° (au-dessus = pas de correction, probable erreur)

Mode: MODE SUPÉRIEUR UNIQUEMENT
Intégration: Pipeline optimiser_videos() dans script.py

Auteur: GitHub Copilot + UNIVERSAL System
Date: 2025-11-23
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import cv2
import numpy as np
import tempfile
import os
from typing import Optional, Tuple, Dict
from pathlib import Path


# ════════════════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════════════════

CONFIG = {
    "min_angle_threshold": 0.8,      # Angle minimum pour déclencher correction (degrés)
    "max_angle_threshold": 5.0,      # Angle maximum accepté (au-delà = probable erreur)
    "sample_frames": 5,              # Nombre de frames à échantillonner pour détection
    "crop_margin": 0.02,             # Marge de recadrage (2% par défaut)
    "enable_logging": True,          # Activer logs détaillés
}


# ════════════════════════════════════════════════════════════════════════════════════════
# FONCTIONS DE DÉTECTION
# ════════════════════════════════════════════════════════════════════════════════════════

def detect_horizon_angle_from_frame(frame_array: np.ndarray) -> Optional[float]:
    """
    Détecte l'angle d'inclinaison de l'horizon sur une frame.
    Réutilise la logique de core.ai_auto_enhance.detect_horizon_angle_premium
    
    Args:
        frame_array: Frame numpy (BGR ou RGB)
        
    Returns:
        Angle en degrés (positif = rotation horaire nécessaire), ou None si échec
    """
    try:
        # Convertir en niveaux de gris
        if len(frame_array.shape) == 3:
            gray = cv2.cvtColor(frame_array, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame_array
        
        # Détection de contours avec Canny
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        
        # Détection de lignes avec Hough Transform
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)
        
        if lines is None or len(lines) == 0:
            return None
        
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
            return None
        
        # Angle médian (plus robuste que la moyenne)
        median_angle = float(np.median(horizontal_angles))
        
        return median_angle
        
    except Exception as e:
        if CONFIG["enable_logging"]:
            print(f"[HORIZON] Erreur détection frame: {e}")
        return None


def detect_horizon_angle_from_video(video_path: str) -> Optional[float]:
    """
    Détecte l'angle d'inclinaison moyen de l'horizon dans une vidéo.
    Échantillonne plusieurs frames pour robustesse.
    
    Args:
        video_path: Chemin vers la vidéo
        
    Returns:
        Angle moyen en degrés, ou None si échec
    """
    try:
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            if CONFIG["enable_logging"]:
                print(f"[HORIZON] Impossible d'ouvrir la vidéo: {video_path}")
            return None
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if total_frames < CONFIG["sample_frames"]:
            sample_frames = total_frames
        else:
            sample_frames = CONFIG["sample_frames"]
        
        # Calculer indices des frames à échantillonner (réparties uniformément)
        frame_indices = np.linspace(0, total_frames - 1, sample_frames, dtype=int)
        
        detected_angles = []
        
        for frame_idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            
            if not ret:
                continue
            
            angle = detect_horizon_angle_from_frame(frame)
            
            if angle is not None:
                detected_angles.append(angle)
        
        cap.release()
        
        if not detected_angles:
            if CONFIG["enable_logging"]:
                print(f"[HORIZON] Aucune ligne horizontale détectée")
            return None
        
        # Angle médian pour robustesse (évite les outliers)
        median_angle = float(np.median(detected_angles))
        
        if CONFIG["enable_logging"]:
            print(f"[HORIZON] Angles détectés sur {len(detected_angles)} frames: {[f'{a:.2f}°' for a in detected_angles]}")
            print(f"[HORIZON] Angle médian: {median_angle:.3f}°")
        
        return median_angle
        
    except Exception as e:
        if CONFIG["enable_logging"]:
            print(f"[HORIZON] Erreur détection vidéo: {e}")
        return None


# ════════════════════════════════════════════════════════════════════════════════════════
# FONCTIONS DE CORRECTION
# ════════════════════════════════════════════════════════════════════════════════════════

def calculate_crop_box(width: int, height: int, angle_deg: float, margin: float = 0.02) -> Tuple[int, int, int, int]:
    """
    Calcule le rectangle de recadrage pour éviter les bandes noires après rotation.
    
    Args:
        width: Largeur de la frame
        height: Hauteur de la frame
        angle_deg: Angle de rotation (degrés)
        margin: Marge supplémentaire (fraction de la dimension)
        
    Returns:
        Tuple (x1, y1, x2, y2) pour recadrage
    """
    # Convertir angle en radians
    angle_rad = np.radians(abs(angle_deg))
    
    # Calculer la perte due à la rotation (formule géométrique)
    # Pour un rectangle, la zone perdue dépend de sin et cos de l'angle
    sin_a = np.sin(angle_rad)
    cos_a = np.cos(angle_rad)
    
    # Nouvelle dimension après rotation (formule exacte)
    new_width = width * cos_a + height * sin_a
    new_height = width * sin_a + height * cos_a
    
    # Calculer dimensions du rectangle inscrit (zone sans bandes noires)
    inscribed_width = (width * height) / (height * cos_a + width * sin_a)
    inscribed_height = (width * height) / (width * cos_a + height * sin_a)
    
    # Appliquer marge de sécurité
    inscribed_width *= (1 - margin)
    inscribed_height *= (1 - margin)
    
    # Calculer coordonnées de recadrage (centré)
    x1 = int((new_width - inscribed_width) / 2)
    y1 = int((new_height - inscribed_height) / 2)
    x2 = int(x1 + inscribed_width)
    y2 = int(y1 + inscribed_height)
    
    return (x1, y1, x2, y2)


def rotate_frame_with_crop(frame: np.ndarray, angle_deg: float, crop_box: Optional[Tuple[int, int, int, int]] = None) -> np.ndarray:
    """
    Applique rotation et recadrage à une frame.
    
    Args:
        frame: Frame numpy (BGR)
        angle_deg: Angle de rotation (degrés, positif = horaire)
        crop_box: Rectangle de recadrage (x1, y1, x2, y2), ou None pour calcul auto
        
    Returns:
        Frame corrigée
    """
    height, width = frame.shape[:2]
    
    # Matrice de rotation (centre de l'image)
    center = (width // 2, height // 2)
    rotation_matrix = cv2.getRotationMatrix2D(center, -angle_deg, 1.0)  # OpenCV utilise sens inverse
    
    # Calculer nouvelles dimensions après rotation
    cos_a = abs(rotation_matrix[0, 0])
    sin_a = abs(rotation_matrix[0, 1])
    new_width = int(height * sin_a + width * cos_a)
    new_height = int(height * cos_a + width * sin_a)
    
    # Ajuster translation pour centrer
    rotation_matrix[0, 2] += (new_width - width) / 2
    rotation_matrix[1, 2] += (new_height - height) / 2
    
    # Appliquer rotation
    rotated = cv2.warpAffine(frame, rotation_matrix, (new_width, new_height), 
                             flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, 
                             borderValue=(0, 0, 0))
    
    # Appliquer recadrage si fourni
    if crop_box is not None:
        x1, y1, x2, y2 = crop_box
        # Vérifier limites
        x1 = max(0, min(x1, new_width))
        y1 = max(0, min(y1, new_height))
        x2 = max(0, min(x2, new_width))
        y2 = max(0, min(y2, new_height))
        
        cropped = rotated[y1:y2, x1:x2]
        return cropped
    
    return rotated


# ════════════════════════════════════════════════════════════════════════════════════════
# FONCTION PRINCIPALE - API PUBLIQUE
# ════════════════════════════════════════════════════════════════════════════════════════

def correct_video_horizon(video_path: str, output_path: Optional[str] = None, 
                         force_angle: Optional[float] = None) -> Dict:
    """
    Corrige automatiquement l'inclinaison de l'horizon dans une vidéo.
    
    Args:
        video_path: Chemin vers la vidéo source
        output_path: Chemin vers la vidéo de sortie (None = auto-généré)
        force_angle: Forcer un angle spécifique (None = détection auto)
        
    Returns:
        Dict avec:
            - success: bool (True si correction appliquée)
            - angle_detected: float (angle détecté en degrés)
            - angle_applied: float (angle réellement appliqué)
            - output_path: str (chemin vidéo corrigée)
            - message: str (message descriptif)
    """
    result = {
        "success": False,
        "angle_detected": 0.0,
        "angle_applied": 0.0,
        "output_path": None,
        "message": ""
    }
    
    try:
        # Vérifier existence fichier
        if not os.path.exists(video_path):
            result["message"] = f"Vidéo non trouvée: {video_path}"
            if CONFIG["enable_logging"]:
                print(f"[HORIZON] ✗ {result['message']}")
            return result
        
        if CONFIG["enable_logging"]:
            print(f"[HORIZON] Analyse vidéo: {os.path.basename(video_path)}")
        
        # ÉTAPE 1: Détection angle
        if force_angle is not None:
            angle = force_angle
            if CONFIG["enable_logging"]:
                print(f"[HORIZON] Angle forcé: {angle:.3f}°")
        else:
            angle = detect_horizon_angle_from_video(video_path)
            
            if angle is None:
                result["message"] = "Aucune ligne d'horizon détectée"
                if CONFIG["enable_logging"]:
                    print(f"[HORIZON] ✗ {result['message']}")
                return result
        
        result["angle_detected"] = angle
        
        # ÉTAPE 2: Vérifier seuils
        if abs(angle) < CONFIG["min_angle_threshold"]:
            result["message"] = f"Angle {angle:.3f}° trop faible (< {CONFIG['min_angle_threshold']}°), pas de correction nécessaire"
            if CONFIG["enable_logging"]:
                print(f"[HORIZON] ✓ {result['message']}")
            result["success"] = True  # Pas d'erreur, juste pas nécessaire
            return result
        
        if abs(angle) > CONFIG["max_angle_threshold"]:
            result["message"] = f"Angle {angle:.3f}° trop élevé (> {CONFIG['max_angle_threshold']}°), probable erreur de détection"
            if CONFIG["enable_logging"]:
                print(f"[HORIZON] ⚠ {result['message']}")
            return result
        
        # ÉTAPE 3: Préparer sortie
        if output_path is None:
            base, ext = os.path.splitext(video_path)
            output_path = f"{base}_horizon_corrected{ext}"
        
        if CONFIG["enable_logging"]:
            print(f"[HORIZON] Correction de {angle:.3f}° en cours...")
        
        # ÉTAPE 4: Traiter vidéo frame par frame
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            result["message"] = "Impossible d'ouvrir la vidéo"
            return result
        
        # Propriétés vidéo
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        
        # Calculer crop box une seule fois
        crop_box = calculate_crop_box(width, height, angle, CONFIG["crop_margin"])
        x1, y1, x2, y2 = crop_box
        cropped_width = x2 - x1
        cropped_height = y2 - y1
        
        if CONFIG["enable_logging"]:
            print(f"[HORIZON] Dimensions originales: {width}x{height}")
            print(f"[HORIZON] Dimensions après correction: {cropped_width}x{cropped_height}")
            print(f"[HORIZON] Perte de recadrage: {((1 - (cropped_width * cropped_height) / (width * height)) * 100):.1f}%")
        
        # Créer writer pour vidéo de sortie
        out = cv2.VideoWriter(output_path, fourcc, fps, (cropped_width, cropped_height))
        
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Appliquer rotation + crop
            corrected_frame = rotate_frame_with_crop(frame, angle, crop_box)
            
            # Écrire frame
            out.write(corrected_frame)
            
            frame_count += 1
            
            # Afficher progression
            if CONFIG["enable_logging"] and frame_count % 30 == 0:
                progress = (frame_count / total_frames) * 100
                print(f"[HORIZON] Progression: {progress:.1f}% ({frame_count}/{total_frames} frames)", end='\r')
        
        # Nettoyage
        cap.release()
        out.release()
        
        if CONFIG["enable_logging"]:
            print(f"\n[HORIZON] ✓ Correction terminée: {frame_count} frames traitées")
            print(f"[HORIZON] ✓ Vidéo corrigée: {output_path}")
        
        result["success"] = True
        result["angle_applied"] = angle
        result["output_path"] = output_path
        result["message"] = f"Horizon corrigé de {angle:.3f}° avec succès"
        
        return result
        
    except Exception as e:
        result["message"] = f"Erreur lors de la correction: {e}"
        if CONFIG["enable_logging"]:
            print(f"[HORIZON] ✗ {result['message']}")
        return result


# ════════════════════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES
# ════════════════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("TEST MODULE HORIZON CORRECTION VIDEO")
    print("=" * 80)
    
    # Test 1: Créer vidéo de test avec horizon incliné
    print("\n[Test 1] Création vidéo de test avec horizon incliné...")
    
    try:
        import tempfile
        from PIL import Image, ImageDraw
        
        # Créer quelques frames avec ligne d'horizon inclinée
        test_frames = []
        width, height = 640, 480
        
        for i in range(30):  # 30 frames = 1 seconde à 30 fps
            img = Image.new('RGB', (width, height), color=(135, 206, 235))  # Ciel bleu
            draw = ImageDraw.Draw(img)
            
            # Dessiner horizon incliné de 3° (pour test visible)
            angle_rad = np.radians(3)
            y_left = height // 2 - int((width // 2) * np.tan(angle_rad))
            y_right = height // 2 + int((width // 2) * np.tan(angle_rad))
            
            draw.line([(0, y_left), (width, y_right)], fill=(34, 139, 34), width=3)
            
            # Ajouter "sol" vert en dessous
            draw.rectangle([0, max(y_left, y_right), width, height], fill=(34, 139, 34))
            
            # Convertir PIL -> numpy
            frame_np = np.array(img)
            frame_bgr = cv2.cvtColor(frame_np, cv2.COLOR_RGB2BGR)
            test_frames.append(frame_bgr)
        
        # Sauvegarder vidéo de test
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
            test_video_path = tmp.name
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(test_video_path, fourcc, 30.0, (width, height))
        
        for frame in test_frames:
            out.write(frame)
        
        out.release()
        
        print(f"✓ Vidéo de test créée: {test_video_path}")
        
        # Test 2: Détecter angle
        print("\n[Test 2] Détection angle d'horizon...")
        angle = detect_horizon_angle_from_video(test_video_path)
        
        if angle is not None:
            print(f"✓ Angle détecté: {angle:.3f}° (attendu: ~3°)")
        else:
            print("✗ Échec détection")
        
        # Test 3: Corriger vidéo
        print("\n[Test 3] Correction vidéo...")
        result = correct_video_horizon(test_video_path)
        
        if result["success"]:
            print(f"✓ {result['message']}")
            print(f"  Angle détecté: {result['angle_detected']:.3f}°")
            print(f"  Angle appliqué: {result['angle_applied']:.3f}°")
            print(f"  Fichier sortie: {result['output_path']}")
        else:
            print(f"✗ {result['message']}")
        
        # Nettoyage
        if os.path.exists(test_video_path):
            os.remove(test_video_path)
        if result["output_path"] and os.path.exists(result["output_path"]):
            os.remove(result["output_path"])
        
        print("\n✓ Tests terminés")
        
    except Exception as e:
        print(f"✗ Erreur tests: {e}")
        import traceback
        traceback.print_exc()

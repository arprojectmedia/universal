"""
Module de filtrage qualité automatique des images.

Analyse la netteté (variance Laplacien) et la texture (entropie) pour identifier
et rejeter automatiquement les images floues ou vides.

Fonctionnalités:
- Détection flou via variance du Laplacien OpenCV
- Calcul entropie pour détecter images vides/sans intérêt
- Rejet automatique vers exports/rejects/
- Logging CSV détaillé (exports/log_quality.csv)
- Feedback IA adaptatif : Ajustement automatique seuil blur (-10% après 3 rejets)
- Création automatique des dossiers

Auteur: AR-Project
Version: 1.1.0
Date: 2025-11-07
"""

import os
import csv
import shutil
import logging
from pathlib import Path
from datetime import datetime
from typing import Tuple, Optional

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# Gestion dépendances
try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("[QUALITY] OpenCV non disponible - Installer: pip install opencv-python")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.warning("[QUALITY] PIL/Pillow non disponible - Installer: pip install pillow")

# Constantes
BLUR_THRESHOLD_SHARP = 150.0    # >150 = net
BLUR_THRESHOLD_LIMIT = 100.0    # 100-150 = limite, <100 = flou
ENTROPY_THRESHOLD = 3.0         # <3 bits/pixel = vide/sans intérêt

REJECT_DIR = "exports/rejects"
LOG_FILE = "exports/log_quality.csv"
LOG_HEADERS = ['timestamp', 'filename', 'blur_score', 'entropy', 'status', 'reason']

# Système de feedback IA adaptatif
_consecutive_blur_rejects = 0  # Compteur rejets flou consécutifs
_blur_threshold_adjusted = BLUR_THRESHOLD_LIMIT  # Seuil dynamique


def ensure_directories() -> None:
    """
    Crée les dossiers nécessaires s'ils n'existent pas.
    
    Dossiers créés:
    - exports/rejects/ : Images rejetées
    - exports/ : Dossier parent pour le log
    """
    try:
        Path(REJECT_DIR).mkdir(parents=True, exist_ok=True)
        Path("exports").mkdir(parents=True, exist_ok=True)
        logger.debug(f"[QUALITY] ✓ Dossiers vérifiés: {REJECT_DIR}")
    except Exception as e:
        logger.error(f"[QUALITY] ❌ Erreur création dossiers: {e}")
        raise


def ensure_log_file() -> None:
    """
    Crée le fichier CSV de log s'il n'existe pas.
    
    Fichier: exports/log_quality.csv
    Headers: timestamp, filename, blur_score, entropy, status, reason
    """
    try:
        # Créer dossier parent si nécessaire
        log_path = Path(LOG_FILE)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        if not log_path.exists():
            with open(LOG_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=LOG_HEADERS)
                writer.writeheader()
            logger.info(f"[QUALITY] ✓ Fichier log créé: {LOG_FILE}")
        else:
            logger.debug(f"[QUALITY] ✓ Fichier log existe: {LOG_FILE}")
    except Exception as e:
        logger.error(f"[QUALITY] ❌ Erreur création log CSV: {e}")
        raise


def log_quality_result(
    filename: str,
    blur_score: float,
    entropy: float,
    status: str,
    reason: str
) -> None:
    """
    Enregistre le résultat de l'analyse qualité dans le CSV.
    
    Args:
        filename: Nom du fichier analysé
        blur_score: Score de netteté (variance Laplacien)
        entropy: Score d'entropie (bits/pixel)
        status: Statut (ACCEPTED / REJECTED)
        reason: Raison du rejet ou "OK"
    
    Example:
        >>> log_quality_result('photo.jpg', 45.3, 2.1, 'REJECTED', 'Flou (45.3 < 100)')
    """
    try:
        ensure_log_file()
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        with open(LOG_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=LOG_HEADERS)
            writer.writerow({
                'timestamp': timestamp,
                'filename': filename,
                'blur_score': f"{blur_score:.2f}",
                'entropy': f"{entropy:.2f}",
                'status': status,
                'reason': reason
            })
        
        logger.debug(f"[QUALITY] ✓ Log enregistré: {filename} - {status}")
        
    except Exception as e:
        logger.error(f"[QUALITY] ❌ Erreur log CSV: {e}")


def calculate_blur_score(image_path: str) -> Optional[float]:
    """
    Calcule le score de netteté via variance du Laplacien.
    
    Méthode:
    1. Convertir en niveaux de gris
    2. Appliquer filtre Laplacien (détection contours)
    3. Calculer variance
    
    Interprétation:
    - >150 : Image nette
    - 100-150 : Limite acceptable
    - <100 : Image floue
    
    Args:
        image_path: Chemin vers l'image
    
    Returns:
        Score de netteté (float) ou None si erreur
    
    Example:
        >>> score = calculate_blur_score('photo.jpg')
        >>> if score and score > 150:
        ...     print("Image nette")
    """
    if not CV2_AVAILABLE:
        logger.warning("[QUALITY] OpenCV requis pour calcul netteté")
        return None
    
    try:
        # Charger image en niveaux de gris
        image = cv2.imread(image_path)
        if image is None:
            logger.error(f"[QUALITY] ❌ Impossible de charger: {image_path}")
            return None
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculer variance du Laplacien
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        variance = laplacian.var()
        
        logger.debug(f"[QUALITY] Blur score: {variance:.2f}")
        return float(variance)
        
    except Exception as e:
        logger.error(f"[QUALITY] ❌ Erreur calcul netteté: {e}")
        return None


def calculate_entropy(image_path: str) -> Optional[float]:
    """
    Calcule l'entropie de l'image (mesure de texture/complexité).
    
    Méthode:
    1. Convertir en niveaux de gris
    2. Calculer histogramme des intensités
    3. Calculer entropie de Shannon: -Σ(p * log2(p))
    
    Interprétation:
    - <3 bits/pixel : Image vide, uniforme, sans intérêt
    - 3-6 bits/pixel : Texture moyenne
    - >6 bits/pixel : Image complexe, texturée
    
    Args:
        image_path: Chemin vers l'image
    
    Returns:
        Entropie en bits/pixel (float) ou None si erreur
    
    Example:
        >>> entropy = calculate_entropy('photo.jpg')
        >>> if entropy and entropy < 3:
        ...     print("Image vide ou sans intérêt")
    """
    if not PIL_AVAILABLE:
        logger.warning("[QUALITY] PIL/Pillow requis pour calcul entropie")
        return None
    
    try:
        # Charger image et convertir en grayscale
        image = Image.open(image_path).convert('L')
        
        # Calculer histogramme
        histogram = image.histogram()
        
        # Normaliser histogramme (probabilités)
        total_pixels = sum(histogram)
        probabilities = [h / total_pixels for h in histogram if h > 0]
        
        # Calculer entropie de Shannon: -Σ(p * log2(p))
        import math
        entropy = -sum(p * math.log2(p) for p in probabilities)
        
        logger.debug(f"[QUALITY] Entropie: {entropy:.2f} bits/pixel")
        return float(entropy)
        
    except Exception as e:
        logger.error(f"[QUALITY] ❌ Erreur calcul entropie: {e}")
        return None


def move_to_rejects(image_path: str, reason: str) -> bool:
    """
    Déplace une image vers le dossier de rejet.
    
    Args:
        image_path: Chemin source de l'image
        reason: Raison du rejet
    
    Returns:
        True si déplacement réussi, False sinon
    
    Example:
        >>> move_to_rejects('photo.jpg', 'Flou (45.3 < 100)')
    """
    try:
        ensure_directories()
        
        filename = Path(image_path).name
        reject_path = Path(REJECT_DIR) / filename
        
        # Gérer collision noms
        counter = 1
        while reject_path.exists():
            stem = Path(filename).stem
            ext = Path(filename).suffix
            reject_path = Path(REJECT_DIR) / f"{stem}_{counter}{ext}"
            counter += 1
        
        # Déplacer fichier
        shutil.move(str(image_path), str(reject_path))
        
        logger.info(f"[QUALITY] 🗑️  Rejeté: {filename} → {reject_path}")
        logger.info(f"[QUALITY]     Raison: {reason}")
        
        return True
        
    except Exception as e:
        logger.error(f"[QUALITY] ❌ Erreur déplacement vers rejects: {e}")
        return False


def auto_quality_filter(image_path: str) -> bool:
    """
    Filtre automatique de qualité d'image avec système de feedback IA adaptatif.
    
    Processus:
    1. Vérifier existence fichier
    2. Calculer netteté (variance Laplacien)
    3. Calculer entropie (texture)
    4. Évaluer qualité selon seuils (adaptatifs)
    5. Si rejet → déplacer vers exports/rejects/
    6. Logger résultat dans exports/log_quality.csv
    
    Système adaptatif:
    - Si 3+ images consécutives rejetées pour flou → abaisse seuil blur de 10%
    - Reset compteur si image acceptée
    
    Critères de rejet:
    - Netteté < 100 : Image floue (seuil adaptatif)
    - Entropie < 3 : Image vide/uniforme/sans intérêt
    
    Args:
        image_path: Chemin vers l'image à analyser
    
    Returns:
        True si image acceptée, False si rejetée
    
    Raises:
        FileNotFoundError: Si fichier inexistant
        ImportError: Si dépendances manquantes (OpenCV/PIL)
    
    Example:
        >>> if auto_quality_filter('photo.jpg'):
        ...     print("Image acceptée")
        ... else:
        ...     print("Image rejetée")
    
    Example output:
        [10:30:45] [INFO] [QUALITY] 🔍 Analyse qualité: photo.jpg
        [10:30:45] [INFO] [QUALITY]     📊 Netteté: 145.32 (limite)
        [10:30:45] [INFO] [QUALITY]     📊 Entropie: 5.67 bits/pixel
        [10:30:45] [INFO] [QUALITY]     ✅ Image acceptée
    """
    global _consecutive_blur_rejects, _blur_threshold_adjusted
    
    # Vérifier dépendances
    if not CV2_AVAILABLE:
        logger.error("[QUALITY] ❌ OpenCV requis: pip install opencv-python")
        raise ImportError("OpenCV (cv2) non disponible")
    
    if not PIL_AVAILABLE:
        logger.error("[QUALITY] ❌ PIL/Pillow requis: pip install pillow")
        raise ImportError("PIL/Pillow non disponible")
    
    # Vérifier existence fichier
    if not Path(image_path).exists():
        logger.error(f"[QUALITY] ❌ Fichier introuvable: {image_path}")
        raise FileNotFoundError(f"Image introuvable: {image_path}")
    
    filename = Path(image_path).name
    
    logger.info(f"[QUALITY] 🔍 Analyse qualité: {filename}")
    
    # Calculer netteté
    blur_score = calculate_blur_score(image_path)
    if blur_score is None:
        logger.error("[QUALITY] ❌ Impossible de calculer netteté")
        return False
    
    # Calculer entropie
    entropy = calculate_entropy(image_path)
    if entropy is None:
        logger.error("[QUALITY] ❌ Impossible de calculer entropie")
        return False
    
    # Afficher scores avec seuil dynamique
    if blur_score > BLUR_THRESHOLD_SHARP:
        blur_status = "(net)"
    elif blur_score > _blur_threshold_adjusted:
        blur_status = "(limite)"
    else:
        blur_status = "(flou)"
    
    logger.info(f"[QUALITY]     📊 Netteté: {blur_score:.2f} {blur_status}")
    logger.info(f"[QUALITY]     📊 Entropie: {entropy:.2f} bits/pixel")
    
    # Afficher seuil adaptatif si modifié
    if _blur_threshold_adjusted != BLUR_THRESHOLD_LIMIT:
        logger.info(f"[QUALITY]     🤖 Seuil adaptatif: {_blur_threshold_adjusted:.1f} (défaut: {BLUR_THRESHOLD_LIMIT})")
    
    # Évaluer qualité avec seuil dynamique
    is_blurry = blur_score < _blur_threshold_adjusted
    is_empty = entropy < ENTROPY_THRESHOLD
    
    # Déterminer statut et raison
    if is_blurry and is_empty:
        status = "REJECTED"
        reason = f"Flou ({blur_score:.1f} < {_blur_threshold_adjusted:.1f}) ET Vide ({entropy:.1f} < {ENTROPY_THRESHOLD})"
        
    elif is_blurry:
        status = "REJECTED"
        reason = f"Flou ({blur_score:.1f} < {_blur_threshold_adjusted:.1f})"
        
    elif is_empty:
        status = "REJECTED"
        reason = f"Vide/Sans intérêt ({entropy:.1f} < {ENTROPY_THRESHOLD})"
        
    else:
        status = "ACCEPTED"
        reason = "OK"
    
    # Logger résultat
    log_quality_result(filename, blur_score, entropy, status, reason)
    
    # Traiter selon statut
    if status == "REJECTED":
        logger.info(f"[QUALITY]     ❌ Image rejetée: {reason}")
        
        # Système de feedback adaptatif (seulement si rejet flou)
        if is_blurry:
            _consecutive_blur_rejects += 1
            logger.debug(f"[QUALITY]     📊 Rejets flou consécutifs: {_consecutive_blur_rejects}")
            
            # Si 3+ rejets consécutifs → abaisser seuil de 10%
            if _consecutive_blur_rejects >= 3:
                old_threshold = _blur_threshold_adjusted
                _blur_threshold_adjusted = round(_blur_threshold_adjusted * 0.9, 1)
                logger.warning(f"[QUALITY]     🤖 FEEDBACK IA: Seuil blur abaissé {old_threshold:.1f} → {_blur_threshold_adjusted:.1f} (-10%)")
                logger.warning(f"[QUALITY]     💡 Raison: {_consecutive_blur_rejects} rejets flou consécutifs")
                _consecutive_blur_rejects = 0  # Reset compteur
        
        # Déplacer vers rejects
        if move_to_rejects(image_path, reason):
            logger.info(f"[QUALITY]     ✓ Déplacé vers: {REJECT_DIR}/{filename}")
            return False
        else:
            logger.error(f"[QUALITY]     ❌ Échec déplacement")
            return False
    
    else:
        logger.info(f"[QUALITY]     ✅ Image acceptée")
        # Reset compteur si image acceptée
        if _consecutive_blur_rejects > 0:
            logger.debug(f"[QUALITY]     🔄 Reset compteur rejets consécutifs")
            _consecutive_blur_rejects = 0
        return True


# ============================================================================
# EXEMPLES D'UTILISATION
# ============================================================================

if __name__ == '__main__':
    """
    Exemples d'utilisation du module quality_filter.
    """
    
    print("\n" + "="*70)
    print("MODULE QUALITY FILTER - Exemples d'utilisation")
    print("="*70 + "\n")
    
    # Exemple 1: Filtre simple
    print("📋 EXEMPLE 1: Filtre qualité simple")
    print("-" * 70)
    
    try:
        # Créer image de test floue
        import numpy as np
        test_dir = Path("temp/quality_test")
        test_dir.mkdir(parents=True, exist_ok=True)
        
        # Image floue (faible netteté)
        blurry_img = np.random.randint(100, 120, (100, 100, 3), dtype=np.uint8)
        cv2.imwrite(str(test_dir / "blurry.jpg"), blurry_img)
        
        # Image nette (haute netteté)
        sharp_img = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        cv2.imwrite(str(test_dir / "sharp.jpg"), sharp_img)
        
        # Tester filtre
        print("\n1️⃣  Test image floue:")
        result1 = auto_quality_filter(str(test_dir / "blurry.jpg"))
        print(f"   Résultat: {'ACCEPTÉE' if result1 else 'REJETÉE'}")
        
        print("\n2️⃣  Test image nette:")
        result2 = auto_quality_filter(str(test_dir / "sharp.jpg"))
        print(f"   Résultat: {'ACCEPTÉE' if result2 else 'REJETÉE'}")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    # Exemple 2: Batch processing
    print("\n\n📋 EXEMPLE 2: Batch processing d'un dossier")
    print("-" * 70)
    
    try:
        photos_dir = Path("temp/quality_test")
        
        if photos_dir.exists():
            photos = list(photos_dir.glob("*.jpg"))
            
            print(f"\n📂 Analyse de {len(photos)} photos...\n")
            
            accepted = 0
            rejected = 0
            
            for photo in photos:
                if auto_quality_filter(str(photo)):
                    accepted += 1
                else:
                    rejected += 1
                print()  # Ligne vide entre images
            
            print(f"\n📊 RÉSULTATS:")
            print(f"   ✅ Acceptées: {accepted}")
            print(f"   ❌ Rejetées: {rejected}")
            print(f"   📁 Log: {LOG_FILE}")
            print(f"   🗑️  Rejects: {REJECT_DIR}")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    # Exemple 3: Vérifier log CSV
    print("\n\n📋 EXEMPLE 3: Contenu du log CSV")
    print("-" * 70)
    
    try:
        if Path(LOG_FILE).exists():
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                print(f"\n📄 {LOG_FILE}:\n")
                print(f"{'Timestamp':<20} {'Filename':<20} {'Blur':<10} {'Entropy':<10} {'Status':<10} {'Reason':<30}")
                print("-" * 100)
                
                for row in reader:
                    print(f"{row['timestamp']:<20} {row['filename']:<20} {row['blur_score']:<10} {row['entropy']:<10} {row['status']:<10} {row['reason']:<30}")
        
    except Exception as e:
        print(f"❌ Erreur lecture log: {e}")
    
    print("\n" + "="*70)
    print("✅ Exemples terminés")
    print("="*70 + "\n")
    
    # Instructions installation
    if not CV2_AVAILABLE:
        print("⚠️  OpenCV non disponible - Installer: pip install opencv-python")
    
    if not PIL_AVAILABLE:
        print("⚠️  PIL/Pillow non disponible - Installer: pip install pillow")
    
    if CV2_AVAILABLE and PIL_AVAILABLE:
        print("✅ Toutes les dépendances sont disponibles")

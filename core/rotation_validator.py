"""
Module de validation PREMIUM pour rotation d'images.
Utilise des algorithmes multi-couches pour prevenir les erreurs de rotation.

Auteur: Systeme de validation intelligente
Date: 2025-11-15
"""

import numpy as np
import cv2
from PIL import Image
from typing import Dict, Tuple, List, Optional
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Resultat de validation de rotation."""
    is_valid: bool
    confidence: float
    reasons: List[str]
    suggested_angle: int
    validation_score: float
    metrics: Dict[str, float]


class RotationValidator:
    """
    Validateur PREMIUM de rotation d'images.
    
    Combine plusieurs algorithmes de validation pour eviter les erreurs:
    1. Verification croisee des methodes de detection
    2. Analyse de coherence geometrique
    3. Validation par detection d'objets
    4. Test de plausibilite visuelle
    5. Verification statistique
    """
    
    def __init__(self, strict_mode: bool = False):
        """
        Initialise le validateur.
        
        Args:
            strict_mode: Si True, applique des criteres plus stricts
        """
        self.strict_mode = strict_mode
        self.min_confidence_strict = 0.75
        self.min_confidence_normal = 0.50
        
        # Charger les cascades OpenCV
        try:
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            self.eye_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_eye.xml'
            )
            self.profile_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_profileface.xml'
            )
        except Exception as e:
            print(f"[VALIDATOR] Erreur chargement cascades: {e}")
            self.face_cascade = None
    
    def validate_rotation(
        self, 
        img: Image.Image, 
        proposed_angle: int, 
        confidence: float,
        method: str
    ) -> ValidationResult:
        """
        Valide une rotation proposee avec algorithmes multi-couches.
        
        Args:
            img: Image PIL originale
            proposed_angle: Angle de rotation propose (0, 90, 180, 270)
            confidence: Confiance initiale de la detection
            method: Methode utilisee pour la detection
            
        Returns:
            ValidationResult avec decision finale
        """
        reasons = []
        validation_score = 0.0
        metrics = {}
        
        # Convertir en OpenCV
        img_array = np.array(img)
        if len(img_array.shape) == 2:
            img_cv = img_array
        else:
            img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        # === VALIDATION 1: Verification croisee des methodes ===
        cross_validation = self._cross_validate_methods(img_cv, proposed_angle, method)
        validation_score += cross_validation['score'] * 0.25
        metrics['cross_validation'] = cross_validation['score']
        reasons.extend(cross_validation['reasons'])
        
        # === VALIDATION 2: Coherence geometrique ===
        geometric_check = self._check_geometric_coherence(img_cv, proposed_angle)
        validation_score += geometric_check['score'] * 0.25
        metrics['geometric'] = geometric_check['score']
        reasons.extend(geometric_check['reasons'])
        
        # === VALIDATION 3: Detection d'objets et semantique ===
        semantic_check = self._check_semantic_validity(img_cv, proposed_angle, method)
        validation_score += semantic_check['score'] * 0.20
        metrics['semantic'] = semantic_check['score']
        reasons.extend(semantic_check['reasons'])
        
        # === VALIDATION 4: Plausibilite visuelle ===
        visual_check = self._check_visual_plausibility(img_cv, proposed_angle)
        validation_score += visual_check['score'] * 0.15
        metrics['visual'] = visual_check['score']
        reasons.extend(visual_check['reasons'])
        
        # === VALIDATION 5: Coherence statistique ===
        statistical_check = self._check_statistical_consistency(img_cv, proposed_angle)
        validation_score += statistical_check['score'] * 0.15
        metrics['statistical'] = statistical_check['score']
        reasons.extend(statistical_check['reasons'])
        
        # === DECISION FINALE ===
        min_confidence = self.min_confidence_strict if self.strict_mode else self.min_confidence_normal
        
        # Combiner confiance initiale et score de validation
        final_confidence = (confidence * 0.6 + validation_score * 0.4)
        
        # Criteres de validation
        is_valid = (
            final_confidence >= min_confidence and
            validation_score >= 0.5 and  # Au moins 50% des validations passent
            len([r for r in reasons if 'BLOQUE' in r]) == 0  # Aucun bloqueur
        )
        
        # Si angle = 0 (pas de rotation), toujours valide
        if proposed_angle == 0:
            is_valid = True
            reasons.append("✓ Orientation originale conservee")
        
        return ValidationResult(
            is_valid=is_valid,
            confidence=final_confidence,
            reasons=reasons,
            suggested_angle=proposed_angle if is_valid else 0,
            validation_score=validation_score,
            metrics=metrics
        )
    
    def _cross_validate_methods(
        self, 
        img_cv: np.ndarray, 
        angle: int,
        primary_method: str
    ) -> Dict:
        """
        Validation croisee: verifie que plusieurs methodes convergent.
        """
        score = 0.0
        reasons = []
        
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY) if len(img_cv.shape) == 3 else img_cv
        
        # Appliquer la rotation proposee
        if angle == 90:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
        elif angle == 180:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_180)
        elif angle == 270:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
        else:
            gray_rot = gray.copy()
        
        # TEST 1: Verifier horizon (haut clair, bas sombre)
        top_brightness = np.mean(gray_rot[:gray_rot.shape[0]//3, :])
        bottom_brightness = np.mean(gray_rot[2*gray_rot.shape[0]//3:, :])
        
        if top_brightness > bottom_brightness + 10:
            score += 0.3
            reasons.append("✓ Horizon coherent (ciel en haut)")
        elif abs(top_brightness - bottom_brightness) < 5:
            score += 0.1  # Image uniforme, neutre
        else:
            reasons.append("⚠ Horizon inverse (potentiel probleme)")
        
        # TEST 2: Verifier lignes horizontales
        edges = cv2.Canny(gray_rot, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=80, minLineLength=80, maxLineGap=10)
        
        horizontal_count = 0
        vertical_count = 0
        
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle_line = abs(np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi)
                if angle_line < 15 or angle_line > 165:
                    horizontal_count += 1
                elif 75 < angle_line < 105:
                    vertical_count += 1
            
            # Plus de lignes horizontales = orientation correcte probable
            if horizontal_count > vertical_count * 1.5:
                score += 0.3
                reasons.append(f"✓ Structures horizontales dominantes ({horizontal_count} vs {vertical_count})")
            elif horizontal_count < vertical_count * 0.5:
                reasons.append(f"⚠ Structures verticales dominantes (image peut-etre mal orientee)")
            else:
                score += 0.1
        
        # TEST 3: Coherence avec methode primaire
        if 'horizon' in primary_method and top_brightness > bottom_brightness:
            score += 0.2
            reasons.append("✓ Coherence methode horizon validee")
        elif 'structures' in primary_method and horizontal_count > 3:
            score += 0.2
            reasons.append("✓ Coherence methode structures validee")
        elif 'faces' in primary_method:
            # Verifier que visages sont bien orientes
            if self.face_cascade is not None:
                faces = self.face_cascade.detectMultiScale(
                    gray_rot, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                )
                if len(faces) > 0:
                    score += 0.2
                    reasons.append(f"✓ {len(faces)} visage(s) detecte(s) dans orientation proposee")
                else:
                    reasons.append("⚠ Aucun visage detecte apres rotation (verifier orientation)")
        
        return {'score': min(1.0, score), 'reasons': reasons}
    
    def _check_geometric_coherence(self, img_cv: np.ndarray, angle: int) -> Dict:
        """
        Verifie la coherence geometrique de l'orientation.
        """
        score = 0.0
        reasons = []
        
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY) if len(img_cv.shape) == 3 else img_cv
        
        if angle == 90:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
        elif angle == 180:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_180)
        elif angle == 270:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
        else:
            gray_rot = gray.copy()
        
        h, w = gray_rot.shape
        
        # TEST 1: Ratio d'aspect (paysages = large, portraits = haut)
        aspect_ratio = w / h
        
        if angle in [90, 270]:  # Rotation de 90 degres change ratio
            if aspect_ratio > 1.3:  # Devient paysage
                score += 0.4
                reasons.append(f"✓ Ratio paysage apres rotation ({aspect_ratio:.2f})")
            elif aspect_ratio < 0.7:  # Devient portrait
                score += 0.4
                reasons.append(f"✓ Ratio portrait apres rotation ({aspect_ratio:.2f})")
            else:
                score += 0.2
        else:
            score += 0.3  # Pas de changement ratio majeur
        
        # TEST 2: Distribution de la luminosite (gradient naturel)
        # Image correcte: souvent plus clair en haut (ciel)
        vertical_gradient = []
        for i in range(10):
            row_start = i * h // 10
            row_end = (i + 1) * h // 10
            row_brightness = np.mean(gray_rot[row_start:row_end, :])
            vertical_gradient.append(row_brightness)
        
        # Calculer tendance (regression lineaire simple)
        x = np.arange(10)
        y = np.array(vertical_gradient)
        
        if len(y) > 0:
            slope = np.polyfit(x, y, 1)[0]
            
            # Slope negative = plus clair en haut (naturel pour paysages)
            if slope < -5:
                score += 0.3
                reasons.append("✓ Gradient lumineux naturel (clair en haut)")
            elif abs(slope) < 3:
                score += 0.15  # Uniform, neutre
            else:
                reasons.append("⚠ Gradient lumineux inverse")
        
        # TEST 3: Symetrie (images bien orientees sont souvent equilibrees)
        left_half = gray_rot[:, :w//2]
        right_half = gray_rot[:, w//2:]
        
        left_mean = np.mean(left_half)
        right_mean = np.mean(right_half)
        symmetry = 1.0 - abs(left_mean - right_mean) / 255.0
        
        if symmetry > 0.85:
            score += 0.3
            reasons.append(f"✓ Image equilibree (symetrie: {symmetry:.2f})")
        elif symmetry > 0.7:
            score += 0.15
        
        return {'score': min(1.0, score), 'reasons': reasons}
    
    def _check_semantic_validity(
        self, 
        img_cv: np.ndarray, 
        angle: int,
        method: str
    ) -> Dict:
        """
        Validation semantique: verifie que les objets sont bien orientes.
        """
        score = 0.0
        reasons = []
        
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY) if len(img_cv.shape) == 3 else img_cv
        
        if angle == 90:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
        elif angle == 180:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_180)
        elif angle == 270:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
        else:
            gray_rot = gray.copy()
        
        # TEST 1: Detection de visages (doivent etre droits)
        if self.face_cascade is not None and 'face' in method.lower():
            faces = self.face_cascade.detectMultiScale(
                gray_rot, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
            )
            
            if len(faces) > 0:
                # Verifier yeux pour confirmer orientation
                eyes_detected = 0
                for (x, y, w, h) in faces:
                    roi_gray = gray_rot[y:y+h, x:x+w]
                    eyes = self.eye_cascade.detectMultiScale(roi_gray)
                    if len(eyes) >= 2:  # Deux yeux minimum
                        eyes_detected += 1
                
                if eyes_detected >= len(faces) * 0.5:  # Au moins 50% des visages avec yeux
                    score += 0.6
                    reasons.append(f"✓ {eyes_detected} visage(s) avec yeux correctement orientes")
                else:
                    score += 0.2
                    reasons.append(f"⚠ Visages detectes mais yeux incertains ({eyes_detected}/{len(faces)})")
            else:
                # Si methode = faces mais pas de visages detectes apres rotation
                reasons.append("⚠ BLOQUE: Methode faces mais aucun visage apres rotation")
                score = 0.0
        else:
            score += 0.4  # Neutre si pas de detection visages
        
        # TEST 2: Detection de texte (OCR simple)
        # Texte horizontal = orientation correcte probable
        try:
            # Detecter contours de caracteres potentiels
            _, binary = cv2.threshold(gray_rot, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filtrer contours ressemblant a du texte (ratio 1:3 a 1:5)
            text_like = 0
            for cnt in contours:
                x, y, w, h = cv2.boundingRect(cnt)
                if 10 < w < 200 and 10 < h < 100:  # Taille raisonnable
                    ratio = w / h if h > 0 else 0
                    if 1.5 < ratio < 8:  # Ratio texte horizontal
                        text_like += 1
            
            if text_like > 10:
                score += 0.3
                reasons.append(f"✓ Elements texte horizontaux detectes ({text_like})")
            elif text_like > 5:
                score += 0.1
        
        except Exception as e:
            pass  # Ignorer erreurs OCR
        
        # TEST 3: Coherence methode
        if method in ['horizon_logic', 'structures_logic', 'horizon_structures_combined']:
            score += 0.3
            reasons.append(f"✓ Methode logique fiable ({method})")
        
        return {'score': min(1.0, score), 'reasons': reasons}
    
    def _check_visual_plausibility(self, img_cv: np.ndarray, angle: int) -> Dict:
        """
        Test de plausibilite visuelle: l'image semble-t-elle naturelle?
        """
        score = 0.0
        reasons = []
        
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY) if len(img_cv.shape) == 3 else img_cv
        
        if angle == 90:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
        elif angle == 180:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_180)
        elif angle == 270:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
        else:
            gray_rot = gray.copy()
        
        # TEST 1: Variance de luminosite (images naturelles ont variance moderee)
        variance = np.var(gray_rot)
        
        if 500 < variance < 5000:
            score += 0.4
            reasons.append(f"✓ Variance naturelle ({variance:.0f})")
        elif variance > 5000:
            score += 0.2
            reasons.append("⚠ Variance elevee (image contrastee)")
        else:
            reasons.append("⚠ Variance faible (image plate)")
        
        # TEST 2: Distribution histogramme (doit etre raisonnablement repartie)
        hist = cv2.calcHist([gray_rot], [0], None, [256], [0, 256])
        hist_normalized = hist.ravel() / hist.sum()
        
        # Entropie (mesure de complexite)
        entropy = -np.sum(hist_normalized * np.log2(hist_normalized + 1e-10))
        
        if entropy > 5.0:
            score += 0.3
            reasons.append(f"✓ Complexite visuelle normale (entropie: {entropy:.2f})")
        elif entropy > 3.0:
            score += 0.15
        else:
            reasons.append(f"⚠ Image simple/uniforme (entropie: {entropy:.2f})")
        
        # TEST 3: Detection de zones surexposees/sous-exposees
        overexposed = np.sum(gray_rot > 250) / gray_rot.size
        underexposed = np.sum(gray_rot < 5) / gray_rot.size
        
        if overexposed < 0.05 and underexposed < 0.05:
            score += 0.3
            reasons.append("✓ Exposition equilibree")
        elif overexposed > 0.2 or underexposed > 0.2:
            reasons.append(f"⚠ Exposition problematique (sur: {overexposed:.1%}, sous: {underexposed:.1%})")
        
        return {'score': min(1.0, score), 'reasons': reasons}
    
    def _check_statistical_consistency(self, img_cv: np.ndarray, angle: int) -> Dict:
        """
        Verification statistique: l'orientation est-elle coherente statistiquement?
        """
        score = 0.0
        reasons = []
        
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY) if len(img_cv.shape) == 3 else img_cv
        
        # Comparer image originale vs rotee
        if angle == 90:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
        elif angle == 180:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_180)
        elif angle == 270:
            gray_rot = cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
        else:
            gray_rot = gray.copy()
        
        # TEST 1: Energie des gradients (images bien orientees ont energie uniforme)
        sobelx = cv2.Sobel(gray_rot, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray_rot, cv2.CV_64F, 0, 1, ksize=3)
        
        energy_x = np.sum(np.abs(sobelx))
        energy_y = np.sum(np.abs(sobely))
        
        energy_ratio = min(energy_x, energy_y) / max(energy_x, energy_y) if max(energy_x, energy_y) > 0 else 0
        
        if energy_ratio > 0.5:
            score += 0.4
            reasons.append(f"✓ Energie gradients equilibree ({energy_ratio:.2f})")
        elif energy_ratio > 0.3:
            score += 0.2
        else:
            reasons.append(f"⚠ Gradients desequilibres ({energy_ratio:.2f})")
        
        # TEST 2: Moments statistiques (skewness, kurtosis)
        mean = np.mean(gray_rot)
        std = np.std(gray_rot)
        
        # Skewness (asymetrie)
        if std > 0:
            skewness = np.mean(((gray_rot - mean) / std) ** 3)
            
            # Skewness proche de 0 = distribution symetrique (naturel)
            if abs(skewness) < 0.5:
                score += 0.3
                reasons.append(f"✓ Distribution symetrique (skewness: {skewness:.2f})")
            elif abs(skewness) < 1.0:
                score += 0.15
        
        # TEST 3: Coherence orientation (comparaison avec 0°)
        if angle != 0:
            # Comparer variance originale vs rotee
            variance_original = np.var(gray)
            variance_rotated = np.var(gray_rot)
            
            variance_diff = abs(variance_original - variance_rotated) / max(variance_original, variance_rotated)
            
            if variance_diff < 0.1:
                score += 0.3
                reasons.append("✓ Variance stable apres rotation")
            elif variance_diff > 0.5:
                reasons.append(f"⚠ Variance change significativement ({variance_diff:.2%})")
        else:
            score += 0.3  # Pas de rotation = toujours coherent
        
        return {'score': min(1.0, score), 'reasons': reasons}
    
    def validate_batch(
        self, 
        results: List[Dict]
    ) -> List[ValidationResult]:
        """
        Valide un batch de rotations proposees.
        
        Args:
            results: Liste de dict avec keys 'image', 'angle', 'confidence', 'method'
            
        Returns:
            Liste de ValidationResult
        """
        validated = []
        
        for i, result in enumerate(results):
            print(f"\n[VALIDATOR] Validation image {i+1}/{len(results)}...")
            
            validation = self.validate_rotation(
                img=result['image'],
                proposed_angle=result['angle'],
                confidence=result['confidence'],
                method=result['method']
            )
            
            validated.append(validation)
            
            # Afficher resultat
            status = "✓ VALIDEE" if validation.is_valid else "✗ REJETEE"
            print(f"[VALIDATOR] {status} - Angle: {validation.suggested_angle}°, "
                  f"Confiance: {validation.confidence:.2f}, Score: {validation.validation_score:.2f}")
            
            if validation.reasons:
                for reason in validation.reasons[:3]:  # Top 3 raisons
                    print(f"  • {reason}")
        
        return validated


# === FONCTIONS UTILITAIRES ===

def create_validator(strict: bool = False) -> RotationValidator:
    """
    Cree une instance de validateur.
    
    Args:
        strict: Mode strict (criteres plus exigeants)
        
    Returns:
        RotationValidator instance
    """
    return RotationValidator(strict_mode=strict)


def validate_single_rotation(
    img: Image.Image,
    angle: int,
    confidence: float,
    method: str,
    strict: bool = False
) -> ValidationResult:
    """
    Fonction utilitaire pour valider une seule rotation.
    
    Args:
        img: Image PIL
        angle: Angle propose (0, 90, 180, 270)
        confidence: Confiance de detection
        method: Methode utilisee
        strict: Mode strict
        
    Returns:
        ValidationResult
    """
    validator = create_validator(strict=strict)
    return validator.validate_rotation(img, angle, confidence, method)

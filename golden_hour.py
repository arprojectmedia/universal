"""
GOLDEN HOUR AI - CORRECTION COLORIMÉTRIQUE CINÉMATOGRAPHIQUE
=============================================================
Simule l'éclairage golden hour avec correction colorimétrique,
bloom cinématographique et contraste doux.

Fonctionnalités:
- Correction colorimétrique tons chauds (warm color grading)
- Bloom cinématographique (soft glow sur highlights)
- Ajustement contraste avec ombres longues
- Vignette douce optionnelle
- Compatible avec LUTs existantes (Phase B)
- 3 intensités: subtle/balanced/dramatic

Architecture:
1. Color grading: boost orange/jaune, réduction bleu
2. Bloom: extraction highlights + blur gaussien + composite
3. Contrast: courbe S douce avec préservation détails
4. Vignette: radial gradient subtil

Auteur: Assistant AI
Date: 2025-11-16
"""

import numpy as np
from typing import List, Optional, Tuple
import cv2


# ============================================================================
# CLASSE PRINCIPALE GOLDEN HOUR ENGINE
# ============================================================================

class GoldenHourEngine:
    """
    Moteur de traitement Golden Hour cinématographique.
    Simule l'éclairage chaleureux du coucher/lever de soleil.
    """
    
    def __init__(self,
                 intensity: float = 0.7,
                 warmth: float = 1.3,
                 bloom_amount: float = 0.3,
                 contrast_boost: float = 1.15,
                 enable_vignette: bool = True,
                 preset: str = "balanced"):
        """
        Initialise le moteur Golden Hour.
        
        Args:
            intensity: Intensité globale de l'effet 0.0-1.0
            warmth: Chaleur des tons 1.0-2.0 (1.0=neutre, 2.0=très chaud)
            bloom_amount: Quantité de bloom 0.0-1.0
            contrast_boost: Boost de contraste 1.0-1.5
            enable_vignette: Activer vignette douce
            preset: "subtle", "balanced", "dramatic"
        """
        self.intensity = intensity
        self.warmth = warmth
        self.bloom_amount = bloom_amount
        self.contrast_boost = contrast_boost
        self.enable_vignette = enable_vignette
        self.preset = preset
        
        # Ajuster paramètres selon preset
        self._apply_preset(preset)
    
    def _apply_preset(self, preset: str):
        """Applique les paramètres d'un preset."""
        if preset == "subtle":
            self.intensity = 0.5
            self.warmth = 1.2
            self.bloom_amount = 0.2
            self.contrast_boost = 1.1
            self.enable_vignette = False
        elif preset == "balanced":
            self.intensity = 0.7
            self.warmth = 1.3
            self.bloom_amount = 0.3
            self.contrast_boost = 1.15
            self.enable_vignette = True
        elif preset == "dramatic":
            self.intensity = 0.9
            self.warmth = 1.5
            self.bloom_amount = 0.5
            self.contrast_boost = 1.25
            self.enable_vignette = True
    
    def apply_warm_color_grading(self, frame: np.ndarray) -> np.ndarray:
        """
        Applique correction colorimétrique tons chauds.
        Boost orange/jaune, réduit bleu, pour simulation golden hour.
        
        Args:
            frame: Frame RGB uint8
            
        Returns:
            Frame avec color grading appliqué
        """
        # Convertir en float pour précision
        frame_float = frame.astype(np.float32) / 255.0
        
        # Séparer canaux BGR (OpenCV)
        b, g, r = cv2.split(frame_float)
        
        # BOOST ROUGE/ORANGE (golden hour)
        # Courbe exponentielle douce pour préserver naturel
        r_boosted = np.power(r, 1.0 / self.warmth)
        r_boosted = np.clip(r_boosted, 0, 1)
        
        # BOOST VERT (pour jaunes/oranges)
        # Moins agressif que rouge
        g_boosted = np.power(g, 1.0 / (self.warmth * 0.7))
        g_boosted = np.clip(g_boosted, 0, 1)
        
        # RÉDUCTION BLEU (ciel moins froid)
        # Courbe inverse pour refroidir légèrement
        b_reduced = np.power(b, self.warmth * 0.6)
        b_reduced = np.clip(b_reduced, 0, 1)
        
        # Recombiner
        frame_graded = cv2.merge([b_reduced, g_boosted, r_boosted])
        
        # Mélanger avec original selon intensité
        frame_result = cv2.addWeighted(
            frame_float, 1.0 - self.intensity,
            frame_graded, self.intensity,
            0
        )
        
        # Reconvertir en uint8
        frame_result = np.clip(frame_result * 255, 0, 255).astype(np.uint8)
        
        return frame_result
    
    def extract_highlights(self, frame: np.ndarray, threshold: float = 0.7) -> np.ndarray:
        """
        Extrait les highlights pour bloom.
        
        Args:
            frame: Frame RGB uint8
            threshold: Seuil d'extraction 0.0-1.0
            
        Returns:
            Masque highlights (float 0-1)
        """
        # Convertir en luminance
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        
        # Extraire pixels au-dessus du seuil
        highlights = np.maximum(gray - threshold, 0) / (1.0 - threshold)
        highlights = np.clip(highlights, 0, 1)
        
        # Adoucir transitions
        highlights = cv2.GaussianBlur(highlights, (5, 5), 0)
        
        return highlights
    
    def apply_bloom(self, frame: np.ndarray) -> np.ndarray:
        """
        Applique bloom cinématographique.
        Effet glow doux sur les highlights.
        
        Args:
            frame: Frame RGB uint8
            
        Returns:
            Frame avec bloom
        """
        if self.bloom_amount < 0.01:
            return frame
        
        # Extraire highlights
        highlights_mask = self.extract_highlights(frame, threshold=0.65)
        
        # Créer version floue pour bloom
        # Bloom avec blur progressif (multi-scale)
        frame_float = frame.astype(np.float32) / 255.0
        
        # Créer bloom layer
        bloom = frame_float.copy()
        
        # Appliquer masque highlights
        for i in range(3):
            bloom[:, :, i] *= highlights_mask
        
        # Blur progressif pour glow naturel
        bloom_large = cv2.GaussianBlur(bloom, (51, 51), 0)
        bloom_medium = cv2.GaussianBlur(bloom, (31, 31), 0)
        bloom_small = cv2.GaussianBlur(bloom, (15, 15), 0)
        
        # Combiner différentes échelles
        bloom_final = (
            bloom_large * 0.5 +
            bloom_medium * 0.3 +
            bloom_small * 0.2
        )
        
        # Composite avec original
        result = frame_float + bloom_final * self.bloom_amount
        result = np.clip(result, 0, 1)
        
        # Reconvertir
        result = (result * 255).astype(np.uint8)
        
        return result
    
    def apply_contrast_curve(self, frame: np.ndarray) -> np.ndarray:
        """
        Applique courbe de contraste douce (courbe S).
        Ombres longues typiques du golden hour.
        
        Args:
            frame: Frame RGB uint8
            
        Returns:
            Frame avec contraste ajusté
        """
        # Convertir en float
        frame_float = frame.astype(np.float32) / 255.0
        
        # Courbe S douce (sigmoïde)
        # f(x) = 1 / (1 + exp(-k * (x - 0.5)))
        # où k contrôle la pente
        
        k = (self.contrast_boost - 1.0) * 10.0  # Scale factor
        
        # Appliquer courbe S
        frame_contrast = 1.0 / (1.0 + np.exp(-k * (frame_float - 0.5)))
        
        # Normaliser pour garder point milieu à 0.5
        frame_contrast = (frame_contrast - np.min(frame_contrast)) / \
                        (np.max(frame_contrast) - np.min(frame_contrast))
        
        # Mélanger avec original
        alpha = (self.contrast_boost - 1.0) / 0.5  # 0 à 1 pour boost 1.0 à 1.5
        alpha = np.clip(alpha, 0, 1)
        
        frame_result = cv2.addWeighted(
            frame_float, 1.0 - alpha,
            frame_contrast, alpha,
            0
        )
        
        # Reconvertir
        frame_result = np.clip(frame_result * 255, 0, 255).astype(np.uint8)
        
        return frame_result
    
    def apply_vignette(self, frame: np.ndarray, strength: float = 0.3) -> np.ndarray:
        """
        Applique vignette radiale douce.
        Concentre l'attention sur le centre.
        
        Args:
            frame: Frame RGB uint8
            strength: Force de la vignette 0.0-1.0
            
        Returns:
            Frame avec vignette
        """
        h, w = frame.shape[:2]
        
        # Créer gradient radial
        center_y, center_x = h / 2, w / 2
        
        # Coordonnées normalisées
        y_coords, x_coords = np.ogrid[:h, :w]
        x_norm = (x_coords - center_x) / (w / 2)
        y_norm = (y_coords - center_y) / (h / 2)
        
        # Distance radiale
        distance = np.sqrt(x_norm**2 + y_norm**2)
        
        # Fonction de vignette douce
        # 1.0 au centre, décroît vers les bords
        vignette = 1.0 - np.clip(distance * strength, 0, 1)
        
        # Adoucir transition
        vignette = np.power(vignette, 0.8)  # Gamma correction pour douceur
        
        # Appliquer à chaque canal
        frame_float = frame.astype(np.float32)
        
        for i in range(3):
            frame_float[:, :, i] *= vignette
        
        frame_result = np.clip(frame_float, 0, 255).astype(np.uint8)
        
        return frame_result
    
    def process_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Traite une frame complète avec effet Golden Hour.
        
        Args:
            frame: Frame RGB uint8
            
        Returns:
            Frame avec effet Golden Hour
        """
        # Pipeline Golden Hour
        result = frame.copy()
        
        # 1. Color grading (tons chauds)
        result = self.apply_warm_color_grading(result)
        
        # 2. Bloom cinématographique
        if self.bloom_amount > 0.01:
            result = self.apply_bloom(result)
        
        # 3. Contraste doux
        if self.contrast_boost > 1.01:
            result = self.apply_contrast_curve(result)
        
        # 4. Vignette (optionnel)
        if self.enable_vignette:
            result = self.apply_vignette(result, strength=0.25)
        
        return result


# ============================================================================
# API PRINCIPALE
# ============================================================================

def apply_golden_hour_to_frames(frames: List[np.ndarray],
                                intensity: float = 0.7,
                                preset: str = "balanced",
                                verbose: bool = True) -> List[np.ndarray]:
    """
    Applique effet Golden Hour à une séquence de frames.
    
    Args:
        frames: Liste de frames RGB uint8
        intensity: Intensité globale 0.0-1.0
        preset: "subtle", "balanced", "dramatic"
        verbose: Afficher progression
        
    Returns:
        Liste de frames avec Golden Hour appliqué
    """
    if len(frames) == 0:
        return frames
    
    if verbose:
        print("\n" + "="*60)
        print("🌅 GOLDEN HOUR AI")
        print("="*60)
        print(f"📊 Frames: {len(frames)}")
        print(f"📐 Résolution: {frames[0].shape[1]}x{frames[0].shape[0]}")
        print(f"🎚️ Preset: {preset}")
        print(f"💪 Intensité: {intensity*100:.0f}%")
        print("")
    
    # Créer engine
    engine = GoldenHourEngine(intensity=intensity, preset=preset)
    
    # Traiter frames
    result_frames = []
    
    for i, frame in enumerate(frames):
        if verbose and (i % 10 == 0 or i == len(frames) - 1):
            print(f"   Traitement frame {i+1}/{len(frames)}...", end='\r')
        
        # Appliquer Golden Hour
        frame_processed = engine.process_frame(frame)
        result_frames.append(frame_processed)
    
    if verbose:
        print(f"   ✓ {len(result_frames)} frames traitées avec Golden Hour          ")
    
    return result_frames


def get_golden_hour_presets(preset: str = "balanced") -> dict:
    """
    Retourne les paramètres d'un preset Golden Hour.
    
    Args:
        preset: "subtle", "balanced", "dramatic"
        
    Returns:
        Dict avec paramètres
    """
    presets = {
        "subtle": {
            "intensity": 0.5,
            "warmth": 1.2,
            "bloom_amount": 0.2,
            "contrast_boost": 1.1,
            "enable_vignette": False
        },
        "balanced": {
            "intensity": 0.7,
            "warmth": 1.3,
            "bloom_amount": 0.3,
            "contrast_boost": 1.15,
            "enable_vignette": True
        },
        "dramatic": {
            "intensity": 0.9,
            "warmth": 1.5,
            "bloom_amount": 0.5,
            "contrast_boost": 1.25,
            "enable_vignette": True
        }
    }
    
    return presets.get(preset, presets["balanced"])


# ============================================================================
# UTILITAIRES
# ============================================================================

def blend_with_lut(frame_golden: np.ndarray, 
                  frame_lut: np.ndarray,
                  blend_mode: str = "screen") -> np.ndarray:
    """
    Mélange Golden Hour avec LUT existante.
    Compatible Phase B (LUT Cinéma).
    
    Args:
        frame_golden: Frame avec Golden Hour
        frame_lut: Frame avec LUT appliquée
        blend_mode: "screen", "overlay", "normal"
        
    Returns:
        Frame combinée
    """
    f1 = frame_golden.astype(np.float32) / 255.0
    f2 = frame_lut.astype(np.float32) / 255.0
    
    if blend_mode == "screen":
        # Screen: 1 - (1-a)*(1-b)
        result = 1.0 - (1.0 - f1) * (1.0 - f2)
    elif blend_mode == "overlay":
        # Overlay: combine multiply et screen
        result = np.where(
            f1 < 0.5,
            2.0 * f1 * f2,
            1.0 - 2.0 * (1.0 - f1) * (1.0 - f2)
        )
    else:  # normal
        result = (f1 + f2) / 2.0
    
    result = np.clip(result * 255, 0, 255).astype(np.uint8)
    return result


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test Golden Hour AI ===")
    print("="*80 + "\n")
    
    # Créer frame test
    print("Génération frame test...")
    h, w = 1080, 1920
    frame_test = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Ciel (bleu)
    frame_test[:h//2, :] = (180, 120, 60)  # BGR
    
    # Sol (vert/brun)
    frame_test[h//2:, :] = (80, 120, 100)
    
    # Soleil (highlight pour bloom)
    cv2.circle(frame_test, (1600, 300), 80, (100, 180, 255), -1)
    cv2.circle(frame_test, (1600, 300), 50, (150, 220, 255), -1)
    
    # Bâtiment (ombres)
    cv2.rectangle(frame_test, (400, 600), (700, 900), (60, 60, 60), -1)
    
    # Test avec preset balanced
    print("\nTest preset BALANCED...")
    preset = get_golden_hour_presets("balanced")
    frames_test = [frame_test]
    
    frames_golden = apply_golden_hour_to_frames(
        frames_test,
        intensity=preset["intensity"],
        preset="balanced",
        verbose=True
    )
    
    print("\n✓ Test réussi!")
    print("Le module Golden Hour AI est opérationnel! 🌅")

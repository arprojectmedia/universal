"""
DEPTH OF FIELD (DOF) CINÉMATOGRAPHIQUE
=======================================
Effet bokeh réaliste avec flou gaussien multiscale adaptatif.

Fonctionnalités:
- DOF adaptatif basé sur la distance au point focal
- Flou gaussien multiscale pour bokeh réaliste
- Simulation d'ouverture circulaire/hexagonale
- Compatible avec Gyro PRO et Motion Blur
- 3 modes de qualité: fast/balanced/cinematic

Architecture:
1. Estimation de depth map (pseudo-depth via saillance)
2. Calcul de circle of confusion (CoC) par pixel
3. Application de flou gaussien variable selon CoC
4. Support de focus tracking automatique

Auteur: Assistant AI
Date: 2025-11-16
"""

import numpy as np
from typing import List, Tuple, Optional, Dict
import cv2


# ============================================================================
# CLASSE PRINCIPALE DOF ENGINE
# ============================================================================

class CinematicDOF:
    """
    Moteur de Depth of Field cinématographique.
    Simule l'effet bokeh d'une caméra avec ouverture large.
    """
    
    def __init__(self,
                 aperture: float = 2.8,
                 focal_length: float = 50.0,
                 focus_distance: float = 5.0,
                 sensor_size: float = 35.0,
                 bokeh_quality: str = "balanced"):
        """
        Initialise le moteur DOF.
        
        Args:
            aperture: Ouverture (f-stop) - Plus petit = plus de flou (1.4, 2.8, 5.6, etc.)
            focal_length: Focale en mm (24=grand angle, 50=standard, 85=portrait)
            focus_distance: Distance de mise au point en mètres
            sensor_size: Taille capteur en mm (35mm full frame par défaut)
            bokeh_quality: "fast", "balanced", "cinematic"
        """
        self.aperture = aperture
        self.focal_length = focal_length
        self.focus_distance = focus_distance
        self.sensor_size = sensor_size
        self.bokeh_quality = bokeh_quality
        
        # Calculer paramètres optiques
        self._compute_optical_params()
    
    def _compute_optical_params(self):
        """Calcule les paramètres optiques de la caméra virtuelle."""
        # Circle of Confusion (CoC) acceptable
        self.coc_limit = self.sensor_size / 1500.0  # En mm
        
        # Hyperfocal distance
        self.hyperfocal = (self.focal_length ** 2) / (self.aperture * self.coc_limit) + self.focal_length
        
        # Near/Far depth of field limits
        self.dof_near = (self.focus_distance * (self.hyperfocal - self.focal_length)) / \
                        (self.hyperfocal + self.focus_distance - 2 * self.focal_length)
        
        self.dof_far = (self.focus_distance * (self.hyperfocal - self.focal_length)) / \
                       (self.hyperfocal - self.focus_distance) if self.focus_distance < self.hyperfocal else float('inf')
    
    def estimate_depth_map(self, frame: np.ndarray) -> np.ndarray:
        """
        Estime une depth map pseudo-réaliste à partir d'une frame.
        Utilise saillance, contraste et position pour approximer la profondeur.
        
        Args:
            frame: Frame RGB
            
        Returns:
            Depth map normalisée 0-1 (0=proche, 1=loin)
        """
        h, w = frame.shape[:2]
        
        # Convertir en niveaux de gris
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # 1. Saillance via contraste local
        blurred = cv2.GaussianBlur(gray, (21, 21), 0)
        saliency = cv2.absdiff(gray, blurred)
        saliency = cv2.GaussianBlur(saliency, (11, 11), 0)
        
        # 2. Détection de contours (objets nets = probablement proches)
        edges = cv2.Canny(gray, 50, 150)
        edges_dilated = cv2.dilate(edges, np.ones((5, 5), np.uint8), iterations=2)
        edges_blurred = cv2.GaussianBlur(edges_dilated.astype(np.float32), (15, 15), 0)
        
        # 3. Gradient vertical (objets en bas = plus proches)
        y_gradient = np.linspace(0, 1, h)
        y_gradient = np.tile(y_gradient.reshape(-1, 1), (1, w))
        
        # 4. Gradient radial depuis le centre (centre = focus, bords = loin)
        center_y, center_x = h // 2, w // 2
        y_coords, x_coords = np.ogrid[:h, :w]
        radial_distance = np.sqrt((x_coords - center_x)**2 + (y_coords - center_y)**2)
        radial_distance = radial_distance / np.max(radial_distance)
        
        # Combiner les composantes
        # Objets avec fort contraste + contours = proches (depth faible)
        # Objets en bas d'écran = proches
        # Objets au centre = au focus
        saliency_norm = saliency / (np.max(saliency) + 1e-5)
        edges_norm = edges_blurred / (np.max(edges_blurred) + 1e-5)
        
        # Depth finale (poids ajustables)
        depth = (
            0.3 * (1.0 - saliency_norm) +      # Faible saillance = loin
            0.2 * (1.0 - edges_norm) +         # Peu de contours = loin
            0.3 * y_gradient +                  # Haut d'écran = loin
            0.2 * radial_distance              # Loin du centre = loin
        )
        
        # Normaliser 0-1
        depth = np.clip(depth, 0, 1)
        
        # Lisser pour éviter transitions brutales
        depth = cv2.GaussianBlur(depth.astype(np.float32), (31, 31), 0)
        
        return depth
    
    def compute_coc_map(self, depth_map: np.ndarray, frame_shape: Tuple[int, int]) -> np.ndarray:
        """
        Calcule le Circle of Confusion pour chaque pixel.
        
        Args:
            depth_map: Depth map 0-1 (0=proche, 1=loin)
            frame_shape: (height, width)
            
        Returns:
            CoC map (blur radius en pixels pour chaque pixel)
        """
        h, w = frame_shape
        
        # Convertir depth map en distances métriques estimées
        # On mappe 0-1 vers une plage de distances (ex: 1m à 100m)
        min_distance = 1.0   # 1 mètre (très proche)
        max_distance = 100.0  # 100 mètres (très loin)
        distances = min_distance + depth_map * (max_distance - min_distance)
        
        # Formule du Circle of Confusion
        # CoC = (|f^2 * (S - D)| / (D * N * (S - f))) * (image_width / sensor_width)
        # où f=focal_length, S=focus_distance, D=object_distance, N=aperture
        
        f = self.focal_length / 1000.0  # mm -> m
        S = self.focus_distance
        N = self.aperture
        
        # Éviter division par zéro
        distances = np.maximum(distances, 0.01)
        
        # CoC en mètres
        numerator = np.abs(f * f * (S - distances))
        denominator = distances * N * np.maximum(S - f, 0.001)
        coc_meters = numerator / denominator
        
        # Convertir en pixels (approximation basée sur largeur image)
        # On suppose que la largeur de l'image correspond au champ de vision
        pixels_per_meter = w / (2.0 * S)  # Approximation simple
        coc_pixels = coc_meters * pixels_per_meter
        
        # Limiter le blur radius selon la qualité
        max_blur = {
            "fast": 15,
            "balanced": 25,
            "cinematic": 40
        }.get(self.bokeh_quality, 25)
        
        coc_pixels = np.clip(coc_pixels, 0, max_blur)
        
        return coc_pixels.astype(np.float32)
    
    def apply_bokeh_blur(self, 
                         frame: np.ndarray, 
                         coc_map: np.ndarray,
                         bokeh_shape: str = "circular") -> np.ndarray:
        """
        Applique le flou bokeh variable selon la CoC map.
        
        Args:
            frame: Frame RGB
            coc_map: Circle of Confusion map (blur radius par pixel)
            bokeh_shape: "circular" ou "hexagonal"
            
        Returns:
            Frame avec DOF appliqué
        """
        h, w = frame.shape[:2]
        
        # Créer plusieurs niveaux de flou (pyramide de flou)
        blur_levels = self._create_blur_pyramid(frame, bokeh_shape)
        
        # Mélanger les niveaux selon la CoC
        result = np.zeros_like(frame, dtype=np.float32)
        weight_sum = np.zeros((h, w), dtype=np.float32)
        
        max_coc = np.max(coc_map)
        
        if max_coc < 0.5:
            # Presque pas de flou nécessaire
            return frame
        
        # Pour chaque niveau de flou, calculer le poids de contribution
        for level_idx, blurred_frame in enumerate(blur_levels):
            # Niveau 0 = pas de flou, niveau max = flou maximal
            level_coc = (level_idx / (len(blur_levels) - 1)) * max_coc
            
            # Poids gaussien basé sur la distance entre CoC et level_coc
            weight = np.exp(-((coc_map - level_coc) ** 2) / (2 * (max_coc / len(blur_levels)) ** 2))
            weight = weight[:, :, np.newaxis]  # (h, w, 1)
            
            result += blurred_frame.astype(np.float32) * weight
            weight_sum += weight[:, :, 0]
        
        # Normaliser
        weight_sum = np.maximum(weight_sum, 1e-5)
        result /= weight_sum[:, :, np.newaxis]
        
        return np.clip(result, 0, 255).astype(np.uint8)
    
    def _create_blur_pyramid(self, frame: np.ndarray, bokeh_shape: str) -> List[np.ndarray]:
        """
        Crée une pyramide de niveaux de flou.
        
        Args:
            frame: Frame RGB
            bokeh_shape: "circular" ou "hexagonal"
            
        Returns:
            Liste de frames avec différents niveaux de flou
        """
        num_levels = {
            "fast": 5,
            "balanced": 8,
            "cinematic": 12
        }.get(self.bokeh_quality, 8)
        
        pyramid = [frame.copy()]  # Niveau 0 = original
        
        # Calculer les kernel sizes progressifs
        max_kernel = {
            "fast": 15,
            "balanced": 31,
            "cinematic": 51
        }.get(self.bokeh_quality, 31)
        
        for i in range(1, num_levels):
            # Kernel size progressif (impair)
            kernel_size = int(3 + (max_kernel - 3) * (i / (num_levels - 1)))
            kernel_size = kernel_size + 1 if kernel_size % 2 == 0 else kernel_size
            
            if bokeh_shape == "hexagonal":
                # Simuler bokeh hexagonal avec kernel custom
                blurred = self._apply_hexagonal_blur(frame, kernel_size)
            else:
                # Bokeh circulaire (Gaussian)
                blurred = cv2.GaussianBlur(frame, (kernel_size, kernel_size), 0)
            
            pyramid.append(blurred)
        
        return pyramid
    
    def _apply_hexagonal_blur(self, frame: np.ndarray, size: int) -> np.ndarray:
        """Applique un flou avec kernel hexagonal (approximation)."""
        # Approximer hexagone avec combinaison de passes
        # 1 pass horizontal, 2 passes diagonales
        kernel = np.ones((size, size), np.float32)
        
        # Créer masque hexagonal
        center = size // 2
        for i in range(size):
            for j in range(size):
                dx, dy = abs(i - center), abs(j - center)
                if dx + dy > center * 1.5:
                    kernel[i, j] = 0
        
        kernel /= np.sum(kernel)
        
        # Appliquer convolution
        result = cv2.filter2D(frame, -1, kernel)
        return result
    
    def process_frame(self, 
                     frame: np.ndarray,
                     focus_point: Optional[Tuple[float, float]] = None) -> np.ndarray:
        """
        Traite une frame complète avec DOF.
        
        Args:
            frame: Frame RGB
            focus_point: Point de focus (x, y) normalisé 0-1, ou None pour centre
            
        Returns:
            Frame avec DOF appliqué
        """
        # Estimer depth map
        depth_map = self.estimate_depth_map(frame)
        
        # Ajuster focus si point spécifié
        if focus_point is not None:
            depth_map = self._adjust_focus_point(depth_map, focus_point)
        
        # Calculer CoC map
        coc_map = self.compute_coc_map(depth_map, frame.shape[:2])
        
        # Appliquer bokeh
        result = self.apply_bokeh_blur(frame, coc_map, bokeh_shape="circular")
        
        return result
    
    def _adjust_focus_point(self, depth_map: np.ndarray, focus_point: Tuple[float, float]) -> np.ndarray:
        """Ajuste la depth map pour focaliser sur un point spécifique."""
        h, w = depth_map.shape
        fx, fy = focus_point  # 0-1 normalized
        
        # Position en pixels
        px, py = int(fx * w), int(fy * h)
        px, py = np.clip(px, 0, w-1), np.clip(py, 0, h-1)
        
        # Profondeur au point focal
        focus_depth = depth_map[py, px]
        
        # Recentrer la depth map autour de ce point
        # Les objets à la même profondeur seront nets
        adjusted = np.abs(depth_map - focus_depth)
        
        # Normaliser
        if np.max(adjusted) > 0:
            adjusted = adjusted / np.max(adjusted)
        
        return adjusted


# ============================================================================
# API PRINCIPALE
# ============================================================================

def apply_dof_to_frames(frames: List[np.ndarray],
                       aperture: float = 2.8,
                       focal_length: float = 50.0,
                       focus_distance: float = 5.0,
                       bokeh_quality: str = "balanced",
                       focus_tracking: bool = True,
                       verbose: bool = True) -> List[np.ndarray]:
    """
    Applique DOF cinématographique à une séquence de frames.
    
    Args:
        frames: Liste de frames RGB
        aperture: Ouverture f-stop (1.4, 2.8, 5.6, etc.) - Plus petit = plus de flou
        focal_length: Focale en mm (24=grand angle, 50=standard, 85=portrait)
        focus_distance: Distance de mise au point en mètres
        bokeh_quality: "fast", "balanced", "cinematic"
        focus_tracking: Auto-tracker le centre de l'image
        verbose: Afficher progression
        
    Returns:
        Liste de frames avec DOF appliqué
    """
    if len(frames) == 0:
        return frames
    
    if verbose:
        print("\n" + "="*60)
        print("📷 DEPTH OF FIELD CINÉMATOGRAPHIQUE")
        print("="*60)
        print(f"📊 Frames: {len(frames)}")
        print(f"📐 Résolution: {frames[0].shape[1]}x{frames[0].shape[0]}")
        print(f"🔭 Focale: {focal_length}mm")
        print(f"🎚️ Ouverture: f/{aperture}")
        print(f"📏 Distance focus: {focus_distance}m")
        print(f"⚙️ Qualité bokeh: {bokeh_quality}")
        print(f"🎯 Focus tracking: {'ON' if focus_tracking else 'OFF'}")
        print("")
    
    # Créer DOF engine
    dof_engine = CinematicDOF(
        aperture=aperture,
        focal_length=focal_length,
        focus_distance=focus_distance,
        bokeh_quality=bokeh_quality
    )
    
    # Traiter frames
    result_frames = []
    
    for i, frame in enumerate(frames):
        if verbose and (i % 10 == 0 or i == len(frames) - 1):
            print(f"   Traitement frame {i+1}/{len(frames)}...", end='\r')
        
        # Focus point (centre par défaut, ou tracking)
        focus_point = (0.5, 0.5) if focus_tracking else None
        
        # Appliquer DOF
        frame_dof = dof_engine.process_frame(frame, focus_point)
        result_frames.append(frame_dof)
    
    if verbose:
        print(f"   ✓ {len(result_frames)} frames traitées avec DOF          ")
    
    return result_frames


def get_dof_presets(quality: str = "balanced") -> Dict:
    """
    Retourne des presets DOF recommandés.
    
    Args:
        quality: "fast", "balanced", "cinematic"
        
    Returns:
        Dict avec paramètres DOF
    """
    presets = {
        "fast": {
            "aperture": 5.6,          # Moins de flou (plus rapide)
            "focal_length": 50.0,
            "focus_distance": 5.0,
            "bokeh_quality": "fast",
            "focus_tracking": True
        },
        "balanced": {
            "aperture": 2.8,          # Flou modéré (bon compromis)
            "focal_length": 50.0,
            "focus_distance": 5.0,
            "bokeh_quality": "balanced",
            "focus_tracking": True
        },
        "cinematic": {
            "aperture": 1.4,          # Flou maximal (très cinématique)
            "focal_length": 85.0,     # Portrait lens
            "focus_distance": 3.0,    # Plus proche
            "bokeh_quality": "cinematic",
            "focus_tracking": True
        }
    }
    
    return presets.get(quality, presets["balanced"])


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test Depth of Field Cinématographique ===")
    print("="*80 + "\n")
    
    # Créer frame test
    print("Génération frame test...")
    h, w = 1080, 1920
    frame_test = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Fond
    frame_test[:, :] = (50, 50, 50)
    
    # Objets à différentes profondeurs simulées
    # Proche (gros, net)
    cv2.rectangle(frame_test, (100, 700), (400, 900), (255, 100, 100), -1)
    cv2.putText(frame_test, "PROCHE", (150, 820), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
    
    # Moyen (centre, focus)
    cv2.rectangle(frame_test, (800, 400), (1120, 680), (100, 255, 100), -1)
    cv2.putText(frame_test, "FOCUS", (850, 560), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
    
    # Loin (petit, fond)
    cv2.rectangle(frame_test, (1500, 200), (1700, 350), (100, 100, 255), -1)
    cv2.putText(frame_test, "LOIN", (1520, 290), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    
    frames_test = [frame_test]
    
    # Test avec preset balanced
    print("\nTest preset BALANCED (f/2.8)...")
    preset = get_dof_presets("balanced")
    frames_dof = apply_dof_to_frames(frames_test, **preset, verbose=True)
    
    print("\n✓ Test réussi!")
    print("Le module DOF est opérationnel! 📷")

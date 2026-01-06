"""
PHASE B : LUT CINÉMA
Look-Up Tables cinématographiques pour grading vidéo professionnel
Intégration pipeline 4K DroneLike Prestige
"""

import numpy as np
from typing import Optional, List
import cv2


# ============================================================================
# DÉFINITION DES LUTs CINÉMATOGRAPHIQUES
# ============================================================================

class CinemaLUT:
    """
    Look-Up Table cinématographique
    Transformation RGB pour grading professionnel
    """
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.lut_table = None
        
    def build_lut_table(self):
        """Construit la table LUT (256x3 pour RGB)"""
        raise NotImplementedError("Sous-classe doit implémenter build_lut_table")
    
    def apply(self, frame: np.ndarray) -> np.ndarray:
        """
        Applique la LUT à une frame
        
        Args:
            frame: Image RGB (H, W, 3) uint8 ou float
            
        Returns:
            Frame avec LUT appliquée
        """
        if self.lut_table is None:
            self.build_lut_table()
        
        # Conversion en uint8 si nécessaire
        if frame.dtype == np.float32 or frame.dtype == np.float64:
            frame = (frame * 255).astype(np.uint8)
        
        # Appliquer LUT via cv2.LUT (très rapide)
        # Séparer les canaux pour application LUT
        if len(frame.shape) == 3 and frame.shape[2] >= 3:
            b, g, r = cv2.split(frame[:, :, :3])
            b = cv2.LUT(b, self.lut_table[:, 0])
            g = cv2.LUT(g, self.lut_table[:, 1])
            r = cv2.LUT(r, self.lut_table[:, 2])
            result = cv2.merge([b, g, r])
            
            # Préserver alpha si présent
            if frame.shape[2] == 4:
                result = np.dstack([result, frame[:, :, 3]])
            
            return result
        else:
            return frame


class TealOrangeLUT(CinemaLUT):
    """
    LUT Teal & Orange - Look cinématographique signature
    Hautes lumières chaudes (orange) + ombres froides (teal/cyan)
    Inspiré du grading Hollywood moderne
    """
    
    def __init__(self):
        super().__init__(
            name="Teal & Orange",
            description="Look cinéma moderne - Ombres froides, lumières chaudes"
        )
    
    def build_lut_table(self):
        """
        Construit courbe Teal & Orange
        - Boost cyan/teal dans ombres (0-85)
        - Transition neutre midtones (85-170)
        - Boost orange/doré dans highlights (170-255)
        """
        lut = np.zeros((256, 3), dtype=np.uint8)
        
        for i in range(256):
            # Normalisation 0-1
            x = i / 255.0
            
            # Courbe S pour contraste
            s_curve = self._s_curve(x, intensity=1.2)
            
            # ROUGE : boost highlights (orange)
            if x < 0.33:  # Ombres
                r = s_curve * 0.90  # Réduction rouge ombres
            elif x < 0.66:  # Midtones
                r = s_curve * 1.05  # Légère augmentation
            else:  # Highlights
                r = min(1.0, s_curve * 1.25)  # Fort boost orange
            
            # VERT : équilibré avec légère reduction ombres
            if x < 0.33:
                g = s_curve * 0.85
            elif x < 0.66:
                g = s_curve * 1.0
            else:
                g = min(1.0, s_curve * 1.15)
            
            # BLEU : boost ombres (teal), réduction highlights
            if x < 0.33:  # Ombres
                b = min(1.0, s_curve * 1.35)  # Fort boost cyan
            elif x < 0.66:  # Midtones
                b = s_curve * 0.95
            else:  # Highlights
                b = s_curve * 0.70  # Réduction bleue highlights
            
            # Conversion en uint8
            lut[i] = [int(b * 255), int(g * 255), int(r * 255)]  # BGR pour OpenCV
        
        self.lut_table = lut
    
    def _s_curve(self, x: float, intensity: float = 1.0) -> float:
        """Courbe S pour contraste cinématographique"""
        # Fonction sigmoïde centrée
        return 1.0 / (1.0 + np.exp(-intensity * 12 * (x - 0.5)))


class GoldLUT(CinemaLUT):
    """
    LUT Film Gold - Rendu doré chaleureux
    Teintes chaudes généralisées (golden hour)
    Parfait pour scènes extérieures, couchers de soleil
    """
    
    def __init__(self):
        super().__init__(
            name="Film Gold",
            description="Rendu doré chaleureux - Golden hour permanent"
        )
    
    def build_lut_table(self):
        """
        Construit courbe Gold
        - Boost général rouge/jaune
        - Réduction bleu global
        - Saturation accrue dans midtones
        """
        lut = np.zeros((256, 3), dtype=np.uint8)
        
        for i in range(256):
            x = i / 255.0
            
            # Courbe de base avec lift ombres
            lifted = self._lift_gamma_gain(x, lift=0.05, gamma=1.1, gain=1.05)
            
            # ROUGE : boost fort sur tout le range
            r = min(1.0, lifted * 1.20 + 0.05)
            
            # VERT : boost modéré (pour teinte dorée, pas rouge pur)
            g = min(1.0, lifted * 1.10 + 0.03)
            
            # BLEU : réduction générale (tons chauds)
            b = lifted * 0.75 - 0.02
            b = max(0.0, b)
            
            lut[i] = [int(b * 255), int(g * 255), int(r * 255)]
        
        self.lut_table = lut
    
    def _lift_gamma_gain(self, x: float, lift: float, gamma: float, gain: float) -> float:
        """Transformation lift/gamma/gain classique"""
        # Lift (décale noirs)
        x = x + lift
        x = max(0.0, min(1.0, x))
        
        # Gamma (courbe midtones)
        x = pow(x, 1.0 / gamma)
        
        # Gain (multiplie tout)
        x = x * gain
        
        return max(0.0, min(1.0, x))


class NeutralCinematicLUT(CinemaLUT):
    """
    LUT Neutral Cinematic - Look cinéma subtil
    Contraste accru, saturation légèrement réduite
    Noirs profonds, highlights préservés
    Style documentaire haut de gamme
    """
    
    def __init__(self):
        super().__init__(
            name="Neutral Cinematic",
            description="Look cinéma subtil - Contraste accru, couleurs naturelles"
        )
    
    def build_lut_table(self):
        """
        Construit courbe Neutral Cinematic
        - Courbe S prononcée (contraste)
        - Désaturation légère
        - Préservation teintes naturelles
        """
        lut = np.zeros((256, 3), dtype=np.uint8)
        
        for i in range(256):
            x = i / 255.0
            
            # Courbe S forte pour contraste cinéma
            s_curved = self._cinematic_curve(x)
            
            # Désaturation légère (ramène vers luminance)
            # Luminance approximative : 0.299R + 0.587G + 0.114B
            # On garde 92% couleur, 8% luminance
            desaturated = s_curved * 0.92 + (0.299 * s_curved + 0.587 * s_curved + 0.114 * s_curved) * 0.08
            
            # Application uniforme sur tous les canaux
            # (la désaturation se fait par convergence vers gris)
            lut[i] = [int(desaturated * 255)] * 3
        
        self.lut_table = lut
    
    def _cinematic_curve(self, x: float) -> float:
        """Courbe S cinématographique forte"""
        # Courbe basée sur fonction cubique
        # Crush noirs, préserve highlights
        if x < 0.5:
            return 2 * x * x
        else:
            return 1 - 2 * (1 - x) * (1 - x)


# ============================================================================
# REGISTRE DES LUTs DISPONIBLES
# ============================================================================

AVAILABLE_LUTS = {
    "cinema": TealOrangeLUT,
    "teal_orange": TealOrangeLUT,
    "gold": GoldLUT,
    "film_gold": GoldLUT,
    "neutral": NeutralCinematicLUT,
    "neutral_cinematic": NeutralCinematicLUT,
}


# ============================================================================
# FONCTION PUBLIQUE D'APPLICATION LUT
# ============================================================================

def apply_lut(frame: np.ndarray, 
              lut_type: str = "cinema",
              intensity: float = 1.0) -> np.ndarray:
    """
    Applique une LUT cinématographique à une frame.
    
    Args:
        frame: Image RGB (H, W, 3) uint8 ou float
        lut_type: Type de LUT ("cinema", "gold", "neutral", ou None)
        intensity: Intensité application LUT 0.0-1.0 (1.0 = 100%)
        
    Returns:
        Frame avec LUT appliquée
        
    Exemples:
        >>> frame_graded = apply_lut(frame, lut_type="cinema")
        >>> frame_gold = apply_lut(frame, lut_type="gold", intensity=0.8)
        >>> frame_neutral = apply_lut(frame, lut_type="neutral")
    """
    if lut_type is None or lut_type.lower() == "none":
        return frame
    
    # Récupérer classe LUT
    lut_type_lower = lut_type.lower()
    if lut_type_lower not in AVAILABLE_LUTS:
        print(f"[LUT] ⚠ LUT '{lut_type}' inconnue, types disponibles: {list(AVAILABLE_LUTS.keys())}")
        return frame
    
    # Créer et appliquer LUT
    lut_class = AVAILABLE_LUTS[lut_type_lower]
    lut = lut_class()
    frame_graded = lut.apply(frame)
    
    # Mélanger selon intensité
    if intensity < 1.0:
        # Conversion en même dtype pour blending
        if frame.dtype != frame_graded.dtype:
            frame = frame.astype(frame_graded.dtype)
        
        frame_graded = cv2.addWeighted(
            frame, 1.0 - intensity,
            frame_graded, intensity,
            0
        )
    
    return frame_graded


def apply_lut_to_frames(frames: List[np.ndarray],
                       lut_type: str = "cinema",
                       intensity: float = 1.0,
                       verbose: bool = True) -> List[np.ndarray]:
    """
    Applique LUT à une liste de frames.
    
    Args:
        frames: Liste de frames RGB
        lut_type: Type de LUT
        intensity: Intensité 0.0-1.0
        verbose: Afficher progression
        
    Returns:
        Liste de frames avec LUT appliquée
    """
    if lut_type is None or lut_type.lower() == "none":
        if verbose:
            print("[LUT] Aucune LUT appliquée (lut_type=None)")
        return frames
    
    if verbose:
        print("\n" + "="*60)
        print("🎨 APPLICATION LUT CINÉMA")
        print("="*60)
        lut_type_lower = lut_type.lower()
        if lut_type_lower in AVAILABLE_LUTS:
            lut_class = AVAILABLE_LUTS[lut_type_lower]
            lut = lut_class()
            print(f"📊 LUT: {lut.name}")
            print(f"📝 Description: {lut.description}")
        print(f"🎚️ Intensité: {intensity*100:.0f}%")
        print(f"📸 Frames: {len(frames)}")
        print("")
    
    graded_frames = []
    
    for i, frame in enumerate(frames):
        frame_graded = apply_lut(frame, lut_type=lut_type, intensity=intensity)
        graded_frames.append(frame_graded)
        
        if verbose and (i + 1) % 10 == 0:
            print(f"   Frame {i+1}/{len(frames)} graded")
    
    if verbose:
        print(f"\n✅ LUT CINÉMA APPLIQUÉE")
        print("="*60 + "\n")
    
    return graded_frames


def get_available_luts() -> dict:
    """
    Retourne la liste des LUTs disponibles avec descriptions.
    
    Returns:
        Dict {nom: description}
    """
    luts_info = {}
    for name, lut_class in AVAILABLE_LUTS.items():
        lut = lut_class()
        luts_info[name] = {
            "name": lut.name,
            "description": lut.description
        }
    
    return luts_info


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test LUT Cinéma ===")
    print("="*80 + "\n")
    
    # Afficher LUTs disponibles
    print("LUTs disponibles:")
    luts = get_available_luts()
    for key, info in luts.items():
        print(f"  • {key}: {info['name']} - {info['description']}")
    print()
    
    # Créer frame test
    print("Création frame test (640x480)...")
    frame_test = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Gradient horizontal (0-255)
    for x in range(640):
        frame_test[:, x] = [x * 255 // 640] * 3
    
    # Ajouter quelques couleurs
    cv2.circle(frame_test, (160, 240), 80, (0, 0, 255), -1)      # Rouge
    cv2.circle(frame_test, (320, 240), 80, (0, 255, 0), -1)      # Vert
    cv2.circle(frame_test, (480, 240), 80, (255, 0, 0), -1)      # Bleu
    
    print("✓ Frame test créée\n")
    
    # Test de chaque LUT
    lut_types = ["cinema", "gold", "neutral"]
    
    for lut_type in lut_types:
        print(f"Test LUT '{lut_type}'...")
        frame_graded = apply_lut(frame_test, lut_type=lut_type)
        
        # Vérifier résultat
        if frame_graded.shape != frame_test.shape:
            print(f"  ✗ Erreur: shape incorrecte {frame_graded.shape}")
        elif np.array_equal(frame_graded, frame_test):
            print(f"  ⚠ Attention: frame inchangée")
        else:
            diff = np.abs(frame_graded.astype(float) - frame_test.astype(float)).mean()
            print(f"  ✓ LUT appliquée (différence moyenne: {diff:.1f})")
    
    print()
    
    # Test intensité
    print("Test intensité 50%...")
    frame_half = apply_lut(frame_test, lut_type="cinema", intensity=0.5)
    diff_half = np.abs(frame_half.astype(float) - frame_test.astype(float)).mean()
    frame_full = apply_lut(frame_test, lut_type="cinema", intensity=1.0)
    diff_full = np.abs(frame_full.astype(float) - frame_test.astype(float)).mean()
    
    if diff_half < diff_full:
        print(f"  ✓ Intensité 50% correcte (diff: {diff_half:.1f} < {diff_full:.1f})")
    else:
        print(f"  ⚠ Intensité incorrecte")
    
    print()
    
    # Test batch
    print("Test application batch (5 frames)...")
    frames_test = [frame_test.copy() for _ in range(5)]
    frames_graded = apply_lut_to_frames(frames_test, lut_type="gold", verbose=True)
    
    if len(frames_graded) == 5:
        print("✓ Batch processing OK")
    else:
        print("✗ Batch processing erreur")
    
    print("\n" + "="*80)
    print("✅ TESTS LUT CINÉMA COMPLÉTÉS")
    print("="*80 + "\n")

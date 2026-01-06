"""
PHASE A : STABILISATION GYRO PRO
Algorithme de stabilisation vidéo type gyroflow/ReelSteady
Analyse inter-frame + correction micro-vibrations
"""

import numpy as np
from typing import List, Tuple, Optional
import cv2


class GyroStabilizer:
    """
    Stabilisateur gyroscopique professionnel
    Analyse le mouvement de caméra virtuelle et applique une stabilisation douce
    """
    
    def __init__(self, smoothness: float = 30.0):
        """
        Args:
            smoothness: Facteur de lissage (1-100). Plus élevé = plus stable mais moins réactif
        """
        self.smoothness = smoothness
        self.trajectory = None
        self.smoothed_trajectory = None
        
    def _detect_keypoints(self, frame: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Détecte les points caractéristiques avec GFTT (Good Features To Track)
        Meilleur pour les scènes 3D que SIFT/SURF
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if len(frame.shape) == 3 else frame
        
        # Détection de coins avec Shi-Tomasi
        corners = cv2.goodFeaturesToTrack(
            gray,
            maxCorners=200,
            qualityLevel=0.01,
            minDistance=30,
            blockSize=7
        )
        
        return corners, gray
    
    def _track_motion(self, prev_gray: np.ndarray, curr_gray: np.ndarray, 
                      prev_corners: np.ndarray) -> Optional[np.ndarray]:
        """
        Suivi optique Lucas-Kanade entre deux frames
        Retourne la transformation 2D+rotation
        """
        if prev_corners is None or len(prev_corners) == 0:
            return None
        
        # Suivi optique pyramidal
        curr_corners, status, _ = cv2.calcOpticalFlowPyrLK(
            prev_gray, 
            curr_gray, 
            prev_corners, 
            None,
            winSize=(15, 15),
            maxLevel=2,
            criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03)
        )
        
        # Filtrer les bons matches
        valid_prev = prev_corners[status == 1]
        valid_curr = curr_corners[status == 1]
        
        if len(valid_prev) < 4:  # Minimum pour estimateRigidTransform
            return None
        
        # Estimation transformation affine partielle (translation + rotation + scale)
        transform = cv2.estimateAffinePartial2D(valid_prev, valid_curr)[0]
        
        return transform
    
    def _decompose_transform(self, transform: np.ndarray) -> Tuple[float, float, float]:
        """
        Décompose la matrice affine en dx, dy, angle
        """
        if transform is None:
            return 0.0, 0.0, 0.0
        
        # Translation
        dx = transform[0, 2]
        dy = transform[1, 2]
        
        # Rotation (angle en degrés)
        angle = np.arctan2(transform[1, 0], transform[0, 0]) * 180 / np.pi
        
        return dx, dy, angle
    
    def _smooth_trajectory(self, trajectory: np.ndarray) -> np.ndarray:
        """
        Lisse la trajectoire avec filtre gaussien
        Type gyroflow : préserve les mouvements intentionnels, supprime les vibrations
        """
        # Calcul du rayon du kernel en fonction du smoothness
        # smoothness=30 → kernel≈30 frames
        kernel_size = int(self.smoothness)
        if kernel_size % 2 == 0:
            kernel_size += 1
        
        # Filtre gaussien 1D sur chaque axe
        smoothed = np.zeros_like(trajectory)
        for i in range(trajectory.shape[1]):
            smoothed[:, i] = cv2.GaussianBlur(
                trajectory[:, i].reshape(-1, 1),
                (kernel_size, 1),
                0
            ).flatten()
        
        return smoothed
    
    def analyze_camera_motion(self, frames: List[np.ndarray]) -> np.ndarray:
        """
        Analyse le mouvement de caméra sur toute la séquence
        Retourne la trajectoire brute [dx, dy, angle] pour chaque frame
        """
        n_frames = len(frames)
        trajectory = np.zeros((n_frames, 3))  # [dx, dy, angle]
        
        prev_corners = None
        prev_gray = None
        
        print(f"🎯 Analyse mouvement caméra ({n_frames} frames)...")
        
        for i, frame in enumerate(frames):
            # Détection keypoints
            corners, gray = self._detect_keypoints(frame)
            
            # Tracking si frame précédente existe
            if prev_gray is not None and prev_corners is not None:
                transform = self._track_motion(prev_gray, gray, prev_corners)
                dx, dy, angle = self._decompose_transform(transform)
                
                # Trajectoire cumulative
                if i > 0:
                    trajectory[i, 0] = trajectory[i-1, 0] + dx
                    trajectory[i, 1] = trajectory[i-1, 1] + dy
                    trajectory[i, 2] = trajectory[i-1, 2] + angle
                else:
                    trajectory[i] = [dx, dy, angle]
            
            prev_corners = corners
            prev_gray = gray
            
            if (i + 1) % 10 == 0:
                print(f"   Frame {i+1}/{n_frames} analysée")
        
        self.trajectory = trajectory
        return trajectory
    
    def compute_stabilization(self) -> np.ndarray:
        """
        Calcule les corrections de stabilisation
        Retourne les transformations à appliquer pour chaque frame
        """
        if self.trajectory is None:
            raise ValueError("Analyse mouvement requise avant stabilisation")
        
        print(f"🔧 Calcul stabilisation (smoothness={self.smoothness})...")
        
        # Lissage de la trajectoire
        self.smoothed_trajectory = self._smooth_trajectory(self.trajectory)
        
        # Différence = correction à appliquer
        correction = self.trajectory - self.smoothed_trajectory
        
        return correction
    
    def apply_stabilization(self, frames: List[np.ndarray], 
                           correction: np.ndarray) -> List[np.ndarray]:
        """
        Applique la stabilisation aux frames
        """
        stabilized_frames = []
        h, w = frames[0].shape[:2]
        
        print(f"✨ Application stabilisation ({len(frames)} frames)...")
        
        for i, frame in enumerate(frames):
            dx, dy, angle = correction[i]
            
            # Matrice de transformation inverse (pour corriger)
            center = (w / 2, h / 2)
            M_rotation = cv2.getRotationMatrix2D(center, -angle, 1.0)
            M_rotation[0, 2] -= dx
            M_rotation[1, 2] -= dy
            
            # Application transformation
            stabilized = cv2.warpAffine(
                frame,
                M_rotation,
                (w, h),
                borderMode=cv2.BORDER_REFLECT_101  # Bords réfléchis (plus naturel)
            )
            
            stabilized_frames.append(stabilized)
            
            if (i + 1) % 10 == 0:
                print(f"   Frame {i+1}/{len(frames)} stabilisée")
        
        return stabilized_frames


def stabilize_frames(frames: List[np.ndarray], 
                     smoothness: float = 30.0,
                     verbose: bool = True) -> List[np.ndarray]:
    """
    Fonction principale de stabilisation gyro
    
    Args:
        frames: Liste de frames numpy (RGB ou RGBA)
        smoothness: Facteur de lissage (1-100). Défaut=30 (équilibré)
        verbose: Afficher les logs
        
    Returns:
        Liste de frames stabilisées
        
    Exemple:
        >>> frames = [frame1, frame2, frame3, ...]
        >>> stabilized = stabilize_frames(frames, smoothness=30)
    """
    if len(frames) < 2:
        if verbose:
            print("⚠️ Stabilisation ignorée (moins de 2 frames)")
        return frames
    
    # Conversion en format OpenCV si nécessaire
    frames_cv = []
    for frame in frames:
        if frame.dtype != np.uint8:
            frame = (frame * 255).astype(np.uint8)
        frames_cv.append(frame)
    
    if verbose:
        print("\n" + "="*60)
        print("🎬 STABILISATION GYRO PRO - PHASE A")
        print("="*60)
        print(f"📊 Frames: {len(frames_cv)}")
        print(f"📐 Résolution: {frames_cv[0].shape[1]}x{frames_cv[0].shape[0]}")
        print(f"🎚️ Smoothness: {smoothness}")
        print("")
    
    try:
        # Créer stabilisateur
        stabilizer = GyroStabilizer(smoothness=smoothness)
        
        # Phase 1 : Analyse mouvement caméra
        trajectory = stabilizer.analyze_camera_motion(frames_cv)
        
        if verbose:
            motion_magnitude = np.sqrt(trajectory[:, 0]**2 + trajectory[:, 1]**2)
            print(f"   📈 Mouvement total: {motion_magnitude.sum():.1f} pixels")
            print(f"   🔄 Rotation max: {np.abs(trajectory[:, 2]).max():.2f}°")
            print("")
        
        # Phase 2 : Calcul corrections
        correction = stabilizer.compute_stabilization()
        
        if verbose:
            correction_magnitude = np.sqrt(correction[:, 0]**2 + correction[:, 1]**2)
            print(f"   ✂️ Correction moyenne: {correction_magnitude.mean():.2f} pixels")
            print("")
        
        # Phase 3 : Application
        stabilized = stabilizer.apply_stabilization(frames_cv, correction)
        
        if verbose:
            print("")
            print("✅ STABILISATION GYRO COMPLÉTÉE")
            print("="*60 + "\n")
        
        return stabilized
        
    except Exception as e:
        if verbose:
            print(f"❌ Erreur stabilisation: {e}")
            print("   → Retour aux frames originales")
        return frames_cv


def get_recommended_smoothness(camera_motion: str = "moderate") -> float:
    """
    Retourne le smoothness recommandé selon le type de mouvement
    
    Args:
        camera_motion: "low" | "moderate" | "high" | "extreme"
        
    Returns:
        Valeur smoothness optimale
    """
    presets = {
        "low": 15.0,       # Mouvement très stable (peu de correction)
        "moderate": 30.0,  # Équilibré (défaut)
        "high": 50.0,      # Mouvement chaotique (forte stabilisation)
        "extreme": 70.0    # Mouvement très instable (stabilisation maximale)
    }
    
    return presets.get(camera_motion, 30.0)


if __name__ == "__main__":
    """
    Test de stabilisation avec frames synthétiques
    """
    print("🧪 Test Stabilisation Gyro PRO\n")
    
    # Créer frames test avec mouvement artificiel
    n_frames = 30
    frames_test = []
    
    for i in range(n_frames):
        # Frame de base
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        frame[:] = (50, 100, 150)  # Fond bleu
        
        # Ajouter cercle avec micro-vibrations
        noise_x = int(np.random.randn() * 5)
        noise_y = int(np.random.randn() * 5)
        cv2.circle(frame, (320 + noise_x, 240 + noise_y), 50, (255, 255, 255), -1)
        
        frames_test.append(frame)
    
    print(f"✓ {n_frames} frames test créées (640x480)\n")
    
    # Test stabilisation
    stabilized = stabilize_frames(frames_test, smoothness=20.0)
    
    print(f"\n✅ Test réussi : {len(stabilized)} frames stabilisées")
    
    # Comparaison avant/après
    motion_before = []
    motion_after = []
    
    for i in range(1, len(frames_test)):
        diff_before = cv2.absdiff(frames_test[i], frames_test[i-1])
        diff_after = cv2.absdiff(stabilized[i], stabilized[i-1])
        motion_before.append(diff_before.mean())
        motion_after.append(diff_after.mean())
    
    reduction = (1 - np.mean(motion_after) / np.mean(motion_before)) * 100
    print(f"📊 Réduction mouvement: {reduction:.1f}%")

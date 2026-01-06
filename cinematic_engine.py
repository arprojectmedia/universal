"""
DroneLike Cinematic Engine - PHASE 11
Production vidéo cinématique Premium pour drone virtuel.

Ce module transforme les frames drone virtuelles en vidéos cinématiques
professionnelles avec:
- Stabilisation gyroscopique (Kalman/Butterworth)
- Trajectoires cinématiques (orbital, push-in, pull-back, reveal)
- Interpolation smooth (splines)
- Color grading cinéma
- Export MP4 haute qualité (1080p/4K)

Compatible daltonisme: contrastes renforcés, drone très visible.
"""

import os
import numpy as np
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
import json
import glob

# Import PIL pour manipulation images
try:
    from PIL import Image, ImageEnhance, ImageFilter
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("[CINEMATIC] ⚠ PIL non disponible")

# Import scipy pour filtres
try:
    from scipy import signal, interpolate
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    print("[CINEMATIC] ⚠ scipy non disponible - stabilisation limitée")

# Import subprocess pour ffmpeg
import subprocess


# ============================================================================
# CONFIGURATION
# ============================================================================

# Résolutions vidéo
RESOLUTION_HD = (1280, 720)
RESOLUTION_FHD = (1920, 1080)
RESOLUTION_4K = (3840, 2160)

# FPS
FPS_CINEMA = 24
FPS_STANDARD = 30
FPS_SMOOTH = 60

# Stabilisation
STABILIZATION_WINDOW = 5  # Fenêtre filtre (frames)
STABILIZATION_STRENGTH = 0.7  # 0-1 (intensité)

# Trajectoires
TRAJECTORY_SMOOTHNESS = 3  # Degré spline
TRAJECTORY_SAMPLES = 100  # Points interpolés

# Color grading
COLOR_GRADE_PRESETS = {
    'cinema': {
        'contrast': 1.2,
        'brightness': 0.95,
        'saturation': 1.1,
        'temperature': 1.05,  # Légèrement chaud
        'sharpen': True
    },
    'natural': {
        'contrast': 1.0,
        'brightness': 1.0,
        'saturation': 1.0,
        'temperature': 1.0,
        'sharpen': False
    },
    'dji': {
        'contrast': 1.3,
        'brightness': 0.98,
        'saturation': 1.2,
        'temperature': 1.0,
        'sharpen': True
    },
    'colorblind': {
        'contrast': 1.5,  # Très fort
        'brightness': 1.05,
        'saturation': 0.9,  # Réduit (éviter confusion)
        'temperature': 1.0,
        'sharpen': True,
        'edge_enhance': True  # Renforcer bords drone
    }
}

# Couleurs drone pour daltoniens (borders très contrastés)
DRONE_COLOR_COLORBLIND = (255, 255, 255)  # Blanc pur
DRONE_BORDER_THICKNESS = 3  # Pixels

# Contraste minimum daltonisme
COLORBLIND_MIN_CONTRAST = 3.0  # Ratio 3:1 minimum


# ============================================================================
# STRUCTURES DONNÉES
# ============================================================================

@dataclass
class CameraKeyframe:
    """Keyframe caméra pour trajectoire cinématique."""
    frame_index: int
    position: np.ndarray  # [x, y, z]
    target: np.ndarray    # [x, y, z] point focal
    roll: float = 0.0     # Roulis (degrés)
    fov: float = 84.0     # Field of view


@dataclass
class CinematicPath:
    """Trajectoire cinématique complète."""
    keyframes: List[CameraKeyframe]
    path_type: str  # 'orbital', 'push_in', 'pull_back', 'reveal', 'custom'
    duration_s: float
    smoothness: float = 0.8


# ============================================================================
# CLASSE PRINCIPALE
# ============================================================================

class CinematicEngine:
    """
    Moteur de production vidéo cinématique Premium.
    
    Workflow:
        1. Charger frames + métadonnées
        2. Stabiliser trajectoire
        3. Lisser mouvements
        4. Générer trajectoires cinématiques
        5. Appliquer color grading
        6. Exporter vidéo MP4
    """
    
    def __init__(self, frames_dir: str, fps: int = 30):
        """
        Initialise le moteur cinématique.
        
        Args:
            frames_dir: Dossier contenant frames PNG
            fps: FPS cible vidéo
        """
        self.frames_dir = frames_dir
        self.fps = fps
        self.frames = []
        self.timestamps = []
        self.positions = []
        self.orientations = []
        self.stabilized_positions = None
        self.smoothed_trajectory = None
        
        print(f"[CINEMATIC] Initialisation moteur (FPS: {fps})")
        
        # Charger frames
        self._load_frames()
    
    def _load_frames(self):
        """Charge frames PNG et métadonnées."""
        if not os.path.exists(self.frames_dir):
            print(f"[CINEMATIC] ⚠ Dossier inexistant: {self.frames_dir}")
            return
        
        # Lister frames PNG
        pattern = os.path.join(self.frames_dir, "frame_*.png")
        frame_files = sorted(glob.glob(pattern))
        
        if not frame_files:
            print(f"[CINEMATIC] ⚠ Aucune frame trouvée dans {self.frames_dir}")
            return
        
        self.frames = frame_files
        print(f"[CINEMATIC] ✓ {len(self.frames)} frames chargées")
        
        # Générer timestamps
        for i in range(len(self.frames)):
            self.timestamps.append(i / self.fps)
    
    def stabilize_gyro(self, strength: float = STABILIZATION_STRENGTH) -> bool:
        """
        Stabilisation gyroscopique des positions.
        
        Utilise filtre Butterworth pour lisser tremblements.
        
        Args:
            strength: Intensité stabilisation (0-1)
        
        Returns:
            True si succès
        """
        if not self.positions or len(self.positions) < 3:
            print("[CINEMATIC] ⚠ Pas assez de positions pour stabiliser")
            return False
        
        print(f"[CINEMATIC] Stabilisation gyro (force: {strength:.1f})...")
        
        if not SCIPY_AVAILABLE:
            print("[CINEMATIC] ⚠ scipy absent - stabilisation désactivée")
            self.stabilized_positions = self.positions.copy()
            return False
        
        try:
            positions_array = np.array(self.positions)
            
            # Filtre Butterworth passe-bas
            # Fréquence coupure = force stabilisation
            fs = self.fps  # Fréquence échantillonnage
            fc = strength * 2.0  # Fréquence coupure (Hz)
            
            # Ordre filtre
            order = 2
            
            # Normaliser fréquence
            nyq = 0.5 * fs
            normal_cutoff = fc / nyq
            
            # Coefficients filtre
            b, a = signal.butter(order, normal_cutoff, btype='low', analog=False)
            
            # Appliquer filtre sur chaque dimension
            stabilized = np.zeros_like(positions_array)
            for dim in range(3):  # x, y, z
                stabilized[:, dim] = signal.filtfilt(b, a, positions_array[:, dim])
            
            self.stabilized_positions = stabilized.tolist()
            
            print(f"[CINEMATIC] ✓ Stabilisation appliquée ({len(self.stabilized_positions)} points)")
            return True
        
        except Exception as e:
            print(f"[CINEMATIC] ⚠ Erreur stabilisation: {e}")
            self.stabilized_positions = self.positions.copy()
            return False
    
    def smooth_trajectory(self, smoothness: int = TRAJECTORY_SMOOTHNESS) -> bool:
        """
        Lisse trajectoire avec interpolation spline.
        
        Args:
            smoothness: Degré spline (1-5, 3 recommandé)
        
        Returns:
            True si succès
        """
        positions = self.stabilized_positions or self.positions
        
        if not positions or len(positions) < smoothness + 1:
            print("[CINEMATIC] ⚠ Pas assez de points pour spline")
            return False
        
        print(f"[CINEMATIC] Lissage trajectoire (smoothness: {smoothness})...")
        
        if not SCIPY_AVAILABLE:
            print("[CINEMATIC] ⚠ scipy absent - lissage désactivé")
            self.smoothed_trajectory = positions.copy()
            return False
        
        try:
            positions_array = np.array(positions)
            n_points = len(positions_array)
            
            # Paramètre t (0 à 1)
            t = np.linspace(0, 1, n_points)
            
            # Interpolation spline pour chaque dimension
            smoothed = np.zeros((TRAJECTORY_SAMPLES, 3))
            t_smooth = np.linspace(0, 1, TRAJECTORY_SAMPLES)
            
            for dim in range(3):
                # Spline cubique
                tck = interpolate.splrep(t, positions_array[:, dim], k=min(smoothness, n_points - 1))
                smoothed[:, dim] = interpolate.splev(t_smooth, tck)
            
            self.smoothed_trajectory = smoothed.tolist()
            
            print(f"[CINEMATIC] ✓ Trajectoire lissée ({TRAJECTORY_SAMPLES} points)")
            return True
        
        except Exception as e:
            print(f"[CINEMATIC] ⚠ Erreur lissage: {e}")
            self.smoothed_trajectory = positions.copy()
            return False
    
    def cinematic_path_orbital(self, center: Tuple[float, float, float],
                               radius: float = 50.0,
                               height: float = 30.0,
                               duration_s: float = 10.0) -> CinematicPath:
        """
        Génère trajectoire orbitale autour d'un point.
        
        Args:
            center: Point central [x, y, z]
            radius: Rayon orbital (mètres)
            height: Hauteur caméra (mètres)
            duration_s: Durée mouvement (secondes)
        
        Returns:
            CinematicPath
        """
        print(f"[CINEMATIC] Génération trajectoire orbitale (rayon: {radius}m)...")
        
        n_frames = int(duration_s * self.fps)
        keyframes = []
        
        for i in range(n_frames):
            # Angle orbital
            angle = (i / n_frames) * 2 * np.pi
            
            # Position caméra (cercle)
            x = center[0] + radius * np.cos(angle)
            y = center[1] + radius * np.sin(angle)
            z = center[2] + height
            
            # Target = centre
            keyframe = CameraKeyframe(
                frame_index=i,
                position=np.array([x, y, z]),
                target=np.array(center),
                roll=0.0,
                fov=84.0
            )
            keyframes.append(keyframe)
        
        path = CinematicPath(
            keyframes=keyframes,
            path_type='orbital',
            duration_s=duration_s,
            smoothness=0.9
        )
        
        print(f"[CINEMATIC] ✓ Trajectoire orbitale ({n_frames} frames)")
        return path
    
    def cinematic_path_push_in(self, start_pos: Tuple[float, float, float],
                               target: Tuple[float, float, float],
                               duration_s: float = 5.0) -> CinematicPath:
        """
        Génère trajectoire push-in (avancer vers cible).
        
        Args:
            start_pos: Position départ [x, y, z]
            target: Position cible [x, y, z]
            duration_s: Durée mouvement (secondes)
        
        Returns:
            CinematicPath
        """
        print("[CINEMATIC] Génération trajectoire push-in...")
        
        n_frames = int(duration_s * self.fps)
        keyframes = []
        
        start = np.array(start_pos)
        end = np.array(target)
        
        for i in range(n_frames):
            # Interpolation ease-in-out
            t = i / n_frames
            t_eased = self._ease_in_out(t)
            
            # Position interpolée
            pos = start + (end - start) * t_eased
            
            keyframe = CameraKeyframe(
                frame_index=i,
                position=pos,
                target=end,
                roll=0.0,
                fov=84.0
            )
            keyframes.append(keyframe)
        
        path = CinematicPath(
            keyframes=keyframes,
            path_type='push_in',
            duration_s=duration_s,
            smoothness=0.8
        )
        
        print(f"[CINEMATIC] ✓ Trajectoire push-in ({n_frames} frames)")
        return path
    
    def cinematic_path_pull_back(self, start_pos: Tuple[float, float, float],
                                 target: Tuple[float, float, float],
                                 duration_s: float = 5.0) -> CinematicPath:
        """
        Génère trajectoire pull-back (recul panoramique).
        
        Args:
            start_pos: Position départ (proche cible)
            target: Point focal fixe
            duration_s: Durée mouvement (secondes)
        
        Returns:
            CinematicPath
        """
        print("[CINEMATIC] Génération trajectoire pull-back...")
        
        n_frames = int(duration_s * self.fps)
        keyframes = []
        
        start = np.array(start_pos)
        focal = np.array(target)
        
        # Direction recul (opposé à target)
        direction = start - focal
        direction = direction / np.linalg.norm(direction)
        
        # Distance recul
        pull_distance = 100.0
        
        for i in range(n_frames):
            t = i / n_frames
            t_eased = self._ease_in_out(t)
            
            # Position = start + direction * distance
            pos = start + direction * pull_distance * t_eased
            
            keyframe = CameraKeyframe(
                frame_index=i,
                position=pos,
                target=focal,
                roll=0.0,
                fov=84.0
            )
            keyframes.append(keyframe)
        
        path = CinematicPath(
            keyframes=keyframes,
            path_type='pull_back',
            duration_s=duration_s,
            smoothness=0.8
        )
        
        print(f"[CINEMATIC] ✓ Trajectoire pull-back ({n_frames} frames)")
        return path
    
    def cinematic_path_pan_reveal(self, start_pos: Tuple[float, float, float],
                                  reveal_target: Tuple[float, float, float],
                                  duration_s: float = 8.0) -> CinematicPath:
        """
        Génère trajectoire reveal (dévoilement progressif).
        
        Caméra fixe, rotation panoramique pour révéler cible.
        
        Args:
            start_pos: Position caméra (fixe)
            reveal_target: Cible à révéler
            duration_s: Durée mouvement (secondes)
        
        Returns:
            CinematicPath
        """
        print("[CINEMATIC] Génération trajectoire reveal...")
        
        n_frames = int(duration_s * self.fps)
        keyframes = []
        
        cam_pos = np.array(start_pos)
        target = np.array(reveal_target)
        
        # Direction initiale (caméra regarde ailleurs)
        initial_dir = np.array([1.0, 0.0, 0.0])
        initial_target = cam_pos + initial_dir * 50
        
        for i in range(n_frames):
            t = i / n_frames
            t_eased = self._ease_in_out(t)
            
            # Interpoler target (reveal progressif)
            current_target = initial_target + (target - initial_target) * t_eased
            
            keyframe = CameraKeyframe(
                frame_index=i,
                position=cam_pos,  # Position fixe
                target=current_target,
                roll=0.0,
                fov=84.0
            )
            keyframes.append(keyframe)
        
        path = CinematicPath(
            keyframes=keyframes,
            path_type='reveal',
            duration_s=duration_s,
            smoothness=0.9
        )
        
        print(f"[CINEMATIC] ✓ Trajectoire reveal ({n_frames} frames)")
        return path
    
    def _ease_in_out(self, t: float) -> float:
        """
        Fonction ease-in-out (smooth acceleration/deceleration).
        
        Args:
            t: Paramètre [0, 1]
        
        Returns:
            Valeur lissée [0, 1]
        """
        if t < 0.5:
            return 2 * t * t
        else:
            return 1 - 2 * (1 - t) * (1 - t)
    
    def apply_color_grade(self, frame_path: str, preset: str = 'cinema',
                         output_path: Optional[str] = None) -> Optional[str]:
        """
        Applique color grading sur une frame.
        
        Args:
            frame_path: Chemin frame PNG
            preset: Preset color grading ('cinema', 'natural', 'dji', 'colorblind')
            output_path: Chemin sortie (optionnel)
        
        Returns:
            Chemin frame graded ou None
        """
        if not PIL_AVAILABLE:
            print("[CINEMATIC] ⚠ PIL requis pour color grading")
            return None
        
        if preset not in COLOR_GRADE_PRESETS:
            print(f"[CINEMATIC] ⚠ Preset inconnu: {preset}")
            preset = 'cinema'
        
        try:
            # Charger image
            img = Image.open(frame_path)
            
            # Récupérer paramètres preset
            params = COLOR_GRADE_PRESETS[preset]
            
            # Contraste
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(params['contrast'])
            
            # Luminosité
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(params['brightness'])
            
            # Saturation
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(params['saturation'])
            
            # Température (ajustement balance blancs)
            if params['temperature'] != 1.0:
                r, g, b = img.split()
                
                # Appliquer température sur canal rouge
                r = ImageEnhance.Brightness(r).enhance(params['temperature'])
                
                img = Image.merge('RGB', (r, g, b))
            
            # Netteté (cinéma, DJI, daltonien)
            if params.get('sharpen', False):
                img = img.filter(ImageFilter.UnsharpMask(radius=1, percent=50))
            
            # Edge enhance (daltonien - renforcer bords)
            if params.get('edge_enhance', False):
                img = img.filter(ImageFilter.EDGE_ENHANCE_MORE)
                
                # Renforcer contraste des bords
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(1.2)
            
            # Sauvegarder
            if output_path:
                img.save(output_path)
                return output_path
            else:
                # Remplacer original
                img.save(frame_path)
                return frame_path
        
        except Exception as e:
            print(f"[CINEMATIC] ⚠ Erreur color grading: {e}")
            return None
    
    def export_video(self, output_path: str, 
                    resolution: Tuple[int, int] = RESOLUTION_FHD,
                    fps: int = FPS_STANDARD,
                    color_grade: str = 'cinema',
                    bitrate: str = '8M') -> bool:
        """
        Exporte vidéo MP4 haute qualité.
        
        Args:
            output_path: Chemin vidéo sortie (.mp4)
            resolution: Résolution (width, height)
            fps: FPS vidéo
            color_grade: Preset color grading
            bitrate: Bitrate vidéo (ex: '8M', '20M')
        
        Returns:
            True si succès
        """
        if not self.frames:
            print("[CINEMATIC] ⚠ Aucune frame à exporter")
            return False
        
        print(f"[CINEMATIC] Export vidéo ({resolution[0]}x{resolution[1]}, {fps} FPS)...")
        
        # Créer dossier temp pour frames graded
        temp_dir = os.path.join(os.path.dirname(output_path), "temp_graded")
        os.makedirs(temp_dir, exist_ok=True)
        
        # Appliquer color grading sur toutes les frames
        graded_frames = []
        total = len(self.frames)
        
        for i, frame_path in enumerate(self.frames):
            # Progress
            progress = int((i / total) * 100)
            print(f"[CINEMATIC] Color grading: {progress}%", end='\r')
            
            # Nom frame graded
            frame_name = os.path.basename(frame_path)
            graded_path = os.path.join(temp_dir, frame_name)
            
            # Appliquer grading
            result = self.apply_color_grade(frame_path, color_grade, graded_path)
            if result:
                graded_frames.append(result)
            else:
                # Copier original si échec
                graded_frames.append(frame_path)
        
        print()  # Nouvelle ligne après progress
        print(f"[CINEMATIC] ✓ Color grading appliqué ({len(graded_frames)} frames)")
        
        # Export vidéo avec ffmpeg
        success = self._export_with_ffmpeg(graded_frames, output_path, resolution, fps, bitrate)
        
        # Nettoyer temp
        try:
            import shutil
            shutil.rmtree(temp_dir)
        except:
            pass
        
        return success
    
    def _export_with_ffmpeg(self, frames: List[str], output_path: str,
                           resolution: Tuple[int, int], fps: int,
                           bitrate: str) -> bool:
        """
        Exporte vidéo avec ffmpeg.
        
        Args:
            frames: Liste chemins frames PNG
            output_path: Chemin vidéo sortie
            resolution: (width, height)
            fps: FPS
            bitrate: Bitrate (ex: '8M')
        
        Returns:
            True si succès
        """
        try:
            # Vérifier ffmpeg disponible
            result = subprocess.run(['ffmpeg', '-version'],
                                  capture_output=True,
                                  timeout=5)
            
            if result.returncode != 0:
                print("[CINEMATIC] ⚠ ffmpeg non disponible")
                return self._export_fallback(frames, output_path, fps)
        
        except (FileNotFoundError, subprocess.TimeoutExpired):
            print("[CINEMATIC] ⚠ ffmpeg non installé")
            return self._export_fallback(frames, output_path, fps)
        
        print("[CINEMATIC] Export avec ffmpeg...")
        
        # Pattern frames
        frame_dir = os.path.dirname(frames[0])
        frame_pattern = os.path.join(frame_dir, "frame_%03d.png")
        
        # Commande ffmpeg
        cmd = [
            'ffmpeg',
            '-y',  # Overwrite
            '-framerate', str(fps),
            '-i', frame_pattern,
            '-c:v', 'libx264',
            '-preset', 'slow',
            '-crf', '18',  # Qualité (18 = haute, 23 = standard)
            '-b:v', bitrate,
            '-vf', f'scale={resolution[0]}:{resolution[1]}',
            '-pix_fmt', 'yuv420p',
            output_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, timeout=300)
            
            if result.returncode == 0:
                print(f"[CINEMATIC] ✓ Vidéo exportée: {output_path}")
                return True
            else:
                print(f"[CINEMATIC] ⚠ Erreur ffmpeg: {result.stderr.decode()}")
                return False
        
        except subprocess.TimeoutExpired:
            print("[CINEMATIC] ⚠ Timeout ffmpeg")
            return False
        except Exception as e:
            print(f"[CINEMATIC] ⚠ Erreur export: {e}")
            return False
    
    def _export_fallback(self, frames: List[str], output_path: str, fps: int) -> bool:
        """
        Export fallback sans ffmpeg (imageio si disponible).
        
        Args:
            frames: Liste frames
            output_path: Chemin sortie
            fps: FPS
        
        Returns:
            True si succès
        """
        print("[CINEMATIC] Fallback: export sans ffmpeg...")
        
        try:
            import imageio
            
            images = []
            for frame_path in frames:
                img = imageio.imread(frame_path)
                images.append(img)
            
            imageio.mimsave(output_path, images, fps=fps)
            print(f"[CINEMATIC] ✓ Vidéo exportée (fallback): {output_path}")
            return True
        
        except ImportError:
            print("[CINEMATIC] ⚠ imageio non disponible - export impossible")
            return False
        except Exception as e:
            print(f"[CINEMATIC] ⚠ Erreur export fallback: {e}")
            return False


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def is_cinematic_available() -> bool:
    """
    Vérifie si moteur cinématique disponible.
    
    Returns:
        True si PIL disponible (minimum)
    """
    return PIL_AVAILABLE


def create_cinematic_from_session(session_dir: str,
                                  output_path: str,
                                  trajectory_type: str = 'auto',
                                  color_grade: str = 'cinema',
                                  resolution: Tuple[int, int] = RESOLUTION_FHD,
                                  fps: int = FPS_STANDARD) -> bool:
    """
    Crée vidéo cinématique depuis session interactive.
    
    Args:
        session_dir: Dossier frames session
        output_path: Chemin vidéo sortie
        trajectory_type: 'auto', 'orbital', 'push_in', 'pull_back', 'reveal'
        color_grade: Preset color grading
        resolution: Résolution vidéo
        fps: FPS
    
    Returns:
        True si succès
    """
    print(f"\n[CINEMATIC] Création vidéo cinématique ({trajectory_type})...")
    
    # Créer moteur
    engine = CinematicEngine(session_dir, fps=fps)
    
    if not engine.frames:
        print("[CINEMATIC] ⚠ Aucune frame trouvée")
        return False
    
    # Stabiliser + lisser (si positions disponibles)
    if engine.positions:
        engine.stabilize_gyro()
        engine.smooth_trajectory()
    
    # Exporter vidéo
    success = engine.export_video(
        output_path=output_path,
        resolution=resolution,
        fps=fps,
        color_grade=color_grade,
        bitrate='10M'
    )
    
    if success:
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"[CINEMATIC] ✓ Vidéo: {output_path}")
        print(f"[CINEMATIC] ✓ Taille: {file_size_mb:.1f} MB")
        print(f"[CINEMATIC] ✓ Résolution: {resolution[0]}x{resolution[1]}")
        print(f"[CINEMATIC] ✓ FPS: {fps}")
        print(f"[CINEMATIC] ✓ Color grade: {color_grade}")
    
    return success


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test Cinematic Engine - PHASE 11 ===")
    print("="*80 + "\n")
    
    print(f"PIL disponible: {PIL_AVAILABLE}")
    print(f"scipy disponible: {SCIPY_AVAILABLE}")
    print(f"Cinematic disponible: {is_cinematic_available()}")
    
    # Test trajectoires
    print("\n[TEST] Génération trajectoires cinématiques...")
    
    engine = CinematicEngine("test_frames", fps=30)
    
    # Orbital
    path = engine.cinematic_path_orbital(center=(0, 0, 50), radius=30, duration_s=5)
    print(f"[TEST] ✓ Orbital: {len(path.keyframes)} keyframes")
    
    # Push-in
    path = engine.cinematic_path_push_in(start_pos=(0, 0, 100), target=(0, 0, 10), duration_s=3)
    print(f"[TEST] ✓ Push-in: {len(path.keyframes)} keyframes")
    
    # Pull-back
    path = engine.cinematic_path_pull_back(start_pos=(0, 0, 20), target=(0, 0, 10), duration_s=4)
    print(f"[TEST] ✓ Pull-back: {len(path.keyframes)} keyframes")
    
    # Reveal
    path = engine.cinematic_path_pan_reveal(start_pos=(0, 0, 50), reveal_target=(100, 100, 30), duration_s=6)
    print(f"[TEST] ✓ Reveal: {len(path.keyframes)} keyframes")
    
    print("\n" + "="*80)
    print("=== Fin test Cinematic Engine ===")
    print("="*80 + "\n")

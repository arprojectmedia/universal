"""
Video Export 4K Premium - DroneLike Prestige
Export vidéo haute qualité 4K UHD avec ffmpeg.

Features:
- Résolution 3840x2160 (4K UHD)
- 60 FPS fluide
- Codec H.264 High Profile
- Bitrate 55 Mbps (qualité professionnelle)
- Audio 320 kbps (si disponible)
- Preset 'slow' pour qualité maximale
- Upscaling intelligent si source < 4K

Architecture:
- export_video_4k(): Fonction principale export
- upscale_frames_4k(): Upscaling frames si nécessaire
- verify_ffmpeg(): Vérification disponibilité ffmpeg
"""

import os
import subprocess
import glob
from typing import Optional, Tuple
import shutil

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("[4K] ⚠ PIL non disponible - pip install Pillow")

try:
    from stabilization_gyro import stabilize_frames, get_recommended_smoothness
    GYRO_AVAILABLE = True
except ImportError:
    GYRO_AVAILABLE = False
    stabilize_frames = None
    get_recommended_smoothness = None
    print("[4K] ⚠ Stabilisation gyro non disponible")

try:
    from lut_cinema import apply_lut, apply_lut_to_frames, get_available_luts
    LUT_AVAILABLE = True
except ImportError:
    LUT_AVAILABLE = False
    apply_lut = None
    apply_lut_to_frames = None
    get_available_luts = None
    print("[4K] ⚠ LUT cinéma non disponible")

try:
    from motion_blur import apply_motion_blur_to_frames, get_recommended_settings
    MOTION_BLUR_AVAILABLE = True
except ImportError:
    MOTION_BLUR_AVAILABLE = False
    apply_motion_blur_to_frames = None
    get_recommended_settings = None
    print("[4K] ⚠ Motion blur non disponible")

try:
    from depth_of_field import apply_dof_to_frames, get_dof_presets
    DOF_AVAILABLE = True
except ImportError:
    DOF_AVAILABLE = False
    apply_dof_to_frames = None
    get_dof_presets = None
    print("[4K] ⚠ Depth of Field non disponible")

try:
    from golden_hour import apply_golden_hour_to_frames, get_golden_hour_presets
    GOLDEN_HOUR_AVAILABLE = True
except ImportError:
    GOLDEN_HOUR_AVAILABLE = False
    apply_golden_hour_to_frames = None
    get_golden_hour_presets = None
    print("[4K] ⚠ Golden Hour non disponible")

try:
    from cinema_rig import apply_cinema_rig_to_frames, get_cinema_rig_presets
    CINEMA_RIG_AVAILABLE = True
except ImportError:
    CINEMA_RIG_AVAILABLE = False
    apply_cinema_rig_to_frames = None
    get_cinema_rig_presets = None
    print("[4K] ⚠ Cinema Rig non disponible")

try:
    from export_8k_ai import export_video_8k_from_4k, UPSCALE_METHOD_LANCZOS
    EXPORT_8K_AVAILABLE = True
except ImportError:
    EXPORT_8K_AVAILABLE = False
    export_video_8k_from_4k = None
    UPSCALE_METHOD_LANCZOS = None
    print("[4K] ⚠ Export 8K AI non disponible")

try:
    from film_grain import apply_film_grain_to_frames, GRAIN_PRESETS
    FILM_GRAIN_AVAILABLE = True
except ImportError:
    FILM_GRAIN_AVAILABLE = False
    apply_film_grain_to_frames = None
    GRAIN_PRESETS = None
    print("[4K] ⚠ Film Grain non disponible")
    print("[4K] ⚠ Cinema Rig non disponible")

# ============================================================================
# CONFIGURATION 4K
# ============================================================================

# Résolution 4K UHD
VIDEO_4K_WIDTH = 3840
VIDEO_4K_HEIGHT = 2160
VIDEO_4K_FPS = 60

# Qualité encoding
VIDEO_4K_BITRATE = "55M"  # 55 Mbps
AUDIO_BITRATE = "320k"    # 320 kbps

# Preset ffmpeg (slow = meilleure qualité, encoding plus long)
FFMPEG_PRESET = "slow"
FFMPEG_CODEC = "libx264"
FFMPEG_PROFILE = "high"

# Répertoire export
EXPORT_4K_DIR = "exports/prestige"
EXPORT_4K_FILENAME = "video_4k.mp4"

# ============================================================================
# VÉRIFICATION FFMPEG
# ============================================================================

def verify_ffmpeg() -> bool:
    """
    Vérifie disponibilité ffmpeg.
    
    Returns:
        True si ffmpeg disponible
    """
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


# ============================================================================
# UPSCALING FRAMES
# ============================================================================

def upscale_frames_4k(frames_dir: str, output_dir: str,
                     enable_gyro: bool = False,
                     gyro_smoothness: float = 30.0,
                     golden_hour: bool = True,
                     golden_hour_intensity: float = 0.7,
                     lut_type: Optional[str] = "cinema",
                     lut_intensity: float = 1.0,
                     cinema_motionblur: bool = True,
                     motionblur_quality: str = "balanced",
                     cinema_dof: bool = True,
                     dof_quality: str = "balanced",
                     cinema_rig: bool = False,
                     cinema_rig_intensity: float = 0.015,
                     film_grain: bool = False,
                     film_grain_preset: str = "medium") -> bool:
    """
    Upscale frames vers 4K si résolution source inférieure.
    GOLDEN HOUR: Correction colorimétrique avant pipeline.
    GYRO: Stabilisation gyro optionnelle.
    LUT: LUT cinéma optionnelle après Golden Hour.
    MOTION BLUR: Motion blur cinéma après LUT.
    DOF: Depth of Field cinématographique après motion blur.
    CINEMA RIG: Micro-shakes organiques JUSTE AVANT upscaling final.
    FILM GRAIN: Grain Kodak Vision3 JUSTE AVANT upscaling final.
    
    Args:
        frames_dir: Dossier frames source
        output_dir: Dossier frames 4K
        enable_gyro: Activer stabilisation gyro (défaut: False)
        gyro_smoothness: Lissage stabilisation 1-100 (défaut: 30)
        golden_hour: Activer Golden Hour AI (défaut: True)
        golden_hour_intensity: Intensité Golden Hour 0.0-1.0 (défaut: 0.7)
        lut_type: Type de LUT ("cinema", "gold", "neutral", None)
        lut_intensity: Intensité LUT 0.0-1.0 (défaut: 1.0)
        cinema_motionblur: Activer motion blur cinéma (défaut: True)
        motionblur_quality: Qualité motion blur ("fast", "balanced", "quality")
        cinema_dof: Activer Depth of Field (défaut: True)
        dof_quality: Qualité DOF ("fast", "balanced", "cinematic")
        cinema_rig: Activer Cinema Rig micro-shakes (défaut: False)
        cinema_rig_intensity: Intensité shakes 0.01-0.03 (défaut: 0.015 = 1.5%)
        film_grain: Activer Film Grain Kodak Vision3 (défaut: False)
        film_grain_preset: Preset grain ("fine", "medium", "heavy")
    
    Returns:
        True si succès
    """
    if not PIL_AVAILABLE:
        print("[4K] ⚠ PIL requis pour upscaling")
        return False
    
    print(f"[4K] Upscaling frames vers {VIDEO_4K_WIDTH}x{VIDEO_4K_HEIGHT}...")
    
    # Créer dossier output
    os.makedirs(output_dir, exist_ok=True)
    
    # Lister frames
    frame_files = sorted(glob.glob(os.path.join(frames_dir, "*.png")))
    
    if not frame_files:
        frame_files = sorted(glob.glob(os.path.join(frames_dir, "*.jpg")))
    
    if not frame_files:
        print("[4K] ⚠ Aucune frame trouvée")
        return False
    
    # GOLDEN HOUR AI (optionnel, AVANT TOUT LE PIPELINE)
    frames_to_process = []
    if golden_hour and GOLDEN_HOUR_AVAILABLE and len(frame_files) > 0:
        print("\n[4K] 🌅 Activation Golden Hour AI...")
        print(f"[4K] Intensité: {golden_hour_intensity*100:.0f}%")
        
        # Charger frames
        import numpy as np
        for frame_path in frame_files:
            try:
                img = Image.open(frame_path)
                frame_array = np.array(img)
                frames_to_process.append(frame_array)
            except Exception as e:
                print(f"[4K] ⚠ Erreur chargement {frame_path}: {e}")
                frames_to_process = []
                break
        
        # Appliquer Golden Hour
        if frames_to_process:
            try:
                frames_to_process = apply_golden_hour_to_frames(
                    frames_to_process,
                    intensity=golden_hour_intensity,
                    preset="balanced",
                    verbose=True
                )
                print("[4K] ✓ Golden Hour AI appliqué\n")
            except Exception as e:
                print(f"[4K] ⚠ Erreur Golden Hour: {e}")
                print("[4K] Continuation sans Golden Hour...\n")
                frames_to_process = []  # Réinitialiser
    elif golden_hour and not GOLDEN_HOUR_AVAILABLE:
        print("[4K] ⚠ Golden Hour demandé mais module non disponible")
    
    # PHASE A : STABILISATION GYRO (optionnelle)
    if enable_gyro and GYRO_AVAILABLE and len(frame_files) > 1:
        print("\n[4K] 🎬 Activation Stabilisation Gyro PRO...")
        print(f"[4K] Smoothness: {gyro_smoothness}")
        
        # Charger frames si pas déjà fait (Golden Hour)
        if not frames_to_process:
            import numpy as np
            for frame_path in frame_files:
                try:
                    img = Image.open(frame_path)
                    frame_array = np.array(img)
                    frames_to_process.append(frame_array)
                except Exception as e:
                    print(f"[4K] ⚠ Erreur chargement {frame_path}: {e}")
                    frames_to_process = []  # Annuler stabilisation si erreur
                    break
        
        # Appliquer stabilisation
        if frames_to_process:
            try:
                frames_to_process = stabilize_frames(
                    frames_to_process, 
                    smoothness=gyro_smoothness,
                    verbose=True
                )
                print("[4K] ✓ Stabilisation gyro complétée\n")
            except Exception as e:
                print(f"[4K] ⚠ Erreur stabilisation: {e}")
                print("[4K] Continuation sans stabilisation...\n")
                frames_to_process = []  # Utiliser frames originales
    elif enable_gyro and not GYRO_AVAILABLE:
        print("[4K] ⚠ Stabilisation gyro demandée mais module non disponible")
    elif enable_gyro and len(frame_files) <= 1:
        print("[4K] ⚠ Stabilisation gyro ignorée (1 seule frame)")
    
    # PHASE B : LUT CINÉMA (optionnelle, APRÈS stabilisation)
    if lut_type and lut_type.lower() != "none" and LUT_AVAILABLE and frames_to_process:
        print(f"\n[4K] 🎨 Activation LUT Cinéma : {lut_type}")
        print(f"[4K] Intensité: {lut_intensity*100:.0f}%")
        
        try:
            frames_to_process = apply_lut_to_frames(
                frames_to_process,
                lut_type=lut_type,
                intensity=lut_intensity,
                verbose=True
            )
            print("[4K] ✓ LUT cinéma appliquée\n")
        except Exception as e:
            print(f"[4K] ⚠ Erreur LUT cinéma: {e}")
            print("[4K] Continuation sans LUT...\n")
    elif lut_type and not LUT_AVAILABLE:
        print("[4K] ⚠ LUT cinéma demandée mais module non disponible")
    
    # MOTION BLUR CINÉMA (optionnel, APRÈS LUT)
    if cinema_motionblur and MOTION_BLUR_AVAILABLE and frames_to_process and len(frames_to_process) > 1:
        print(f"\n[4K] 🎥 Activation Motion Blur Cinéma")
        print(f"[4K] Qualité: {motionblur_quality}")
        
        try:
            # Récupérer settings recommandés
            settings = get_recommended_settings(fps=60, quality=motionblur_quality)
            
            frames_to_process = apply_motion_blur_to_frames(
                frames_to_process,
                shutter_angle=settings["shutter_angle"],
                samples=settings["samples"],
                intensity=settings["intensity"],
                mode=settings["mode"],
                verbose=True
            )
            print("[4K] ✓ Motion blur cinéma appliqué\n")
        except Exception as e:
            print(f"[4K] ⚠ Erreur motion blur: {e}")
            print("[4K] Continuation sans motion blur...\n")
    elif cinema_motionblur and not MOTION_BLUR_AVAILABLE:
        print("[4K] ⚠ Motion blur demandé mais module non disponible")
    elif cinema_motionblur and len(frames_to_process) <= 1:
        print("[4K] ⚠ Motion blur ignoré (1 seule frame)")
    
    # DEPTH OF FIELD CINÉMATOGRAPHIQUE (optionnel, APRÈS MOTION BLUR)
    if cinema_dof and DOF_AVAILABLE and frames_to_process and len(frames_to_process) > 0:
        print(f"\n[4K] 📷 Activation Depth of Field Cinématographique")
        print(f"[4K] Qualité: {dof_quality}")
        
        try:
            # Récupérer preset DOF
            dof_preset = get_dof_presets(quality=dof_quality)
            
            frames_to_process = apply_dof_to_frames(
                frames_to_process,
                aperture=dof_preset["aperture"],
                focal_length=dof_preset["focal_length"],
                focus_distance=dof_preset["focus_distance"],
                bokeh_quality=dof_preset["bokeh_quality"],
                focus_tracking=dof_preset["focus_tracking"],
                verbose=True
            )
            print("[4K] ✓ Depth of Field appliqué\n")
        except Exception as e:
            print(f"[4K] ⚠ Erreur DOF: {e}")
            print("[4K] Continuation sans DOF...\n")
    elif cinema_dof and not DOF_AVAILABLE:
        print("[4K] ⚠ DOF demandé mais module non disponible")
    
    # CINEMA RIG MICRO-SHAKES (optionnel, JUSTE AVANT UPSCALING)
    if cinema_rig and CINEMA_RIG_AVAILABLE and frames_to_process and len(frames_to_process) > 1:
        print(f"\n[4K] 🎬 Activation Cinema Camera Rig")
        print(f"[4K] Shake intensity: {cinema_rig_intensity:.3f} ({cinema_rig_intensity*100:.1f}%)")
        
        try:
            frames_to_process = apply_cinema_rig_to_frames(
                frames_to_process,
                shake_intensity=cinema_rig_intensity,
                breathing_amount=cinema_rig_intensity * 0.3,  # 30% de l'intensité shake
                roll_intensity=cinema_rig_intensity * 0.15,   # 15% de l'intensité shake
                quality="balanced",
                verbose=True
            )
            print("[4K] ✓ Cinema Rig appliqué\n")
        except Exception as e:
            print(f"[4K] ⚠ Erreur Cinema Rig: {e}")
            print("[4K] Continuation sans Cinema Rig...\n")
    elif cinema_rig and not CINEMA_RIG_AVAILABLE:
        print("[4K] ⚠ Cinema Rig demandé mais module non disponible")
    elif cinema_rig and len(frames_to_process) <= 1:
        print("[4K] ⚠ Cinema Rig ignoré (1 seule frame)")
    
    # FILM GRAIN KODAK VISION3 (optionnel, JUSTE AVANT UPSCALING)
    if film_grain and FILM_GRAIN_AVAILABLE and frames_to_process:
        print(f"\n[4K] 🎞 Activation Film Grain Kodak Vision3")
        print(f"[4K] Preset: {film_grain_preset}")
        
        try:
            frames_to_process = apply_film_grain_to_frames(
                frames_to_process,
                preset=film_grain_preset,
                verbose=True
            )
            print("[4K] ✓ Film Grain appliqué\n")
        except Exception as e:
            print(f"[4K] ⚠ Erreur Film Grain: {e}")
            print("[4K] Continuation sans Film Grain...\n")
    elif film_grain and not FILM_GRAIN_AVAILABLE:
        print("[4K] ⚠ Film Grain demandé mais module non disponible")
    
    print(f"[4K] Traitement {len(frame_files)} frames...")
    
    # Vérifier résolution première frame
    first_img = Image.open(frame_files[0])
    src_width, src_height = first_img.size
    
    print(f"[4K] Résolution source: {src_width}x{src_height}")
    
    # Si déjà 4K, copier directement
    if src_width == VIDEO_4K_WIDTH and src_height == VIDEO_4K_HEIGHT:
        print("[4K] Frames déjà en 4K - copie directe")
        for frame_file in frame_files:
            shutil.copy(frame_file, output_dir)
        return True
    
    # Upscaling requis
    print(f"[4K] Upscaling requis: {src_width}x{src_height} → {VIDEO_4K_WIDTH}x{VIDEO_4K_HEIGHT}")
    
    for i, frame_file in enumerate(frame_files):
        try:
            # Charger frame (stabilisée si disponible, sinon originale)
            if frames_to_process:
                # Utiliser frame stabilisée déjà en mémoire
                frame_array = frames_to_process[i]
                img = Image.fromarray(frame_array)
            else:
                # Charger depuis fichier original
                img = Image.open(frame_file)
            
            # Upscale avec LANCZOS (haute qualité)
            img_4k = img.resize(
                (VIDEO_4K_WIDTH, VIDEO_4K_HEIGHT),
                Image.Resampling.LANCZOS
            )
            
            # Sauvegarder
            filename = os.path.basename(frame_file)
            output_path = os.path.join(output_dir, filename)
            img_4k.save(output_path, quality=95)
            
            # Progress
            if (i + 1) % 10 == 0 or i == len(frame_files) - 1:
                progress = (i + 1) / len(frame_files) * 100
                print(f"[4K] Upscaling: {progress:.1f}%", end='\r')
        
        except Exception as e:
            print(f"\n[4K] ⚠ Erreur frame {filename}: {e}")
            continue
    
    print(f"\n[4K] ✓ {len(frame_files)} frames upscalées en 4K")
    return True


# ============================================================================
# EXPORT VIDÉO 4K
# ============================================================================

def export_video_4k(frames_dir: str, 
                   output_path: Optional[str] = None,
                   fps: int = VIDEO_4K_FPS,
                   audio_file: Optional[str] = None,
                   bitrate: str = None,
                   ffmpeg_preset: str = None,
                   enable_gyro: bool = True,
                   gyro_smoothness: float = 30.0,
                   golden_hour: bool = True,
                   golden_hour_intensity: float = 0.7,
                   lut_type: Optional[str] = "cinema",
                   lut_intensity: float = 1.0,
                   cinema_motionblur: bool = True,
                   motionblur_quality: str = "balanced",
                   cinema_dof: bool = True,
                   dof_quality: str = "balanced",
                   cinema_rig: bool = False,
                   cinema_rig_intensity: float = 0.015,
                   film_grain: bool = False,
                   film_grain_preset: str = "medium",
                   perf_profile: str = "BALANCED") -> Tuple[bool, str]:
    """
    Exporte vidéo 4K depuis frames (Phase P6: support presets Cinema Rig).
    GOLDEN HOUR: Correction colorimétrique tons chauds + bloom.
    GYRO: Stabilisation Gyro PRO intégrée.
    LUT: LUT Cinéma après Golden Hour.
    MOTION BLUR: Motion blur cinéma après LUT.
    DOF: Depth of Field cinématographique après motion blur.
    CINEMA RIG: Micro-shakes organiques juste avant upscaling.
    FILM GRAIN: Grain organique Kodak Vision3.
    
    Phase P6: bitrate et ffmpeg_preset peuvent être override via presets.
    Phase P7.3: perf_profile optimise threads/GPU (ZÉRO breaking change).
    
    Args:
        frames_dir: Dossier contenant frames PNG/JPG
        output_path: Chemin sortie (optionnel)
        fps: FPS vidéo (défaut: 60)
        audio_file: Fichier audio optionnel
        bitrate: Bitrate vidéo (ex: "55M", None=défaut 55M)
        ffmpeg_preset: Preset FFmpeg (None=défaut "slow")
        enable_gyro: Activer stabilisation gyro PRO (défaut: True)
        gyro_smoothness: Lissage stabilisation 1-100 (défaut: 30=équilibré)
        golden_hour: Activer Golden Hour AI (défaut: True)
        golden_hour_intensity: Intensité Golden Hour 0.0-1.0 (défaut: 0.7)
        lut_type: Type LUT ("cinema", "gold", "neutral", None)
        lut_intensity: Intensité LUT 0.0-1.0 (défaut: 1.0)
        cinema_motionblur: Activer motion blur cinéma (défaut: True)
        motionblur_quality: Qualité motion blur ("fast", "balanced", "quality")
        cinema_dof: Activer Depth of Field (défaut: True)
        dof_quality: Qualité DOF ("fast", "balanced", "cinematic")
        cinema_rig: Activer Cinema Rig micro-shakes (défaut: False)
        cinema_rig_intensity: Intensité shakes 0.01-0.03 (défaut: 0.015)
        film_grain: Activer Film Grain Kodak Vision3 (défaut: False)
        film_grain_preset: Preset grain ("fine", "medium", "heavy")
        perf_profile: Profil performance "SAFE"/"BALANCED"/"TURBO" (défaut: "BALANCED")
                     [PHASE P7.3] Optimise threads FFmpeg + GPU si TURBO
    
    Returns:
        (succès, chemin_vidéo)
    """
    # Phase P7.3: Détecter hardware et appliquer profil de performance
    try:
        from core.performance_optimizer import get_hardware_info, get_best_profile
        hw = get_hardware_info()
        profile = get_best_profile(hw, perf_profile)
        
        # Override preset si pas fourni explicitement
        if ffmpeg_preset is None:
            actual_preset = profile.ffmpeg_preset
            print(f"[P7.3] Profil {profile.name}: preset={profile.ffmpeg_preset}, threads={profile.max_threads}")
        else:
            actual_preset = ffmpeg_preset
            print(f"[P7.3] Preset manuel: {ffmpeg_preset} (profil {profile.name} ignoré)")
        
        # Stocker threads pour FFmpeg
        perf_threads = profile.max_threads
        perf_use_gpu = profile.use_gpu
        perf_gpu_codec = profile.gpu_codec
        
    except ImportError:
        # Fallback: comportement legacy si performance_optimizer absent
        print("[P7.3] ⚠ performance_optimizer non disponible - mode legacy")
        actual_preset = ffmpeg_preset if ffmpeg_preset is not None else FFMPEG_PRESET
        perf_threads = 4  # Default safe
        perf_use_gpu = False
        perf_gpu_codec = None
    
    # Phase P6: Résoudre bitrate (override ou défaut)
    actual_bitrate = bitrate if bitrate is not None else VIDEO_4K_BITRATE
    
    print("\n" + "="*80)
    print("=== EXPORT VIDÉO 4K UHD PREMIUM ===")
    print("="*80 + "\n")
    
    # Vérifier ffmpeg
    if not verify_ffmpeg():
        print("[4K] ✗ ffmpeg non trouvé dans PATH")
        print("[4K] Installer: https://ffmpeg.org/download.html")
        return False, ""
    
    print("[4K] ✓ ffmpeg disponible")
    
    # Vérifier frames
    if not os.path.exists(frames_dir):
        print(f"[4K] ✗ Dossier frames introuvable: {frames_dir}")
        return False, ""
    
    # Créer dossier export
    os.makedirs(EXPORT_4K_DIR, exist_ok=True)
    
    # Chemin output
    if output_path is None:
        output_path = os.path.join(EXPORT_4K_DIR, EXPORT_4K_FILENAME)
    
    # Upscaling frames si nécessaire
    frames_4k_dir = os.path.join(EXPORT_4K_DIR, "frames_4k_temp")
    
    print("[4K] Préparation frames 4K...")
    if golden_hour and GOLDEN_HOUR_AVAILABLE:
        print(f"[4K] 🌅 Golden Hour AI activé: {golden_hour_intensity*100:.0f}%")
    if enable_gyro and GYRO_AVAILABLE:
        print(f"[4K] 🎯 Stabilisation Gyro PRO activée (smoothness={gyro_smoothness})")
    if lut_type and lut_type.lower() != "none" and LUT_AVAILABLE:
        print(f"[4K] 🎨 LUT Cinéma activée: {lut_type} ({lut_intensity*100:.0f}%)")
    if cinema_motionblur and MOTION_BLUR_AVAILABLE:
        print(f"[4K] 🎥 Motion Blur Cinéma activé: {motionblur_quality}")
    if cinema_dof and DOF_AVAILABLE:
        print(f"[4K] 📷 Depth of Field activé: {dof_quality}")
    if cinema_rig and CINEMA_RIG_AVAILABLE:
        print(f"[4K] 🎬 Cinema Rig activé: intensity {cinema_rig_intensity:.3f}")
    if film_grain and FILM_GRAIN_AVAILABLE:
        print(f"[4K] 🎞 Film Grain activé: {film_grain_preset}")
    
    if not upscale_frames_4k(frames_dir, frames_4k_dir, 
                            enable_gyro=enable_gyro, 
                            gyro_smoothness=gyro_smoothness,
                            golden_hour=golden_hour,
                            golden_hour_intensity=golden_hour_intensity,
                            lut_type=lut_type,
                            lut_intensity=lut_intensity,
                            cinema_motionblur=cinema_motionblur,
                            motionblur_quality=motionblur_quality,
                            cinema_dof=cinema_dof,
                            dof_quality=dof_quality,
                            cinema_rig=cinema_rig,
                            cinema_rig_intensity=cinema_rig_intensity,
                            film_grain=film_grain,
                            film_grain_preset=film_grain_preset):
        print("[4K] ✗ Erreur préparation frames")
        return False, ""
    
    # Pattern frames
    frame_pattern = os.path.join(frames_4k_dir, "frame_%03d.png")
    
    # Vérifier pattern existe
    test_files = glob.glob(os.path.join(frames_4k_dir, "*.png"))
    if not test_files:
        test_files = glob.glob(os.path.join(frames_4k_dir, "*.jpg"))
        if test_files:
            frame_pattern = os.path.join(frames_4k_dir, "frame_%03d.jpg")
    
    if not test_files:
        print("[4K] ✗ Aucune frame trouvée après upscaling")
        return False, ""
    
    print(f"[4K] ✓ {len(test_files)} frames 4K prêtes")
    
    # Commande ffmpeg
    print(f"[4K] Encoding vidéo 4K UHD ({VIDEO_4K_WIDTH}x{VIDEO_4K_HEIGHT}, {fps} FPS)...")
    
    # Phase P7.3: Utiliser GPU si profil TURBO
    if perf_use_gpu and perf_gpu_codec:
        codec = perf_gpu_codec  # h264_nvenc, hevc_nvenc, etc.
        print(f"[P7.3] 🚀 GPU Encoding: {codec} (Profil {perf_profile})")
        print(f"[P7.3] Threads: {perf_threads}")
        
        ffmpeg_cmd = [
            "ffmpeg",
            "-y",  # Overwrite
            "-framerate", str(fps),
            "-i", frame_pattern,
            "-c:v", codec,  # GPU codec
            "-preset", actual_preset,
            "-b:v", actual_bitrate,
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            "-threads", str(perf_threads),  # P7.3: threads optimisés
        ]
    else:
        # CPU encoding (legacy/BALANCED/SAFE)
        print(f"[4K] Codec: {FFMPEG_CODEC}, Profile: {FFMPEG_PROFILE}, Preset: {actual_preset}")
        print(f"[P7.3] Threads: {perf_threads} (CPU encoding)")
        
        ffmpeg_cmd = [
            "ffmpeg",
            "-y",  # Overwrite
            "-framerate", str(fps),
            "-i", frame_pattern,
            "-c:v", FFMPEG_CODEC,
            "-profile:v", FFMPEG_PROFILE,
            "-preset", actual_preset,
            "-b:v", actual_bitrate,
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            "-threads", str(perf_threads),  # P7.3: threads optimisés
        ]
    
    print(f"[4K] Bitrate: {actual_bitrate}")
    
    # Audio optionnel
    if audio_file and os.path.exists(audio_file):
        print(f"[4K] Ajout audio: {audio_file}")
        ffmpeg_cmd.extend([
            "-i", audio_file,
            "-c:a", "aac",
            "-b:a", AUDIO_BITRATE,
            "-shortest"  # Sync durée vidéo/audio
        ])
    
    # Output
    ffmpeg_cmd.append(output_path)
    
    # Exécuter ffmpeg
    try:
        print("[4K] Export 4K en cours...")
        print("[4K] (Preset 'slow' : peut prendre plusieurs minutes)")
        
        result = subprocess.run(
            ffmpeg_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=600  # 10 min max
        )
        
        if result.returncode != 0:
            print(f"[4K] ✗ Erreur ffmpeg:")
            print(result.stderr.decode('utf-8', errors='ignore')[-500:])
            return False, ""
        
        # Vérifier fichier créé
        if not os.path.exists(output_path):
            print("[4K] ✗ Fichier vidéo non créé")
            return False, ""
        
        # Stats
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        
        print("\n" + "="*80)
        print("[4K] ✓✓✓ EXPORT 4K RÉUSSI ✓✓✓")
        print("="*80)
        print(f"[4K] Fichier: {output_path}")
        print(f"[4K] Taille: {file_size_mb:.1f} MB")
        print(f"[4K] Résolution: {VIDEO_4K_WIDTH}x{VIDEO_4K_HEIGHT}")
        print(f"[4K] FPS: {fps}")
        print(f"[4K] Codec: {FFMPEG_CODEC} ({FFMPEG_PROFILE})")
        print(f"[4K] Bitrate: {actual_bitrate}")
        print("="*80 + "\n")
        
        # Cleanup frames temporaires
        try:
            shutil.rmtree(frames_4k_dir)
            print("[4K] ✓ Frames temporaires supprimées")
        except:
            pass
        
        return True, output_path
    
    except subprocess.TimeoutExpired:
        print("[4K] ✗ Timeout ffmpeg (> 10 min)")
        return False, ""
    
    except Exception as e:
        print(f"[4K] ✗ Erreur export: {e}")
        import traceback
        traceback.print_exc()
        return False, ""


# ============================================================================
# FONCTION HELPER POUR INTÉGRATION
# ============================================================================

def export_prestige_4k(session_dir: str,
                      preset_name: str = "STANDARD",
                      enable_gyro: bool = None,
                      gyro_smoothness: float = None,
                      golden_hour: bool = None,
                      golden_hour_intensity: float = None,
                      lut_type: Optional[str] = None,
                      lut_intensity: float = None,
                      cinema_motionblur: bool = None,
                      motionblur_quality: str = None,
                      cinema_dof: bool = None,
                      dof_quality: str = None,
                      cinema_rig: bool = None,
                      cinema_rig_intensity: float = None,
                      film_grain: bool = None,
                      film_grain_preset: str = None,
                      perf_profile: str = "BALANCED") -> bool:
    """
    Export 4K depuis session MODE PRESTIGE avec support des presets Cinema Rig (Phase P6).
    
    Phase P6: Si preset_name est fourni, utilise cinema_rig_config pour déterminer
    automatiquement les paramètres. Les paramètres explicites ont priorité.
    
    Phase P7.3: perf_profile optimise threads/GPU (ZÉRO breaking change).
    
    Presets disponibles:
    - ECO: Preview rapide (FHD, minimal effects)
    - STANDARD: Production standard (comportement actuel) [DÉFAUT]
    - CINEMA: Tournage professionnel (4K, full effects)
    - ULTRA: Qualité maximale (8K, tous effets)
    
    Args:
        session_dir: Dossier session contenant frames/
        preset_name: Preset Cinema Rig (ECO/STANDARD/CINEMA/ULTRA)
        enable_gyro: Activer stabilisation gyro (None = depuis preset)
        gyro_smoothness: Lissage stabilisation 1-100 (None = depuis preset)
        golden_hour: Activer Golden Hour AI (None = depuis preset)
        golden_hour_intensity: Intensité Golden Hour 0.0-1.0 (None = depuis preset)
        lut_type: Type LUT ("cinema", "gold", "neutral", None = depuis preset)
        lut_intensity: Intensité LUT 0.0-1.0 (None = depuis preset)
        cinema_motionblur: Activer motion blur cinéma (None = depuis preset)
        motionblur_quality: Qualité motion blur (None = depuis preset)
        cinema_dof: Activer Depth of Field (None = depuis preset)
        dof_quality: Qualité DOF (None = depuis preset)
        cinema_rig: Activer Cinema Rig micro-shakes (None = depuis preset)
        cinema_rig_intensity: Intensité shakes (None = depuis preset)
        film_grain: Activer Film Grain Kodak Vision3 (None = depuis preset)
        film_grain_preset: Preset grain (None = depuis preset)
        perf_profile: Profil performance "SAFE"/"BALANCED"/"TURBO" (défaut: "BALANCED")
                     [PHASE P7.3] Optimise threads FFmpeg + GPU si TURBO
    
    Returns:
        True si succès
    """
    # Phase P6: Charger config depuis preset si disponible
    try:
        from cinema_rig_config import get_preset
        preset_config = get_preset(preset_name)
        use_preset_config = True
        print(f"[4K] ✓ Configuration chargée depuis preset: {preset_name}")
    except ImportError:
        print(f"[4K] ⚠ cinema_rig_config non disponible - utilisation paramètres par défaut")
        preset_config = {}
        use_preset_config = False
    
    # Résoudre les paramètres: explicite > preset > défaut legacy
    if use_preset_config:
        # Résolution gyro
        enable_gyro = enable_gyro if enable_gyro is not None else preset_config.get("enable_gyro_stabilization", True)
        gyro_smoothness = gyro_smoothness if gyro_smoothness is not None else preset_config.get("gyro_smoothness", 30.0)
        
        # Résolution Golden Hour
        golden_hour = golden_hour if golden_hour is not None else preset_config.get("enable_golden_hour", False)
        golden_hour_intensity = golden_hour_intensity if golden_hour_intensity is not None else preset_config.get("golden_hour_intensity", 0.7)
        
        # Résolution LUT
        lut_enabled = preset_config.get("enable_lut_cinema", False)
        lut_type = lut_type if lut_type is not None else ("cinema" if lut_enabled else None)
        lut_intensity = lut_intensity if lut_intensity is not None else 1.0
        
        # Résolution Motion Blur
        cinema_motionblur = cinema_motionblur if cinema_motionblur is not None else preset_config.get("enable_motion_blur", False)
        motionblur_quality = motionblur_quality if motionblur_quality is not None else "balanced"
        
        # Résolution DOF
        cinema_dof = cinema_dof if cinema_dof is not None else preset_config.get("enable_depth_of_field", False)
        dof_quality = dof_quality if dof_quality is not None else preset_config.get("dof_bokeh_quality", "balanced")
        
        # Résolution Cinema Rig
        cinema_rig = cinema_rig if cinema_rig is not None else preset_config.get("enable_cinema_rig", False)
        cinema_rig_intensity = cinema_rig_intensity if cinema_rig_intensity is not None else preset_config.get("shake_intensity", 0.015)
        
        # Résolution Film Grain
        film_grain = film_grain if film_grain is not None else preset_config.get("enable_film_grain", False)
        film_grain_preset = film_grain_preset if film_grain_preset is not None else "medium"
    else:
        # Fallback: comportement legacy (STANDARD)
        enable_gyro = enable_gyro if enable_gyro is not None else True
        gyro_smoothness = gyro_smoothness if gyro_smoothness is not None else 30.0
        golden_hour = golden_hour if golden_hour is not None else False
        golden_hour_intensity = golden_hour_intensity if golden_hour_intensity is not None else 0.7
        lut_type = lut_type if lut_type is not None else None
        lut_intensity = lut_intensity if lut_intensity is not None else 1.0
        cinema_motionblur = cinema_motionblur if cinema_motionblur is not None else False
        motionblur_quality = motionblur_quality if motionblur_quality is not None else "balanced"
        cinema_dof = cinema_dof if cinema_dof is not None else False
        dof_quality = dof_quality if dof_quality is not None else "balanced"
        cinema_rig = cinema_rig if cinema_rig is not None else False
        cinema_rig_intensity = cinema_rig_intensity if cinema_rig_intensity is not None else 0.015
        film_grain = film_grain if film_grain is not None else False
        film_grain_preset = film_grain_preset if film_grain_preset is not None else "medium"
    
    # Phase P6: Extraire paramètres export depuis preset
    if use_preset_config:
        fps = preset_config.get("fps", VIDEO_4K_FPS)
        bitrate = f"{preset_config.get('bitrate_4k_mbps', 55)}M"
        ffmpeg_preset_export = preset_config.get("ffmpeg_preset_4k", "slow")
    else:
        # Legacy: utiliser les défauts du module
        fps = VIDEO_4K_FPS
        bitrate = None  # export_video_4k utilisera VIDEO_4K_BITRATE
        ffmpeg_preset_export = None  # export_video_4k utilisera FFMPEG_PRESET
    
    frames_dir = os.path.join(session_dir, "frames")
    
    if not os.path.exists(frames_dir):
        # Tenter dossier preview_frames
        frames_dir = os.path.join(session_dir, "preview_frames")
    
    if not os.path.exists(frames_dir):
        print(f"[4K] ⚠ Dossier frames introuvable: {session_dir}")
        return False
    
    # Nom output basé sur session
    session_name = os.path.basename(session_dir)
    output_filename = f"video_4k_{session_name}.mp4"
    output_path = os.path.join(EXPORT_4K_DIR, output_filename)
    
    # Export avec Golden Hour + gyro + LUT cinéma + motion blur + DOF + Cinema Rig + Film Grain
    success, video_path = export_video_4k(
        frames_dir=frames_dir,
        output_path=output_path,
        fps=fps,
        bitrate=bitrate,
        ffmpeg_preset=ffmpeg_preset_export,
        enable_gyro=enable_gyro,
        gyro_smoothness=gyro_smoothness,
        golden_hour=golden_hour,
        golden_hour_intensity=golden_hour_intensity,
        lut_type=lut_type,
        lut_intensity=lut_intensity,
        cinema_motionblur=cinema_motionblur,
        motionblur_quality=motionblur_quality,
        cinema_dof=cinema_dof,
        dof_quality=dof_quality,
        cinema_rig=cinema_rig,
        cinema_rig_intensity=cinema_rig_intensity,
        film_grain=film_grain,
        film_grain_preset=film_grain_preset,
        perf_profile=perf_profile)  # P7.3: passer profil performance
    
    return success


# ============================================================================
# FONCTION EXPORT 8K PRESTIGE
# ============================================================================

def export_prestige_8k(
    frames_4k_dir: str,
    output_video_8k: str,
    fps: int = VIDEO_4K_FPS,
    audio_file: Optional[str] = None,
    upscale_method: str = "lanczos",
    sharpen: bool = True,
    sharpen_strength: float = 0.3,
    crf: int = 20,
    preset: str = "medium",
    keep_frames: bool = False
) -> bool:
    """
    Export 8K depuis frames 4K avec upscaling AI.
    
    Args:
        frames_4k_dir: Dossier frames 4K source
        output_video_8k: Chemin vidéo 8K output
        fps: Frame rate
        audio_file: Audio optionnel
        upscale_method: "lanczos", "edsr", "realesrgan"
        sharpen: Appliquer sharpening adaptatif
        sharpen_strength: Force sharpening 0.0-1.0
        crf: Qualité H.265 (18-28, 20 recommandé)
        preset: Preset encoding H.265
        keep_frames: Conserver frames 8K
    
    Returns:
        True si succès
    """
    if not EXPORT_8K_AVAILABLE:
        print("[8K] ✗ Module export_8k_ai non disponible")
        return False
    
    if not os.path.exists(frames_4k_dir):
        print(f"[8K] ✗ Dossier 4K introuvable: {frames_4k_dir}")
        return False
    
    # Export 8K
    success, video_path = export_video_8k_from_4k(
        frames_4k_dir=frames_4k_dir,
        output_video_8k=output_video_8k,
        fps=fps,
        audio_file=audio_file,
        upscale_method=upscale_method,
        sharpen=sharpen,
        sharpen_strength=sharpen_strength,
        crf=crf,
        preset=preset,
        keep_frames=keep_frames,
        verbose=True
    )
    
    return success


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test Export Vidéo 4K Premium ===")
    print("="*80 + "\n")
    
    # Vérifier ffmpeg
    ffmpeg_ok = verify_ffmpeg()
    print(f"ffmpeg disponible: {ffmpeg_ok}")
    
    if not ffmpeg_ok:
        print("\n[ERR] ffmpeg requis pour export 4K")
        print("Installer: https://ffmpeg.org/download.html")
        exit(1)
    
    # Test upscaling (créer frames test)
    print("\n[TEST] Création frames test...")
    test_dir = "test_frames_temp"
    os.makedirs(test_dir, exist_ok=True)
    
    if PIL_AVAILABLE:
        # Créer 5 frames test 1920x1080
        for i in range(5):
            img = Image.new('RGB', (1920, 1080), color=(100, 150, 200))
            img.save(os.path.join(test_dir, f"frame_{i:03d}.png"))
        
        print("✓ 5 frames test créées (1920x1080)")
        
        # Test upscaling
        print("\n[TEST] Upscaling vers 4K...")
        upscale_ok = upscale_frames_4k(test_dir, "test_frames_4k_temp")
        
        if upscale_ok:
            print("✓ Upscaling réussi")
            
            # Test export vidéo
            print("\n[TEST] Export vidéo 4K...")
            success, video_path = export_video_4k(
                "test_frames_4k_temp",
                "test_video_4k.mp4",
                fps=30
            )
            
            if success:
                print("\n✓ Tous les tests réussis!")
                print(f"✓ Vidéo test: {video_path}")
                
                # Cleanup
                try:
                    shutil.rmtree(test_dir)
                    shutil.rmtree("test_frames_4k_temp")
                    os.remove("test_video_4k.mp4")
                    print("✓ Fichiers test supprimés")
                except:
                    pass
            else:
                print("\n✗ Échec export vidéo")
        else:
            print("✗ Échec upscaling")
    else:
        print("\n⚠ PIL requis pour tests complets")

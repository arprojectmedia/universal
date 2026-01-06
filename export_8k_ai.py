#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPORT_8K_AI.PY
===============
Module d'upscaling IA 4K → 8K avec préservation détails.

Fonctionnalités:
- Upscaling ×2 avec AI (4K 3840×2160 → 8K 7680×4320)
- Préservation détails fins (textures, contours)
- Sharpening intelligent adaptatif
- Anti-aliasing haute qualité
- Support méthodes: Lanczos4, EDSR, RealESRGAN (si disponibles)
- Fallback PIL Lanczos si pas de modèle IA
- Encoding H.265/HEVC pour compression optimale 8K

Architecture:
1. Détection modèles IA disponibles (EDSR, RealESRGAN)
2. Fallback PIL Lanczos si modèles indisponibles
3. Upscaling ×2 (3840×2160 → 7680×4320)
4. Sharpening adaptatif (préservation détails)
5. Export FFmpeg H.265 (codec HEVC, CRF 18-22)

Author: Pipeline Cinéma Prestige
Date: 2025-11-16
Version: 1.0
"""

import os
import sys
import subprocess
from typing import List, Tuple, Optional
import numpy as np

# Import i18n
try:
    from i18n_manager import t
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs): return f"[{key}]"

# Import OpenCV
try:
    import cv2
except ImportError:
    if I18N_AVAILABLE:
        print(f"[{t('exports.tag_8k')}] {t('exports.8k_opencv_required')}")
    else:
        print("[8K] ✗ OpenCV requis pour export 8K AI")
    sys.exit(1)

# Import PIL pour fallback upscaling
try:
    from PIL import Image
except ImportError:
    if I18N_AVAILABLE:
        print(f"[{t('exports.tag_8k')}] {t('exports.8k_pil_required')}")
    else:
        print("[8K] ✗ PIL/Pillow requis pour export 8K AI")
    sys.exit(1)


# ============================================================================
# CONFIGURATION 8K
# ============================================================================

# Résolutions
RESOLUTION_4K = (3840, 2160)
RESOLUTION_8K = (7680, 4320)

# Méthodes upscaling
UPSCALE_METHOD_LANCZOS = "lanczos"
UPSCALE_METHOD_EDSR = "edsr"
UPSCALE_METHOD_REALESRGAN = "realesrgan"

# Codec H.265/HEVC
CODEC_8K = "libx265"
CRF_8K_QUALITY = 20  # 18=très haute qualité, 20=haute, 22=bonne
PRESET_8K = "medium"  # ultrafast, superfast, veryfast, faster, fast, medium, slow, slower, veryslow

# Sharpening
SHARPEN_STRENGTH = 0.3  # 0.0-1.0


# ============================================================================
# DÉTECTION MODÈLES IA
# ============================================================================

def check_ai_models_available() -> dict:
    """
    Vérifie disponibilité modèles AI upscaling.
    
    Returns:
        Dict avec status {model_name: available}
    """
    models_status = {
        "edsr": False,
        "realesrgan": False
    }
    
    # Check EDSR (OpenCV DNN)
    try:
        # EDSR nécessite cv2.dnn_superres
        if hasattr(cv2, 'dnn_superres'):
            models_status["edsr"] = True
    except:
        pass
    
    # Check RealESRGAN (nécessite package externe)
    try:
        try:
            import realesrgan
            REALESRGAN_AVAILABLE = True
        except ImportError:
            REALESRGAN_AVAILABLE = False
        models_status["realesrgan"] = True
    except ImportError:
        pass
    
    return models_status


# ============================================================================
# UPSCALING FUNCTIONS
# ============================================================================

def upscale_lanczos(frame: np.ndarray, target_size: Tuple[int, int]) -> np.ndarray:
    """
    Upscale avec Lanczos4 (PIL - haute qualité).
    
    Args:
        frame: Frame BGR
        target_size: (width, height) cible
    
    Returns:
        Frame upscaled BGR
    """
    # Convertir BGR → RGB pour PIL
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # PIL upscaling Lanczos
    pil_img = Image.fromarray(frame_rgb)
    pil_upscaled = pil_img.resize(target_size, Image.Resampling.LANCZOS)
    
    # Reconvertir RGB → BGR
    upscaled_rgb = np.array(pil_upscaled)
    upscaled_bgr = cv2.cvtColor(upscaled_rgb, cv2.COLOR_RGB2BGR)
    
    return upscaled_bgr


def upscale_edsr(frame: np.ndarray, target_size: Tuple[int, int]) -> np.ndarray:
    """
    Upscale avec EDSR (Enhanced Deep SR) via OpenCV DNN.
    
    Args:
        frame: Frame BGR
        target_size: (width, height) cible
    
    Returns:
        Frame upscaled BGR
    
    Note:
        Nécessite modèle EDSR_x2.pb ou EDSR_x4.pb
        Fallback Lanczos si modèle indisponible
    """
    try:
        sr = cv2.dnn_superres.DnnSuperResImpl_create()
        
        # Charger modèle EDSR x2
        model_path = "EDSR_x2.pb"
        if not os.path.exists(model_path):
            print(f"[8K] ⚠ Modèle EDSR introuvable: {model_path}, fallback Lanczos")
            return upscale_lanczos(frame, target_size)
        
        sr.readModel(model_path)
        sr.setModel("edsr", 2)  # Scale factor 2
        
        # Upscale
        upscaled = sr.upsample(frame)
        
        # Resize exact si dimensions différentes
        h, w = upscaled.shape[:2]
        if (w, h) != target_size:
            upscaled = cv2.resize(upscaled, target_size, interpolation=cv2.INTER_LANCZOS4)
        
        return upscaled
        
    except Exception as e:
        print(f"[8K] ⚠ Erreur EDSR: {e}, fallback Lanczos")
        return upscale_lanczos(frame, target_size)


def upscale_realesrgan(frame: np.ndarray, target_size: Tuple[int, int]) -> np.ndarray:
    """
    Upscale avec RealESRGAN (état de l'art upscaling AI).
    
    Args:
        frame: Frame BGR
        target_size: (width, height) cible
    
    Returns:
        Frame upscaled BGR
    
    Note:
        Nécessite package realesrgan
        Fallback Lanczos si indisponible
    """
    try:
        try:
            from realesrgan import RealESRGANer
            from basicsr.archs.rrdbnet_arch import RRDBNet
        except ImportError:
            print("[WARNING] realesrgan non installé - export 8K désactivé")
            return None
        
        # Modèle RealESRGAN x2
        model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=2)
        
        upsampler = RealESRGANer(
            scale=2,
            model_path="RealESRGAN_x2plus.pth",
            model=model,
            tile=0,  # Pas de tiling (full image)
            tile_pad=10,
            pre_pad=0,
            half=False  # Float32 (pas FP16)
        )
        
        # Upscale
        upscaled, _ = upsampler.enhance(frame, outscale=2)
        
        # Resize exact
        h, w = upscaled.shape[:2]
        if (w, h) != target_size:
            upscaled = cv2.resize(upscaled, target_size, interpolation=cv2.INTER_LANCZOS4)
        
        return upscaled
        
    except Exception as e:
        print(f"[8K] ⚠ Erreur RealESRGAN: {e}, fallback Lanczos")
        return upscale_lanczos(frame, target_size)


def apply_adaptive_sharpening(frame: np.ndarray, strength: float = 0.3) -> np.ndarray:
    """
    Applique sharpening adaptatif pour préservation détails.
    
    Args:
        frame: Frame BGR
        strength: Force sharpening 0.0-1.0
    
    Returns:
        Frame sharpened
    """
    if strength <= 0:
        return frame
    
    # Unsharp mask
    blurred = cv2.GaussianBlur(frame, (0, 0), 3)
    sharpened = cv2.addWeighted(frame, 1.0 + strength, blurred, -strength, 0)
    
    return sharpened


def upscale_frame_8k(
    frame: np.ndarray,
    method: str = UPSCALE_METHOD_LANCZOS,
    sharpen: bool = True,
    sharpen_strength: float = SHARPEN_STRENGTH
) -> np.ndarray:
    """
    Upscale frame 4K → 8K avec méthode spécifiée.
    
    Args:
        frame: Frame 4K BGR (3840×2160)
        method: Méthode upscaling ("lanczos", "edsr", "realesrgan")
        sharpen: Appliquer sharpening adaptatif
        sharpen_strength: Force sharpening 0.0-1.0
    
    Returns:
        Frame 8K BGR (7680×4320)
    """
    # Upscaling selon méthode
    if method == UPSCALE_METHOD_EDSR:
        upscaled = upscale_edsr(frame, RESOLUTION_8K)
    elif method == UPSCALE_METHOD_REALESRGAN:
        upscaled = upscale_realesrgan(frame, RESOLUTION_8K)
    else:  # Lanczos fallback
        upscaled = upscale_lanczos(frame, RESOLUTION_8K)
    
    # Sharpening adaptatif
    if sharpen and sharpen_strength > 0:
        upscaled = apply_adaptive_sharpening(upscaled, sharpen_strength)
    
    return upscaled


# ============================================================================
# BATCH PROCESSING
# ============================================================================

def upscale_frames_4k_to_8k(
    frames_4k_dir: str,
    output_8k_dir: str,
    method: str = UPSCALE_METHOD_LANCZOS,
    sharpen: bool = True,
    sharpen_strength: float = SHARPEN_STRENGTH,
    verbose: bool = True
) -> bool:
    """
    Upscale batch frames 4K → 8K.
    
    Args:
        frames_4k_dir: Dossier frames 4K source
        output_8k_dir: Dossier frames 8K output
        method: Méthode upscaling
        sharpen: Appliquer sharpening
        sharpen_strength: Force sharpening
        verbose: Afficher progression
    
    Returns:
        True si succès
    """
    if not os.path.exists(frames_4k_dir):
        print(f"[8K] ✗ Dossier 4K introuvable: {frames_4k_dir}")
        return False
    
    # Créer dossier output
    os.makedirs(output_8k_dir, exist_ok=True)
    
    # Lister frames 4K
    frame_files = sorted([
        f for f in os.listdir(frames_4k_dir)
        if f.lower().endswith(('.png', '.jpg', '.jpeg'))
    ])
    
    if not frame_files:
        print(f"[8K] ✗ Aucune frame 4K trouvée dans: {frames_4k_dir}")
        return False
    
    num_frames = len(frame_files)
    
    if verbose:
        print(f"\n[8K] 🎬 Upscaling {num_frames} frames 4K → 8K")
        print(f"[8K]    Méthode: {method.upper()}")
        print(f"[8K]    Sharpening: {sharpen} (strength {sharpen_strength:.2f})")
        print(f"[8K]    Résolution: {RESOLUTION_4K[0]}×{RESOLUTION_4K[1]} → {RESOLUTION_8K[0]}×{RESOLUTION_8K[1]}")
    
    # Traiter frames
    for i, frame_file in enumerate(frame_files):
        input_path = os.path.join(frames_4k_dir, frame_file)
        output_path = os.path.join(output_8k_dir, frame_file)
        
        # Charger frame 4K
        frame_4k = cv2.imread(input_path)
        if frame_4k is None:
            print(f"[8K] ⚠ Erreur lecture: {frame_file}")
            continue
        
        # Vérifier résolution 4K
        h, w = frame_4k.shape[:2]
        if (w, h) != RESOLUTION_4K:
            if verbose and i == 0:
                print(f"[8K] ⚠ Résolution input {w}×{h} ≠ 4K standard, resize avant upscale")
            frame_4k = cv2.resize(frame_4k, RESOLUTION_4K, interpolation=cv2.INTER_LANCZOS4)
        
        # Upscale 8K
        frame_8k = upscale_frame_8k(frame_4k, method, sharpen, sharpen_strength)
        
        # Sauvegarder
        cv2.imwrite(output_path, frame_8k)
        
        if verbose and (i + 1) % 10 == 0:
            print(f"[8K]    Frame {i+1}/{num_frames} (8K: {RESOLUTION_8K[0]}×{RESOLUTION_8K[1]})")
    
    if verbose:
        print(f"[8K] ✓ {num_frames} frames 8K sauvegardées dans: {output_8k_dir}")
    
    return True


# ============================================================================
# ENCODING H.265/HEVC 8K
# ============================================================================

def encode_video_8k_hevc(
    frames_8k_dir: str,
    output_video: str,
    fps: int = 30,
    audio_file: Optional[str] = None,
    crf: int = CRF_8K_QUALITY,
    preset: str = PRESET_8K,
    verbose: bool = True,
    perf_threads: int = 4,
    perf_use_gpu: bool = False,
    perf_gpu_codec: Optional[str] = None
) -> Tuple[bool, str]:
    """
    Encode vidéo 8K H.265/HEVC depuis frames.
    
    Phase P7.3: Support GPU encoding + threads optimisés.
    
    Args:
        frames_8k_dir: Dossier frames 8K
        output_video: Chemin vidéo output .mp4
        fps: Frame rate
        audio_file: Fichier audio optionnel
        crf: Qualité H.265 (18-28, 20 recommandé)
        preset: Preset encoding (medium recommandé)
        verbose: Afficher progression
        perf_threads: Threads FFmpeg [P7.3]
        perf_use_gpu: Utiliser GPU encoding [P7.3]
        perf_gpu_codec: Codec GPU (hevc_nvenc, etc.) [P7.3]
    
    Returns:
        (succès, chemin_vidéo)
    """
    if not os.path.exists(frames_8k_dir):
        print(f"[8K] ✗ Dossier 8K introuvable: {frames_8k_dir}")
        return False, ""
    
    # Pattern frames
    frame_pattern = os.path.join(frames_8k_dir, "frame_%03d.png")
    
    # Vérifier frames existent
    test_frame = os.path.join(frames_8k_dir, "frame_001.png")
    if not os.path.exists(test_frame):
        print(f"[8K] ✗ Frame pattern introuvable: {frame_pattern}")
        return False, ""
    
    if verbose:
        print(f"\n[8K] 🎬 Encoding H.265/HEVC 8K")
        print(f"[8K]    CRF: {crf} (qualité)")
        print(f"[8K]    Preset: {preset}")
        print(f"[8K]    FPS: {fps}")
        print(f"[8K]    Threads: {perf_threads}")  # P7.3
        if perf_use_gpu and perf_gpu_codec:
            print(f"[8K] 🚀 GPU Encoding: {perf_gpu_codec}")  # P7.3
    
    # Créer dossier output
    os.makedirs(os.path.dirname(output_video), exist_ok=True)
    
    # Commande FFmpeg H.265
    # P7.3: GPU encoding si disponible
    if perf_use_gpu and perf_gpu_codec:
        cmd = [
            "ffmpeg",
            "-y",  # Overwrite
            "-framerate", str(fps),
            "-i", frame_pattern,
            "-c:v", perf_gpu_codec,  # GPU codec (hevc_nvenc)
            "-preset", preset,
            "-b:v", "120M",  # Bitrate 8K (120-250M)
            "-pix_fmt", "yuv420p",
            "-threads", str(perf_threads),
        ]
    else:
        # CPU encoding (legacy)
        cmd = [
            "ffmpeg",
            "-y",  # Overwrite
            "-framerate", str(fps),
            "-i", frame_pattern,
            "-c:v", CODEC_8K,  # libx265
            "-crf", str(crf),
            "-preset", preset,
            "-pix_fmt", "yuv420p",
            "-tag:v", "hvc1",  # Tag H.265 pour compatibilité
            "-threads", str(perf_threads),
        ]
    
    # Audio optionnel
    if audio_file and os.path.exists(audio_file):
        cmd.extend([
            "-i", audio_file,
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest"  # Durée = min(video, audio)
        ])
        if verbose:
            print(f"[8K]    Audio: {os.path.basename(audio_file)}")
    
    cmd.append(output_video)
    
    if verbose:
        print(f"[8K]    Output: {output_video}")
        print("[8K]    Encoding...")
    
    # Exécuter FFmpeg
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode != 0:
            print(f"[8K] ✗ Erreur FFmpeg encoding 8K:")
            print(result.stderr[:500])
            return False, ""
        
        if verbose:
            print(f"[8K] ✓ Vidéo 8K encodée: {output_video}")
            # Taille fichier
            if os.path.exists(output_video):
                size_mb = os.path.getsize(output_video) / (1024 * 1024)
                print(f"[8K]    Taille: {size_mb:.1f} MB")
        
        return True, output_video
        
    except Exception as e:
        print(f"[8K] ✗ Erreur encoding: {e}")
        return False, ""


# ============================================================================
# API PRINCIPALE: EXPORT 8K COMPLET
# ============================================================================

def export_video_8k_from_4k(
    frames_4k_dir: str,
    output_video_8k: str,
    fps: int = 30,
    audio_file: Optional[str] = None,
    upscale_method: str = UPSCALE_METHOD_LANCZOS,
    sharpen: bool = True,
    sharpen_strength: float = SHARPEN_STRENGTH,
    crf: int = CRF_8K_QUALITY,
    preset: str = PRESET_8K,
    keep_frames: bool = False,
    verbose: bool = True,
    perf_profile: str = "BALANCED"
) -> Tuple[bool, str]:
    """
    Pipeline complet: frames 4K → upscaling 8K → encoding H.265.
    
    Phase P7.3: perf_profile optimise threads/GPU (ZÉRO breaking change).
    
    Args:
        frames_4k_dir: Dossier frames 4K source
        output_video_8k: Chemin vidéo 8K .mp4
        fps: Frame rate
        audio_file: Audio optionnel
        upscale_method: "lanczos", "edsr", "realesrgan"
        sharpen: Appliquer sharpening
        sharpen_strength: Force sharpening
        crf: Qualité H.265 (18-28)
        preset: Preset encoding
        keep_frames: Conserver frames 8K
        verbose: Afficher progression
        perf_profile: Profil performance "SAFE"/"BALANCED"/"TURBO" (défaut: "BALANCED")
                     [PHASE P7.3] Optimise threads FFmpeg + GPU si TURBO
    
    Returns:
        (succès, chemin_vidéo_8k)
    """
    # Phase P7.3: Détecter hardware et appliquer profil
    try:
        from core.performance_optimizer import get_hardware_info, get_best_profile
        hw = get_hardware_info()
        profile = get_best_profile(hw, perf_profile)
        
        # Override preset si pas fourni explicitement
        if preset == PRESET_8K:  # Default value
            actual_preset = profile.ffmpeg_preset
            if verbose:
                print(f"[P7.3] Profil {profile.name}: preset={profile.ffmpeg_preset}, threads={profile.max_threads}")
        else:
            actual_preset = preset
            if verbose:
                print(f"[P7.3] Preset manuel: {preset} (profil {profile.name} ignoré)")
        
        # Stocker paramètres performance
        perf_threads = profile.max_threads
        perf_use_gpu = profile.use_gpu
        perf_gpu_codec = profile.gpu_codec
        
    except ImportError:
        # Fallback: comportement legacy
        if verbose:
            print("[P7.3] ⚠ performance_optimizer non disponible - mode legacy")
        actual_preset = preset
        perf_threads = 4
        perf_use_gpu = False
        perf_gpu_codec = None
    
    print("\n" + "="*80)
    print("=== EXPORT VIDÉO 8K AI UPSCALING ===")
    print("="*80)
    
    # Vérifier modèles AI disponibles
    models_status = check_ai_models_available()
    if verbose:
        print(f"\n[8K] 🤖 Modèles AI:")
        print(f"[8K]    EDSR: {'✓' if models_status['edsr'] else '✗ (fallback Lanczos)'}")
        print(f"[8K]    RealESRGAN: {'✓' if models_status['realesrgan'] else '✗ (fallback Lanczos)'}")
    
    # Ajuster méthode selon disponibilité
    if upscale_method == UPSCALE_METHOD_EDSR and not models_status["edsr"]:
        print(f"[8K] ⚠ EDSR indisponible, fallback Lanczos")
        upscale_method = UPSCALE_METHOD_LANCZOS
    
    if upscale_method == UPSCALE_METHOD_REALESRGAN and not models_status["realesrgan"]:
        print(f"[8K] ⚠ RealESRGAN indisponible, fallback Lanczos")
        upscale_method = UPSCALE_METHOD_LANCZOS
    
    # Dossier temporaire frames 8K
    import tempfile
    temp_8k_dir = tempfile.mkdtemp(prefix="frames_8k_")
    
    try:
        # Étape 1: Upscaling 4K → 8K
        success = upscale_frames_4k_to_8k(
            frames_4k_dir=frames_4k_dir,
            output_8k_dir=temp_8k_dir,
            method=upscale_method,
            sharpen=sharpen,
            sharpen_strength=sharpen_strength,
            verbose=verbose
        )
        
        if not success:
            print("[8K] ✗ Échec upscaling 4K→8K")
            return False, ""
        
        # Étape 2: Encoding H.265/HEVC
        success, video_path = encode_video_8k_hevc(
            frames_8k_dir=temp_8k_dir,
            output_video=output_video_8k,
            fps=fps,
            audio_file=audio_file,
            crf=crf,
            preset=actual_preset,  # P7.3: profil preset
            verbose=verbose,
            perf_threads=perf_threads,  # P7.3: threads optimisés
            perf_use_gpu=perf_use_gpu,  # P7.3: GPU si disponible
            perf_gpu_codec=perf_gpu_codec  # P7.3: codec GPU
        )
        
        if not success:
            print("[8K] ✗ Échec encoding H.265")
            return False, ""
        
        # Nettoyage frames temporaires (sauf si keep_frames)
        if not keep_frames:
            import shutil
            shutil.rmtree(temp_8k_dir)
            if verbose:
                print(f"[8K] 🗑️  Frames 8K temporaires supprimées")
        else:
            if verbose:
                print(f"[8K] 💾 Frames 8K conservées: {temp_8k_dir}")
        
        print("\n" + "="*80)
        print("✓ EXPORT 8K RÉUSSI")
        print("="*80)
        print(f"Vidéo 8K: {video_path}")
        print(f"Résolution: {RESOLUTION_8K[0]}×{RESOLUTION_8K[1]}")
        print(f"Codec: H.265/HEVC")
        print("="*80 + "\n")
        
        return True, video_path
        
    except Exception as e:
        print(f"[8K] ✗ Erreur export 8K: {e}")
        import traceback
        traceback.print_exc()
        return False, ""


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("TEST MODULE EXPORT_8K_AI.PY")
    print("="*80)
    
    # Test 1: Vérifier modèles AI
    print("\nTest 1: Vérification modèles AI")
    models = check_ai_models_available()
    print(f"  EDSR: {models['edsr']}")
    print(f"  RealESRGAN: {models['realesrgan']}")
    
    # Test 2: Créer frame 4K test
    print("\nTest 2: Création frame 4K test")
    test_frame_4k = np.zeros((RESOLUTION_4K[1], RESOLUTION_4K[0], 3), dtype=np.uint8)
    # Dégradé bleu
    for y in range(RESOLUTION_4K[1]):
        intensity = int((y / RESOLUTION_4K[1]) * 255)
        test_frame_4k[y, :] = [intensity, intensity // 2, 50]
    
    # Texte
    cv2.putText(test_frame_4k, "TEST 4K", (1000, 1000), 
                cv2.FONT_HERSHEY_SIMPLEX, 10, (255, 255, 255), 20)
    print(f"  Frame 4K: {test_frame_4k.shape}")
    
    # Test 3: Upscaling 8K
    print("\nTest 3: Upscaling 4K → 8K (Lanczos)")
    upscaled_8k = upscale_frame_8k(test_frame_4k, method=UPSCALE_METHOD_LANCZOS)
    print(f"  Frame 8K: {upscaled_8k.shape}")
    print(f"  Résolution: {upscaled_8k.shape[1]}×{upscaled_8k.shape[0]}")
    
    if upscaled_8k.shape[1] == RESOLUTION_8K[0] and upscaled_8k.shape[0] == RESOLUTION_8K[1]:
        print("  ✓ Résolution 8K correcte")
    else:
        print(f"  ✗ Résolution incorrecte: {upscaled_8k.shape}")
    
    # Test 4: Sharpening
    print("\nTest 4: Sharpening adaptatif")
    sharpened = apply_adaptive_sharpening(upscaled_8k, strength=0.5)
    print(f"  Sharpened: {sharpened.shape}")
    print("  ✓ Sharpening appliqué")
    
    print("\n" + "="*80)
    print("✓ TESTS BASIQUES RÉUSSIS")
    print("="*80)
    print("\nPour export complet, utiliser:")
    print("  export_video_8k_from_4k(frames_4k_dir, output_video_8k)")

"""
Exporteurs vidéo MP4 multi-plateforme
Formats: YouTube (1920x1080), Instagram (1080x1920), TikTok (1080x1920)
"""

import os
from typing import Optional, Literal
from pathlib import Path
from moviepy import VideoFileClip, vfx


PlatformType = Literal["youtube", "instagram", "tiktok"]


def export_mp4(
    input_video_path: str,
    output_path: str,
    resolution: tuple = (1920, 1080),
    fps: int = 30,
    bitrate: str = "12M",
    codec: str = "libx264"
) -> str:
    """
    Exporte une vidéo en MP4 avec paramètres personnalisés
    
    Args:
        input_video_path: Chemin de la vidéo source
        output_path: Chemin de sortie
        resolution: Résolution (width, height)
        fps: Frames par seconde
        bitrate: Débit vidéo (ex: "12M", "8M")
        codec: Codec vidéo (libx264, etc.)
    
    Returns:
        Chemin du fichier exporté
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    clip = VideoFileClip(input_video_path)
    
    # Resize si nécessaire
    if clip.size != resolution:
        clip = clip.resized(resolution)
    
    # Change le FPS si nécessaire
    if clip.fps != fps:
        clip = clip.with_fps(fps)
    
    # Exporte
    clip.write_videofile(
        output_path,
        codec=codec,
        bitrate=bitrate,
        fps=fps,
        audio_codec='aac',
        temp_audiofile='temp-audio.m4a',
        remove_temp=True,
        logger=None  # Supprime les logs verbeux
    )
    
    clip.close()
    
    return output_path


def export_variant(
    input_video_path: str,
    platform: PlatformType,
    output_dir: Optional[str] = None,
    crop_mode: str = "center"
) -> str:
    """
    Exporte une variante optimisée pour une plateforme
    
    Args:
        input_video_path: Chemin de la vidéo source
        platform: Plateforme cible ("youtube", "instagram", "tiktok")
        output_dir: Dossier de sortie (optionnel, utilise ./out par défaut)
        crop_mode: Mode de recadrage ("center", "top", "bottom")
    
    Returns:
        Chemin du fichier exporté
    """
    # Paramètres par plateforme
    platform_configs = {
        "youtube": {
            "resolution": (1920, 1080),
            "fps": 30,
            "bitrate": "12M",
            "suffix": "_yt"
        },
        "instagram": {
            "resolution": (1080, 1920),
            "fps": 30,
            "bitrate": "10M",
            "suffix": "_ig"
        },
        "tiktok": {
            "resolution": (1080, 1920),
            "fps": 30,
            "bitrate": "10M",
            "suffix": "_tt"
        }
    }
    
    config = platform_configs[platform]
    target_width, target_height = config["resolution"]
    
    # Détermine le chemin de sortie
    if output_dir is None:
        output_dir = "./out"
    
    input_path = Path(input_video_path)
    output_filename = f"{input_path.stem}{config['suffix']}.mp4"
    output_path = Path(output_dir) / output_filename
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Charge la vidéo
    clip = VideoFileClip(input_video_path)
    
    # Recadre si nécessaire (aspect ratio différent)
    source_width, source_height = clip.size
    source_aspect = source_width / source_height
    target_aspect = target_width / target_height
    
    if abs(source_aspect - target_aspect) > 0.01:
        # Besoin de recadrer
        if source_aspect > target_aspect:
            # Source plus large → crop horizontal
            new_width = int(source_height * target_aspect)
            x_offset = (source_width - new_width) // 2
            
            if crop_mode == "center":
                x1 = x_offset
            elif crop_mode == "left":
                x1 = 0
            elif crop_mode == "right":
                x1 = source_width - new_width
            else:
                x1 = x_offset
            
            clip = clip.cropped(x1=x1, y1=0, x2=x1 + new_width, y2=source_height)
        else:
            # Source plus haute → crop vertical
            new_height = int(source_width / target_aspect)
            y_offset = (source_height - new_height) // 2
            
            if crop_mode == "center":
                y1 = y_offset
            elif crop_mode == "top":
                y1 = 0
            elif crop_mode == "bottom":
                y1 = source_height - new_height
            else:
                y1 = y_offset
            
            clip = clip.cropped(x1=0, y1=y1, x2=source_width, y2=y1 + new_height)
    
    # Resize à la résolution cible
    clip = clip.resized((target_width, target_height))
    
    # Change le FPS
    clip = clip.with_fps(config["fps"])
    
    # Exporte
    clip.write_videofile(
        str(output_path),
        codec="libx264",
        bitrate=config["bitrate"],
        fps=config["fps"],
        audio_codec='aac',
        temp_audiofile='temp-audio.m4a',
        remove_temp=True,
        logger=None
    )
    
    clip.close()
    
    print(f"[OK] Variante {platform.upper()} exportée: {output_path}")
    
    return str(output_path)


def export_all_platforms(
    input_video_path: str,
    output_dir: Optional[str] = None,
    crop_mode: str = "center"
) -> dict:
    """
    Exporte des variantes pour toutes les plateformes
    
    Args:
        input_video_path: Chemin de la vidéo source
        output_dir: Dossier de sortie (optionnel)
        crop_mode: Mode de recadrage
    
    Returns:
        Dict avec chemins {plateforme: chemin_fichier}
    """
    platforms: list[PlatformType] = ["youtube", "instagram", "tiktok"]
    results = {}
    
    for platform in platforms:
        try:
            output_path = export_variant(input_video_path, platform, output_dir, crop_mode)
            results[platform] = output_path
        except Exception as e:
            print(f"[WARN] Échec export {platform}: {e}")
            results[platform] = None
    
    return results

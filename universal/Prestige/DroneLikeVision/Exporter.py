"""
Exporter PREMIUM - Export vidéo professionnel pour DroneLike Vision
====================================================================

Fonctionnalités PREMIUM :
- Codecs professionnels : ProRes 422 HQ, HEVC Main10, H.264
- Audio stéréo 48 kHz (ambiance ou silence)
- Bitrate auto-adaptatif (>= 50 Mbps en 4K/60)
- Métadonnées complètes (projet, location, provider, datetime, colorimétrie)
- Filigrane optionnel Universal Prestige
- Vérification d'intégrité (durée, frames, MD5)
"""

import os
import hashlib
import subprocess
import json
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
from dataclasses import dataclass, asdict

try:
    from moviepy import ImageSequenceClip, concatenate_videoclips, AudioFileClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    try:
        from moviepy.editor import ImageSequenceClip, concatenate_videoclips, AudioFileClip  # type: ignore
        MOVIEPY_AVAILABLE = True
    except ImportError:
        print("[WARNING] moviepy not installed - video export will be disabled")
        MOVIEPY_AVAILABLE = False
        ImageSequenceClip = concatenate_videoclips = AudioFileClip = None

from PIL import Image, ImageDraw, ImageFont, ImageEnhance

# Configuration du logger
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [Exporter] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


@dataclass
class ExportMetadata:
    """Métadonnées d'export vidéo"""
    project: str = "DroneLike Vision"
    location: Optional[str] = None
    provider: Optional[str] = None  # cesium, maptiler, maplibre
    datetime_export: str = ""
    backend: str = "CPU"
    codec: str = "h264"
    resolution: str = "3840x2160"
    fps: int = 60
    bitrate_mbps: float = 50.0
    duration_sec: float = 0.0
    total_frames: int = 0
    audio_track: bool = False
    color_primaries: str = "bt709"  # bt709, bt2020
    transfer_characteristics: str = "bt709"
    matrix_coefficients: str = "bt709"
    watermark: bool = False


@dataclass
class ExportResult:
    """Résultat d'export avec intégrité"""
    out: str
    codec: str
    size_mb: float
    fps: int
    duration: float
    md5: str
    bitrate_mbps: float
    resolution: str
    audio: bool
    metadata: Dict[str, Any]


class ExporterPREMIUM:
    """
    Gestionnaire d'export PREMIUM pour DroneLike Vision
    
    Features:
    - Codecs pro : ProRes 422 HQ (10-bit), HEVC Main10, H.264
    - Audio stéréo 48 kHz
    - Bitrate adaptatif intelligent
    - Métadonnées complètes
    - Filigrane optionnel
    - Vérification MD5
    """
    
    def __init__(self, output_dir: str = "export"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Vérifier FFmpeg
        self.ffmpeg_available = self._check_ffmpeg()
        if not self.ffmpeg_available:
            logger.warning("FFmpeg not found - some features may be unavailable")
        
        # Vérifier codecs disponibles
        self.codecs_available = self._detect_codecs() if self.ffmpeg_available else {}
        logger.info(f"Available codecs: {list(self.codecs_available.keys())}")
    
    def _check_ffmpeg(self) -> bool:
        """Vérifie disponibilité FFmpeg"""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                version = result.stdout.split('\n')[0]
                logger.info(f"FFmpeg detected: {version}")
                return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass
        return False
    
    def _detect_codecs(self) -> Dict[str, str]:
        """Détecte codecs FFmpeg disponibles"""
        codecs = {}
        
        # ProRes
        try:
            result = subprocess.run(
                ["ffmpeg", "-codecs"],
                capture_output=True,
                text=True,
                timeout=5
            )
            output = result.stdout.lower()
            
            if "prores" in output:
                codecs["prores"] = "prores_ks"  # ProRes encoder
            
            if "hevc" in output or "libx265" in output:
                codecs["hevc"] = "libx265"
            
            if "h264" in output or "libx264" in output:
                codecs["h264"] = "libx264"
            
        except Exception as e:
            logger.warning(f"Codec detection failed: {e}")
        
        return codecs
    
    def assemble_video(
        self,
        frames_dir: Path,
        out_path: str,
        fps: int = 60,
        codec: str = "h264",
        bitrate: str = "auto",
        audio: str = "auto",
        metadata: Optional[ExportMetadata] = None,
        watermark: bool = False
    ) -> ExportResult:
        """
        Assemble frames en vidéo professionnelle
        
        Args:
            frames_dir: Répertoire contenant frames (frame_000000.png, ...)
            out_path: Chemin de sortie (ex: "output.mp4" ou "output.mov")
            fps: Images par seconde (30, 60, 120...)
            codec: "prores", "hevc", ou "h264"
            bitrate: "auto" ou valeur manuelle (ex: "50M")
            audio: "auto" (silence 48kHz), chemin fichier audio, ou None
            metadata: Métadonnées d'export
            watermark: Ajouter filigrane Universal Prestige
        
        Returns:
            ExportResult avec infos complètes + MD5
        """
        logger.info(f"=" * 80)
        logger.info(f"ASSEMBLE VIDEO - {codec.upper()}")
        logger.info(f"=" * 80)
        
        frames_dir = Path(frames_dir)
        
        # Lister frames
        frame_files = sorted(frames_dir.glob("frame_*.png"))
        if not frame_files:
            raise FileNotFoundError(f"No frames found in {frames_dir}")
        
        total_frames = len(frame_files)
        duration = total_frames / fps
        
        logger.info(f"Frames: {total_frames} files")
        logger.info(f"FPS: {fps}")
        logger.info(f"Duration: {duration:.2f}s")
        
        # Détecter résolution (lire première frame)
        first_frame = Image.open(frame_files[0])
        width, height = first_frame.size
        resolution = f"{width}x{height}"
        logger.info(f"Resolution: {resolution}")
        
        # Métadonnées
        if metadata is None:
            metadata = ExportMetadata()
        
        metadata.datetime_export = datetime.now().isoformat()
        metadata.codec = codec
        metadata.resolution = resolution
        metadata.fps = fps
        metadata.duration_sec = duration
        metadata.total_frames = total_frames
        metadata.watermark = watermark
        
        # Bitrate auto
        if bitrate == "auto":
            bitrate = self._calculate_bitrate(width, height, fps, codec)
            logger.info(f"Bitrate (auto): {bitrate}")
        
        metadata.bitrate_mbps = self._parse_bitrate(bitrate)
        
        # Audio
        audio_path = None
        if audio == "auto":
            # Générer silence stéréo 48 kHz
            audio_path = self._generate_silence(duration)
            metadata.audio_track = True if audio_path else False
        elif audio and Path(audio).exists():
            audio_path = audio
            metadata.audio_track = True
        else:
            metadata.audio_track = False
        
        # Filigrane
        if watermark:
            logger.info("Applying watermark...")
            self._apply_watermark_to_frames(frame_files)
        
        # Choisir encoder
        if codec == "prores":
            result = self._encode_prores(
                frame_files, out_path, fps, audio_path, metadata
            )
        elif codec == "hevc":
            result = self._encode_hevc(
                frame_files, out_path, fps, bitrate, audio_path, metadata
            )
        else:  # h264
            result = self._encode_h264(
                frame_files, out_path, fps, bitrate, audio_path, metadata
            )
        
        # Vérification intégrité
        logger.info("Verifying integrity...")
        md5_hash = self._compute_md5(result.out)
        result.md5 = md5_hash
        
        # Vérifier durée/frames
        actual_duration, actual_frames = self._verify_video(result.out, fps)
        if abs(actual_duration - duration) > 0.1:
            logger.warning(f"Duration mismatch: expected {duration:.2f}s, got {actual_duration:.2f}s")
        
        if abs(actual_frames - total_frames) > 1:
            logger.warning(f"Frame count mismatch: expected {total_frames}, got {actual_frames}")
        
        # Sauvegarder métadonnées JSON
        self._save_metadata(result.out, metadata, result)
        
        logger.info(f"=" * 80)
        logger.info(f"EXPORT COMPLETE")
        logger.info(f"Output: {result.out}")
        logger.info(f"Codec: {result.codec}")
        logger.info(f"Size: {result.size_mb:.1f} MB")
        logger.info(f"Duration: {result.duration:.2f}s @ {result.fps}fps")
        logger.info(f"Bitrate: {result.bitrate_mbps:.1f} Mbps")
        logger.info(f"MD5: {result.md5}")
        logger.info(f"=" * 80)
        
        return result
    
    def _calculate_bitrate(self, width: int, height: int, fps: int, codec: str) -> str:
        """
        Calcule bitrate optimal selon résolution/fps/codec
        
        Targets:
        - 4K@60fps : >= 50 Mbps (H.264), >= 30 Mbps (HEVC), >= 150 Mbps (ProRes)
        - 1080p@30fps : >= 8 Mbps (H.264), >= 5 Mbps (HEVC)
        """
        pixels = width * height
        
        # Base bitrate (Mbps)
        if codec == "prores":
            # ProRes 422 HQ cible ~150-220 Mbps en 4K
            base = pixels / 1e6 * 0.4  # ~40 bits/pixel
        elif codec == "hevc":
            # HEVC plus efficace (50% de H.264)
            base = pixels / 1e6 * 0.15
        else:  # h264
            base = pixels / 1e6 * 0.25
        
        # Ajuster selon FPS
        fps_factor = fps / 30.0
        bitrate_mbps = base * fps_factor
        
        # Minimum 4K@60
        if width >= 3840 and fps >= 60:
            if codec == "prores":
                bitrate_mbps = max(bitrate_mbps, 150)
            elif codec == "hevc":
                bitrate_mbps = max(bitrate_mbps, 30)
            else:
                bitrate_mbps = max(bitrate_mbps, 50)
        
        # Minimum absolu (pour éviter 0M)
        if codec == "prores":
            bitrate_mbps = max(bitrate_mbps, 20)
        elif codec == "hevc":
            bitrate_mbps = max(bitrate_mbps, 3)
        else:
            bitrate_mbps = max(bitrate_mbps, 5)
        
        return f"{int(bitrate_mbps)}M"
    
    def _parse_bitrate(self, bitrate: str) -> float:
        """Parse bitrate string to Mbps"""
        if bitrate.endswith('M'):
            return float(bitrate[:-1])
        elif bitrate.endswith('K'):
            return float(bitrate[:-1]) / 1000.0
        else:
            return float(bitrate) / 1e6
    
    def _generate_silence(self, duration: float) -> Optional[str]:
        """Génère piste audio silence stéréo 48 kHz"""
        if not self.ffmpeg_available:
            logger.warning("FFmpeg not available, skipping audio generation")
            return None
        
        silence_path = self.output_dir / "temp_silence.wav"
        
        try:
            cmd = [
                "ffmpeg", "-y",
                "-f", "lavfi",
                "-i", f"anullsrc=channel_layout=stereo:sample_rate=48000:duration={duration}",
                "-acodec", "pcm_s16le",
                str(silence_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Generated silence: {duration:.2f}s @ 48kHz stereo")
            return str(silence_path)
            
        except subprocess.CalledProcessError as e:
            logger.warning(f"Silence generation failed: {e}")
            return None
    
    def _apply_watermark_to_frames(self, frame_files: List[Path]):
        """
        Applique filigrane "Universal Prestige" (coin inférieur droit)
        
        Note: Modifie les frames in-place
        """
        logger.info(f"Applying watermark to {len(frame_files)} frames...")
        
        for i, frame_path in enumerate(frame_files):
            img = Image.open(frame_path)
            draw = ImageDraw.Draw(img)
            
            # Position coin inférieur droit
            text = "Universal Prestige"
            
            # Font
            try:
                font = ImageFont.truetype("arial.ttf", 24)
            except:
                font = ImageFont.load_default()
            
            # Taille texte
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # Position (20px marge)
            x = img.width - text_width - 20
            y = img.height - text_height - 20
            
            # Background semi-transparent
            padding = 10
            bg_bbox = [
                x - padding,
                y - padding,
                x + text_width + padding,
                y + text_height + padding
            ]
            draw.rectangle(bg_bbox, fill=(0, 0, 0, 128))
            
            # Texte
            draw.text((x, y), text, fill=(255, 255, 255, 220), font=font)
            
            # Sauvegarder
            img.save(frame_path)
            
            if i % 100 == 0:
                logger.info(f"  Watermark: {i+1}/{len(frame_files)}")
        
        logger.info("✓ Watermark applied to all frames")
    
    def _encode_prores(
        self,
        frame_files: List[Path],
        out_path: str,
        fps: int,
        audio_path: Optional[str],
        metadata: ExportMetadata
    ) -> ExportResult:
        """
        Encode ProRes 422 HQ (10-bit, MOV container)
        """
        if "prores" not in self.codecs_available:
            logger.warning("ProRes not available, falling back to H.264")
            return self._encode_h264(frame_files, out_path.replace('.mov', '.mp4'), fps, "auto", audio_path, metadata)
        
        logger.info("Encoding ProRes 422 HQ (10-bit)...")
        
        # Ensure .mov extension
        if not out_path.endswith('.mov'):
            out_path = out_path.replace('.mp4', '.mov')
        
        out_full = str(self.output_dir / out_path)
        
        # FFmpeg command (correct input order)
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", str(frame_files[0].parent / "frame_%06d.png")
        ]
        
        # Audio input (before encoding options)
        if audio_path:
            cmd += ["-i", audio_path]
        
        # Video encoding options
        cmd += [
            "-c:v", "prores_ks",
            "-profile:v", "3",  # ProRes 422 HQ
            "-pix_fmt", "yuv422p10le",  # 10-bit
            "-color_primaries", "bt2020" if metadata.color_primaries == "bt2020" else "bt709",
            "-color_trc", "bt2020-10" if metadata.color_primaries == "bt2020" else "bt709",
            "-colorspace", "bt2020nc" if metadata.color_primaries == "bt2020" else "bt709"
        ]
        
        # Audio encoding options
        if audio_path:
            cmd += ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
        
        # Metadata
        cmd += [
            "-metadata", f"title={metadata.project}",
            "-metadata", f"comment=Location: {metadata.location or 'Unknown'}, Provider: {metadata.provider or 'Unknown'}",
            "-metadata", f"creation_time={metadata.datetime_export}"
        ]
        
        cmd.append(out_full)
        
        # Execute
        logger.info(f"Running FFmpeg (ProRes)...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"FFmpeg failed: {result.stderr}")
            raise RuntimeError(f"ProRes encoding failed")
        
        # Get file size
        size_mb = Path(out_full).stat().st_size / (1024 * 1024)
        
        return ExportResult(
            out=out_full,
            codec="prores_422_hq",
            size_mb=size_mb,
            fps=fps,
            duration=metadata.duration_sec,
            md5="",  # Will be filled later
            bitrate_mbps=metadata.bitrate_mbps,
            resolution=metadata.resolution,
            audio=metadata.audio_track,
            metadata=asdict(metadata)
        )
    
    def _encode_hevc(
        self,
        frame_files: List[Path],
        out_path: str,
        fps: int,
        bitrate: str,
        audio_path: Optional[str],
        metadata: ExportMetadata
    ) -> ExportResult:
        """
        Encode HEVC Main10 (10-bit, MP4 container)
        Fallback H.264 si HEVC indisponible
        """
        if "hevc" not in self.codecs_available:
            logger.warning("HEVC not available, falling back to H.264")
            return self._encode_h264(frame_files, out_path, fps, bitrate, audio_path, metadata)
        
        logger.info("Encoding HEVC Main10 (10-bit)...")
        
        out_full = str(self.output_dir / out_path)
        
        # FFmpeg command (correct input order)
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", str(frame_files[0].parent / "frame_%06d.png")
        ]
        
        # Audio input (before encoding options)
        if audio_path:
            cmd += ["-i", audio_path]
        
        # Video encoding options
        cmd += [
            "-c:v", "libx265",
            "-preset", "slow",  # Meilleure qualité
            "-profile:v", "main10",
            "-pix_fmt", "yuv420p10le",  # 10-bit
            "-b:v", bitrate,
            "-maxrate", bitrate,
            "-bufsize", f"{int(self._parse_bitrate(bitrate) * 2)}M",
            "-color_primaries", "bt2020" if metadata.color_primaries == "bt2020" else "bt709",
            "-color_trc", "bt2020-10" if metadata.color_primaries == "bt2020" else "bt709",
            "-colorspace", "bt2020nc" if metadata.color_primaries == "bt2020" else "bt709"
        ]
        
        # Audio encoding options
        if audio_path:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
        
        # Metadata
        cmd += [
            "-metadata", f"title={metadata.project}",
            "-metadata", f"comment=Location: {metadata.location or 'Unknown'}, Provider: {metadata.provider or 'Unknown'}",
            "-metadata", f"creation_time={metadata.datetime_export}"
        ]
        
        cmd.append(out_full)
        
        # Execute
        logger.info(f"Running FFmpeg (HEVC)...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"FFmpeg failed: {result.stderr}")
            raise RuntimeError(f"HEVC encoding failed")
        
        size_mb = Path(out_full).stat().st_size / (1024 * 1024)
        
        return ExportResult(
            out=out_full,
            codec="hevc_main10",
            size_mb=size_mb,
            fps=fps,
            duration=metadata.duration_sec,
            md5="",
            bitrate_mbps=self._parse_bitrate(bitrate),
            resolution=metadata.resolution,
            audio=metadata.audio_track,
            metadata=asdict(metadata)
        )
    
    def _encode_h264(
        self,
        frame_files: List[Path],
        out_path: str,
        fps: int,
        bitrate: str,
        audio_path: Optional[str],
        metadata: ExportMetadata
    ) -> ExportResult:
        """
        Encode H.264 High Profile (8-bit, MP4 container)
        """
        logger.info("Encoding H.264 High Profile...")
        
        out_full = str(self.output_dir / out_path)
        
        # FFmpeg command (correct input order)
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", str(frame_files[0].parent / "frame_%06d.png")
        ]
        
        # Audio input (before encoding options)
        if audio_path:
            cmd += ["-i", audio_path]
        
        # Video encoding options
        cmd += [
            "-c:v", "libx264",
            "-preset", "slow",
            "-profile:v", "high",
            "-pix_fmt", "yuv420p",
            "-b:v", bitrate,
            "-maxrate", bitrate,
            "-bufsize", f"{int(self._parse_bitrate(bitrate) * 2)}M",
            "-color_primaries", "bt709",
            "-color_trc", "bt709",
            "-colorspace", "bt709"
        ]
        
        # Audio encoding options
        if audio_path:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
        
        # Metadata
        cmd += [
            "-metadata", f"title={metadata.project}",
            "-metadata", f"comment=Location: {metadata.location or 'Unknown'}, Provider: {metadata.provider or 'Unknown'}",
            "-metadata", f"creation_time={metadata.datetime_export}"
        ]
        
        cmd.append(out_full)
        
        # Execute
        logger.info(f"Running FFmpeg (H.264)...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"FFmpeg failed: {result.stderr}")
            raise RuntimeError(f"H.264 encoding failed")
        
        size_mb = Path(out_full).stat().st_size / (1024 * 1024)
        
        return ExportResult(
            out=out_full,
            codec="h264_high",
            size_mb=size_mb,
            fps=fps,
            duration=metadata.duration_sec,
            md5="",
            bitrate_mbps=self._parse_bitrate(bitrate),
            resolution=metadata.resolution,
            audio=metadata.audio_track,
            metadata=asdict(metadata)
        )
    
    def _compute_md5(self, file_path: str) -> str:
        """Calcule hash MD5 du fichier vidéo"""
        md5_hash = hashlib.md5()
        
        with open(file_path, "rb") as f:
            # Lire par chunks (1 MB)
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                md5_hash.update(chunk)
        
        hash_hex = md5_hash.hexdigest()
        logger.info(f"MD5: {hash_hex}")
        return hash_hex
    
    def _verify_video(self, file_path: str, expected_fps: int) -> tuple:
        """
        Vérifie durée et nombre de frames via FFprobe
        
        Returns:
            (duration_sec, frame_count)
        """
        if not self.ffmpeg_available:
            return (0.0, 0)
        
        try:
            # Get duration
            cmd_duration = [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                file_path
            ]
            result = subprocess.run(cmd_duration, capture_output=True, text=True)
            duration = float(result.stdout.strip())
            
            # Get frame count
            cmd_frames = [
                "ffprobe", "-v", "error",
                "-select_streams", "v:0",
                "-count_frames",
                "-show_entries", "stream=nb_read_frames",
                "-of", "default=noprint_wrappers=1:nokey=1",
                file_path
            ]
            result = subprocess.run(cmd_frames, capture_output=True, text=True)
            frames = int(result.stdout.strip())
            
            logger.info(f"Verification: {duration:.2f}s, {frames} frames")
            return (duration, frames)
            
        except Exception as e:
            logger.warning(f"Verification failed: {e}")
            return (0.0, 0)
    
    def _save_metadata(self, video_path: str, metadata: ExportMetadata, result: ExportResult):
        """Sauvegarde métadonnées JSON"""
        meta_path = Path(video_path).with_suffix('.json')
        
        full_meta = {
            "export": asdict(metadata),
            "result": asdict(result),
            "verification": {
                "md5": result.md5,
                "size_mb": result.size_mb,
                "duration_sec": result.duration
            }
        }
        
        with open(meta_path, 'w') as f:
            json.dump(full_meta, f, indent=2)
        
        logger.info(f"Metadata saved: {meta_path}")
    
    def export_frames(
        self,
        frames: List[Image.Image],
        prefix: str = "frame",
        format: str = "png"
    ) -> List[str]:
        """
        Exporte frames en images individuelles
        
        Returns:
            Liste des chemins créés
        """
        frames_dir = self.output_dir / "frames"
        frames_dir.mkdir(exist_ok=True)
        
        paths = []
        
        for i, frame in enumerate(frames):
            filename = f"{prefix}_{i:06d}.{format}"
            filepath = frames_dir / filename
            
            frame.save(filepath, optimize=True)
            paths.append(str(filepath))
        
        logger.info(f"✓ Exported {len(paths)} frames to {frames_dir}")
        return paths


# Alias pour compatibilité
Exporter = ExporterPREMIUM


if __name__ == "__main__":
    print("=" * 80)
    print("  EXPORTER PREMIUM - Test")
    print("=" * 80)
    
    # Initialiser
    exporter = ExporterPREMIUM("test_export")
    
    # Créer frames de test (30 frames @ 1920x1080)
    from PIL import ImageDraw
    import numpy as np
    
    print("\n[1/3] Generating test frames...")
    test_frames_dir = Path("test_frames_export")
    test_frames_dir.mkdir(exist_ok=True)
    
    for i in range(30):
        img = Image.new('RGB', (1920, 1080), (i * 8, 50, 100))
        draw = ImageDraw.Draw(img)
        
        # Gradient
        arr = np.array(img)
        for y in range(1080):
            arr[y, :, 0] = int((y / 1080) * 255)
        img = Image.fromarray(arr)
        
        draw = ImageDraw.Draw(img)
        
        # Text
        try:
            font = ImageFont.truetype("arial.ttf", 48)
        except:
            font = ImageFont.load_default()
        
        draw.text((50, 50), f"Frame {i:06d}", fill=(255, 255, 255), font=font)
        
        img.save(test_frames_dir / f"frame_{i:06d}.png")
    
    print(f"✓ Created 30 test frames")
    
    # Test 1: H.264 (rapide)
    print("\n[2/3] Test H.264 export...")
    metadata_h264 = ExportMetadata(
        location="Geneva",
        provider="maplibre",
        backend="GPU"
    )
    
    result_h264 = exporter.assemble_video(
        frames_dir=test_frames_dir,
        out_path="test_h264.mp4",
        fps=30,
        codec="h264",
        bitrate="auto",
        audio="auto",
        metadata=metadata_h264,
        watermark=False
    )
    
    print(f"\n✓ H.264 Export:")
    print(f"  File: {result_h264.out}")
    print(f"  Size: {result_h264.size_mb:.1f} MB")
    print(f"  Bitrate: {result_h264.bitrate_mbps:.1f} Mbps")
    print(f"  MD5: {result_h264.md5}")
    
    # Test 2: HEVC (si disponible)
    if "hevc" in exporter.codecs_available:
        print("\n[3/3] Test HEVC export...")
        metadata_hevc = ExportMetadata(
            location="Paris",
            provider="cesium",
            backend="GPU",
            color_primaries="bt2020"
        )
        
        result_hevc = exporter.assemble_video(
            frames_dir=test_frames_dir,
            out_path="test_hevc.mp4",
            fps=30,
            codec="hevc",
            bitrate="auto",
            audio="auto",
            metadata=metadata_hevc,
            watermark=True
        )
        
        print(f"\n✓ HEVC Export:")
        print(f"  File: {result_hevc.out}")
        print(f"  Size: {result_hevc.size_mb:.1f} MB")
        print(f"  Bitrate: {result_hevc.bitrate_mbps:.1f} Mbps")
        print(f"  MD5: {result_hevc.md5}")
    else:
        print("\n[3/3] HEVC not available (skipped)")
    
    print("\n" + "=" * 80)
    print("✓ Exporter PREMIUM tests complete")
    print("=" * 80)

"""
PRESTIGE VISUAL & SOUND ENGINE
Module dédié pour générer l'intro cinématique du Mode Prestige
avec voix, sound design et lasers synchronisés.
"""

import os
import sys
import logging
import numpy as np
import tempfile
from pathlib import Path
from typing import Optional, Tuple, Any
from dataclasses import dataclass

# Audio
import wave
from pydub import AudioSegment
from scipy import signal
from scipy.io import wavfile

# Video
try:
    from moviepy import ImageSequenceClip, AudioFileClip, CompositeVideoClip, VideoClip, VideoFileClip
    from moviepy import concatenate_videoclips
    MOVIEPY_AVAILABLE = True
except ImportError:
    # Fallback pour anciennes versions
    try:
        from moviepy.editor import ImageSequenceClip, AudioFileClip, CompositeVideoClip, VideoClip, VideoFileClip  # type: ignore
        from moviepy.editor import concatenate_videoclips  # type: ignore
        MOVIEPY_AVAILABLE = True
    except ImportError:
        print("[WARNING] moviepy not installed - video features disabled")
        MOVIEPY_AVAILABLE = False
        ImageSequenceClip = AudioFileClip = CompositeVideoClip = VideoClip = VideoFileClip = None
        concatenate_videoclips = None

from PIL import Image, ImageDraw, ImageFont, ImageFilter

# TTS
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PrestigeConfig:
    """Configuration pour l'intro Prestige"""
    duration: float = 6.5
    fps: int = 30
    width: int = 1920
    height: int = 1080
    sample_rate: int = 44100
    voice_text: str = (
        "Welcome to Drone-Like Vision — entering the Prestige Mode. "
        "You are now crossing the gate to a parallel dimension of creation. "
        "Prepare for visual intelligence beyond reality."
    )
    watermark: bool = True
    laser_colors: dict = None
    
    def __post_init__(self):
        if self.laser_colors is None:
            self.laser_colors = {
                'cyan': (0, 229, 255),
                'magenta': (255, 45, 170),
                'gold': (245, 197, 66)
            }


def build_intro_audio(config: PrestigeConfig, output_path: str) -> Optional[str]:
    """
    Génère l'audio complet : voix + sound design + ducking + normalisation
    
    Returns:
        str: Chemin du fichier audio généré, ou None si échec
    """
    logger.info("[INTRO] Building audio layers...")
    
    try:
        # === 1) SOUND DESIGN (6 couches) ===
        duration = config.duration
        sr = config.sample_rate
        samples = int(duration * sr)
        t = np.linspace(0, duration, samples)
        
        # Couche 1: Basses profondes (30-80 Hz) avec pulse
        logger.info("[INTRO] Layer 1: Deep bass (30-80Hz)")
        bass_freq = 40 + 20 * np.sin(2 * np.pi * 0.5 * t)
        bass = 0.4 * np.sin(2 * np.pi * bass_freq * t)
        # Enveloppe: montée sur 2s, pic à 3s, descente douce
        envelope = np.ones_like(t)
        envelope[t < 2.0] = (t[t < 2.0] / 2.0) ** 0.7
        envelope[t >= 3.0] = 1.0 - 0.3 * ((t[t >= 3.0] - 3.0) / (duration - 3.0)) ** 0.5
        bass *= envelope
        
        # Couche 2: Impulsions électriques (600-2000 Hz)
        logger.info("[INTRO] Layer 2: Electrical pulses")
        electrical = np.zeros_like(t)
        pulse_times = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
        for pt in pulse_times:
            if pt < duration:
                pulse_idx = int(pt * sr)
                pulse_width = int(0.05 * sr)
                if pulse_idx + pulse_width < samples:
                    freq = 1200 + 400 * np.random.random()
                    pulse = 0.3 * np.sin(2 * np.pi * freq * np.linspace(0, 0.05, pulse_width))
                    pulse *= np.exp(-10 * np.linspace(0, 0.05, pulse_width))
                    electrical[pulse_idx:pulse_idx + pulse_width] += pulse
        
        # Couche 3: Engrenages mécaniques (125-250 Hz)
        logger.info("[INTRO] Layer 3: Mechanical gears")
        gears = 0.2 * (
            np.sin(2 * np.pi * 125 * t) +
            0.7 * np.sin(2 * np.pi * 187.5 * t) +
            0.5 * np.sin(2 * np.pi * 250 * t)
        )
        # Modulation rotation
        rotation = 1 + 0.3 * np.sin(2 * np.pi * 0.8 * t)
        gears *= rotation * envelope
        
        # Couche 4: Résonance métallique (3-5 kHz)
        logger.info("[INTRO] Layer 4: Metallic resonance")
        metallic = 0.15 * (
            np.sin(2 * np.pi * 3200 * t) +
            0.6 * np.sin(2 * np.pi * 4500 * t)
        )
        decay = np.exp(-0.5 * t)
        metallic *= decay
        
        # Couche 5: Glitches digitaux (random)
        logger.info("[INTRO] Layer 5: Digital glitches")
        glitches = np.zeros_like(t)
        num_glitches = int(duration * 2)
        for _ in range(num_glitches):
            pos = np.random.random() * duration
            if pos < duration:
                idx = int(pos * sr)
                glitch_len = int(0.02 * sr)
                if idx + glitch_len < samples:
                    freq = 800 + np.random.random() * 2200
                    glitch = 0.2 * np.random.random(glitch_len) * np.sin(
                        2 * np.pi * freq * np.linspace(0, 0.02, glitch_len)
                    )
                    glitches[idx:idx + glitch_len] += glitch
        
        # Couche 6: Sweep ascendant (200-4000 Hz)
        logger.info("[INTRO] Layer 6: Ascending sweep")
        sweep_start = int(0.7 * duration * sr)
        sweep_samples = samples - sweep_start
        if sweep_samples > 0:
            sweep_t = np.linspace(0, duration - 0.7 * duration, sweep_samples)
            sweep_freq = 200 + 3800 * (sweep_t / (duration - 0.7 * duration))
            sweep = 0.25 * np.sin(2 * np.pi * sweep_freq * sweep_t)
            sweep *= np.linspace(0, 1, sweep_samples) ** 0.5
            
            full_sweep = np.zeros_like(t)
            full_sweep[sweep_start:] = sweep
        else:
            full_sweep = np.zeros_like(t)
        
        # Mix toutes les couches
        sound_design = bass + electrical + gears + metallic + glitches + full_sweep
        
        # Normalisation à -12 dBFS (fond)
        max_val = np.abs(sound_design).max()
        if max_val > 0:
            sound_design = sound_design / max_val * 0.25  # -12 dBFS
        
        # Fade in/out
        fade_in_samples = int(0.4 * sr)
        fade_out_samples = int(0.4 * sr)
        sound_design[:fade_in_samples] *= np.linspace(0, 1, fade_in_samples)
        sound_design[-fade_out_samples:] *= np.linspace(1, 0, fade_out_samples)
        
        # === 2) VOIX (TTS) ===
        voice_audio = None
        voice_engine = None
        
        if GTTS_AVAILABLE:
            try:
                logger.info("[INTRO] TTS: Attempting gTTS (Google)")
                temp_voice_mp3 = tempfile.mktemp(suffix='.mp3')
                tts = gTTS(text=config.voice_text, lang='en', slow=False)
                tts.save(temp_voice_mp3)
                
                # Convertir MP3 -> WAV
                voice_segment = AudioSegment.from_mp3(temp_voice_mp3)
                voice_segment = voice_segment.set_frame_rate(sr).set_channels(1)
                
                temp_voice_wav = tempfile.mktemp(suffix='.wav')
                voice_segment.export(temp_voice_wav, format='wav')
                
                # Charger en numpy
                _, voice_data = wavfile.read(temp_voice_wav)
                voice_audio = voice_data.astype(np.float32) / 32768.0
                voice_engine = "gTTS"
                
                # Cleanup temp
                try:
                    os.unlink(temp_voice_mp3)
                    os.unlink(temp_voice_wav)
                except:
                    pass
                    
                logger.info("[INTRO] ✓ gTTS voice generated successfully")
                
            except Exception as e:
                logger.warning(f"[INTRO] gTTS failed: {e}, trying pyttsx3...")
        
        if voice_audio is None and PYTTSX3_AVAILABLE:
            try:
                logger.info("[INTRO] TTS: Attempting pyttsx3 (offline)")
                temp_voice_wav = tempfile.mktemp(suffix='.wav')
                
                engine = pyttsx3.init()
                # Configuration voix grave
                voices = engine.getProperty('voices')
                # Chercher voix masculine
                male_voice = None
                for v in voices:
                    if 'male' in v.name.lower() or 'david' in v.name.lower():
                        male_voice = v
                        break
                if male_voice:
                    engine.setProperty('voice', male_voice.id)
                
                engine.setProperty('rate', 140)  # Légèrement ralenti
                engine.setProperty('volume', 1.0)
                
                engine.save_to_file(config.voice_text, temp_voice_wav)
                engine.runAndWait()
                
                # Charger
                _, voice_data = wavfile.read(temp_voice_wav)
                if voice_data.ndim > 1:
                    voice_data = voice_data.mean(axis=1)
                voice_audio = voice_data.astype(np.float32) / 32768.0
                voice_engine = "pyttsx3"
                
                try:
                    os.unlink(temp_voice_wav)
                except:
                    pass
                    
                logger.info("[INTRO] ✓ pyttsx3 voice generated successfully")
                
            except Exception as e:
                logger.warning(f"[INTRO] pyttsx3 failed: {e}")
        
        if voice_audio is None:
            logger.warning("[INTRO] No TTS available, continuing without voice")
            voice_engine = "none (skipped)"
        
        # === 3) DUCKING & MIX ===
        final_audio = sound_design.copy()
        
        if voice_audio is not None:
            # Resample voice si nécessaire
            if len(voice_audio) != samples:
                from scipy import interpolate
                old_indices = np.linspace(0, len(voice_audio) - 1, len(voice_audio))
                new_indices = np.linspace(0, len(voice_audio) - 1, samples)
                interpolator = interpolate.interp1d(old_indices, voice_audio, kind='linear')
                voice_audio = interpolator(new_indices)
            
            # Normaliser voix à -6 dBFS
            voice_max = np.abs(voice_audio).max()
            if voice_max > 0:
                voice_audio = voice_audio / voice_max * 0.5  # -6 dBFS
            
            # Ducking: réduire sound_design de -6dB quand la voix est présente
            voice_envelope = np.abs(voice_audio)
            voice_envelope = signal.medfilt(voice_envelope, kernel_size=2049)  # Lissage
            voice_threshold = 0.05
            ducking_mask = voice_envelope > voice_threshold
            
            # Smooth ducking transitions
            kernel = signal.windows.hann(int(0.05 * sr))
            kernel /= kernel.sum()
            ducking_smooth = signal.convolve(ducking_mask.astype(float), kernel, mode='same')
            
            # Appliquer ducking
            ducking_factor = 1.0 - 0.5 * ducking_smooth  # -6 dB = 0.5
            final_audio *= ducking_factor
            
            # Ajouter voix
            final_audio += voice_audio
            
            # Traitement voix: légère reverb
            # Simple reverb avec delay et feedback
            reverb = final_audio.copy()
            delay_samples = int(0.03 * sr)
            for i in range(3):
                delayed = np.zeros_like(reverb)
                delay_offset = delay_samples * (i + 1)
                if delay_offset < len(reverb):
                    delayed[delay_offset:] = reverb[:-delay_offset] * (0.3 ** (i + 1))
                    final_audio += delayed
            
            # Spatialisation stereo (subtle width)
            # Convertir en stereo avec légère différence de phase
            stereo = np.zeros((samples, 2), dtype=np.float32)
            stereo[:, 0] = final_audio
            # Canal droit légèrement délayé (Haas effect)
            haas_delay = int(0.001 * sr)
            stereo[haas_delay:, 1] = final_audio[:-haas_delay] * 0.95
            stereo[:haas_delay, 1] = final_audio[:haas_delay] * 0.95
            
            final_audio = stereo
        
        # === 4) NORMALISATION FINALE ===
        # Limiter à -1 dBFS
        if final_audio.ndim == 1:
            max_val = np.abs(final_audio).max()
        else:
            max_val = np.abs(final_audio).max()
        
        if max_val > 0:
            final_audio = final_audio / max_val * 0.89  # -1 dBFS
        
        # === 5) EXPORT WAV ===
        logger.info(f"[INTRO] Exporting audio to {output_path}")
        
        # Convertir en int16
        if final_audio.ndim == 1:
            audio_int16 = (final_audio * 32767).astype(np.int16)
            channels = 1
        else:
            audio_int16 = (final_audio * 32767).astype(np.int16)
            channels = 2
        
        with wave.open(output_path, 'w') as wav_file:
            wav_file.setnchannels(channels)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sr)
            wav_file.writeframes(audio_int16.tobytes())
        
        logger.info(f"[INTRO] ✓ Audio complete | TTS: {voice_engine}")
        return output_path
        
    except Exception as e:
        logger.error(f"[INTRO] Audio generation failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def detect_audio_peaks(audio_path: str, config: PrestigeConfig) -> list:
    """
    Détecte les transitoires/pics dans l'audio pour synchroniser les lasers
    
    Returns:
        list: Liste de timestamps (en secondes) des pics détectés
    """
    try:
        sr, audio_data = wavfile.read(audio_path)
        
        # Mono
        if audio_data.ndim > 1:
            audio_data = audio_data.mean(axis=1)
        
        # Normaliser
        audio_data = audio_data.astype(np.float32) / 32768.0
        
        # Enveloppe d'amplitude
        envelope = np.abs(audio_data)
        
        # Détecter pics locaux
        from scipy.signal import find_peaks
        peaks, properties = find_peaks(envelope, height=0.3, distance=int(0.2 * sr))
        
        # Convertir en timestamps
        peak_times = peaks / sr
        
        logger.info(f"[INTRO] Detected {len(peak_times)} audio peaks for laser sync")
        return peak_times.tolist()
        
    except Exception as e:
        logger.warning(f"[INTRO] Peak detection failed: {e}, using default timing")
        # Fallback: pics manuels
        return [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0]


def build_intro_visual(config: PrestigeConfig, audio_peaks: list, output_path: str) -> Optional[str]:
    """
    Génère la vidéo intro avec lasers synchronisés, engrenages et effets
    
    Args:
        config: Configuration
        audio_peaks: Liste des timestamps de pics audio
        output_path: Chemin de sortie MP4
        
    Returns:
        str: Chemin du fichier vidéo, ou None si échec
    """
    logger.info("[INTRO] Building visual sequence...")
    
    try:
        frames = []
        total_frames = int(config.duration * config.fps)
        
        # Police pour texte
        try:
            font_large = ImageFont.truetype("arial.ttf", 72)
            font_medium = ImageFont.truetype("arial.ttf", 48)
            font_small = ImageFont.truetype("arial.ttf", 32)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        for frame_num in range(total_frames):
            t = frame_num / config.fps  # Temps en secondes
            progress = t / config.duration
            
            # Fond sombre avec bokeh subtil
            img = Image.new('RGB', (config.width, config.height), (8, 10, 18))
            draw = ImageDraw.Draw(img)
            
            # Particules de fond (bokeh)
            if progress < 0.9:
                np.random.seed(42 + frame_num // 10)
                for _ in range(30):
                    x = np.random.randint(0, config.width)
                    y = np.random.randint(0, config.height)
                    r = np.random.randint(2, 8)
                    alpha = int(50 + 100 * np.random.random() * (1 - progress))
                    color = (alpha // 3, alpha // 2, alpha)
                    draw.ellipse([x - r, y - r, x + r, y + r], fill=color)
            
            # === LASERS SYNCHRONISÉS ===
            # Vérifier si on est proche d'un pic
            near_peak = any(abs(t - peak) < 0.1 for peak in audio_peaks)
            
            if progress < 0.85:
                num_lasers = 12 if near_peak else 6
                laser_intensity = 255 if near_peak else 180
                
                for i in range(num_lasers):
                    angle = (2 * np.pi * i / num_lasers) + (t * 0.5)
                    
                    # Sélectionner couleur
                    if i % 3 == 0:
                        color = tuple(int(c * laser_intensity / 255) for c in config.laser_colors['cyan'])
                    elif i % 3 == 1:
                        color = tuple(int(c * laser_intensity / 255) for c in config.laser_colors['magenta'])
                    else:
                        color = tuple(int(c * laser_intensity / 255) for c in config.laser_colors['gold'])
                    
                    # Position
                    cx, cy = config.width // 2, config.height // 2
                    length = 300 + 200 * progress
                    x1 = cx + int(50 * np.cos(angle))
                    y1 = cy + int(50 * np.sin(angle))
                    x2 = cx + int(length * np.cos(angle))
                    y2 = cy + int(length * np.sin(angle))
                    
                    # Largeur variable
                    width = 4 if near_peak else 2
                    draw.line([x1, y1, x2, y2], fill=color, width=width)
            
            # === ENGRENAGES STYLISÉS ===
            if 0.2 <= progress <= 0.8:
                gear_progress = (progress - 0.2) / 0.6
                gear_alpha = int(255 * np.sin(gear_progress * np.pi))
                
                # 3 engrenages concentriques
                for gi in range(3):
                    radius = 100 + gi * 80
                    teeth = 12 + gi * 4
                    rotation = t * (0.5 + gi * 0.2) * (1 if gi % 2 == 0 else -1)
                    
                    cx, cy = config.width // 2, config.height // 2
                    
                    # Dessiner dents
                    for tooth in range(teeth):
                        angle = (2 * np.pi * tooth / teeth) + rotation
                        inner_r = radius - 10
                        outer_r = radius + 15
                        
                        x1 = cx + int(inner_r * np.cos(angle))
                        y1 = cy + int(inner_r * np.sin(angle))
                        x2 = cx + int(outer_r * np.cos(angle))
                        y2 = cy + int(outer_r * np.sin(angle))
                        
                        color = (gear_alpha // 2, gear_alpha // 3, gear_alpha // 4)
                        draw.line([x1, y1, x2, y2], fill=color, width=3)
                    
                    # Cercle central
                    draw.ellipse(
                        [cx - radius, cy - radius, cx + radius, cy + radius],
                        outline=(gear_alpha // 2, gear_alpha // 3, gear_alpha // 4),
                        width=2
                    )
            
            # === GLYPHES/DIGITS ORBITAUX ===
            if 0.3 <= progress <= 0.75:
                glyph_progress = (progress - 0.3) / 0.45
                num_glyphs = 8
                orbit_radius = 250
                
                for gi in range(num_glyphs):
                    angle = (2 * np.pi * gi / num_glyphs) + (t * 1.5)
                    cx, cy = config.width // 2, config.height // 2
                    
                    x = cx + int(orbit_radius * np.cos(angle))
                    y = cy + int(orbit_radius * np.sin(angle))
                    
                    # Caractère random
                    chars = "01ABCDEF"
                    char = chars[(gi + frame_num // 5) % len(chars)]
                    
                    alpha = int(200 * np.sin(glyph_progress * np.pi))
                    draw.text(
                        (x, y),
                        char,
                        fill=(alpha, alpha // 2, alpha // 3),
                        font=font_small,
                        anchor="mm"
                    )
            
            # === GATE FLASH @ 3.0s ===
            gate_time = 3.0
            if abs(t - gate_time) < 0.2:
                flash_progress = 1.0 - abs(t - gate_time) / 0.2
                flash_alpha = int(255 * flash_progress)
                
                # Flash blanc central
                overlay = Image.new('RGBA', (config.width, config.height), (255, 255, 255, flash_alpha // 2))
                img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
                
                # Glitch léger
                if flash_progress > 0.7:
                    # Décalage RGB
                    arr = np.array(img)
                    shift = int(10 * flash_progress)
                    arr_shifted = arr.copy()
                    arr_shifted[:, shift:, 0] = arr[:, :-shift, 0]  # Red shift
                    arr_shifted[:, :-shift, 2] = arr[:, shift:, 2]  # Blue shift
                    img = Image.fromarray(arr_shifted)
            
            # === TEXTE FINAL ===
            if progress >= 0.5:
                text_alpha = int(255 * min(1.0, (progress - 0.5) / 0.3))
                
                # Titre principal
                title = "PRESTIGE MODE"
                bbox = draw.textbbox((0, 0), title, font=font_large)
                text_width = bbox[2] - bbox[0]
                text_x = (config.width - text_width) // 2
                text_y = config.height // 2 - 100
                
                # Ombre
                draw.text((text_x + 3, text_y + 3), title, fill=(0, 0, 0, text_alpha), font=font_large)
                # Texte
                draw.text((text_x, text_y), title, fill=(text_alpha, text_alpha, text_alpha), font=font_large)
                
                # Sous-titre
                if progress >= 0.65:
                    subtitle_alpha = int(255 * min(1.0, (progress - 0.65) / 0.25))
                    subtitle = "DRONE-LIVE VISION"
                    bbox_sub = draw.textbbox((0, 0), subtitle, font=font_medium)
                    sub_width = bbox_sub[2] - bbox_sub[0]
                    sub_x = (config.width - sub_width) // 2
                    sub_y = text_y + 100
                    
                    draw.text((sub_x, sub_y), subtitle, fill=(0, 200, 255, subtitle_alpha), font=font_medium)
            
            # === WATERMARK ===
            if config.watermark:
                wm_text = "UNIVERSAL • Prestige"
                wm_alpha = int(255 * 0.35)
                bbox_wm = draw.textbbox((0, 0), wm_text, font=font_small)
                wm_width = bbox_wm[2] - bbox_wm[0]
                wm_x = config.width - wm_width - 30
                wm_y = config.height - 60
                
                draw.text((wm_x, wm_y), wm_text, fill=(wm_alpha, wm_alpha, wm_alpha), font=font_small)
            
            # Appliquer glow sur les éléments brillants (après 40%)
            if progress > 0.4:
                img = img.filter(ImageFilter.GaussianBlur(radius=1))
            
            frames.append(np.array(img))
            
            if frame_num % 30 == 0:
                logger.info(f"[INTRO] Rendering frame {frame_num + 1}/{total_frames}")
        
        # === ASSEMBLAGE VIDÉO ===
        logger.info("[INTRO] Assembling video clip...")
        clip = ImageSequenceClip(frames, fps=config.fps)
        
        # Pas d'audio ici (sera ajouté dans render_intro)
        
        # Exporter
        logger.info(f"[INTRO] Exporting to {output_path}")
        clip.write_videofile(
            output_path,
            codec='libx264',
            bitrate='8M',
            audio=False,
            logger=None
        )
        
        logger.info("[INTRO] ✓ Visual complete")
        return output_path
        
    except Exception as e:
        logger.error(f"[INTRO] Visual generation failed: {e}")
        import traceback
        traceback.print_exc()
        return None


def render_intro(duration_s: float = 6.5, watermark: bool = True) -> Optional[Any]:
    """
    Fonction principale: génère l'intro complète avec audio + vidéo
    
    Args:
        duration_s: Durée de l'intro en secondes (6-8s recommandé)
        watermark: Afficher le watermark UNIVERSAL
        
    Returns:
        VideoClip: Clip MoviePy prêt à être concaténé, ou None si échec
    """
    logger.info(f"[INTRO] === PRESTIGE VISUAL & SOUND ENGINE ===")
    logger.info(f"[INTRO] Rendering intro: {duration_s}s")
    
    try:
        # Configuration
        config = PrestigeConfig(duration=duration_s, watermark=watermark)
        
        # Créer dossier temp
        temp_dir = Path(tempfile.gettempdir()) / "prestige_intro"
        temp_dir.mkdir(exist_ok=True)
        
        audio_path = str(temp_dir / "intro_audio.wav")
        video_path = str(temp_dir / "intro_video.mp4")
        
        # === 1) AUDIO ===
        audio_file = build_intro_audio(config, audio_path)
        if not audio_file:
            logger.warning("[INTRO] Audio generation failed, continuing without audio")
            audio_peaks = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
        else:
            # Détecter pics pour sync lasers
            audio_peaks = detect_audio_peaks(audio_file, config)
        
        # === 2) VIDÉO ===
        video_file = build_intro_visual(config, audio_peaks, video_path)
        if not video_file:
            logger.error("[INTRO] Visual generation failed")
            return None
        
        # === 3) COMBINAISON ===
        video_clip = VideoFileClip(video_file)
        
        if audio_file and os.path.exists(audio_file):
            audio_clip = AudioFileClip(audio_file)
            video_clip = video_clip.with_audio(audio_clip)
            logger.info("[INTRO] Lasers synced: OK")
        
        # === 4) FADE IN/OUT ===
        # MoviePy 2.x: Appliquer les effets via .apply()
        import moviepy.video.fx as vfx
        
        fade_in_effect = vfx.FadeIn(0.4)
        video_clip = fade_in_effect.apply(video_clip)
        
        fade_out_effect = vfx.FadeOut(0.4)
        video_clip = fade_out_effect.apply(video_clip)
        
        logger.info("[INTRO] Prestige Visual & Sound Ready ✓")
        
        return video_clip
        
    except Exception as e:
        logger.error(f"[INTRO] Render failed: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    # Test autonome
    print("=== PRESTIGE INTRO TEST ===")
    clip = render_intro(duration_s=6.5, watermark=True)
    
    if clip:
        output = "out/intro_test.mp4"
        os.makedirs("out", exist_ok=True)
        
        clip.write_videofile(
            output,
            codec='libx264',
            bitrate='8M',
            logger=None
        )
        print(f"\n✓ Intro saved to: {output}")
    else:
        print("\n✗ Intro generation failed")

"""
Gestion audio et voix-off pour DroneLive Vision
Son d'intro futuriste + TTS (Text-To-Speech)
"""

import os
import wave
import struct
import math
from pathlib import Path
from typing import Optional


def generate_intro_sfx(output_path: str, duration_sec: float = 2.0) -> str:
    """
    Génère un son d'intro futuriste synthétique
    
    Args:
        output_path: Chemin de sortie du fichier WAV
        duration_sec: Durée en secondes
    
    Returns:
        Chemin du fichier généré
    """
    sample_rate = 44100
    num_samples = int(sample_rate * duration_sec)
    
    # Génère un effet sonore: fréquence basse montante + chime
    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        
        # Fréquence basse qui monte (60Hz -> 200Hz)
        freq_bass = 60 + (140 * t / duration_sec)
        bass = 0.3 * math.sin(2 * math.pi * freq_bass * t)
        
        # Chime harmonique à 1200Hz
        chime = 0.15 * math.sin(2 * math.pi * 1200 * t) * math.exp(-3 * t)
        
        # Combine et applique envelope
        envelope = math.exp(-1.5 * t)
        signal = (bass + chime) * envelope
        
        # Converti en 16-bit PCM
        sample = int(signal * 32767)
        sample = max(-32768, min(32767, sample))
        samples.append(sample)
    
    # Sauvegarde en WAV
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with wave.open(output_path, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            wav_file.writeframes(struct.pack('<h', sample))
    
    return output_path


def play_intro_sfx(assets_path: Optional[str] = None) -> str:
    """
    Charge ou génère le son d'intro
    
    Args:
        assets_path: Dossier des assets (optionnel)
    
    Returns:
        Chemin du fichier audio
    """
    if assets_path is None:
        assets_path = Path(__file__).parent.parent / "assets" / "sfx"
    else:
        assets_path = Path(assets_path)
    
    sfx_path = assets_path / "prestige_intro.wav"
    
    # Génère si n'existe pas
    if not sfx_path.exists():
        print(f"[INFO] Génération du son d'intro: {sfx_path}")
        generate_intro_sfx(str(sfx_path))
    
    return str(sfx_path)


def tts_voiceover(text: str, lang: str = "fr", output_path: Optional[str] = None) -> Optional[str]:
    """
    Génère une voix-off avec TTS
    
    Args:
        text: Texte à synthétiser
        lang: Code langue (fr, en, etc.)
        output_path: Chemin de sortie (optionnel)
    
    Returns:
        Chemin du fichier audio généré ou None si échec
    """
    try:
        import pyttsx3
        
        # Initialise le moteur TTS
        engine = pyttsx3.init()
        
        # Configure la voix
        voices = engine.getProperty('voices')
        
        # Cherche une voix dans la langue demandée
        target_voice = None
        lang_code = lang.lower()[:2]
        
        for voice in voices:
            if lang_code in voice.languages or lang_code in voice.id.lower():
                target_voice = voice.id
                break
        
        if target_voice:
            engine.setProperty('voice', target_voice)
        
        # Configure vitesse et volume
        engine.setProperty('rate', 150)  # Vitesse de parole
        engine.setProperty('volume', 0.9)
        
        # Génère le fichier audio
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            engine.save_to_file(text, output_path)
            engine.runAndWait()
            return output_path
        else:
            # Parle directement
            engine.say(text)
            engine.runAndWait()
            return None
            
    except ImportError:
        print("[WARN] pyttsx3 non installé. Voix-off désactivée.")
        print("[INFO] Installez: pip install pyttsx3")
        return None
    except Exception as e:
        print(f"[WARN] TTS échoué: {e}")
        return None


def get_default_voiceover_text(lang: str = "fr") -> str:
    """
    Retourne le texte par défaut pour la voix-off
    
    Args:
        lang: Code langue
    
    Returns:
        Texte de voix-off
    """
    texts = {
        "fr": "Mode Prestige activé. Connexion à DroneLive Vision Virtuelle.",
        "en": "Prestige Mode activated. Connecting to DroneLive Virtual Vision.",
        "es": "Modo Prestigio activado. Conectando a Visión Virtual DroneLive.",
        "de": "Prestige-Modus aktiviert. Verbindung zu DroneLive Virtual Vision.",
    }
    
    return texts.get(lang, texts["fr"])

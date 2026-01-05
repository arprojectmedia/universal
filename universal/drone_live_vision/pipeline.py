"""
Pipeline principal DroneLive Vision
Orchestrateur de la génération vidéo drone virtuelle
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
import numpy as np
from moviepy import VideoFileClip, ImageClip, AudioFileClip, CompositeVideoClip, concatenate_videoclips
from PIL import Image

from .geo_utils import to_latlon, validate_coords
from .camera_profiles import CAMERA_PROFILES, generate_camera_path
from .overlays import add_watermark, add_title
from .audio_voice import play_intro_sfx, tts_voiceover, get_default_voiceover_text
from .exporters import export_mp4, export_all_platforms


class DronePipeline:
    """Pipeline complet de génération vidéo drone"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialise le pipeline
        
        Args:
            config: Configuration (dict depuis prestige.json)
        """
        self.config = config
        self.latitude: Optional[float] = None
        self.longitude: Optional[float] = None
        self.address: Optional[str] = None
        self.input_video: Optional[str] = None
        self.camera_profile: str = config.get("camera", {}).get("default_profile", "orbit_45")
        self.altitude: float = config.get("camera", {}).get("default_altitude", 80.0)
        self.lang: str = "fr"
        self.client_name: str = "Universal"
        self.watermark_text: str = os.getenv("AR_PROJECT_WATERMARK", "AR-Project – L'intelligence créative")
        
        # Flags
        self.enable_intro_audio: bool = config.get("audio", {}).get("intro_sfx", True)
        self.enable_voiceover: bool = config.get("audio", {}).get("voiceover", True)
        self.export_4k: bool = False
        
        # Résultats intermédiaires
        self.video_clip: Optional[VideoFileClip] = None
        self.intro_audio_path: Optional[str] = None
        self.voiceover_audio_path: Optional[str] = None
    
    def ingest(
        self,
        address: Optional[str] = None,
        latlon: Optional[tuple] = None,
        input_video: Optional[str] = None
    ) -> "DronePipeline":
        """
        Ingère les paramètres d'entrée
        
        Args:
            address: Adresse textuelle (ex: "Lac Léman, Genève")
            latlon: Tuple (latitude, longitude)
            input_video: Chemin vers vidéo existante
        
        Returns:
            self (chaînage)
        """
        if input_video:
            self.input_video = input_video
            print(f"[INGEST] Vidéo source: {input_video}")
        elif latlon:
            lat, lon = latlon
            if validate_coords(lat, lon):
                self.latitude = lat
                self.longitude = lon
                print(f"[INGEST] Coordonnées: {lat}, {lon}")
            else:
                raise ValueError(f"Coordonnées invalides: {lat}, {lon}")
        elif address:
            self.address = address
            print(f"[INGEST] Adresse: {address}")
        else:
            raise ValueError("Doit fournir: address, latlon, ou input_video")
        
        return self
    
    def geocode(self) -> "DronePipeline":
        """
        Géocode l'adresse en coordonnées GPS
        
        Returns:
            self (chaînage)
        """
        if self.latitude and self.longitude:
            # Déjà géocodé
            return self
        
        if not self.address:
            raise ValueError("Aucune adresse à géocoder")
        
        print(f"[GEOCODE] Résolution: {self.address}...")
        result = to_latlon(self.address)
        
        if result:
            self.latitude = result["lat"]
            self.longitude = result["lon"]
            print(f"[GEOCODE] Trouvé: {self.latitude}, {self.longitude}")
        else:
            raise ValueError(f"Impossible de géocoder: {self.address}")
        
        return self
    
    def build_scene(self) -> "DronePipeline":
        """
        Construit la scène 3D virtuelle (placeholder pour l'instant)
        
        Returns:
            self (chaînage)
        """
        if self.input_video:
            # Mode vidéo réelle: charge la vidéo
            print(f"[SCENE] Chargement vidéo: {self.input_video}")
            self.video_clip = VideoFileClip(self.input_video)
        else:
            # Mode virtuel: génère une scène placeholder
            print(f"[SCENE] Génération scène virtuelle pour: {self.latitude}, {self.longitude}")
            
            # Pour l'instant: crée une image placeholder bleue (ciel)
            # TODO: Intégrer vraie génération 3D/satellite
            width = 1920 if not self.export_4k else 3840
            height = 1080 if not self.export_4k else 2160
            
            # Crée une image de test (ciel bleu + texte)
            img = Image.new('RGB', (width, height), color=(135, 206, 235))  # Sky blue
            
            # Ajoute du texte de debug
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(img)
            try:
                font = ImageFont.truetype("arial.ttf", 48)
            except:
                font = ImageFont.load_default()
            
            text = f"DroneLive Vision\n{self.latitude:.4f}, {self.longitude:.4f}"
            draw.text((width // 2 - 200, height // 2 - 50), text, fill=(255, 255, 255), font=font)
            
            # Convertit en clip vidéo
            duration = CAMERA_PROFILES[self.camera_profile]["duration_sec"]
            self.video_clip = ImageClip(np.array(img), duration=duration)
            self.video_clip = self.video_clip.with_fps(self.config["render"]["fps"])
        
        return self
    
    def simulate_camera(self) -> "DronePipeline":
        """
        Applique les mouvements de caméra virtuels
        
        Returns:
            self (chaînage)
        """
        if not self.video_clip:
            raise ValueError("Aucune scène à simuler (appeler build_scene d'abord)")
        
        print(f"[CAMERA] Profil: {self.camera_profile}, Altitude: {self.altitude}m")
        
        # Génère le path de caméra
        profile = CAMERA_PROFILES[self.camera_profile]
        fps = self.config["render"]["fps"]
        
        # Pour l'instant: applique un effet de zoom/pan basique
        # TODO: Implémenter vraie simulation 3D avec le path généré
        
        # Exemple simple: zoom in/out selon le profil
        if "dolly" in self.camera_profile:
            # Zoom progressif
            self.video_clip = self.video_clip.resized(lambda t: 1 + 0.3 * t / self.video_clip.duration)
        
        return self
    
    def apply_overlays(self) -> "DronePipeline":
        """
        Applique les overlays (watermark, titres)
        
        Returns:
            self (chaînage)
        """
        if not self.video_clip:
            raise ValueError("Aucune vidéo pour overlays")
        
        print("[OVERLAYS] Application watermark et titres...")
        
        # Applique le watermark sur chaque frame
        def apply_watermark_frame(get_frame, t):
            frame = get_frame(t)
            return add_watermark(frame, text=self.watermark_text)
        
        self.video_clip = self.video_clip.transform(apply_watermark_frame)
        
        # Ajoute un titre au début (3 premières secondes)
        title_duration = 3.0
        if self.video_clip.duration >= title_duration:
            def apply_title_frame(get_frame, t):
                frame = get_frame(t)
                if t < title_duration:
                    # Fade in du titre
                    opacity = min(1.0, t / 0.5)  # Fade in sur 0.5s
                    if t > title_duration - 0.5:
                        opacity = (title_duration - t) / 0.5  # Fade out
                    
                    if opacity > 0.1:
                        title_text = f"{self.client_name} - DroneLive Vision"
                        subtitle = self.address if self.address else f"{self.latitude:.4f}, {self.longitude:.4f}"
                        frame = add_title(frame, title_text, subtitle)
                
                return frame
            
            self.video_clip = self.video_clip.transform(apply_title_frame)
        
        return self
    
    def voiceover(self) -> "DronePipeline":
        """
        Génère et applique la voix-off
        
        Returns:
            self (chaînage)
        """
        if not self.enable_voiceover:
            print("[VOICEOVER] Désactivé")
            return self
        
        print(f"[VOICEOVER] Génération TTS en {self.lang}...")
        
        text = get_default_voiceover_text(self.lang)
        
        # Génère le fichier audio
        temp_dir = Path("./temp")
        temp_dir.mkdir(exist_ok=True)
        voiceover_path = temp_dir / "voiceover.wav"
        
        result = tts_voiceover(text, self.lang, str(voiceover_path))
        
        if result:
            self.voiceover_audio_path = result
            print(f"[VOICEOVER] Généré: {result}")
        else:
            print("[VOICEOVER] Échec TTS, continue sans voix-off")
        
        return self
    
    def render(self) -> "DronePipeline":
        """
        Assemble et rend la vidéo finale
        
        Returns:
            self (chaînage)
        """
        if not self.video_clip:
            raise ValueError("Aucune vidéo à rendre")
        
        print("[RENDER] Assemblage final...")
        
        # Combine avec l'intro AI startup si activé
        clips_to_combine = []
        
        if self.enable_intro_audio:
            # Chemin vers l'intro visuelle et audio
            intro_video_path = Path(__file__).parent.parent / "assets" / "visuals" / "ai_startup.mp4"
            intro_audio_path = play_intro_sfx()
            self.intro_audio_path = intro_audio_path
            
            # Vérifie si l'intro visuelle existe
            if intro_video_path.exists():
                print("[RENDER] → Chargement intro AI Startup (visuel + audio)...")
                
                # Charge la vidéo d'intro
                intro_visual = VideoFileClip(str(intro_video_path))
                
                # Remplace l'audio par notre intro audio puissant
                intro_audio = AudioFileClip(intro_audio_path)
                intro_clip = intro_visual.with_audio(intro_audio)
                
                # Assure la même résolution que la vidéo principale
                target_resolution = (1920, 1080)
                if intro_clip.size != target_resolution:
                    intro_clip = intro_clip.resized(target_resolution)
                
                clips_to_combine.append(intro_clip)
                
                print(f"[RENDER] → Intro AI: {intro_clip.duration:.1f}s | {intro_clip.size}")
                
            else:
                # Fallback: clip noir avec audio si vidéo intro n'existe pas
                print("[RENDER] → Intro visuelle non trouvée, utilise clip noir...")
                intro_duration = 5.0
                black_frame = np.zeros((1080, 1920, 3), dtype=np.uint8)
                intro_clip = ImageClip(black_frame, duration=intro_duration)
                intro_clip = intro_clip.with_fps(self.config["render"]["fps"])
                intro_audio = AudioFileClip(intro_audio_path).with_duration(intro_duration)
                intro_clip = intro_clip.with_audio(intro_audio)
                
                clips_to_combine.append(intro_clip)
        
        # Ajoute le clip principal avec transition fade
        if clips_to_combine:
            # Applique un fade in sur le clip principal (0.5s)
            print("[RENDER] → Application transition fade...")
            from moviepy.video.fx import FadeIn as FadeInFX
            main_clip_with_fade = self.video_clip.fx(FadeInFX, 0.5)
            clips_to_combine.append(main_clip_with_fade)
        else:
            clips_to_combine.append(self.video_clip)
        
        # Concatène avec transition
        if len(clips_to_combine) > 1:
            print(f"[RENDER] → Concaténation {len(clips_to_combine)} clips...")
            self.video_clip = concatenate_videoclips(clips_to_combine, method="compose")
        
        # Ajoute la voix-off si disponible
        if self.voiceover_audio_path and os.path.exists(self.voiceover_audio_path):
            try:
                vo_audio = AudioFileClip(self.voiceover_audio_path)
                # Mixe avec l'audio existant ou remplace
                if self.video_clip.audio:
                    from moviepy import CompositeAudioClip
                    mixed_audio = CompositeAudioClip([self.video_clip.audio, vo_audio])
                    self.video_clip = self.video_clip.with_audio(mixed_audio)
                else:
                    self.video_clip = self.video_clip.with_audio(vo_audio)
            except Exception as e:
                print(f"[WARN] Impossible d'ajouter voix-off: {e}")
        
        return self
    
    def export(
        self,
        output_path: str,
        export_variants: bool = False
    ) -> str:
        """
        Exporte la vidéo finale
        
        Args:
            output_path: Chemin de sortie
            export_variants: Si True, exporte aussi les variantes plateformes
        
        Returns:
            Chemin du fichier principal exporté
        """
        if not self.video_clip:
            raise ValueError("Aucune vidéo à exporter")
        
        print(f"[EXPORT] Écriture: {output_path}")
        
        # Détermine la résolution
        if self.export_4k:
            resolution = (3840, 2160)
        else:
            resolution = (
                self.config["render"]["resolution"]["width"],
                self.config["render"]["resolution"]["height"]
            )
        
        # Resize si nécessaire
        if self.video_clip.size != resolution:
            self.video_clip = self.video_clip.resized(resolution)
        
        # Exporte
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        self.video_clip.write_videofile(
            output_path,
            codec=self.config["render"]["codec"],
            bitrate=self.config["render"]["bitrate"],
            fps=self.config["render"]["fps"],
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )
        
        print(f"[OK] Vidéo exportée: {output_path}")
        
        # Exporte les variantes si demandé
        if export_variants:
            print("[EXPORT] Génération variantes plateformes...")
            variants = export_all_platforms(output_path, output_dir=os.path.dirname(output_path))
            for platform, path in variants.items():
                if path:
                    print(f"  - {platform}: {path}")
        
        # Nettoyage
        self.video_clip.close()
        
        return output_path
    
    def cleanup(self):
        """Nettoie les ressources temporaires"""
        if self.video_clip:
            self.video_clip.close()
        
        # Supprime les fichiers temporaires
        temp_files = [self.voiceover_audio_path]
        for f in temp_files:
            if f and os.path.exists(f):
                try:
                    os.remove(f)
                except:
                    pass

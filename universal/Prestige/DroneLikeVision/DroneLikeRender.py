"""
DroneLike Renderer
Moteur de rendu pour les vues drone virtuelles
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from typing import Optional, Tuple, List
from .DroneLikeCore import DroneLikeEngine, DroneLikeConfig


class DroneLikeRenderer:
    """
    Renderer pour générer les frames de vue drone
    
    Applique les effets visuels, overlays et post-processing
    """
    
    def __init__(self, engine: DroneLikeEngine):
        self.engine = engine
        self.config = engine.config
        
    def render_frame(
        self,
        background: Optional[Image.Image] = None,
        add_hud: bool = True,
        add_motion_blur: bool = False
    ) -> Image.Image:
        """
        Génère une frame de rendu
        
        Args:
            background: Image de fond (ou génère un ciel par défaut)
            add_hud: Ajouter l'interface HUD
            add_motion_blur: Ajouter motion blur
            
        Returns:
            Image PIL de la frame rendue
        """
        # Créer fond si non fourni
        if background is None:
            background = self._generate_sky_background()
        
        # Redimensionner background si nécessaire
        if background.size != (self.config.width, self.config.height):
            background = background.resize(
                (self.config.width, self.config.height),
                Image.Resampling.LANCZOS
            )
        
        frame = background.copy()
        
        # Appliquer effets
        if add_motion_blur:
            frame = self._apply_motion_blur(frame)
        
        # Ajouter HUD
        if add_hud:
            frame = self._add_hud_overlay(frame)
        
        return frame
    
    def _generate_sky_background(self) -> Image.Image:
        """Génère un fond de ciel dégradé"""
        img = Image.new('RGB', (self.config.width, self.config.height))
        draw = ImageDraw.Draw(img)
        
        # Dégradé de ciel
        for y in range(self.config.height):
            # Bleu ciel dégradé
            t = y / self.config.height
            r = int(135 + (200 - 135) * t)
            g = int(206 + (230 - 206) * t)
            b = int(235 + (255 - 235) * t)
            draw.line([(0, y), (self.config.width, y)], fill=(r, g, b))
        
        # Ajouter quelques nuages
        np.random.seed(42)
        for _ in range(5):
            x = np.random.randint(0, self.config.width)
            y = np.random.randint(0, self.config.height // 2)
            w = np.random.randint(100, 300)
            h = np.random.randint(50, 100)
            
            # Nuage blanc semi-transparent
            cloud = Image.new('RGBA', (w, h), (255, 255, 255, 100))
            cloud = cloud.filter(ImageFilter.GaussianBlur(radius=20))
            img.paste(cloud, (x, y), cloud)
        
        return img
    
    def _apply_motion_blur(self, frame: Image.Image, strength: float = 2.0) -> Image.Image:
        """Applique un flou de mouvement directionnel"""
        # Calculer direction du mouvement
        velocity_mag = np.linalg.norm(self.engine.velocity)
        
        if velocity_mag > 0.1:
            # Appliquer blur gaussien léger
            return frame.filter(ImageFilter.GaussianBlur(radius=strength))
        
        return frame
    
    def _add_hud_overlay(self, frame: Image.Image) -> Image.Image:
        """Ajoute l'overlay HUD (Head-Up Display) style drone"""
        # Convertir en RGBA pour overlay
        overlay = Image.new('RGBA', frame.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Couleur HUD (cyan)
        hud_color = (0, 255, 255, 200)
        
        # Crosshair central
        cx, cy = self.config.width // 2, self.config.height // 2
        crosshair_size = 20
        draw.line([
            (cx - crosshair_size, cy),
            (cx + crosshair_size, cy)
        ], fill=hud_color, width=2)
        draw.line([
            (cx, cy - crosshair_size),
            (cx, cy + crosshair_size)
        ], fill=hud_color, width=2)
        draw.ellipse([
            cx - 5, cy - 5,
            cx + 5, cy + 5
        ], outline=hud_color, width=2)
        
        # Horizon artificiel
        horizon_y = cy
        pitch_offset = int(self.engine.rotation[0] * 2)  # Pitch influence
        draw.line([
            (100, horizon_y + pitch_offset),
            (self.config.width - 100, horizon_y + pitch_offset)
        ], fill=hud_color, width=1)
        
        # Altitude et vitesse
        altitude = self.engine.position[2]
        speed = np.linalg.norm(self.engine.velocity)
        
        # Texte altitude (gauche)
        alt_text = f"ALT: {altitude:.1f}m"
        draw.text((20, 20), alt_text, fill=hud_color)
        
        # Texte vitesse (droite)
        speed_text = f"SPD: {speed:.1f}m/s"
        draw.text((self.config.width - 150, 20), speed_text, fill=hud_color)
        
        # Position GPS (bas gauche)
        pos_text = f"POS: ({self.engine.position[0]:.1f}, {self.engine.position[1]:.1f})"
        draw.text((20, self.config.height - 40), pos_text, fill=hud_color)
        
        # Rotation (bas droite)
        rot_text = f"YAW: {self.engine.rotation[1]:.1f}°"
        draw.text((self.config.width - 150, self.config.height - 40), rot_text, fill=hud_color)
        
        # Coins du cadre
        corner_size = 30
        corners = [
            (20, 20),  # Top-left
            (self.config.width - 20, 20),  # Top-right
            (20, self.config.height - 20),  # Bottom-left
            (self.config.width - 20, self.config.height - 20)  # Bottom-right
        ]
        
        for i, (x, y) in enumerate(corners):
            if i == 0:  # Top-left
                draw.line([(x, y), (x + corner_size, y)], fill=hud_color, width=2)
                draw.line([(x, y), (x, y + corner_size)], fill=hud_color, width=2)
            elif i == 1:  # Top-right
                draw.line([(x, y), (x - corner_size, y)], fill=hud_color, width=2)
                draw.line([(x, y), (x, y + corner_size)], fill=hud_color, width=2)
            elif i == 2:  # Bottom-left
                draw.line([(x, y), (x + corner_size, y)], fill=hud_color, width=2)
                draw.line([(x, y), (x, y - corner_size)], fill=hud_color, width=2)
            else:  # Bottom-right
                draw.line([(x, y), (x - corner_size, y)], fill=hud_color, width=2)
                draw.line([(x, y), (x, y - corner_size)], fill=hud_color, width=2)
        
        # Combiner overlay avec frame
        frame_rgba = frame.convert('RGBA')
        combined = Image.alpha_composite(frame_rgba, overlay)
        
        return combined.convert('RGB')
    
    def render_sequence(
        self,
        trajectory: List[dict],
        background: Optional[Image.Image] = None,
        add_hud: bool = True
    ) -> List[Image.Image]:
        """
        Génère une séquence complète de frames
        
        Args:
            trajectory: Liste de positions/rotations
            background: Image de fond
            add_hud: Ajouter HUD
            
        Returns:
            Liste d'images PIL
        """
        frames = []
        
        for waypoint in trajectory:
            # Mettre à jour position/rotation du moteur
            pos = waypoint['position']
            rot = waypoint['rotation']
            
            self.engine.set_position(pos[0], pos[1], pos[2])
            self.engine.set_rotation(rot[0], rot[1], rot[2])
            
            # Render frame
            frame = self.render_frame(
                background=background,
                add_hud=add_hud,
                add_motion_blur=False
            )
            
            frames.append(frame)
        
        return frames


if __name__ == "__main__":
    # Test du renderer
    from .DroneLikeCore import DroneLikeEngine
    
    engine = DroneLikeEngine()
    renderer = DroneLikeRenderer(engine)
    
    print("DroneLike Renderer initialized")
    
    # Générer une frame de test
    frame = renderer.render_frame(add_hud=True)
    print(f"Generated test frame: {frame.size}")
    
    # Sauvegarder
    frame.save("test_drone_frame.png")
    print("Saved to test_drone_frame.png")

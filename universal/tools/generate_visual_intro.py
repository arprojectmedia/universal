"""
Générateur d'intro visuelle pour Mode Prestige
Séquence de démarrage IA: arcs électriques, engrenages, circuits, logo AR-Project
"""

import os
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math


def create_ai_startup_frame(frame_num: int, total_frames: int, width: int = 1920, height: int = 1080):
    """
    Crée une frame de la séquence de démarrage IA
    
    Args:
        frame_num: Numéro de la frame actuelle
        total_frames: Nombre total de frames
        width, height: Dimensions
    
    Returns:
        Image PIL
    """
    # Progression temporelle (0.0 à 1.0)
    t = frame_num / max(total_frames - 1, 1)
    
    # Fond noir
    img = Image.new('RGB', (width, height), color=(0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # === PHASE 1: ARCS ÉLECTRIQUES (0.0 - 0.3) ===
    if t < 0.3:
        phase_t = t / 0.3
        
        # Arcs électriques bleu-cyan
        num_arcs = 8
        for arc_idx in range(num_arcs):
            # Position aléatoire mais déterministe
            seed = arc_idx + frame_num
            np.random.seed(seed)
            
            x1 = np.random.randint(0, width)
            y1 = np.random.randint(0, height)
            x2 = x1 + np.random.randint(-200, 200)
            y2 = y1 + np.random.randint(-200, 200)
            
            # Intensité qui pulse
            intensity = int(255 * phase_t * (0.5 + 0.5 * math.sin(frame_num * 0.5 + arc_idx)))
            color = (0, intensity // 2, intensity)
            
            draw.line([(x1, y1), (x2, y2)], fill=color, width=3)
    
    # === PHASE 2: ENGRENAGES DIGITAUX (0.2 - 0.5) ===
    if 0.2 <= t <= 0.5:
        phase_t = (t - 0.2) / 0.3
        
        # Centre de l'écran
        cx, cy = width // 2, height // 2
        
        # Dessine des cercles concentriques (engrenages abstraits)
        num_gears = 5
        for i in range(num_gears):
            radius = 100 + i * 80
            alpha = int(255 * phase_t * (1 - i / num_gears))
            
            # Rotation
            rotation = (frame_num * 2 + i * 30) % 360
            
            # Cercle
            color = (alpha // 3, alpha // 2, alpha)
            draw.ellipse(
                [(cx - radius, cy - radius), (cx + radius, cy + radius)],
                outline=color,
                width=2
            )
            
            # Dents d'engrenage (lignes radiales)
            num_teeth = 12
            for tooth in range(num_teeth):
                angle = math.radians(rotation + tooth * 360 / num_teeth)
                x1 = cx + radius * 0.9 * math.cos(angle)
                y1 = cy + radius * 0.9 * math.sin(angle)
                x2 = cx + radius * 1.1 * math.cos(angle)
                y2 = cy + radius * 1.1 * math.sin(angle)
                
                draw.line([(x1, y1), (x2, y2)], fill=color, width=1)
    
    # === PHASE 3: CIRCUITS LUMINEUX (0.4 - 0.7) ===
    if 0.4 <= t <= 0.7:
        phase_t = (t - 0.4) / 0.3
        
        # Grille de circuits
        grid_spacing = 80
        for x in range(0, width, grid_spacing):
            for y in range(0, height, grid_spacing):
                # Propagation depuis le centre
                dist_from_center = math.sqrt((x - width//2)**2 + (y - height//2)**2)
                max_dist = math.sqrt((width//2)**2 + (height//2)**2)
                
                if dist_from_center / max_dist < phase_t:
                    # Point lumineux
                    intensity = int(255 * (1 - dist_from_center / max_dist))
                    color = (intensity // 4, intensity // 2, intensity)
                    draw.ellipse([(x-2, y-2), (x+2, y+2)], fill=color)
                    
                    # Connexions horizontales/verticales
                    if x + grid_spacing < width:
                        draw.line([(x, y), (x + grid_spacing, y)], fill=color, width=1)
                    if y + grid_spacing < height:
                        draw.line([(x, y), (x, y + grid_spacing)], fill=color, width=1)
    
    # === PHASE 4: PULSATION CENTRALE (0.6 - 0.9) ===
    if 0.6 <= t <= 0.9:
        phase_t = (t - 0.6) / 0.3
        
        cx, cy = width // 2, height // 2
        
        # Pulsation énergétique
        pulse_radius = int(400 * phase_t)
        pulse_intensity = int(255 * (1 - phase_t))
        
        # Cercles concentriques qui s'étendent
        for r in range(0, pulse_radius, 20):
            alpha = int(pulse_intensity * (1 - r / pulse_radius))
            color = (alpha, alpha // 2, alpha // 4)
            draw.ellipse(
                [(cx - r, cy - r), (cx + r, cy + r)],
                outline=color,
                width=2
            )
    
    # === PHASE 5: LOGO AR-PROJECT (0.7 - 1.0) ===
    if t >= 0.7:
        phase_t = (t - 0.7) / 0.3
        
        # Fade in du logo
        alpha = int(255 * min(phase_t * 2, 1.0))
        
        # Texte principal
        try:
            font_large = ImageFont.truetype("arialbd.ttf", 72)
            font_medium = ImageFont.truetype("arial.ttf", 36)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
        
        # "AR-Project"
        text1 = "AR-Project"
        bbox1 = draw.textbbox((0, 0), text1, font=font_large)
        text1_width = bbox1[2] - bbox1[0]
        text1_x = (width - text1_width) // 2
        text1_y = height // 2 - 80
        
        draw.text((text1_x, text1_y), text1, fill=(alpha, alpha, alpha), font=font_large)
        
        # "The Creative Intelligence"
        text2 = "The Creative Intelligence"
        bbox2 = draw.textbbox((0, 0), text2, font=font_medium)
        text2_width = bbox2[2] - bbox2[0]
        text2_x = (width - text2_width) // 2
        text2_y = height // 2 + 20
        
        draw.text((text2_x, text2_y), text2, fill=(alpha // 2, alpha // 2, alpha), font=font_medium)
        
        # Ligne décorative
        if phase_t > 0.5:
            line_alpha = int(alpha * (phase_t - 0.5) / 0.5)
            line_y = height // 2
            line_width = int(300 * (phase_t - 0.5) / 0.5)
            
            draw.line(
                [(width // 2 - line_width, line_y), (width // 2 + line_width, line_y)],
                fill=(line_alpha // 2, line_alpha // 2, line_alpha),
                width=2
            )
    
    # === POST-PROCESSING: Glow effect ===
    if t > 0.4:
        # Léger flou pour effet de lueur
        img = img.filter(ImageFilter.GaussianBlur(radius=1))
    
    return img


def generate_ai_startup_video(output_path: str, duration: float = 5.0, fps: int = 30):
    """
    Génère la vidéo complète de démarrage IA
    
    Args:
        output_path: Chemin de sortie MP4
        duration: Durée en secondes
        fps: Frames par seconde
    """
    try:
        from moviepy import ImageSequenceClip
    except ImportError:
        print("[ERROR] MoviePy requis: pip install moviepy")
        return None
    
    print(f"[VIDEO] Génération intro visuelle ({duration}s @ {fps} fps)...")
    
    total_frames = int(duration * fps)
    frames = []
    
    for frame_num in range(total_frames):
        if frame_num % 10 == 0:
            print(f"  → Frame {frame_num + 1}/{total_frames}...")
        
        frame = create_ai_startup_frame(frame_num, total_frames)
        frames.append(np.array(frame))
    
    print("  → Assemblage vidéo...")
    
    # Crée le clip
    clip = ImageSequenceClip(frames, fps=fps)
    
    # Export
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    clip.write_videofile(
        output_path,
        codec='libx264',
        bitrate='8M',
        fps=fps,
        audio=False,
        logger=None
    )
    
    print(f"[OK] Intro vidéo générée: {output_path}")
    print(f"     Durée: {duration}s | FPS: {fps} | Résolution: 1920x1080")
    
    return output_path


if __name__ == "__main__":
    # Génère la vidéo d'intro
    base_path = Path(__file__).parent.parent / "assets" / "visuals"
    base_path.mkdir(parents=True, exist_ok=True)
    
    output_video = base_path / "ai_startup.mp4"
    
    print("=" * 60)
    print("GÉNÉRATION INTRO VISUELLE - MODE PRESTIGE")
    print("=" * 60)
    print()
    
    generate_ai_startup_video(str(output_video), duration=5.0, fps=30)
    
    print()
    print("=" * 60)
    print("✓ INTRO VISUELLE TERMINÉE")
    print("=" * 60)
    print()
    print(f"Fichier: {output_video}")
    print()

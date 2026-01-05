"""
Overlays vidéo: watermark, titres, callouts
"""

from typing import Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
import numpy as np


def add_watermark(
    frame: np.ndarray,
    text: str = "AR-Project – L'intelligence créative",
    position: str = "bottom-right",
    opacity: float = 0.7,
    font_size: int = 24
) -> np.ndarray:
    """
    Ajoute un watermark sur une frame
    
    Args:
        frame: Frame numpy (H, W, 3) RGB
        text: Texte du watermark
        position: Position (bottom-right, bottom-left, top-right, top-left)
        opacity: Opacité du texte (0.0 à 1.0)
        font_size: Taille de la police
    
    Returns:
        Frame avec watermark
    """
    h, w, _ = frame.shape
    
    # Convertit en PIL pour le texte
    pil_img = Image.fromarray(frame)
    overlay = Image.new('RGBA', pil_img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Charge une police (fallback si non disponible)
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    # Calcule la taille du texte
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Calcule la position
    margin = 20
    if position == "bottom-right":
        x = w - text_width - margin
        y = h - text_height - margin
    elif position == "bottom-left":
        x = margin
        y = h - text_height - margin
    elif position == "top-right":
        x = w - text_width - margin
        y = margin
    elif position == "top-left":
        x = margin
        y = margin
    else:
        x = w - text_width - margin
        y = h - text_height - margin
    
    # Dessine le texte avec opacité
    alpha = int(255 * opacity)
    draw.text((x, y), text, fill=(255, 255, 255, alpha), font=font)
    
    # Combine avec la frame originale
    pil_img = pil_img.convert('RGBA')
    watermarked = Image.alpha_composite(pil_img, overlay)
    
    # Retourne en numpy RGB
    return np.array(watermarked.convert('RGB'))


def add_title(
    frame: np.ndarray,
    title: str,
    subtitle: Optional[str] = None,
    position: str = "top-center",
    font_size_title: int = 48,
    font_size_subtitle: int = 28,
    bg_opacity: float = 0.5
) -> np.ndarray:
    """
    Ajoute un titre principal (et sous-titre optionnel) sur une frame
    
    Args:
        frame: Frame numpy (H, W, 3) RGB
        title: Texte du titre
        subtitle: Texte du sous-titre (optionnel)
        position: Position (top-center, center, bottom-center)
        font_size_title: Taille police titre
        font_size_subtitle: Taille police sous-titre
        bg_opacity: Opacité du fond noir derrière le texte
    
    Returns:
        Frame avec titre
    """
    h, w, _ = frame.shape
    
    pil_img = Image.fromarray(frame)
    overlay = Image.new('RGBA', pil_img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Charge les polices
    try:
        font_title = ImageFont.truetype("arialbd.ttf", font_size_title)
        font_subtitle = ImageFont.truetype("arial.ttf", font_size_subtitle)
    except:
        font_title = ImageFont.load_default()
        font_subtitle = ImageFont.load_default()
    
    # Mesure le titre
    bbox_title = draw.textbbox((0, 0), title, font=font_title)
    title_width = bbox_title[2] - bbox_title[0]
    title_height = bbox_title[3] - bbox_title[1]
    
    # Mesure le sous-titre si présent
    total_height = title_height
    subtitle_width = 0
    subtitle_height = 0
    if subtitle:
        bbox_subtitle = draw.textbbox((0, 0), subtitle, font=font_subtitle)
        subtitle_width = bbox_subtitle[2] - bbox_subtitle[0]
        subtitle_height = bbox_subtitle[3] - bbox_subtitle[1]
        total_height += subtitle_height + 10
    
    # Calcule la position verticale
    if position == "top-center":
        y_start = 60
    elif position == "center":
        y_start = (h - total_height) // 2
    elif position == "bottom-center":
        y_start = h - total_height - 60
    else:
        y_start = 60
    
    # Dessine un fond semi-transparent
    bg_margin = 30
    bg_x1 = (w - max(title_width, subtitle_width)) // 2 - bg_margin
    bg_y1 = y_start - bg_margin
    bg_x2 = (w + max(title_width, subtitle_width)) // 2 + bg_margin
    bg_y2 = y_start + total_height + bg_margin
    
    bg_alpha = int(255 * bg_opacity)
    draw.rectangle([(bg_x1, bg_y1), (bg_x2, bg_y2)], fill=(0, 0, 0, bg_alpha))
    
    # Dessine le titre
    x_title = (w - title_width) // 2
    draw.text((x_title, y_start), title, fill=(255, 255, 255, 255), font=font_title)
    
    # Dessine le sous-titre si présent
    if subtitle:
        x_subtitle = (w - subtitle_width) // 2
        y_subtitle = y_start + title_height + 10
        draw.text((x_subtitle, y_subtitle), subtitle, fill=(200, 200, 200, 255), font=font_subtitle)
    
    # Combine
    pil_img = pil_img.convert('RGBA')
    result = Image.alpha_composite(pil_img, overlay)
    
    return np.array(result.convert('RGB'))


def add_callout(
    frame: np.ndarray,
    text: str,
    position: Tuple[int, int],
    arrow_to: Optional[Tuple[int, int]] = None,
    font_size: int = 20
) -> np.ndarray:
    """
    Ajoute un callout (annotation avec flèche) sur une frame
    
    Args:
        frame: Frame numpy (H, W, 3) RGB
        text: Texte du callout
        position: Position (x, y) du texte
        arrow_to: Position (x, y) de la pointe de la flèche (optionnel)
        font_size: Taille de la police
    
    Returns:
        Frame avec callout
    """
    pil_img = Image.fromarray(frame)
    overlay = Image.new('RGBA', pil_img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Charge la police
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    # Mesure le texte
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Position du texte
    x, y = position
    
    # Dessine fond du callout
    padding = 8
    draw.rectangle(
        [(x - padding, y - padding), (x + text_width + padding, y + text_height + padding)],
        fill=(0, 0, 0, 200)
    )
    
    # Dessine le texte
    draw.text((x, y), text, fill=(255, 255, 0, 255), font=font)
    
    # Dessine la flèche si spécifiée
    if arrow_to:
        arrow_start_x = x + text_width // 2
        arrow_start_y = y + text_height + padding
        arrow_end_x, arrow_end_y = arrow_to
        
        # Ligne de la flèche
        draw.line(
            [(arrow_start_x, arrow_start_y), (arrow_end_x, arrow_end_y)],
            fill=(255, 255, 0, 255),
            width=2
        )
        
        # Pointe de la flèche (petit triangle)
        arrow_size = 8
        draw.polygon([
            (arrow_end_x, arrow_end_y),
            (arrow_end_x - arrow_size, arrow_end_y - arrow_size),
            (arrow_end_x + arrow_size, arrow_end_y - arrow_size)
        ], fill=(255, 255, 0, 255))
    
    # Combine
    pil_img = pil_img.convert('RGBA')
    result = Image.alpha_composite(pil_img, overlay)
    
    return np.array(result.convert('RGB'))

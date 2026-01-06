import os
import logging
from typing import Optional

# Simuler une IA de précomposition (à remplacer par la vraie logique IA si besoin)
def precompose_image(image_path: str, directive: str, category: str, network: str) -> Optional[str]:
    """
    Applique une directive IA à l'image et sauvegarde le résultat dans WORK/_precomposed/.
    Retourne le chemin de l'image générée ou None si échec.
    """
    try:
        from PIL import Image, ImageDraw
        # Charger l'image d'origine
        img = Image.open(image_path)
        # Simuler une modification visuelle (ex: halo)
        draw = ImageDraw.Draw(img)
        draw.rectangle([10, 10, 100, 100], outline="red", width=5)
        # Créer le dossier de sortie
        work_dir = os.path.dirname(os.path.dirname(image_path))
        precompose_dir = os.path.join(work_dir, '_precomposed')
        os.makedirs(precompose_dir, exist_ok=True)
        # Sauvegarder avec le même nom
        basename = os.path.basename(image_path)
        out_path = os.path.join(precompose_dir, basename)
        img.save(out_path)
        logging.info(f"precompose_ok: {out_path}")
        return out_path
    except Exception as e:
        logging.error(f"precompose_failed: {e}")
        return None

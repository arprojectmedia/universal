import os
import shutil
from math import ceil
from PIL import Image, ImageOps

# Minimal copy of FORMATS_RESEAUX used pour créer les dossiers
FORMATS_RESEAUX = {
    "Instagram": {"Post": (1080, 1080), "Story": (1080, 1920), "Reel": (1080, 1920), "Carrousel": (1080, 1080)},
    "TikTok": {"Vidéo": (1080, 1920), "Photo": (1080, 1920)},
    "Facebook": {"Post": (1200, 630), "Story": (1080, 1920), "Reel": (1080, 1920)},
}


def create_client_output_dirs(base_client, reseaux=None):
    """
    Crée l'arborescence d'exports pour un client.
    """
    if reseaux is None:
        reseaux = list(FORMATS_RESEAUX.keys())

    exports_root = os.path.join(base_client, "exports")
    os.makedirs(exports_root, exist_ok=True)

    for reseau in reseaux:
        reseau_folder = reseau.lower()
        formats = FORMATS_RESEAUX.get(reseau, {})
        for format_nom in formats.keys():
            target = os.path.join(exports_root, reseau_folder, format_nom.lower())
            photos = os.path.join(target, "photos")
            videos = os.path.join(target, "videos")
            preview = os.path.join(target, "preview")
            os.makedirs(photos, exist_ok=True)
            os.makedirs(videos, exist_ok=True)
            os.makedirs(preview, exist_ok=True)

    os.makedirs(os.path.join(exports_root, "preview_all"), exist_ok=True)


def generate_preview_collage(base_client, reseau=None, cols=3, thumb_size=(300, 300), max_images=9, out_name="preview_collage.jpg"):
    """
    Génère un collage à partir des images trouvées dans exports.
    """
    if reseau:
        search_root = os.path.join(base_client, "exports", reseau.lower())
    else:
        search_root = os.path.join(base_client, "exports")

    if not os.path.isdir(search_root):
        print(f"[WARN] Dossier introuvable pour prévisualisation : {search_root}")
        return None

    imgs = []
    for root, _, files in os.walk(search_root):
        for f in files:
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                imgs.append(os.path.join(root, f))
                if len(imgs) >= max_images:
                    break
        if len(imgs) >= max_images:
            break

    if not imgs:
        print("[INFO] Aucune image trouvée pour générer un collage.")
        return None

    n = len(imgs)
    rows = ceil(n / cols)
    thumb_w, thumb_h = thumb_size
    collage_w = cols * thumb_w
    collage_h = rows * thumb_h

    collage = Image.new('RGB', (collage_w, collage_h), (255, 255, 255))

    for idx, img_path in enumerate(imgs):
        try:
            img = Image.open(img_path).convert('RGB')
            thumb = ImageOps.fit(img, thumb_size, Image.LANCZOS)
            x = (idx % cols) * thumb_w
            y = (idx // cols) * thumb_h
            collage.paste(thumb, (x, y))
        except Exception as e:
            print(f"[WARN] Impossible d'ouvrir {img_path} : {e}")

    if reseau:
        out_dir = os.path.join(base_client, "exports", reseau.lower())
    else:
        out_dir = os.path.join(base_client, "exports", "preview_all")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, out_name)
    try:
        collage.save(out_path, "JPEG", quality=90)
        print(f"[OK] Collage généré : {out_path}")
        return out_path
    except Exception as e:
        print(f"[ERREUR] Impossible d'enregistrer le collage : {e}")
        return None

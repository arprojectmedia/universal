import os
import cv2
import numpy as np
import json
from typing import Optional

def process_image_superior(input_path: str, output_path: str, options: Optional[dict] = None) -> bool:
    """
    Applique l'effet Supérieur Premium à une image.
    """
    print(f"[SUPERIOR] Start → {input_path}")
    opts = options or {}
    preset_name = opts.get('preset', 'clean')
    preset_path = os.path.join(os.path.dirname(__file__), 'superior_presets.json')
    preset = {}
    try:
        with open(preset_path, 'r', encoding='utf-8') as f:
            presets = json.load(f)
        preset = presets.get(preset_name, presets.get('clean', {}))
    except Exception as e:
        print(f"[SUPERIOR] Error preset: {e}")
        preset = {}
    intensity = float(opts.get('intensity', preset.get('intensity', 0.7)))
    contrast = float(opts.get('contrast', preset.get('contrast', 1.12)))
    denoise = int(opts.get('denoise', preset.get('denoise', 7)))
    vignette = float(opts.get('vignette', preset.get('vignette', 0.12)))

    # === Bootstrap mode: inject placeholder if no file ===
    bootstrap = opts.get('bootstrap', False)
    if bootstrap and (not os.path.exists(input_path) or cv2.imread(input_path) is None):
        print(f"[SUPERIOR] Bootstrap mode: no input file, injecting placeholder.")
        import numpy as np
        img = np.zeros((512, 512, 3), dtype=np.uint8)
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        ok = cv2.imwrite(output_path, img)
        if not ok:
            print(f"[SUPERIOR] Error: cannot write placeholder {output_path}")
            return False
        print(f"[SUPERIOR] Placeholder written → {output_path}")
        return True

    # === Étape PRECOMPOSE optionnelle ===
    directive = None
    directive_source = None
    precompose_path = None
    try:
        # Chercher directive par image (prioritaire)
        input_dir = os.path.dirname(input_path)
        basename = os.path.splitext(os.path.basename(input_path))[0]
        per_image_directive = os.path.join(input_dir, f"{basename}.directive.txt")
        global_directive = os.path.join(input_dir, "_directive.txt")
        if os.path.isfile(per_image_directive):
            with open(per_image_directive, "r", encoding="utf-8") as f:
                directive = f.read().strip()
            directive_source = per_image_directive
        elif os.path.isfile(global_directive):
            with open(global_directive, "r", encoding="utf-8") as f:
                directive = f.read().strip()
            directive_source = global_directive
        if directive:
            print(f"[PRECOMPOSE] directive_present: True, directive_source: {directive_source}")
            try:
                from precompose import precompose_image
                # Catégorie et réseau peuvent être passés via options ou fixés
                category = opts.get('category', 'default')
                network = opts.get('network', 'default')
                precompose_path = precompose_image(input_path, directive, category, network)
                if precompose_path:
                    print(f"[PRECOMPOSE] precompose_ok: {precompose_path}")
                    input_path = precompose_path  # Remplacer l'entrée du pipeline
                else:
                    print(f"[PRECOMPOSE] precompose_failed, fallback_original: {input_path}")
            except Exception as e:
                print(f"[PRECOMPOSE] precompose_failed: {e}, fallback_original: {input_path}")
        else:
            print(f"[PRECOMPOSE] directive_present: False")
    except Exception as e:
        print(f"[PRECOMPOSE] directive_read_error: {e}, fallback_original: {input_path}")

    # === Pipeline existant inchangé ===
    try:
        img = cv2.imread(input_path)
        if img is None:
            print(f"[SUPERIOR] Error: image not found {input_path}")
            return False
        # Micro-contraste
        blur = cv2.GaussianBlur(img, (0,0), 3.0)
        detail = cv2.normalize(img.astype(np.float32) - blur.astype(np.float32), None, -intensity, intensity, cv2.NORM_MINMAX)
        img = np.clip(img.astype(np.float32) + detail, 0, 255).astype(np.uint8)
        # Denoising
        img = cv2.fastNlMeansDenoisingColored(img, None, denoise, denoise, 7, 21)
        # Color grading neutre
        img = cv2.convertScaleAbs(img, alpha=contrast, beta=0)
        # Vignettage subtil
        h, w = img.shape[:2]
        kernel_x = cv2.getGaussianKernel(w, int(w*0.5))
        kernel_y = cv2.getGaussianKernel(h, int(h*0.5))
        kernel = kernel_y @ kernel_x.T
        vignette_mask = kernel / kernel.max()
        vignette_3 = np.dstack([vignette_mask]*3)
        img = np.clip(img.astype(np.float32) * (1.0 - vignette*vignette_3), 0, 255).astype(np.uint8)
        # Output
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        ok = cv2.imwrite(output_path, img)
        if not ok:
            print(f"[SUPERIOR] Error: cannot write {output_path}")
            return False
        print(f"[SUPERIOR] Done → {output_path}")
        return True
    except Exception as e:
        print(f"[SUPERIOR] Error → {e}")
        return False

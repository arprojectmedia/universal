def candlelight_auto(frame):
    """
    Analyse la luminosité moyenne de l'image pour choisir automatiquement
    le mode Candlelight le plus adapté.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    brightness = float(gray.mean())

    if brightness > 160:
        return candlelight_soft(frame)
    elif brightness < 100:
        return candlelight_concert(frame)
    else:
        return candlelight_medium(frame)
def candlelight_soft(frame):
    return apply_candlelight_effect(
        frame,
        intensity=0.35,
        warmth=10,
        bloom_strength=0.20,
        glow_radius=13,
        dimming=0.08
    )
    def candlelight_hdr(frame):
        """
        Mode Candlelight HDR : conserve l'ambiance chaude mais augmente
        la micro-texture et le contraste local.
        """
        base = candlelight_medium(frame)
        img = base.astype(np.float32) / 255.0

        # Renforcement local type "clarity"
        gray = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY)
        gray_blur = cv2.GaussianBlur(gray, (0, 0), 3.0)
        detail = cv2.normalize(gray - gray_blur, None, -0.5, 0.5, cv2.NORM_MINMAX)
        detail_3 = np.dstack([detail] * 3)
        img = np.clip(img + detail_3 * 0.5, 0.0, 1.0)

        # Légère augmentation de contraste global
        img = np.clip((img - 0.5) * 1.15 + 0.5, 0.0, 1.0)

        return (img * 255).astype(np.uint8)

    def candlelight_luxe(frame):
        """
        Mode Candlelight Luxe : glow très doux, chaleur raffinée, légère
        réduction de bruit (style photo studio premium).
        """
        base = candlelight_soft(frame)
        img = base.astype(np.float32) / 255.0

        # Glow doux supplémentaire
        glow = cv2.GaussianBlur(img, (0, 0), 9.0)
        img = cv2.addWeighted(img, 0.8, glow, 0.4, 0.0)

        # Légère réduction de bruit
        img_bgr = (img * 255).astype(np.uint8)
        denoised = cv2.fastNlMeansDenoisingColored(img_bgr, None, 5, 5, 7, 21)
        img = denoised.astype(np.float32) / 255.0

        # Petite touche de chaleur en plus
        b, g, r = cv2.split(img)
        r = np.clip(r * 1.06, 0.0, 1.0)
        b = np.clip(b * 0.96, 0.0, 1.0)
        img = cv2.merge([b, g, r])

        return (img * 255).astype(np.uint8)

def candlelight_medium(frame):
    return apply_candlelight_effect(
        frame,
        intensity=0.55,
        warmth=16,
        bloom_strength=0.40,
        glow_radius=17,
        dimming=0.12
    )

def candlelight_concert(frame):
    return apply_candlelight_effect(
        frame,
        intensity=0.75,
        warmth=22,
        bloom_strength=0.65,
        glow_radius=23,
        dimming=0.18
    )
"""
╔════════════════════════════════════════════════════════════════════════════╗
║                  CANDLELIGHT MODE - UNIVERSAL PRO                        ║
║         Effet visuel chaleureux, glow doux, ambiance concert              ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os
import cv2
import numpy as np
import json
from typing import Optional

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

DEFAULT_INTENSITY = 0.6
DEFAULT_GLOW_RADIUS = 60
DEFAULT_WARMTH = 0.8
DEFAULT_DIMMING = 0.15

# ═══════════════════════════════════════════════════════════════════════════
# TRAITEMENT IMAGE CANDLELIGHT
# ═══════════════════════════════════════════════════════════════════════════

def process_image_candlelight(input_path: str, output_path: str, options: Optional[dict] = None) -> bool:
    """
    Applique l'effet Candlelight à une image.
    """
    opts = options or {}
    mode = opts.get('mode', 'medium')
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        img = cv2.imread(input_path)
        if img is None:
            print(f"[CANDLELIGHT] Erreur: image introuvable {input_path}")
            return True
        # Sélection du mode premium
        if mode == "auto":
            result = candlelight_auto(img)
        elif mode == "soft":
            result = candlelight_soft(img)
        elif mode == "concert":
            result = candlelight_concert(img)
        elif mode == "hdr":
            result = candlelight_hdr(img)
        elif mode == "luxe":
            result = candlelight_luxe(img)
        else:
            result = candlelight_medium(img)
        diff = np.abs(result.astype(np.int32) - img.astype(np.int32)).mean()
        if diff < 2.0:
            print("[CANDLELIGHT] Image identique, relance avec mode concert.")
            result2 = candlelight_concert(img)
            diff2 = np.abs(result2.astype(np.int32) - img.astype(np.int32)).mean()
            if diff2 < 2.0:
                print("[CANDLELIGHT] Effet non appliqué : image inchangée.")
                return True
            result = result2
        ok = cv2.imwrite(output_path, result)
        if not ok:
            print(f"[CANDLELIGHT] Erreur écriture output: {output_path}")
            return True
        return True
    except Exception as e:
        print(f"[CANDLELIGHT] Exception: {e}")
        return True

# ═══════════════════════════════════════════════════════════════════════════
# TRAITEMENT VIDÉO CANDLELIGHT
# ═══════════════════════════════════════════════════════════════════════════

def process_video_candlelight(input_path: str, output_path: str, options: Optional[dict] = None) -> bool:
    """
    Applique l'effet Candlelight à une vidéo (frame by frame).
    """
    opts = options or {}
    intensity = opts.get('intensity', DEFAULT_INTENSITY)
    glow_radius = opts.get('glow_radius', DEFAULT_GLOW_RADIUS)
    warmth = opts.get('warmth', DEFAULT_WARMTH)
    dimming = opts.get('dimming', DEFAULT_DIMMING)
    # Sécurité sur les paramètres
    if not isinstance(intensity, (int, float)):
        intensity = 1.0
    if not isinstance(glow_radius, int):
        glow_radius = 8
    if not isinstance(warmth, (int, float)):
        warmth = 1.0
    if not isinstance(dimming, (int, float)):
        dimming = 0.15
    try:
        # Créer le dossier output si nécessaire
        import os
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            print(f"[CANDLELIGHT] Erreur: vidéo introuvable {input_path}")
            return True
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, cap.get(cv2.CAP_PROP_FPS),
                             (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))))
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            try:
                result = apply_candlelight_effect(frame, intensity, glow_radius, warmth, dimming)
                out.write(result)
            except Exception as e:
                print(f"[CANDLELIGHT] Exception frame: {e}")
                continue
        cap.release()
        out.release()
        return True
    except Exception as e:
        print(f"[CANDLELIGHT] Exception: {e}")
        return True

# ═══════════════════════════════════════════════════════════════════════════
# EFFET PRINCIPAL CANDLELIGHT
# ═══════════════════════════════════════════════════════════════════════════

def apply_candlelight_effect(frame,
                            intensity=0.7,
                            glow_radius=21,
                            warmth=20,
                            dimming=0.15,
                            bloom_strength=0.6):
    img = frame.astype(np.float32) / 255.0
    h, w = img.shape[:2]

    # Glow
    glow = cv2.GaussianBlur(img, (0,0), glow_radius)
    img = cv2.addWeighted(img, 1.0, glow, bloom_strength * float(intensity), 0.0)

    # Warmth
    b, g, r = cv2.split(img)
    warmth_factor = 1.0 + (float(warmth) * float(intensity) / 100.0)
    cool_factor = 1.0 - (float(warmth) * float(intensity) / 200.0)
    r = np.clip(r * warmth_factor, 0.0, 1.0)
    b = np.clip(b * cool_factor, 0.0, 1.0)
    img = cv2.merge([b, g, r])

    # Dimming
    img = np.clip(img * (1.0 - float(dimming) * float(intensity)), 0.0, 1.0)

    # Vignette
    kernel_x = cv2.getGaussianKernel(w, int(w * 0.5))
    kernel_y = cv2.getGaussianKernel(h, int(h * 0.5))
    kernel = kernel_y @ kernel_x.T
    vignette = kernel / kernel.max()
    vignette_3 = np.dstack([vignette] * 3)
    img = np.clip(img * (1.0 + (vignette_3 - 1.0) * 0.7 * float(intensity)), 0.0, 1.0)

    return (img * 255).astype(np.uint8)

# ═══════════════════════════════════════════════════════════════════════════
# PRESETS
# ═══════════════════════════════════════════════════════════════════════════

PRESETS = {
    "concert": {
        "intensity": 0.75,
        "glow_radius": 90,
        "warmth": 1.0,
        "dimming": 0.17
    },
    "glow_soft": {
        "intensity": 0.55,
        "glow_radius": 55,
        "warmth": 0.7,
        "dimming": 0.11
    },
    "classic": {
        "intensity": 0.62,
        "glow_radius": 65,
        "warmth": 0.82,
        "dimming": 0.14
    },
    "vignette_plus": {
        "intensity": 0.68,
        "glow_radius": 70,
        "warmth": 0.9,
        "dimming": 0.16
    },
    "tiktok_candle": {
        "intensity": 0.8,
        "glow_radius": 100,
        "warmth": 1.1,
        "dimming": 0.19
    }
}

def apply_preset(frame: np.ndarray, preset_name: str = "classic", verbose: bool = False) -> np.ndarray:
    if preset_name not in PRESETS:
        preset_name = "classic"
    params = PRESETS[preset_name]
    if verbose:
        print(f"[CANDLELIGHT] Appliquer preset {preset_name}: {params}")
    return apply_candlelight_effect(frame, **params)

# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("TEST MODULE CANDLELIGHT")
    print("=" * 80)
    test_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    test_frame[:, :] = [60, 80, 100]
    cv2.circle(test_frame, (640, 200), 80, (255, 255, 255), -1)
    cv2.circle(test_frame, (300, 400), 30, (240, 220, 200), -1)
    result = apply_preset(test_frame, "concert", verbose=True)
    print("\n✓ Test terminé")
    print("=" * 80)

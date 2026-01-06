import cv2
import numpy as np
import os
from modules.candlelight.candlelight import apply_candlelight_effect

def test_candlelight_internal():
    input_path = "test_input.jpg"
    output_dir = "outputs/candlelight"
    output_path = os.path.join(output_dir, "test_output.jpg")
    # Créer un input factice si absent
    if not os.path.exists(input_path):
        img = np.zeros((512, 512, 3), dtype=np.uint8)
        img[:] = [60, 80, 100]
        cv2.circle(img, (256, 256), 120, (255, 255, 255), -1)
        cv2.imwrite(input_path, img)
    img = cv2.imread(input_path)
    if img is None:
        print("[CANDLELIGHT TEST] Erreur lecture input.")
        return
    # Appliquer l'effet premium
    result = apply_candlelight_effect(img, intensity=0.8, glow_radius=80, warmth=1.0, dimming=0.15)
    if result is None:
        print("[CANDLELIGHT TEST] Erreur: résultat None.")
        return
    # Créer le dossier output si nécessaire
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    cv2.imwrite(output_path, result)
    # Vérifier la différence visuelle
    diff = np.abs(result.astype(np.int32) - img.astype(np.int32)).mean()
    if diff < 2.0:
        print("[CANDLELIGHT TEST] Erreur: image non modifiée.")
        return
    print("Candlelight opérationnel : test interne validé.")

if __name__ == "__main__":
    test_candlelight_internal()

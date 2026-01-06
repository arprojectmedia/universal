import cv2
from .candlelight import (
    candlelight_soft,
    candlelight_medium,
    candlelight_concert,
    candlelight_auto,
    candlelight_hdr,
    candlelight_luxe,
)

def process_video_candlelight(input_path: str,
                              output_path: str,
                              mode: str = "auto"):
    """
    Applique le mode Candlelight choisi à chaque frame d'une vidéo.
    Ne dépend pas de FastAPI, utilisable en local par Universal.
    """
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"Impossible d'ouvrir la vidéo : {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if mode == "soft":
                processed = candlelight_soft(frame)
            elif mode == "concert":
                processed = candlelight_concert(frame)
            elif mode == "hdr":
                processed = candlelight_hdr(frame)
            elif mode == "luxe":
                processed = candlelight_luxe(frame)
            elif mode == "auto":
                processed = candlelight_auto(frame)
            else:
                processed = candlelight_medium(frame)

            out.write(processed)
    finally:
        cap.release()
        out.release()

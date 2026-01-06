import time

def geocode_stub(payload):
    # Simule la géocodification
    loc = payload.get("location", {})
    if "lat" in loc and "lng" in loc:
        return {"lat": loc["lat"], "lng": loc["lng"], "bbox": [loc["lat"]-0.001, loc["lng"]-0.001, loc["lat"]+0.001, loc["lng"]+0.001], "source": "direct"}
    # Fallback mock
    return {"lat": 48.8584, "lng": 2.2945, "bbox": [48.8583, 2.2944, 48.8585, 2.2946], "source": "stub"}

def plan_stub(payload, geo):
    # Simule la génération d'un plan de vol
    return {
        "waypoints": geo and [
            {"lat": geo["lat"], "lng": geo["lng"], "alt_m": payload.get("flight", {}).get("altitude_m", 100)}
        ] or [],
        "altitude": payload.get("flight", {}).get("altitude_m", 100),
        "speed": payload.get("flight", {}).get("speed_mps", 5),
        "duration": payload.get("output", {}).get("duration_sec", 60),
        "style": payload.get("flight", {}).get("style", "orbit")
    }

def shotlist_stub(payload, plan):
    # Simule la création d'une shotlist
    return [{"type": plan.get("style", "orbit"), "duration": plan.get("duration", 60)}]

def render_stub(payload, plan, shotlist):
    # Simule le rendu vidéo (stub)
    time.sleep(0.1)
    return {"preview_path": "preview_stub.json", "video_path": "final_video_stub.mp4", "meta": {"frames": 1800, "fps": 30}}

def postprocess_stub(payload, render_artifacts):
    # Simule l'export final
    return {"exports": [render_artifacts.get("video_path", "final_video_stub.mp4")], "log": "run.log"}

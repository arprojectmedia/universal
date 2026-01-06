import os
import time
import json
from datetime import datetime
from pathlib import Path
from .engine_stub import geocode_stub, plan_stub, shotlist_stub, render_stub, postprocess_stub
from .logger import log_step

EXPORTS_ROOT = "exports/prestige"


def run_prestige_pipeline(payload: dict) -> dict:
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_path = payload.get("project_path")
    export_dir = os.path.join(project_path, EXPORTS_ROOT, run_id)
    os.makedirs(export_dir, exist_ok=True)
    outputs = {}
    warnings = []
    logs = []
    t0 = time.time()
    try:
        # Step 1: Geocode
        t1 = time.time()
        geo = geocode_stub(payload)
        log_step("step_01_geocode_location", "ok", time.time()-t1, str(geo))
        # Step 2: Mission plan
        t2 = time.time()
        plan = plan_stub(payload, geo)
        log_step("step_02_build_mission_plan", "ok", time.time()-t2, str(plan))
        # Step 3: Shotlist
        t3 = time.time()
        shotlist = shotlist_stub(payload, plan)
        log_step("step_03_select_shotlist", "ok", time.time()-t3, str(shotlist))
        # Step 4: Render simulation
        t4 = time.time()
        render_artifacts = render_stub(payload, plan, shotlist)
        log_step("step_04_render_simulation", "ok", time.time()-t4, str(render_artifacts))
        # Step 5: Postprocess
        t5 = time.time()
        exports = postprocess_stub(payload, render_artifacts)
        log_step("step_05_postprocess", "ok", time.time()-t5, str(exports))
        # Write outputs
        with open(os.path.join(export_dir, "mission.json"), "w", encoding="utf-8") as f:
            json.dump({"payload": payload, "geo": geo, "plan": plan, "shotlist": shotlist}, f, indent=2)
        with open(os.path.join(export_dir, "render_preview.json"), "w", encoding="utf-8") as f:
            json.dump(render_artifacts, f, indent=2)
        with open(os.path.join(export_dir, "run.log"), "w", encoding="utf-8") as f:
            f.write(f"Run {run_id} completed.\n")
        # Simulate video file
        video_path = os.path.join(export_dir, "final_video_stub.mp4")
        with open(video_path, "wb") as f:
            f.write(b"STUB_MP4_FILE_PRESTIGE_PIPELINE")
        outputs = {
            "mission_json": os.path.join(export_dir, "mission.json"),
            "render_preview": os.path.join(export_dir, "render_preview.json"),
            "final_video": video_path,
            "run_log": os.path.join(export_dir, "run.log")
        }
        status = "ok"
    except Exception as e:
        status = "error"
        warnings.append(str(e))
    total_time = time.time() - t0
    return {
        "status": status,
        "run_id": run_id,
        "export_dir": export_dir,
        "outputs": outputs,
        "warnings": warnings,
        "duration_sec": total_time
    }

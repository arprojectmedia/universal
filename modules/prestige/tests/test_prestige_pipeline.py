import os
from modules.prestige.pipeline_prestige import run_prestige_pipeline

def test_run_prestige_pipeline_ok(tmp_path):
    payload = {
        "project_path": str(tmp_path),
        "mode": "prestige",
        "location": {"address": "1 Infinite Loop, Cupertino"},
        "output": {"duration_sec": 60, "fps": 30, "resolution": "4k", "aspect_ratio": "16:9", "format": "mp4"}
    }
    result = run_prestige_pipeline(payload)
    assert result["status"] == "ok"
    assert "export_dir" in result
    assert os.path.isdir(result["export_dir"])

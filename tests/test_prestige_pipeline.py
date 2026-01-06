import os
import shutil
import pytest
from modules.prestige import mission_validator, pipeline_prestige

def test_pipeline_ok(tmp_path):
    payload = {
        "project_path": str(tmp_path),
        "mode": "prestige",
        "location": {"address": "1 Infinite Loop, Cupertino"},
        "output": {"duration_sec": 60, "fps": 30, "resolution": "4k", "aspect_ratio": "16:9", "format": "mp4"}
    }
    validated = mission_validator.validate_and_normalize(payload)
    result = pipeline_prestige.run_prestige_pipeline(validated)
    assert result["status"] == "ok"
    assert os.path.isdir(result["export_dir"])
    assert os.path.isfile(result["outputs"]["mission_json"])
    assert os.path.isfile(result["outputs"]["final_video"])
    assert os.path.isfile(result["outputs"]["run_log"])
    # Clean up
    shutil.rmtree(result["export_dir"], ignore_errors=True)

def test_pipeline_rejects_image_field():
    payload = {
        "project_path": "C:/tmp/test_prestige",
        "mode": "prestige",
        "location": {"address": "1 Infinite Loop, Cupertino"},
        "output": {"duration_sec": 60, "fps": 30, "resolution": "4k", "aspect_ratio": "16:9", "format": "mp4"},
        "image": "should_not_be_here"
    }
    with pytest.raises(mission_validator.MissionPrestigeValidationError):
        validated = mission_validator.validate_and_normalize(payload)
        pipeline_prestige.run_prestige_pipeline(validated)

import pytest
from modules.prestige import mission_validator

# Payload conforme
valid_payload = {
    "project_path": "C:/clients/test_prestige",
    "mode": "prestige",
    "location": {"address": "1 Infinite Loop, Cupertino"},
    "output": {"duration_sec": 60, "fps": 30, "resolution": "4k", "aspect_ratio": "16:9", "format": "mp4"}
}

def test_valid_payload_ok():
    result = mission_validator.validate_and_normalize(valid_payload)
    assert result["mode"] == "prestige"
    assert result["output"]["resolution"] == "4k"

# Payload avec champ image interdit
invalid_payload_image = {
    "project_path": "C:/clients/test_prestige",
    "mode": "prestige",
    "location": {"address": "1 Infinite Loop, Cupertino"},
    "output": {"duration_sec": 60, "fps": 30, "resolution": "4k", "aspect_ratio": "16:9", "format": "mp4"},
    "image": "should_not_be_here"
}

def test_payload_with_image_rejected():
    with pytest.raises(mission_validator.MissionPrestigeValidationError):
        mission_validator.validate_and_normalize(invalid_payload_image)

# Payload avec champ inconnu strict
invalid_payload_unknown = {
    "project_path": "C:/clients/test_prestige",
    "mode": "prestige",
    "location": {"address": "1 Infinite Loop, Cupertino"},
    "output": {"duration_sec": 60, "fps": 30, "resolution": "4k", "aspect_ratio": "16:9", "format": "mp4"},
    "foo_bar": 123
}

def test_payload_with_unknown_field_rejected():
    with pytest.raises(mission_validator.MissionPrestigeValidationError):
        mission_validator.validate_and_normalize(invalid_payload_unknown)

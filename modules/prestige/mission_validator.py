import json
import os
from pathlib import Path
from typing import Any, Dict
from jsonschema import validate, ValidationError, Draft7Validator

SCHEMA_PATH = Path(__file__).parent.parent.parent / "docs" / "contracts" / "mission_prestige.schema.json"

FORBIDDEN_KEYS = {"image", "photo", "jpeg", "png", "raw", "asset_image", "candlelight"}

class MissionPrestigeValidationError(Exception):
    pass

def load_schema() -> Dict[str, Any]:
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)

SCHEMA = load_schema()


def validate_and_normalize(payload: Dict[str, Any], default_language: str = "fr") -> Dict[str, Any]:
    # 1. Rejet strict de tout champ interdit (récursif)
    def check_forbidden_keys(obj, path="root"):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if any(fk in k.lower() for fk in FORBIDDEN_KEYS):
                    raise MissionPrestigeValidationError(f"Champ interdit détecté : '{k}' (à {path})")
                check_forbidden_keys(v, path + f".{k}")
        elif isinstance(obj, list):
            for idx, item in enumerate(obj):
                check_forbidden_keys(item, path + f"[{idx}]")
    check_forbidden_keys(payload)

    # 2. Validation stricte du schéma
    validator = Draft7Validator(SCHEMA)
    errors = sorted(validator.iter_errors(payload), key=lambda e: e.path)
    if errors:
        msg = "; ".join([f"{list(e.path)}: {e.message}" for e in errors])
        raise MissionPrestigeValidationError(f"Payload non conforme au contrat : {msg}")

    # 3. Normalisation valeurs par défaut
    normalized = dict(payload)
    normalized.setdefault("mode", "prestige")
    if "language" not in normalized:
        normalized["language"] = default_language
    # output: valeurs par défaut si manquantes
    output_defaults = {"duration_sec": 60, "fps": 30, "resolution": "4k", "aspect_ratio": "16:9", "format": "mp4"}
    if "output" in normalized:
        for k, v in output_defaults.items():
            normalized["output"].setdefault(k, v)
    else:
        normalized["output"] = output_defaults.copy()
    return normalized

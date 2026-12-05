import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "contracts" / "telemetry.schema.json"

with open(SCHEMA_PATH) as f:
    _schema = json.load(f)
_validator = Draft202012Validator(_schema, format_checker=FormatChecker())


def validate(payload: bytes) -> tuple[dict | None, str | None]:
    """Renvoie (message, None) si valide, sinon (None, raison_du_rejet)."""
    try:
        message = json.loads(payload.decode("utf-8"))
        _validator.validate(message)
        return message, None
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, "invalid_json"
    except ValidationError as e:
        return None, f"schema: {e.json_path}: {e.message}"


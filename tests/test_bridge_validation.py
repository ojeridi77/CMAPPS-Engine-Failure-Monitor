import copy
import json

from bridge.validation import validate

VALID_MESSAGE = {
    "message_id": "3f6c1e2a-0000-4000-8000-000000000001",
    "engine_id": "ENG-007",
    "cycle": 1,
    "event_time": "2026-11-23T17:00:00.000Z",
    "op_settings": [-0.0007, -0.0004, 100.0],
    "sensors": {
        "s2": 641.82, "s3": 1589.70, "s4": 1400.60, "s7": 554.36,
        "s8": 2388.06, "s11": 47.47, "s12": 521.66, "s13": 2388.02,
        "s15": 8.4195, "s17": 392.0, "s20": 39.06, "s21": 23.4190,
    },
}


def to_payload(msg: dict) -> bytes:
    return json.dumps(msg).encode()



def test_valid_message():
    msg = copy.deepcopy(VALID_MESSAGE)
    message, reason = validate(to_payload(msg))
    assert message is not None
    assert reason is None

def test_invalid_json():
    message, reason = validate(b"pas du json")
    assert message is None
    assert reason == "invalid_json"

def test_sensor_delete():
    msg = copy.deepcopy(VALID_MESSAGE)
    del msg["sensors"]["s3"]
    message, reason = validate(to_payload(msg))
    assert message is None
    assert "s3" in reason

def test_cycle_zero():
    msg = copy.deepcopy(VALID_MESSAGE)
    msg["cycle"] = 0
    message, reason = validate(to_payload(msg))
    assert message is None
    assert "cycle" in reason

def test_wrong_engine_id():
    msg = copy.deepcopy(VALID_MESSAGE)
    msg["engine_id"] = "MOTEUR-7"
    message, reason = validate(to_payload(msg))
    assert message is None
    assert "engine_id" in reason

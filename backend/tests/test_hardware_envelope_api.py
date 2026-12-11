from fastapi.testclient import TestClient

from billi.api import app
from billi.hardware import validate_commands
from billi.transport import build_envelope


client = TestClient(app)


def test_envelope_replay_returns_existing_simulator_timeline():
    envelope = build_envelope(validate_commands([
        {"action": "face", "payload": {"expression": "LISTENING"}},
        {"action": "speak", "payload": {"text": "hello"}},
    ]))
    response = client.post("/api/hardware/replay-envelope", json={"envelope": envelope})
    assert response.status_code == 200
    body = response.json()
    assert body["connected"] is False
    assert body["final_state"]["speech"] == ["hello"]
    assert body["timeline"][0]["state"]["face"]["expression"] == "LISTENING"


def test_envelope_replay_rejects_tampering():
    envelope = build_envelope(validate_commands([
        {"action": "speak", "payload": {"text": "hello"}},
    ]))
    envelope["payload"]["commands"][0]["payload"]["text"] = "tampered"
    response = client.post("/api/hardware/replay-envelope", json={"envelope": envelope})
    assert response.status_code == 400
    assert "checksum" in response.json()["detail"]


def test_envelope_replay_rejects_too_many_commands():
    commands = [{"action": "speak", "payload": {"text": str(index)}} for index in range(33)]
    response = client.post("/api/hardware/replay-envelope", json={
        "envelope": {
            "version": 1,
            "kind": "billi-r20.hardware.commands",
            "payload": {
                "device": "billi-r20",
                "commands": commands,
            },
            "checksum": "invalid",
        }
    })
    assert response.status_code == 400
    assert "at most 32" in response.json()["detail"]


def test_envelope_replay_rejects_oversized_payload():
    envelope = build_envelope(validate_commands([
        {"action": "speak", "payload": {"text": "x" * 4000}},
    ]))
    envelope["payload"]["commands"][0]["payload"]["text"] = "x" * 65500
    response = client.post("/api/hardware/replay-envelope", json={"envelope": envelope})
    assert response.status_code == 400
    assert "exceeds" in response.json()["detail"]


def test_offline_text_replay_endpoint_returns_simulation_only():
    from billi.transport import export_envelope
    document = export_envelope(validate_commands([
        {"action": "speak", "payload": {"text": "offline"}},
    ]))
    response = client.post("/api/hardware/replay-envelope-text", json={"document": document})
    assert response.status_code == 200
    assert response.json()["connected"] is False
    assert response.json()["final_state"]["speech"] == ["offline"]


def test_offline_text_replay_endpoint_rejects_invalid_document():
    response = client.post("/api/hardware/replay-envelope-text", json={"document": "{not-json"})
    assert response.status_code == 400
    assert "valid JSON" in response.json()["detail"]

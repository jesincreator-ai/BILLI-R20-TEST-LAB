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

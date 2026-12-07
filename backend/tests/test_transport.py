from billi.hardware import validate_commands
from billi.transport import build_envelope, validate_envelope


def test_envelope_round_trip_is_versioned_and_checksummed():
    commands = validate_commands([{"action": "face", "payload": {"expression": "CALM"}}])
    envelope = build_envelope(commands)
    assert envelope["version"] == 1
    assert envelope["kind"] == "billi-r20.hardware.commands"
    assert validate_envelope(envelope)[0].action == "face"


def test_envelope_rejects_tampering():
    commands = validate_commands([{"action": "speak", "payload": {"text": "hello"}}])
    envelope = build_envelope(commands)
    envelope["payload"]["commands"][0]["payload"]["text"] = "tampered"
    try:
        validate_envelope(envelope)
    except ValueError as exc:
        assert "checksum" in str(exc)
    else:
        raise AssertionError("tampered envelope accepted")

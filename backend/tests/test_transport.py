from billi.hardware import validate_commands
from billi.transport import build_envelope, export_envelope, import_envelope, validate_envelope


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


def test_offline_export_import_is_deterministic():
    commands = validate_commands([
        {"action": "face", "payload": {"expression": "LISTENING"}},
        {"action": "speak", "payload": {"text": "hello"}},
    ])
    document = export_envelope(commands)
    assert document.endswith("\n")
    assert document == export_envelope(commands)
    imported = import_envelope(document)
    assert [item.action for item in imported] == ["face", "speak"]


def test_offline_import_rejects_invalid_json():
    try:
        import_envelope("{not-json")
    except ValueError as exc:
        assert "valid JSON" in str(exc)
    else:
        raise AssertionError("invalid JSON accepted")


def test_offline_replay_helper_rejects_tampered_document_before_simulation():
    from billi.transport import replay_envelope
    commands = validate_commands([{"action": "speak", "payload": {"text": "hello"}}])
    document = export_envelope(commands)
    tampered = document.replace("hello", "tampered")
    try:
        replay_envelope(tampered)
    except ValueError as exc:
        assert "checksum" in str(exc)
    else:
        raise AssertionError("tampered document reached simulation")

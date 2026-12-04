from billi.hardware import export_micropython, simulate, validate_commands


def test_simulator_is_truthful_and_deterministic():
    commands = validate_commands([{"action": "face", "payload": {"expression": "LISTENING"}}])
    result = simulate(commands)
    assert result["connected"] is False
    assert result["applied"][0]["payload"]["expression"] == "LISTENING"


def test_micropython_export_has_no_credentials():
    commands = validate_commands([{"action": "servo", "payload": {"channel": 1, "angle": 90}}])
    output = export_micropython(commands)
    assert "COMMANDS =" in output
    assert "Wi-Fi" in output
    assert "password" not in output.lower()


def test_invalid_action_is_rejected():
    try:
        validate_commands([{"action": "connect_wifi", "payload": {}}])
    except ValueError as exc:
        assert "unsupported" in str(exc)
    else:
        raise AssertionError("invalid action accepted")

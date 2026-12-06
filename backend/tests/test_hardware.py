from billi.hardware import (
    MicroPythonAdapter,
    SimulatorState,
    export_micropython,\n    replay,
    simulate,
    validate_commands,
)


def test_simulator_is_truthful_and_deterministic():
    commands = validate_commands(
        [
            {"action": "face", "payload": {"expression": "LISTENING"}},
            {"action": "servo", "payload": {"channel": 1, "angle": 90}},
            {"action": "speak", "payload": {"text": "hello"}},
        ]
    )
    result = simulate(commands)
    assert result["connected"] is False
    assert result["state"]["face"]["expression"] == "LISTENING"
    assert result["state"]["servos"]["1"]["angle"] == 90
    assert result["state"]["speech"] == ["hello"]
    assert result["state"]["applied_count"] == 3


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


def test_micropython_adapter_refuses_unconnected_apply():
    adapter = MicroPythonAdapter()
    try:
        adapter.apply(
            type("Command", (), {"action": "face", "payload": {}})(),
            SimulatorState(),
        )
    except RuntimeError as exc:
        assert "not connected" in str(exc)
    else:
        raise AssertionError("unconnected adapter accepted command")


def test_replay_returns_deterministic_timeline():
    commands = validate_commands([
        {"action": "face", "payload": {"expression": "THINKING"}},
        {"action": "speak", "payload": {"text": "vanakkam"}},
    ])
    result = replay(commands)
    assert result["connected"] is False
    assert [item["index"] for item in result["timeline"]] == [0, 1]
    assert result["timeline"][0]["state"]["face"]["expression"] == "THINKING"
    assert result["final_state"]["speech"] == ["vanakkam"]

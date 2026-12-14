from pathlib import Path

from billi.transport import import_envelope, replay_envelope


EXAMPLE_PATH = Path(__file__).parents[2] / "examples" / "billi-envelope.json"


def test_checked_in_example_envelope_is_valid_and_replayable():
    document = EXAMPLE_PATH.read_text(encoding="utf-8")
    commands = import_envelope(document)

    assert [command.action for command in commands] == ["face", "speak"]

    result = replay_envelope(document)
    assert result["connected"] is False
    assert result["simulation_only"] is True
    assert [entry["command"]["action"] for entry in result["timeline"]] == ["face", "speak"]
    assert result["final_state"]["speech"]["text"] == "BILLI simulator ready"


def test_checked_in_example_envelope_has_stable_checksum():
    document = EXAMPLE_PATH.read_text(encoding="utf-8")
    assert "453a0737fa85963c5e5c86b4e672f3ccf7fe9467565062595fb0780684bcbfe9" in document

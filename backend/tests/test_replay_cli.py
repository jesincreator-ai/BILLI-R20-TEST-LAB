from io import StringIO

from billi.hardware import validate_commands
from billi.replay_cli import (
    EXIT_INPUT_ERROR,
    EXIT_OK,
    EXIT_VALIDATION_ERROR,
    main,
)
from billi.transport import export_envelope


def test_cli_replays_stdin_with_deterministic_json():
    document = export_envelope(validate_commands([
        {"action": "speak", "payload": {"text": "hello"}},
    ]))
    output = StringIO()
    errors = StringIO()
    code = main(["-", "--compact"], stdin=StringIO(document), stdout=output, stderr=errors)
    assert code == EXIT_OK
    assert errors.getvalue() == ""
    assert output.getvalue().endswith("\n")
    assert '"connected":false' in output.getvalue()


def test_cli_returns_validation_exit_code_for_tampered_document():
    document = export_envelope(validate_commands([
        {"action": "speak", "payload": {"text": "hello"}},
    ])).replace("hello", "tampered")
    errors = StringIO()
    code = main(["-"], stdin=StringIO(document), stdout=StringIO(), stderr=errors)
    assert code == EXIT_VALIDATION_ERROR
    assert "validation_error:" in errors.getvalue()


def test_cli_returns_input_exit_code_for_missing_file():
    errors = StringIO()
    code = main(["/definitely/missing/billi-envelope.json"], stdout=StringIO(), stderr=errors)
    assert code == EXIT_INPUT_ERROR
    assert "input_error:" in errors.getvalue()

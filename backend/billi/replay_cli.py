"""Offline envelope replay CLI for BILLI R-20 simulator.

This entrypoint only validates an envelope and replays it in the disconnected
simulator. It never opens serial/network transport.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence, TextIO

from .transport import replay_envelope

EXIT_OK = 0
EXIT_INPUT_ERROR = 2
EXIT_VALIDATION_ERROR = 3
EXIT_RUNTIME_ERROR = 4


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Replay a BILLI R-20 envelope offline.")
    parser.add_argument("document", help="Path to an envelope JSON file, or '-' for stdin.")
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Write compact JSON instead of indented JSON.",
    )
    return parser


def _read_document(source: str, stdin: TextIO) -> str:
    if source == "-":
        return stdin.read()
    try:
        return Path(source).read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot read envelope file: {exc}") from exc


def main(
    argv: Sequence[str] | None = None,
    *,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    stderr = stderr or sys.stderr
    args = _parser().parse_args(argv)
    try:
        document = _read_document(args.document, stdin)
    except ValueError as exc:
        print(f"input_error: {exc}", file=stderr)
        return EXIT_INPUT_ERROR
    try:
        result = replay_envelope(document)
    except ValueError as exc:
        print(f"validation_error: {exc}", file=stderr)
        return EXIT_VALIDATION_ERROR
    except Exception as exc:  # pragma: no cover - defensive boundary
        print(f"runtime_error: {exc}", file=stderr)
        return EXIT_RUNTIME_ERROR
    json.dump(result, stdout, ensure_ascii=False, indent=None if args.compact else 2, sort_keys=True)
    stdout.write("\n")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())

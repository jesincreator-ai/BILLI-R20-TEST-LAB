"""Versioned, checksummed transport envelope for BILLI R-20 commands.

This module validates payload integrity and resource bounds but never opens a serial/network connection.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from .hardware import HardwareCommand, replay, validate_commands

ENVELOPE_VERSION = 1
ENVELOPE_KIND = "billi-r20.hardware.commands"
MAX_COMMANDS = 32
MAX_ENVELOPE_BYTES = 64 * 1024


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _checksum(payload: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()


def build_envelope(commands: list[HardwareCommand]) -> dict[str, Any]:
    if not commands:
        raise ValueError("envelope commands must be a non-empty list")
    if len(commands) > MAX_COMMANDS:
        raise ValueError(f"envelope supports at most {MAX_COMMANDS} commands")
    payload = {
        "device": "billi-r20",
        "commands": [{"action": c.action, "payload": c.payload} for c in commands],
    }
    envelope = {
        "version": ENVELOPE_VERSION,
        "kind": ENVELOPE_KIND,
        "payload": payload,
        "checksum": _checksum(payload),
    }
    if len(_canonical(envelope).encode("utf-8")) > MAX_ENVELOPE_BYTES:
        raise ValueError(f"envelope exceeds {MAX_ENVELOPE_BYTES} bytes")
    return envelope


def validate_envelope(envelope: dict[str, Any]) -> list[HardwareCommand]:
    if not isinstance(envelope, dict):
        raise ValueError("envelope must be an object")
    if len(_canonical(envelope).encode("utf-8")) > MAX_ENVELOPE_BYTES:
        raise ValueError(f"envelope exceeds {MAX_ENVELOPE_BYTES} bytes")
    if envelope.get("version") != ENVELOPE_VERSION:
        raise ValueError("unsupported envelope version")
    if envelope.get("kind") != ENVELOPE_KIND:
        raise ValueError("unsupported envelope kind")
    payload = envelope.get("payload")
    if not isinstance(payload, dict) or payload.get("device") != "billi-r20":
        raise ValueError("invalid envelope payload")
    if envelope.get("checksum") != _checksum(payload):
        raise ValueError("checksum mismatch")
    raw_commands = payload.get("commands")
    if not isinstance(raw_commands, list) or not raw_commands:
        raise ValueError("envelope commands must be a non-empty list")
    if len(raw_commands) > MAX_COMMANDS:
        raise ValueError(f"envelope supports at most {MAX_COMMANDS} commands")
    return validate_commands(raw_commands)


def export_envelope(commands: list[HardwareCommand]) -> str:
    """Return a stable UTF-8 JSON document for offline file transport."""
    return _canonical(build_envelope(commands)) + "\n"


def import_envelope(document: str) -> list[HardwareCommand]:
    """Parse and validate an offline envelope document without executing it."""
    if not isinstance(document, str) or not document.strip():
        raise ValueError("envelope document must be non-empty text")
    if len(document.encode("utf-8")) > MAX_ENVELOPE_BYTES:
        raise ValueError(f"envelope document exceeds {MAX_ENVELOPE_BYTES} bytes")
    try:
        envelope = json.loads(document)
    except json.JSONDecodeError as exc:
        raise ValueError("envelope document is not valid JSON") from exc
    return validate_envelope(envelope)


def replay_envelope(document: str) -> dict[str, Any]:
    """Validate an offline envelope, then replay it in the disconnected simulator."""
    return replay(import_envelope(document))

"""Versioned, checksummed transport envelope for BILLI R-20 commands.

This module validates payload integrity but never opens a serial/network connection.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from .hardware import HardwareCommand, validate_commands

ENVELOPE_VERSION = 1
ENVELOPE_KIND = "billi-r20.hardware.commands"


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _checksum(payload: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()


def build_envelope(commands: list[HardwareCommand]) -> dict[str, Any]:
    payload = {
        "device": "billi-r20",
        "commands": [{"action": c.action, "payload": c.payload} for c in commands],
    }
    return {
        "version": ENVELOPE_VERSION,
        "kind": ENVELOPE_KIND,
        "payload": payload,
        "checksum": _checksum(payload),
    }


def validate_envelope(envelope: dict[str, Any]) -> list[HardwareCommand]:
    if not isinstance(envelope, dict):
        raise ValueError("envelope must be an object")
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
    return validate_commands(raw_commands)

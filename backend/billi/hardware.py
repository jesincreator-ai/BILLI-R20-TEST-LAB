"""Safe hardware command contract for the BILLI R-20 simulator and ESP32 export.

This module is provider-free and does not claim a physical device is connected.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any


SUPPORTED_ACTIONS = frozenset({"face", "servo", "sensor_read", "speak"})


@dataclass(frozen=True)
class HardwareCommand:
    action: str
    payload: dict[str, Any]

    def __post_init__(self) -> None:
        if self.action not in SUPPORTED_ACTIONS:
            raise ValueError("unsupported hardware action")
        if not isinstance(self.payload, dict):
            raise ValueError("payload must be an object")


def validate_commands(commands: list[dict[str, Any]]) -> list[HardwareCommand]:
    result: list[HardwareCommand] = []
    for item in commands:
        if not isinstance(item, dict):
            raise ValueError("each command must be an object")
        result.append(HardwareCommand(action=str(item.get("action", "")), payload=dict(item.get("payload") or {})))
    return result


def simulate(commands: list[HardwareCommand]) -> dict[str, Any]:
    return {
        "device": "billi-r20-simulator",
        "connected": False,
        "applied": [{"action": command.action, "payload": command.payload} for command in commands],
        "note": "simulation_only",
    }


def export_micropython(commands: list[HardwareCommand]) -> str:
    encoded = json.dumps(
        [{"action": command.action, "payload": command.payload} for command in commands],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return (
        "# Generated command payload for BILLI R-20 ESP32 MicroPython adapter.\n"
        "# This file does not connect to hardware or include Wi-Fi credentials.\n"
        f"COMMANDS = {encoded}\n"
    )

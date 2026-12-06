"""Safe hardware command contract for the BILLI R-20 simulator and ESP32 export.

This module is provider-free and does not claim a physical device is connected.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from typing import Any, Protocol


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


@dataclass
class SimulatorState:
    face: dict[str, Any] = field(default_factory=dict)
    servos: dict[str, Any] = field(default_factory=dict)
    sensors: dict[str, Any] = field(default_factory=dict)
    speech: list[str] = field(default_factory=list)
    applied_count: int = 0


class CommandAdapter(Protocol):
    def apply(self, command: HardwareCommand, state: SimulatorState) -> dict[str, Any]:
        ...


class SimulatorAdapter:
    """Deterministic, disconnected simulator adapter."""

    def apply(self, command: HardwareCommand, state: SimulatorState) -> dict[str, Any]:
        if command.action == "face":
            state.face = dict(command.payload)
        elif command.action == "servo":
            channel = str(command.payload.get("channel", "default"))
            state.servos[channel] = dict(command.payload)
        elif command.action == "sensor_read":
            sensor = str(command.payload.get("sensor", "unknown"))
            state.sensors[sensor] = dict(command.payload)
        elif command.action == "speak":
            text = str(command.payload.get("text", ""))
            state.speech.append(text)
        state.applied_count += 1
        return {"action": command.action, "payload": command.payload}


class MicroPythonAdapter:
    """Export-only boundary for a future serial/firmware transport."""

    connected = False

    def apply(self, command: HardwareCommand, state: SimulatorState) -> dict[str, Any]:
        raise RuntimeError("MicroPython transport is not connected; export commands instead")


def validate_commands(commands: list[dict[str, Any]]) -> list[HardwareCommand]:
    result: list[HardwareCommand] = []
    for item in commands:
        if not isinstance(item, dict):
            raise ValueError("each command must be an object")
        result.append(HardwareCommand(action=str(item.get("action", "")), payload=dict(item.get("payload") or {})))
    return result


def _state_snapshot(state: SimulatorState) -> dict[str, Any]:
    return {
        "face": dict(state.face),
        "servos": {key: dict(value) for key, value in state.servos.items()},
        "sensors": {key: dict(value) for key, value in state.sensors.items()},
        "speech": list(state.speech),
        "applied_count": state.applied_count,
    }


def replay(commands: list[HardwareCommand]) -> dict[str, Any]:
    """Replay commands and return a deterministic timeline for browser/CI use."""
    state = SimulatorState()
    adapter = SimulatorAdapter()
    timeline: list[dict[str, Any]] = []
    for index, command in enumerate(commands):
        applied = adapter.apply(command, state)
        timeline.append({"index": index, "applied": applied, "state": _state_snapshot(state)})
    return {
        "device": "billi-r20-simulator",
        "connected": False,
        "timeline": timeline,
        "final_state": _state_snapshot(state),
        "note": "simulation_only",
    }


def simulate(commands: list[HardwareCommand]) -> dict[str, Any]:
    state = SimulatorState()
    adapter = SimulatorAdapter()
    applied = [adapter.apply(command, state) for command in commands]
    return {
        "device": "billi-r20-simulator",
        "connected": False,
        "applied": applied,
        "state": {
            "face": state.face,
            "servos": state.servos,
            "sensors": state.sensors,
            "speech": state.speech,
            "applied_count": state.applied_count,
        },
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

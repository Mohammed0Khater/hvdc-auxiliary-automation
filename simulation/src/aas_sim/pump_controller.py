\
"""Reference model for one simulated cooling-water pump.

This is not PLC firmware and not a safety function. It is a small Python model
used to understand and unit-test the intended sequence before implementing it
in IEC 61131-3 Structured Text.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class PumpCommand(IntEnum):
    STOP = 0
    START = 1
    RESET = 2


class FaultMode(IntEnum):
    HEALTHY = 0
    NO_RUNNING_FEEDBACK = 1
    EQUIPMENT_UNAVAILABLE = 2


@dataclass
class PumpState:
    start_output: bool = False
    running_feedback: bool = False
    equipment_fault: bool = False
    start_failed: bool = False
    available: bool = True
    flow_m3h: float = 0.0
    outlet_temperature_c: float = 36.0


class PumpController:
    """Deterministic one-second-tick model of a single pump control function."""

    FEEDBACK_DELAY_SECONDS = 1.0
    START_TIMEOUT_SECONDS = 5.0

    def __init__(self) -> None:
        self.state = PumpState()
        self.command = PumpCommand.STOP
        self.fault_mode = FaultMode.HEALTHY
        self._feedback_elapsed = 0.0
        self._start_elapsed = 0.0

    def set_command(self, command: int | PumpCommand) -> None:
        try:
            self.command = PumpCommand(command)
        except ValueError as exc:
            raise ValueError("Command must be 0 (STOP), 1 (START), or 2 (RESET).") from exc

    def set_fault_mode(self, fault_mode: int | FaultMode) -> None:
        try:
            self.fault_mode = FaultMode(fault_mode)
        except ValueError as exc:
            raise ValueError(
                "Fault mode must be 0 (healthy), 1 (no feedback), or 2 (unavailable)."
            ) from exc

    def tick(self, elapsed_seconds: float = 1.0) -> PumpState:
        """Advance the simulation; elapsed time must be positive."""
        if elapsed_seconds <= 0:
            raise ValueError("elapsed_seconds must be greater than zero")

        s = self.state
        s.equipment_fault = self.fault_mode == FaultMode.EQUIPMENT_UNAVAILABLE
        s.available = not s.equipment_fault and not s.start_failed

        if self.command == PumpCommand.STOP:
            s.start_output = False
            s.running_feedback = False
            self._feedback_elapsed = 0.0
            self._start_elapsed = 0.0

        elif self.command == PumpCommand.RESET:
            if self.fault_mode == FaultMode.HEALTHY:
                s.start_failed = False
                s.start_output = False
                s.running_feedback = False
                self._feedback_elapsed = 0.0
                self._start_elapsed = 0.0
                self.command = PumpCommand.STOP

        elif self.command == PumpCommand.START:
            s.available = not s.equipment_fault and not s.start_failed
            if s.available:
                s.start_output = True
            else:
                s.start_output = False

        # Simulated equipment feedback is intentionally separate from command output.
        if s.start_output:
            if self.fault_mode == FaultMode.HEALTHY:
                self._feedback_elapsed += elapsed_seconds
                if self._feedback_elapsed >= self.FEEDBACK_DELAY_SECONDS:
                    s.running_feedback = True
            else:
                s.running_feedback = False
                self._feedback_elapsed = 0.0

            if not s.running_feedback:
                self._start_elapsed += elapsed_seconds
                if self._start_elapsed >= self.START_TIMEOUT_SECONDS:
                    s.start_failed = True
                    s.start_output = False
                    s.running_feedback = False
                    self._feedback_elapsed = 0.0
                    self._start_elapsed = 0.0
            else:
                self._start_elapsed = 0.0
        else:
            s.running_feedback = False
            self._feedback_elapsed = 0.0
            self._start_elapsed = 0.0

        s.available = not s.equipment_fault and not s.start_failed
        s.flow_m3h = 85.0 if s.running_feedback else 0.0
        s.outlet_temperature_c = 32.5 if s.running_feedback else 36.0
        return s

    def snapshot(self) -> dict[str, object]:
        """Return a JSON-friendly state snapshot."""
        s = self.state
        return {
            "command": self.command.name,
            "fault_mode": self.fault_mode.name,
            "start_output": s.start_output,
            "running_feedback": s.running_feedback,
            "equipment_fault": s.equipment_fault,
            "start_failed": s.start_failed,
            "available": s.available,
            "flow_m3h": s.flow_m3h,
            "outlet_temperature_c": s.outlet_temperature_c,
        }


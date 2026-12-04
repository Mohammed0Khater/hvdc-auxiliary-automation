\
"""Run the three introductory pump-control scenarios."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "simulation" / "src"))

from aas_sim.pump_controller import FaultMode, PumpCommand, PumpController  # noqa: E402


def show(label: str, controller: PumpController) -> None:
    print(f"\n--- {label} ---")
    print(json.dumps(controller.snapshot(), indent=2))


def run_normal() -> None:
    pump = PumpController()
    pump.set_command(PumpCommand.START)
    pump.tick(1.0)
    show("Normal start – feedback should be present", pump)
    pump.set_command(PumpCommand.STOP)
    pump.tick(1.0)
    show("Normal stop", pump)


def run_no_feedback() -> None:
    pump = PumpController()
    pump.set_fault_mode(FaultMode.NO_RUNNING_FEEDBACK)
    pump.set_command(PumpCommand.START)
    for _ in range(5):
        pump.tick(1.0)
    show("No running feedback – timeout should latch start_failed", pump)
    pump.set_fault_mode(FaultMode.HEALTHY)
    pump.set_command(PumpCommand.RESET)
    pump.tick(1.0)
    show("Reset after fault is cleared", pump)


def run_unavailable() -> None:
    pump = PumpController()
    pump.set_fault_mode(FaultMode.EQUIPMENT_UNAVAILABLE)
    pump.set_command(PumpCommand.START)
    pump.tick(1.0)
    show("Equipment unavailable – start must be blocked", pump)


if __name__ == "__main__":
    run_normal()
    run_no_feedback()
    run_unavailable()

\
import pytest

from aas_sim.pump_controller import FaultMode, PumpCommand, PumpController


def test_normal_start_produces_running_feedback_after_delay():
    pump = PumpController()
    pump.set_command(PumpCommand.START)
    state = pump.tick(1.0)
    assert state.start_output is True
    assert state.running_feedback is True
    assert state.start_failed is False


def test_stop_removes_output_and_running_feedback():
    pump = PumpController()
    pump.set_command(PumpCommand.START)
    pump.tick(1.0)
    pump.set_command(PumpCommand.STOP)
    state = pump.tick(1.0)
    assert state.start_output is False
    assert state.running_feedback is False


def test_unavailable_pump_blocks_start():
    pump = PumpController()
    pump.set_fault_mode(FaultMode.EQUIPMENT_UNAVAILABLE)
    pump.set_command(PumpCommand.START)
    state = pump.tick(1.0)
    assert state.available is False
    assert state.equipment_fault is True
    assert state.start_output is False


def test_missing_feedback_latches_start_failure_after_timeout():
    pump = PumpController()
    pump.set_fault_mode(FaultMode.NO_RUNNING_FEEDBACK)
    pump.set_command(PumpCommand.START)
    for _ in range(5):
        state = pump.tick(1.0)
    assert state.start_failed is True
    assert state.start_output is False
    assert state.running_feedback is False


def test_reset_is_rejected_while_fault_is_active():
    pump = PumpController()
    pump.set_fault_mode(FaultMode.NO_RUNNING_FEEDBACK)
    pump.set_command(PumpCommand.START)
    for _ in range(5):
        pump.tick(1.0)
    pump.set_command(PumpCommand.RESET)
    state = pump.tick(1.0)
    assert state.start_failed is True


def test_reset_clears_latched_failure_after_fault_cleared():
    pump = PumpController()
    pump.set_fault_mode(FaultMode.NO_RUNNING_FEEDBACK)
    pump.set_command(PumpCommand.START)
    for _ in range(5):
        pump.tick(1.0)
    pump.set_fault_mode(FaultMode.HEALTHY)
    pump.set_command(PumpCommand.RESET)
    state = pump.tick(1.0)
    assert state.start_failed is False
    assert state.start_output is False
    assert pump.command == PumpCommand.STOP


def test_flow_and_temperature_change_with_running_state():
    pump = PumpController()
    pump.set_command(PumpCommand.START)
    running = pump.tick(1.0)
    assert running.flow_m3h == pytest.approx(85.0)
    assert running.outlet_temperature_c == pytest.approx(32.5)
    pump.set_command(PumpCommand.STOP)
    stopped = pump.tick(1.0)
    assert stopped.flow_m3h == pytest.approx(0.0)
    assert stopped.outlet_temperature_c == pytest.approx(36.0)


def test_invalid_command_is_rejected():
    pump = PumpController()
    with pytest.raises(ValueError):
        pump.set_command(99)


def test_invalid_fault_mode_is_rejected():
    pump = PumpController()
    with pytest.raises(ValueError):
        pump.set_fault_mode(99)


def test_non_positive_time_step_is_rejected():
    pump = PumpController()
    with pytest.raises(ValueError):
        pump.tick(0)

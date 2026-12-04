\
# Start Here – Your first three sessions

This repository is a guided engineering laboratory, not a one-click finished solution. Work in sequence.

## Session 1 – Understand the project (60–90 minutes)

1. Open `primer.md`.
2. Learn the difference between field equipment, PLC, HMI and SCADA.
3. Read `docs/01_PROJECT_SCOPE.md`.
4. Open `engineering/equipment_register.csv`, `engineering/io_list.csv` and `engineering/modbus_register_map.csv`.
5. Explain aloud what one pump's start request, running feedback, fault and availability mean.

**Do not install OpenPLC or FUXA yet.**

## Session 2 – Run the reference pump logic (45–60 minutes)

1. Install Python 3.12 or a later compatible Python 3.x release.
2. Open PowerShell in this repository folder.
3. Run:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\scripts\setup_windows.ps1
   .\scripts\run_tests.ps1
   ```

4. Run the scenarios:

   ```powershell
   .\scripts\run_demo.ps1
   ```

5. Read `simulation/src/aas_sim/pump_controller.py` line by line.
6. For every test in `tests/test_pump_controller.py`, explain why it passes.

**Exit criterion:** all tests pass and you can explain the normal start, no-feedback timeout, equipment-unavailable and reset behaviours.

## Session 3 – Build the first PLC POU (60–120 minutes)

1. Install OpenPLC Editor using the link in `docs/00_STEP_BY_STEP_WINDOWS.md`.
2. Start with the editor's built-in simulator if available for the selected target.
3. Create a project named `HVDC_AAS_Lab`.
4. Create a Structured Text program/POU named `MAIN`.
5. Use `plc/MAIN.st` as the learning reference. Follow the exact variable/address steps in the guide; do not assume the entire file can be pasted unchanged into every editor view.
6. Compile and resolve syntax errors before connecting a runtime.
7. Test STOP, START, feedback, fault and reset cases in the simulator/debugger.

**Exit criterion:** the PLC logic compiles and the pump output/status variables behave as expected in the simulator.

## What comes next

Follow the rest of `docs/00_STEP_BY_STEP_WINDOWS.md`: start the runtime with Docker, upload the program, add the Modbus TCP server, configure FUXA, then expand the equipment and documentation package.

## Working rule

Do not move to the next milestone while the current milestone is failing. Capture a screenshot, record the error and troubleshoot the smallest failing layer first.

# HVDC Converter Station – Auxiliary Automation System

**Independent educational engineering project | PLC | HMI/SCADA | Modbus TCP | OPC UA | FAT/SAT**

A staged training project for designing, implementing and verifying a simulated auxiliary automation system for an HVDC converter station.

> **Scope and safety:** This is an educational software simulation. It is not affiliated with Hitachi Energy, does not reproduce the proprietary MACH platform, and must never be connected to EEHC or any production/operational-technology network. All equipment values and thresholds are fictional. It is not a safety-certified or production control design.

## Live HMI Simulation Overview

![FUXA HMI Simulation Screen](reports/evidence/FAT-009_fuxa_live.png)

*Verified local FUXA 1.3.6 HMI screen connected via Modbus TCP (`127.0.0.1:5020`) to OpenPLC Runtime v4 (`MAIN` program) across Cooling, Ventilation, AC Supply, DC Supply, and Fire/Water interfaces.*

## Start here

1. Read [`START_HERE.md`](START_HERE.md).
2. Read [`primer.md`](primer.md) before coding.
3. Follow [`docs/00_STEP_BY_STEP_WINDOWS.md`](docs/00_STEP_BY_STEP_WINDOWS.md) in order.
4. Review the multi-layer verification results in [`reports/11_FAT_SAT_TEST_REPORT.md`](reports/11_FAT_SAT_TEST_REPORT.md).

## What was built and verified

A simulated station auxiliary automation package covering:

- Cooling duty/standby pump control (`P-101` / `P-102`) with 5s start-timeout latch, reset interlocks, and automatic standby changeover.
- Ventilation fan control (`FAN-201` / `FAN-202`) with `30.0 °C / 28.0 °C` hysteresis, high-temperature alarm (`35.0 °C`), and standby changeover.
- AC auxiliary supply monitoring (`400.0 V`) with normal-to-backup automatic transfer and 3s transfer-timeout detection.
- DC auxiliary supply monitoring (`110.0 V` battery/charger) with low-voltage threshold (`100.0 V`) and separate alarm acknowledgement vs. clearance.
- Fire-system and water-leak external alarm interfaces (read-only simulation inputs).
- Complete requirements, Modbus register map, FAT/SAT execution records, defect register, and handover package.

## Technology choices

| Tool | Use | Cost/licensing note |
|---|---|---|
| OpenPLC Editor/Runtime v4 | IEC 61131-3 PLC programming and runtime | Open-source project; review current licence notices |
| FUXA 1.3.6 | Web HMI/SCADA | Open-source project |
| Python 3.12+ | Reference process model, Modbus FAT runner, and test support | Free/open source |
| pytest | Automated unit & regression tests | Free/open source |
| Docker Desktop | Local containerized runtime services | Free for personal use subject to Docker's current terms |
| Wireshark | Loopback Modbus TCP packet inspection | Free/open source |
| diagrams.net | Architecture diagrams | Free |
| Git/GitHub | Version control and repository | Free tiers available |
| asyncua | Local OPC UA bridge and security testing | Free/open source |

## Repository map

```text
hvdc-auxiliary-automation-starter/
├── START_HERE.md
├── README.md
├── primer.md
├── compose.yaml
├── requirements-dev.txt
├── plc/
├── simulation/src/aas_sim/pump_controller.py
├── simulation/src/run_demo.py
├── scripts/run_modbus_fat.py
├── tests/test_pump_controller.py
├── engineering/*.csv
├── opcua/
├── docs/00_STEP_BY_STEP_WINDOWS.md
├── docs/01_PROJECT_SCOPE.md
├── docs/02_CUSTOMER_REQUIREMENTS.md
├── docs/03_FUNCTIONAL_DESIGN.md
├── docs/04_SYSTEM_ARCHITECTURE.md
├── docs/05_COMMUNICATION_DESIGN.md
├── docs/06_FAT_PROCEDURE.md
├── docs/07_SAT_PROCEDURE.md
├── docs/08_HANDOVER_TEMPLATE.md
├── reports/defect_register.csv
├── reports/11_FAT_SAT_TEST_REPORT.md
├── reports/evidence/
├── scada/FUXA_SETUP.md
├── network/NETWORK_LAB.md
└── .github/workflows/tests.yml
```

## Current implementation status

| Component | Status | Verification Evidence |
|---|---|---|
| Pump-control reference model (`Python`) | **Implemented & Verified** | 10/10 unit tests passing (`reports/evidence/01_python_unit_tests.log`) |
| Automated unit & regression tests (`pytest`) | **Implemented & Verified** | 10/10 regression passing (`reports/evidence/03_regression_pytest.log`) |
| Full 5-subsystem IEC 61131-3 ST PLC logic | **Implemented & Verified** | Compiled & running in OpenPLC Runtime v4 (`FAT-001`..`009`, `FAT-011`..`022`) |
| OpenPLC Runtime v4 & FUXA Docker deployment | **Implemented & Verified** | Loopback-bound `compose.yaml` (`SAT-001`..`009` passed) |
| Modbus TCP integration (`127.0.0.1:5020`) | **Implemented & Verified** | Zero-based Coils `0..38` & HR `0..16` verified (`reports/evidence/02_plc_modbus_fat.log`) |
| Complete FUXA HMI screens & stale-data handling | **Implemented & Verified** | Live scaling + `NaN`/toast comms-loss detection (`reports/evidence/FAT-009_fuxa_live.png`) |
| OPC UA bridge (`127.0.0.1:4840`) | **Implemented (Local Lab)** | Server/client scripts in `opcua/` (certificates excluded from repo) |
| FAT, Defect Register, Regression & Simulated SAT | **Completed (Local Simulation)** | `docs/06_FAT_PROCEDURE.md`, `docs/07_SAT_PROCEDURE.md`, `reports/11_FAT_SAT_TEST_REPORT.md` |
| Physical HVDC station / hardware integration | **Not Applicable** | Software-in-the-loop educational simulation only |

## First commands (Windows PowerShell)

From the project folder:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup_windows.ps1
.\scripts\run_tests.ps1
.\scripts\run_demo.ps1
```

## Project author

**Mohammed Medhat Khater**  
Communication and Computer Engineering graduate  
Interest areas: HVDC, industrial automation, control and protection, SCADA and industrial communication.

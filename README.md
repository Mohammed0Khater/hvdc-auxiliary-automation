\
# HVDC Converter Station – Auxiliary Automation System

**Independent educational engineering project | PLC | HMI/SCADA | Modbus TCP | OPC UA | FAT/SAT**

A staged training project for designing, implementing and verifying a simulated auxiliary automation system for an HVDC converter station.

> **Scope and safety:** This is an educational software simulation. It is not affiliated with Hitachi Energy, does not reproduce the proprietary MACH platform, and must never be connected to EEHC or any production/operational-technology network. All equipment values and thresholds are fictional. It is not a safety-certified or production control design.

## Start here

1. Read [`START_HERE.md`](START_HERE.md).
2. Read [`primer.md`](primer.md) before coding.
3. Follow [`docs/00_STEP_BY_STEP_WINDOWS.md`](docs/00_STEP_BY_STEP_WINDOWS.md) in order. Do not install every component at once.
4. Run the Python pump-control exercise and pass its tests before moving to OpenPLC.

## What you will build

A simulated station auxiliary automation package covering:

- Cooling duty/standby pump control and failure response.
- Ventilation fan monitoring and changeover (later milestone).
- AC auxiliary source monitoring and simulated changeover (later milestone).
- DC battery/charger monitoring (later milestone).
- Fire-system and water-leak external alarm interfaces (monitoring only).
- PLC logic, HMI/SCADA screens, Modbus TCP and OPC UA interfaces.
- Requirements, I/O and tag registers, network design, FAT/SAT and handover records.

## Technology choices

| Tool | Use | Cost/licensing note |
|---|---|---|
| OpenPLC Editor/Runtime v4 | IEC 61131-3 PLC programming and runtime | Open-source project; review current licence notices |
| FUXA 1.3.6 | Web HMI/SCADA | Open-source project |
| Python 3.12+ | Reference process model and test support | Free/open source |
| pytest | Automated tests | Free/open source |
| Docker Desktop | Local services | Free for personal use subject to Docker's current terms |
| Wireshark | Network packet inspection | Free/open source |
| diagrams.net | Architecture diagrams | Free |
| Git/GitHub | Version control and repository | Free tiers available |
| asyncua (optional) | OPC UA learning server | Free/open source |

Versions and official download links are listed in the step-by-step guide. Re-check upstream release notes before installing because software changes.

## Repository map

```text
hvdc-auxiliary-automation-starter/
├── START_HERE.md
├── README.md
├── primer.md
├── compose.yaml
├── requirements-dev.txt
├── plc/MAIN.st
├── simulation/src/aas_sim/pump_controller.py
├── simulation/src/run_demo.py
├── tests/test_pump_controller.py
├── engineering/*.csv
├── docs/00_STEP_BY_STEP_WINDOWS.md
├── docs/01_PROJECT_SCOPE.md
├── docs/02_CUSTOMER_REQUIREMENTS.md
├── docs/03_FUNCTIONAL_DESIGN.md
├── docs/04_SYSTEM_ARCHITECTURE.md
├── docs/05_COMMUNICATION_DESIGN.md
├── docs/06_FAT_PROCEDURE.md
├── docs/07_SAT_PROCEDURE.md
├── docs/08_HANDOVER_TEMPLATE.md
├── scada/FUXA_SETUP.md
├── network/NETWORK_LAB.md
└── .github/workflows/tests.yml
```

## Current implementation status

| Component | Included in starter pack | Status |
|---|---:|---|
| Pump-control reference model | Yes | Runnable Python implementation |
| Automated unit tests | Yes | Ready to run |
| PLC Structured Text exercise | Yes | Starter logic; compile and validate in the selected OpenPLC Editor version |
| OpenPLC Runtime deployment | Yes | Compose file and setup instructions |
| FUXA deployment | Yes | Compose file and manual configuration instructions |
| Full cooling/ventilation/AC/DC PLC logic | No | Build in the ordered milestones |
| Complete FUXA screens | No | Configure in FUXA following the included screen/tag instructions |
| OPC UA bridge | Not yet | Add after Modbus and PLC path is working |

The starter pack intentionally does not pretend that unbuilt HMI screens, device integrations or test results already exist.

## First commands (Windows PowerShell)

From the extracted project folder:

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

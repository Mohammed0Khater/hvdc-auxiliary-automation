\
# Project Scope and Engineering Assumptions

## 1. Purpose

Design and verify a local software simulation of selected auxiliary automation functions for a fictional HVDC converter station. The learning goal is to practise the workflow described by an early-career auxiliary automation project engineering role: requirements, design, PLC implementation, HMI/SCADA, communication, integration, testing and documentation.

## 2. In scope

- One cooling duty pump in the first vertical slice; add a standby pump in the next milestone.
- Ventilation duty/standby pair.
- AC auxiliary supply monitoring and simulated changeover.
- DC battery/charger monitoring.
- Fire and water leakage indications as read-only external signals.
- PLC-based control logic, simulated I/O, Modbus TCP and FUXA HMI/SCADA.
- Optional OPC UA telemetry extension.
- Customer requirements, design documents, registers, WBS, FAT/SAT and handover records.

## 3. Out of scope

- HVDC converter electrical design or power flow simulation.
- MACH platform or any Hitachi Energy proprietary system.
- Protection relay design/settings or protection algorithms.
- Real switchgear, motor starters or field instrumentation operation.
- Certified functional safety, fire protection or safety instrumented functions.
- Production-grade cybersecurity approval.
- Connection to EEHC, utility, substation, company OT or public networks.

## 4. Fictional station assumptions

| Item | Training assumption |
|---|---|
| Station identifier | HVDC-AAS-LAB-01 |
| Cooling pumps | P-101 duty, P-102 standby (phase 2) |
| Ventilation fans | FAN-201 duty, FAN-202 standby (phase 3) |
| Modbus TCP port | 5020 in the local lab |
| FUXA web port | 1881 |
| OpenPLC Runtime API port | 8443 |
| Temperature unit | °C |
| Flow unit | m³/h |
| Pressure unit | bar |
| All thresholds | Fictional and for software demonstration only |

## 5. Operating philosophy

The PLC owns control decisions. HMI/SCADA sends requests and displays the resulting state. The operator interface must not bypass PLC permissives or interlocks. Simulation fault commands are strictly for the local training model and must be visibly labelled as simulation-only.

## 6. Acceptance boundaries

A feature is accepted only when its documented test has been executed and actual results/evidence have been recorded. An item not implemented or not tested must remain marked Planned, In Progress or Not Tested.

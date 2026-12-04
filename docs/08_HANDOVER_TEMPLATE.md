# Handover Package — HVDC Auxiliary Automation (Training Simulation)

**Project:** HVDC Auxiliary Automation Starter (5-Subsystem Full Plant Expansion)  
**Handover Date:** 2026-12-05  
**Software Revision:** Git `5c721d2`  
**Status:** Completed local simulation FAT, defect resolution, regression, and simulated SAT.

> **Important Notice:** This handover covers a local laboratory/training simulation (`127.0.0.1` loopback). It is not a physical HVDC converter station commissioning or safety-integrity certificate.

## 1. Delivered Artefacts

| Artefact | Path | Description |
|---|---|---|
| PLC Structured Text Logic | `plc/` | IEC 61131-3 `MAIN` program covering Cooling (`P101`/`P102`), Ventilation (`FAN201`/`FAN202`), AC Supply, DC Supply, and Fire/Water interfaces |
| Modbus Register Map | `engineering/modbus_register_map.csv` | Zero-based Modbus TCP coil (`0..38`) and holding register (`0..16`) mapping |
| Docker Compose Stack | `compose.yaml` | Local loopback-bound `openplc-runtime` (`8443`, `5020`) and `fuxa:1.3.6` (`1881`) services |
| FUXA HMI Configuration | `deploy/fuxa_appdata/`, `deploy/fuxa_db/` | 5-subsystem operator view with `SIMULATION ONLY` banner, engineering unit scaling, and comms-loss indication |
| FAT & SAT Records | `docs/06_FAT_PROCEDURE.md`, `docs/07_SAT_PROCEDURE.md` | Executed test matrices (`FAT-001`..`FAT-022`, `SAT-001`..`SAT-009`) |
| Defect Register | `reports/defect_register.csv` | Defect tracking log (`DEF-001` logged, root-caused, fixed, and verified via retest) |
| Multi-Layer Test Report | `reports/11_FAT_SAT_TEST_REPORT.md` | Consolidated report distinguishing Python unit tests, PLC simulation, Modbus integration, and FUXA visual checks |
| Evidence Logs & Backups | `reports/evidence/` | Pytest logs, live Modbus FAT logs, SAT execution logs, and `sat_backup/` archive |

## 2. Verification Summary

- **Python Unit Tests (`pytest`):** 10/10 passed (`01_python_unit_tests.log`, `03_regression_pytest.log`).
- **PLC Simulation & Modbus Integration (`FAT-001`..`009`, `FAT-011`..`022`):** 21/21 passed (`02_plc_modbus_fat.log`), including `FAT-013` retest after `DEF-001` timing fix.
- **Visual FUXA & Local SAT (`FAT-009`, `FAT-010`, `SAT-001`..`009`):** All 9 SAT checks passed, confirming container restart persistence, live scaling (`85.0 m³/h`, `32.5 °C`, `400.0 V`, `110.0 V`), `NaN` + toast notification on comms loss, automatic recovery, and volume/database backup & restore.

## 3. Operational & Security Reminders

1. All exposed ports (`1881`, `5020`, `8443`) remain bound strictly to `127.0.0.1`.
2. Modbus TCP on port `5020` is unauthenticated; keep isolated to localhost.
3. Backup archive is stored at `reports/evidence/sat_backup/` (`fuxa_appdata`, `fuxa_db`, `openplc-runtime-data.tar.gz`).

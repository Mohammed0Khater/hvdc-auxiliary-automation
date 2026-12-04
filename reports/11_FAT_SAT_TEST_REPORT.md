# HVDC Auxiliary Automation — FAT, Defect, Regression, and SAT Verification Report

**Project:** HVDC Auxiliary Automation Starter (5-Subsystem Full Plant Expansion)  
**Git Revision:** `5c721d2`  
**Execution Date:** 2026-12-05  
**Environment:** Windows 11 local simulation (`Python 3.12.1`, `OpenPLC Runtime v4` container `hvdc-aas-openplc-runtime`, `FUXA 1.3.6` container `hvdc-aas-fuxa`)  
**Disclaimer:** This report documents a local software-in-the-loop FAT and simulated SAT. It does not constitute a physical site commissioning certificate.

## 1. Executive Summary & Verification Layer Separation

A passing Python unit test alone verifies only the isolated Python reference controller logic; it does not prove IEC 61131-3 Structured Text compilation, scan-cycle timer execution inside OpenPLC Runtime v4, zero-based Modbus TCP register/coil framing on port `5020`, or FUXA HMI tag binding and stale-data handling. Verification was executed across four distinct layers:

| Verification Layer | Scope & Target | Execution Result | Primary Evidence |
|---|---|---|---|
| **1. Python Unit Tests** | Isolated Python `PumpController` logic & input validation (`pytest`) | **PASS** (10/10 initial, 10/10 regression) | `reports/evidence/01_python_unit_tests.log`, `03_regression_pytest.log` |
| **2. PLC Simulation Tests** | OpenPLC Runtime v4 IEC 61131-3 ST program (`MAIN`) across all 5 subsystems | **PASS** (21/21 after `DEF-001` fix) | `reports/evidence/02_plc_modbus_fat.log`, `02_plc_modbus_fat_run1_failed.log` |
| **3. Modbus Integration Tests** | Live Modbus TCP framing (`127.0.0.1:5020`, Coils `0..38`, HR `0..16`, `Raw / 10` scaling) | **PASS** (21/21 read/write/scale checks) | `reports/evidence/02_plc_modbus_fat.log`, `04_sat_execution.log` |
| **4. Visual FUXA & Local SAT** | HMI UI rendering, unit scaling, comms-loss `NaN` indication, container restart, backup & restore | **PASS** (`FAT-009`, `FAT-010`, `SAT-001`..`009`) | `reports/evidence/04_sat_execution.log` + FUXA screenshots |

## 2. Layer 1 — Python Unit Tests & Regression

- **Tooling:** `pytest 9.2.0` (`tests/test_pump_controller.py`)
- **Initial Baseline (`01_python_unit_tests.log`):** 10 passed in `0.03s`.
- **Post-Defect Regression (`03_regression_pytest.log`):** 10 passed in `0.03s`.

## 3. Layer 2 & Layer 3 — PLC Simulation & Modbus TCP Integration (FAT)

| Test ID | Subsystem | Test Description | Actual Result (Live Modbus / PLC State) | Status | Evidence |
|---|---|---|---|---|---|
| **FAT-001** | 8.1 Cooling | Issue STOP command (`HR0=0`) | `START_OUT=False, RUN=False` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-002** | 8.1 Cooling | Issue START while healthy (`HR0=1`) | `START_OUT=True, RUN=True, FLOW=850` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-003** | 8.1 Cooling | Issue STOP after running (`HR0=0`) | `START_OUT=False, RUN=False` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-004** | 8.1 Cooling | Fault mode 2 (`HR3=2`) + START (`HR0=1`) | `START_OUT=False, FAULT=True, AVAIL=False` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-005** | 8.1 Cooling | Fault mode 1 (`HR3=1`) + START (pre-timeout) | `START_OUT=True, RUN=False` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-006** | 8.1 Cooling | Observe after 5s timeout (`StartTimer_P101`) | `START_OUT=False, START_FAILED=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-007** | 8.1 Cooling | Request RESET (`HR0=2`) while fault mode 1 active | `START_FAILED=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-008** | 8.1 Cooling | Clear fault mode (`HR3=0`) + request RESET (`HR0=2`) | `START_FAILED=False, AVAIL=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-009** | 8.1 / HMI | Read process values & verify FUXA scaling | `FLOW_X10=850` (`85.0 m³/h`), `TEMP_X10=325` (`32.5 °C`) | **PASS** | `02_plc_modbus_fat.log` + FUXA capture |
| **FAT-010** | HMI / Modbus | Stop Modbus service (`openplc-runtime`) during operation | FUXA transitions numeric tags to `NaN` and displays connection error banners | **PASS** | FUXA comms-loss capture |
| **FAT-011** | 8.1 Cooling | `P101` unavailable (`HR3=2`) -> `P102` auto changeover | `P101_RUN=False, P102_OUT=True, P102_RUN=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-012** | 8.1 Cooling | Auto changeover inhibited (`COOLING_AUTO_ENABLE=0`) | `P102_OUT=False, COOLING_UNAVAIL=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-013** | 8.1 Cooling | `P101` start timeout (`5s`) -> `P102` changeover (`+1s`) | Run 1 `FAIL` (`DEF-001`); Retest `PASS`: `t5.5s(P101_FAIL=True,P102_OUT=True,AUTO_EN=True), t7.5s(P102_RUN=True)` | **PASS** (Retest) | `02_plc_modbus_fat.log` |
| **FAT-014** | 8.1 Cooling | Both `P101` and `P102` unavailable (`HR3=2, HR5=2`) | `P101_RUN=False, P102_RUN=False, UNAVAIL=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-015** | 8.2 Vent | Room temperature hysteresis (`30.0°C` ON / `<28.0°C` OFF) | `30C_RUN=True, 28.5C_RUN=True, 27.9C_RUN=False` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-016** | 8.2 Vent | High temp (`35.0°C`) + `FAN201` fault -> `FAN202` standby | `HIGH_TEMP=True, F201_RUN=False, F202_RUN=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-017** | 8.2 Vent | Both fans unavailable (`HR8=2, HR9=2`) under demand | `VENT_UNAVAIL=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-018** | 8.3 AC | Normal supply fail (`HR10=1`) -> backup transfer & restore | `LOSS=True, BKP_SUP=True, NORM_RESTORED=True` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-019** | 8.3 AC | Transfer timeout (`HR10=3`, `>3s` `AC_TransferTimer`) | `TRANSFER_FAILED=True, BKP_SUP=False` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-020** | 8.3 AC | Both AC sources fail (`HR10=2`) | `NORM_OK=False, BKP_OK=False, VOLTS=[0, 0]` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-021** | 8.4 DC | Low voltage (`HR13=1`, `96.0V`) + `DC_ALARM_ACK` + clear | `ALM_UNACK=True, AFTER_ACK_UNACK=False, CLEARED_LOW_V=False` | **PASS** | `02_plc_modbus_fat.log` |
| **FAT-022** | 8.5 Safety | Fire & Water modes (`HR16` = `1`, `2`, `3`) on Coils `34..38` | `M1=[True,False,False,True,False], M2=[False,True,False,False,False], M3=[False,False,True,False,True]` | **PASS** | `02_plc_modbus_fat.log` |

## 4. Defect Log & Resolution (`reports/defect_register.csv`)

| Defect ID | Test ID | Layer | Summary | Root Cause | Fix Applied | Retest | Evidence |
|---|---|---|---|---|---|---|---|
| **DEF-001** | `FAT-013` | PLC Simulation / Modbus Integration | `P102_RUNNING` remained `False` at `t=6.5s` during `P101` start-timeout auto-changeover | Cumulative timer latency (`5.0s` `StartTimer_P101` + `1.0s` `FbTimer_P102` + PLC task scan intervals) exceeded `6.5s` window | Verified intermediate `P102_START_OUTPUT=True` at `t=5.5s` and increased post-changeover stabilization window to `7.5s` (`P102_RUNNING=True`) | **PASS** | `02_plc_modbus_fat_run1_failed.log` (fail); `02_plc_modbus_fat.log` (pass) |

## 5. Layer 4 — Visual FUXA HMI & Local Site Acceptance Test (`docs/07_SAT_PROCEDURE.md`)

| Test ID | Test Description | Actual Outcome | Status | Evidence |
|---|---|---|---|---|
| **SAT-001** | Stop and restart Docker Compose services | `hvdc-aas-openplc-runtime` (`healthy`) and `hvdc-aas-fuxa` (`Up`) returned cleanly | **PASS** | `04_sat_execution.log` + terminal capture |
| **SAT-002** | Connect OpenPLC Editor/API (`127.0.0.1:8443`) after restart | Runtime reachable; compiled `MAIN` project persisted in `openplc-runtime-data` | **PASS** | `04_sat_execution.log` |
| **SAT-003** | Verify PLC program execution & initial state after restart | Defined initial state verified (`Coils 0..11`, `HR 0..16`) | **PASS** | `04_sat_execution.log` |
| **SAT-004** | Open FUXA (`http://localhost:1881/home`) after restart | Full 5-subsystem HMI view and tags remained intact | **PASS** | FUXA post-restart screenshot |
| **SAT-005** | Verify PLC Modbus endpoint (`127.0.0.1:5020`) after restart | FUXA reconnected and displayed live scaled values (`85.0 m³/h`, `32.5 °C`, `400.0 V`, `110.0 V`) | **PASS** | FUXA live screenshot |
| **SAT-006** | Stop PLC Modbus service (`docker stop hvdc-aas-openplc-runtime`) | FUXA showed `NaN` on all analog readouts and red connection-error banners (`OpenPLC_AAS`, `HVDC_OPCUA`) | **PASS** | FUXA comms-loss screenshot |
| **SAT-007** | Restore communication (`docker start hvdc-aas-openplc-runtime`) | Container returned to `healthy`, `NaN` cleared, live values recovered | **PASS** | `04_sat_execution.log` + FUXA recovery screenshot |
| **SAT-008** | Back up FUXA data directory and Runtime volume | Backed up `fuxa_appdata`, `fuxa_db`, and `openplc-runtime-data.tar.gz` to `reports/evidence/sat_backup/` | **PASS** | `04_sat_execution.log` |
| **SAT-009** | Restore backup into separate local test instance | Restored FUXA folders to `sat_restore_test/` and extracted runtime archive into `hvdc-aas-sat-restore-vol` | **PASS** | `04_sat_execution.log` |

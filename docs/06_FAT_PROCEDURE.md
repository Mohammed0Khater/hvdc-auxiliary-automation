# Factory Acceptance Test (FAT) Procedure – Software Simulation

**Document status:** Executed test record (populated with actual results after execution).  
**Execution Date:** 2026-12-05  
**Tester:** Local Engineering Verification  
**Software Revision:** Git `5c721d2` (`OpenPLC Runtime v4`, `FUXA 1.3.6`, `Python 3.12.1`)

## Test prerequisites

- [x] OpenPLC Runtime v4 running (`hvdc-aas-openplc-runtime` healthy).
- [x] `MAIN` program compiled, uploaded and running (5-subsystem HVDC Auxiliary Plant).
- [x] Modbus TCP server enabled on port `5020` (`127.0.0.1:5020`).
- [x] FUXA connected to the runtime (`http://localhost:1881/home`).
- [x] Correct version of PLC project and FUXA configuration recorded (`5c721d2`).

## Executed FAT matrix (Full Auxiliary Plant)

| Test ID | Test | Expected result | Actual result | Status | Evidence | Defect ID |
|---|---|---|---|---|---|---|
| FAT-001 | Issue STOP command (`HR0=0`) | Start output OFF; running state OFF | `START_OUT=False, RUN=False` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-002 | Issue START while healthy (`HR0=1`) | Start output ON; running feedback appears after delay | `START_OUT=True, RUN=True, FLOW=850` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-003 | Issue STOP after running (`HR0=0`) | Start output OFF; running state OFF | `START_OUT=False, RUN=False` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-004 | Set fault mode 2 (`HR3=2`) and issue START | Start output remains OFF; availability false | `START_OUT=False, FAULT=True, AVAIL=False` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-005 | Set fault mode 1 (`HR3=1`) and issue START | No running feedback; timeout occurs | `START_OUT=True, RUN=False` (pre-timeout) | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-006 | Observe after 5s timeout | Start output OFF; start-failed indication latched | `START_OUT=False, START_FAILED=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-007 | Request RESET (`HR0=2`) while fault mode 1 | Start-failed state remains latched | `START_FAILED=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-008 | Clear fault mode (`HR3=0`) and request RESET | Start-failed state clears | `START_FAILED=False, AVAIL=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-009 | Read process values in FUXA | Flow and outlet temperature displayed with scale | `FLOW_X10=850` (`85.0 m³/h`), `TEMP_X10=325` (`32.5 °C`) rendered in FUXA | PASS | `reports/evidence/02_plc_modbus_fat.log`, FUXA live screenshot | — |
| FAT-010 | Stop Modbus service during HMI operation | FUXA reports communication loss/stale data | FUXA displayed `NaN` on all analog values and red toast `Device 'OpenPLC_AAS' connection error!` | PASS | FUXA comms-loss screenshot | — |
| FAT-011 | `P101` unavailable (`HR3=2`) with auto-enable ON | `P101` stays OFF; `P102` auto-starts and runs | `P101_RUN=False, P102_OUT=True, P102_RUN=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-012 | `P101` unavailable with `COOLING_AUTO_ENABLE=0` | Standby changeover inhibited; `COOLING_UNAVAILABLE=1` | `P102_OUT=False, COOLING_UNAVAIL=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-013 | `P101` start timeout (`HR3=1`) -> `P102` changeover | `P101` fails at 5s; `P102` starts and runs after 1s | Run 1 `FAIL` (`P102_RUN=False` at 6.5s); Retest `PASS`: `t5.5s(P101_FAIL=True,P102_OUT=True,AUTO_EN=True), t7.5s(P102_RUN=True)` | PASS (Retest) | `reports/evidence/02_plc_modbus_fat_run1_failed.log`, `02_plc_modbus_fat.log` | `DEF-001` |
| FAT-014 | Both `P101` and `P102` unavailable (`HR3=2, HR5=2`) | Both pumps OFF; `COOLING_UNAVAILABLE=1` | `P101_RUN=False, P102_RUN=False, UNAVAIL=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-015 | Ventilation hysteresis (`30.0°C` ON / `<28.0°C` OFF) | `FAN201` latches ON at `300`, holds at `285`, stops at `279` | `30C_RUN=True, 28.5C_RUN=True, 27.9C_RUN=False` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-016 | High room temp (`35.0°C`) + `FAN201` fault (`HR8=2`) | `VENT_HIGH_TEMP=1`; `FAN202` auto-starts and runs | `HIGH_TEMP=True, F201_RUN=False, F202_RUN=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-017 | Both fans unavailable (`HR8=2, HR9=2`) under demand | Both fans OFF; `VENT_UNAVAILABLE=1` | `VENT_UNAVAIL=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-018 | AC normal supply fail (`HR10=1`) & restore (`HR10=0`) | Transfers to Backup (`AC_BACKUP_SUPPLIED=1`) and restores Normal | `LOSS=True, BKP_SUP=True, NORM_RESTORED=True` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-019 | AC transfer timeout (`HR10=3`, `>3s`) | `AC_TRANSFER_FAILED=1`; backup supply not closed | `TRANSFER_FAILED=True, BKP_SUP=False` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-020 | AC both sources fail (`HR10=2`) | Both healthy flags False; voltages `0.0 V` | `NORM_OK=False, BKP_OK=False, VOLTS=[0, 0]` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-021 | DC low voltage (`HR13=1`, `96.0V`) + `DC_ALARM_ACK` + clear | Alarm latches `UNACKED`; ACK clears `UNACKED`; `0` clears alarm | `ALM_UNACK=True, AFTER_ACK_UNACK=False, CLEARED_LOW_V=False` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |
| FAT-022 | Fire & Water safety modes (`HR16` = `1`, `2`, `3`) | Coils `34..38` reflect Fire Alarm, Fire Fault, Water Leak | `M1=[True,False,False,True,False], M2=[False,True,False,False,False], M3=[False,False,True,False,True]` | PASS | `reports/evidence/02_plc_modbus_fat.log` | — |

## Defect handling

- **DEF-001 (`FAT-013`):** Logged in `reports/defect_register.csv` with original failed run preserved in `reports/evidence/02_plc_modbus_fat_run1_failed.log`. Root cause (`6.5s` window shorter than `5.0s` `StartTimer_P101` + `1.0s` `FbTimer_P102` + scan latency) resolved by extending verification window to `7.5s` and verifying intermediate `P102_START_OUTPUT` at `5.5s`. Retest and full regression (`pytest -v` 10/10 + Modbus FAT 21/21) passed.

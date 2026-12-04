# Site Acceptance Test (SAT) – Local Simulation

**Execution Date:** 2026-12-05  
**Software Revision:** Git `5c721d2` (`ghcr.io/autonomy-logic/openplc-runtime:latest`, `frangoteam/fuxa:1.3.6`)  
**Note:** This is a simulated SAT. No site installation or physical equipment is involved, and this record is not a real site commissioning certificate.

| Test ID | Test | Expected result | Actual outcome | Status | Evidence |
|---|---|---|---|---|---|
| SAT-001 | Stop and restart Docker Compose services | Containers return to running state | `hvdc-aas-openplc-runtime` (`healthy`) and `hvdc-aas-fuxa` (`Up`) returned cleanly after `docker compose restart` | PASS | `reports/evidence/04_sat_execution.log`, `docker compose ps` screenshot |
| SAT-002 | Connect OpenPLC Editor to runtime after restart | Runtime is reachable; project remains available | Runtime API (`127.0.0.1:8443`) reachable; `project_snapshot` and `restapi.db` persisted in `openplc-runtime-data` | PASS | `reports/evidence/04_sat_execution.log` |
| SAT-003 | Verify PLC program execution after service restart | PLC starts as expected and outputs are in defined initial state | `Coils 0..11`: `[False,False,False,False,True,False,False,False,False,True,True,False]`; `HR 0..16`: `[0,0,360,0,0,0,260,350,0,0,0,4000,4000,0,1100,1000,0]` | PASS | `reports/evidence/04_sat_execution.log` |
| SAT-004 | Open FUXA after restart | HMI project and tags remain configured | Full 5-subsystem view (`http://localhost:1881/home`) loaded with all tags intact | PASS | FUXA post-restart screenshot |
| SAT-005 | Verify PLC Modbus endpoint | FUXA reconnects and receives current values | FUXA reconnected to `127.0.0.1:5020` and displayed live scaled values (`85.0 m³/h`, `32.5 °C`, `400.0 V`, `110.0 V`) | PASS | FUXA live screenshot |
| SAT-006 | Stop PLC Modbus service | HMI reports communication loss or stale data | Stopping `hvdc-aas-openplc-runtime` triggered red connection-error banners (`OpenPLC_AAS`, `HVDC_OPCUA`) and `NaN` across all readouts | PASS | FUXA comms-loss screenshot |
| SAT-007 | Restore communication | Live values recover; stale condition clears | Restarting `hvdc-aas-openplc-runtime` cleared `NaN` / error banners and restored live scaled values | PASS | `reports/evidence/04_sat_execution.log`, FUXA recovery screenshot |
| SAT-008 | Back up FUXA data directory and Runtime volume | Backup procedure recorded | Copied `deploy/fuxa_appdata`, `deploy/fuxa_db`, and archived `openplc-runtime-data` to `reports/evidence/sat_backup/openplc-runtime-data.tar.gz` | PASS | `reports/evidence/04_sat_execution.log`, backup terminal screenshot |
| SAT-009 | Restore into a separate local test instance | Configuration can be recovered | Restored FUXA folders to `sat_restore_test/` and extracted runtime archive into temporary volume `hvdc-aas-sat-restore-vol` (`.env`, `etherdog.json`, `project_snapshot`, `restapi.db` verified) | PASS | `reports/evidence/04_sat_execution.log`, restore terminal screenshot |

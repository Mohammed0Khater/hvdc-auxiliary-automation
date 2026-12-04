\
# Site Acceptance Test (SAT) – Local Simulation

This is a simulated SAT. No site installation or physical equipment is involved.

| Test ID | Test | Expected result | Status |
|---|---|---|---|
| SAT-001 | Stop and restart Docker Compose services | Containers return to running state | Not tested |
| SAT-002 | Connect OpenPLC Editor to runtime after restart | Runtime is reachable; project remains available | Not tested |
| SAT-003 | Verify PLC program execution after service restart | PLC starts as expected and outputs are in defined initial state | Not tested |
| SAT-004 | Open FUXA after restart | HMI project and tags remain configured | Not tested |
| SAT-005 | Verify PLC Modbus endpoint | FUXA reconnects and receives current values | Not tested |
| SAT-006 | Stop PLC Modbus service | HMI reports communication loss or stale data | Not tested |
| SAT-007 | Restore communication | Live values recover; stale condition clears | Not tested |
| SAT-008 | Back up FUXA data directory and Runtime volume | Backup procedure recorded | Not tested |
| SAT-009 | Restore into a separate local test instance | Configuration can be recovered | Not tested |

Record actual outcomes, dates, versions, screenshots and any outstanding defects. A SAT simulation is not a real site commissioning certificate.

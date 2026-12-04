\
# Factory Acceptance Test (FAT) Procedure – Software Simulation

**Document status:** Blank execution procedure. Populate actual results only after running the tests.

## Test prerequisites

- OpenPLC Runtime v4 running.
- MAIN program compiled, uploaded and running.
- Modbus TCP server enabled on port 5020.
- FUXA connected to the runtime.
- Correct version of PLC project and FUXA configuration recorded.

## Test record fields

For every test record: test ID, date, tester, software revision, preconditions, steps, expected result, actual result, PASS/FAIL/NOT TESTED, evidence filename and defect ID (if applicable).

## Initial FAT matrix

| Test ID | Test | Expected result | Requirement |
|---|---|---|---|
| FAT-001 | Issue STOP command | Start output OFF; running state OFF | REQ-002 |
| FAT-002 | Issue START while healthy | Start output ON; running feedback appears after delay | REQ-002 |
| FAT-003 | Issue STOP after running | Start output OFF; running state OFF | REQ-002 |
| FAT-004 | Set fault mode 2 and issue START | Start output remains OFF; availability false | REQ-003 |
| FAT-005 | Set fault mode 1 and issue START | No running feedback; timeout occurs | REQ-004 |
| FAT-006 | Observe after timeout | Start output OFF; start-failed indication latched | REQ-005 |
| FAT-007 | Request RESET while fault mode 1 | Start-failed state remains latched | REQ-006 |
| FAT-008 | Clear fault mode and request RESET | Start-failed state clears | REQ-006 |
| FAT-009 | Read process values in FUXA | Flow and outlet temperature displayed with scale | REQ-007 |
| FAT-010 | Stop Modbus service during HMI operation | FUXA reports communication loss/stale data | REQ-016 |

## Detailed example – FAT-005

**Objective:** Verify that the simulated pump start is withdrawn when running feedback does not arrive within the configured timeout.

**Preconditions:** PLC running; FUXA connected; command STOP; fault mode 0; no latched start failure.

**Steps:**
1. Set fault mode to 1 (no feedback).
2. Set command to START.
3. Observe start output.
4. Observe running feedback remains false.
5. Wait for the configured five-second timeout plus one scan/update interval.
6. Observe start output and start-failed status.

**Expected:** start output initially turns ON, running feedback remains OFF, start-failed latches after timeout, and start output turns OFF.

**Actual result:** ______________________________

**Status:** PASS / FAIL / NOT TESTED

**Evidence:** _________________________________

**Defect ID:** ________________________________

## Defect handling

Any deviation becomes a defect record in `reports/defect_register.csv`. Re-test after correction and retain the original failed result as part of the history.

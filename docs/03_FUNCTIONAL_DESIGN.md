\
# Functional Design Specification (FDS) – Training Baseline

## 1. Purpose

Describe the expected software behaviour for the simulated cooling pump control function. Extend this document as the other systems are implemented.

## 2. Control ownership

- PLC logic evaluates commands, availability, fault conditions and feedback timeout.
- HMI/SCADA submits a command value and displays PLC state.
- The simulator supplies fictional fault conditions and feedback behaviour.
- No physical equipment is connected.

## 3. P-101 command register

| Value | Meaning | Expected PLC action |
|---:|---|---|
| 0 | STOP | Remove start output and simulated running state |
| 1 | START | Start only if available and no latched start failure |
| 2 | RESET | Clear latched start failure only when the injected fault is cleared |

## 4. Simulation fault register

| Value | Meaning | Expected behaviour |
|---:|---|---|
| 0 | Healthy | Running feedback follows the simulated start after delay |
| 1 | No feedback | Start output is initially issued but running feedback does not arrive; timeout latches start failure |
| 2 | Equipment unavailable | Availability goes false; start request is blocked |

## 5. First pump sequence

1. Read the HMI command and simulation fault value.
2. Determine whether the equipment is available.
3. For START, issue the start output only if the equipment is available and no start-failed latch is active.
4. When healthy, simulate running feedback after approximately one second.
5. If start output is active but running feedback does not arrive within five seconds, latch start failure and remove the output.
6. For STOP, remove the output and simulated running feedback.
7. For RESET, clear the start-failed latch only when fault mode is healthy.
8. Publish the start output, run state, fault, availability, flow and outlet temperature to HMI-visible registers.

The one-second feedback delay and five-second timeout are illustrative software settings. They are not plant design values.

## 6. Failure behaviour

- Equipment-unavailable condition: reject the start request and show unavailable/fault status.
- Missing running feedback: remove start output and latch start-failed state after timeout.
- Reset while injected fault is active: reject the reset; the fault remains latched.
- Communication loss: HMI must show stale/invalid data rather than falsely displaying a healthy live state. This is implemented in a later integration milestone.

## 7. Later extensions

- P-102 standby pump and automatic failover.
- Manual/automatic and local/remote modes with explicit priority rules.
- Ventilation temperature control and fan standby sequence.
- AC supply monitoring and simulated transfer request.
- DC battery/charger monitoring.
- External fire and water leakage alarm interfaces.
- Alarm acknowledgement and event log.

\
# FUXA Configuration Notes

## Device connection

- Device name: `OpenPLC_AAS`
- Driver: Modbus TCP
- Host from inside FUXA container: `openplc-runtime`
- Port: `5020`
- Unit ID: `1` (verify against server configuration)
- Polling: 1000 ms for the training demonstration

Do not use `localhost` as the Modbus host from the FUXA container. In a container, localhost refers to that same container. Docker Compose service DNS resolves `openplc-runtime` to the Runtime container.

## Tag mapping

| Tag | Area | Zero-based offset | Data type | HMI use |
|---|---|---:|---|---|
| P101_START_OUTPUT | Coil | 0 | Boolean | Read-only status |
| P101_RUNNING | Coil | 1 | Boolean | Read-only status |
| P101_EQUIPMENT_FAULT | Coil | 2 | Boolean | Read-only alarm/status |
| P101_START_FAILED | Coil | 3 | Boolean | Read-only alarm/status |
| P101_AVAILABLE | Coil | 4 | Boolean | Read-only status |
| P101_COMMAND | Holding register | 0 | Unsigned 16-bit | Operator command |
| CW_FLOW_X10 | Holding register | 1 | Unsigned 16-bit | Display divided by 10 |
| CW_OUTLET_TEMP_X10 | Holding register | 2 | Unsigned 16-bit | Display divided by 10 |
| P101_FAULT_MODE | Holding register | 3 | Unsigned 16-bit | Simulation selector only |

## Screen: Cooling_Pump_Test

Add the title `HVDC AAS – Cooling Pump Test (SIMULATION ONLY)`.

Add:
- Running indicator.
- Available indicator.
- Equipment-fault indicator.
- Start-failed indicator.
- Numeric flow display (register value / 10).
- Numeric outlet-temperature display (register value / 10).
- P101 command selector: STOP=0, START=1, RESET=2.
- Fault selector: Healthy=0, No feedback=1, Unavailable=2.

Make command tags writable, and status tags read-only in the HMI design. FUXA device/tag dialogs vary by version; confirm each tag's data area and offset against the table.

## Alarm screen (later milestone)

Add columns for alarm tag, description, priority, active/cleared state, timestamp and acknowledgement status. Keep acknowledgement separate from reset.

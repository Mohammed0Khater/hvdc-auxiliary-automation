\
# System Architecture

## 1. Logical architecture

```text
                   OPERATOR / SUPERVISORY LEVEL
              +------------------------------------+
              | FUXA HMI / SCADA                   |
              | Process mimic, tags, alarms        |
              +-----------------+------------------+
                                |
                      Modbus TCP / 5020
                                |
                   CONTROL LEVEL (SIMULATED PLC)
              +-----------------v------------------+
              | OpenPLC Runtime v4                 |
              | IEC 61131-3 control program        |
              | Permissives, interlocks, timers    |
              +-----------------+------------------+
                                |
                         Simulated I/O
                                |
                   FIELD / PROCESS LEVEL
              +-----------------v------------------+
              | Cooling pump P-101 / P-102         |
              | Ventilation FAN-201 / FAN-202      |
              | AC and DC auxiliary systems       |
              | Fire / water external indications |
              +------------------------------------+
```

## 2. Services

| Service | Host/container | Port | Purpose |
|---|---|---:|---|
| OpenPLC Runtime v4 | `openplc-runtime` | 8443/tcp | Editor-to-runtime API (HTTPS) |
| PLC Modbus server | `openplc-runtime` | 5020/tcp | PLC data to FUXA |
| FUXA | `fuxa` | 1881/tcp | HMI/SCADA web application |
| Optional OPC UA server | Local Python process | 4840/tcp | Structured telemetry exercise |

## 3. Deployment notes

All services run on the user's Windows computer via Docker Desktop. Containers communicate over the Compose bridge network. The Compose file publishes service ports only on `127.0.0.1` so they are not intentionally exposed on other network interfaces.

## 4. Design boundary

The first PLC program contains an internal simulation of the pump response. A later, more advanced revision should replace internal feedback generation with a separate field-device simulator and a PLC Modbus client/remote-device interface. The report must be transparent about which approach is actually implemented.

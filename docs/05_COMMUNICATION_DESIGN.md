\
# Communication Design

## 1. Purpose

Record the local communication paths for the training system. Addresses and ports below are laboratory settings, not a real HVDC station configuration.

## 2. Interface list

| Source | Destination | Protocol | Port | Purpose |
|---|---|---|---:|---|
| OpenPLC Editor on Windows | OpenPLC Runtime | HTTPS/API | 8443 | Project upload, runtime control and debugging |
| FUXA container | OpenPLC Runtime | Modbus TCP | 5020 | Read status and write HMI command registers |
| Optional Python OPC UA client | Python OPC UA server | OPC UA TCP | 4840 | Browse/read structured telemetry |

## 3. Addressing convention

The Modbus register map in `engineering/modbus_register_map.csv` uses zero-based addresses. Do not confuse these offsets with 4xxxx-style reference numbers. In FUXA select the correct data area (coil or holding register) and enter the offset shown in the CSV.

## 4. Data quality and communication-loss behaviour

A disconnected client must not continue presenting old values as current. The SCADA design should show connection state and stale/invalid data. A future integration test must stop the PLC Modbus server and confirm the HMI presents communication loss.

## 5. Security assumptions

- Bind host-published ports to localhost only.
- Do not port-forward the lab from a router.
- Do not connect to a production/utility network.
- Use non-trivial runtime credentials.
- Never commit passwords, private keys, certificates or tokens.
- Treat Modbus TCP as an unauthenticated protocol unless protected by an appropriate architecture; do not expose it to untrusted networks.

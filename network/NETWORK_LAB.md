\
# Network Lab

## Local logical networks

For the first implementation, Docker Compose provides a private bridge network. Host-published ports are bound to loopback only.

| Service | Container name | Internal service port | Host published port |
|---|---|---:|---:|
| OpenPLC Runtime API | openplc-runtime | 8443/tcp | 127.0.0.1:8443 |
| OpenPLC Modbus server | openplc-runtime | 5020/tcp | 127.0.0.1:5020 |
| FUXA | fuxa | 1881/tcp | 127.0.0.1:1881 |

## Later segmented design (documentation exercise)

- Control zone: PLC and simulated field devices.
- Supervisory zone: HMI/SCADA.
- Engineering zone: engineering workstation.
- Controlled conduits: only the protocol/ports required for operation.

This is a conceptual training model, not a deployable OT security design. Do not create real VLANs or firewall routes on a production/utility network for this exercise.

## Wireshark filters

- Modbus TCP: `tcp.port == 5020`
- OpenPLC API (TLS): `tcp.port == 8443` (payload encrypted)
- OPC UA (optional): `tcp.port == 4840`

On Windows, loopback captures may require Npcap's loopback adapter. Do not capture or publish credentials, tokens, or private information.

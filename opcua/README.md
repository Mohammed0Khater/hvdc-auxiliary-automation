\
# OPC UA extension (later milestone)

Do not start this until the OpenPLC-to-FUXA Modbus connection works. The intended namespace is `urn:hvdc:aas:lab`.

Suggested nodes:

```text
HVDC_Station
├── Cooling
│   ├── Flow
│   ├── OutletTemperature
│   └── P101
│       ├── Running
│       ├── Available
│       └── StartFailed
└── Alarms
    └── CoolingUnavailable
```

Use `asyncua` from https://opcua-asyncio.readthedocs.io/. Begin with localhost and an unsecured development endpoint only; then practise certificates and secure endpoints. Never expose this service publicly.

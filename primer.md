\
# Industrial Auxiliary Automation – Beginner's Primer

**Read this before implementing the project.** Revisit the relevant section whenever you reach a new milestone.

## 1. What is an HVDC converter station?

HVDC means High Voltage Direct Current. An HVDC transmission scheme transfers electrical power using direct current over its transmission link. Converter stations connect the DC system to AC networks and contain major electrical, control, protection and auxiliary equipment.

This project does **not** model the power-electronic conversion process, converter control or HVDC protection. It focuses on selected auxiliary services that support station operation.

## 2. What are auxiliary systems?

Auxiliary systems are supporting plant services. Examples include:

- Cooling-water or cooling-medium circulation.
- HVAC and equipment-room ventilation.
- AC auxiliary distribution.
- DC battery and charger systems.
- Fire-system status interfaces.
- Water-leak detection.
- Communication and monitoring infrastructure.

A failure in an auxiliary service may affect the availability of the main installation. Automation monitors equipment, coordinates defined sequences and informs operators of abnormal conditions.

## 3. The automation hierarchy

### Field/process level

Sensors measure physical quantities (temperature, pressure, flow, voltage). Actuators perform actions (motors, valves, breakers). Feedback signals confirm the state of equipment.

### Control level

A PLC reads signals, executes logic repeatedly and updates outputs. It implements the control sequence, permissives, interlocks and alarms assigned to it.

### Supervisory level

An HMI/SCADA system presents process information to operators, displays alarms and allows authorised commands. The HMI is not a substitute for PLC interlocks.

### Engineering level

Engineering workstations and engineering documents are used to configure, test, maintain and version the control system.

## 4. PLC basics

A Programmable Logic Controller (PLC) is an industrial controller designed to run control logic predictably. A simplified scan cycle is:

1. Read or update input image.
2. Execute the program.
3. Update output image.
4. Repeat.

Real runtime scheduling, task configuration, communication and I/O update details depend on the PLC platform.

### Common signal types

| Signal | Meaning | Example |
|---|---|---|
| DI | Digital input | Pump running feedback |
| DO | Digital output | Pump start output |
| AI | Analogue input | Cooling-water temperature |
| AO | Analogue output | Simulated speed reference |

Physical analogue interfaces commonly include 4–20 mA and 0–10 V. The starter project represents analogue values digitally for simulation.

## 5. IEC 61131-3 languages

- **LD (Ladder Diagram):** graphical relay-style logic; useful for discrete control and interlocks.
- **ST (Structured Text):** text-based language; useful for calculations, sequences and data handling.
- **FBD (Function Block Diagram):** functional blocks connected to represent logic and signal flow.
- **SFC (Sequential Function Chart):** step/transition representation for sequences.

This project starts with ST so the logic can be version-controlled as text. You should also learn to read simple Ladder diagrams.

## 6. Permissives, interlocks and trips

A **permissive** is a condition that must be true before an operation is allowed. Example: a pump must be available and not faulted before a start command can be accepted.

An **interlock** blocks an operation when a defined condition prohibits it. Example: a pump start output is removed when an equipment fault is active.

A **trip** is a defined action that moves equipment or a system to a specified state because a protection or fault condition occurred. This training project only simulates ordinary equipment-control fault responses; it does not implement protection relays or safety trips.

Do not assume every alarm is an interlock or every interlock is a safety function.

## 7. Operating modes

- **Local/remote** identifies where a command originates.
- **Manual/automatic** identifies whether an operator or automatic sequence requests the action.

They are separate concepts. A real project defines priority, mode switching, command ownership and what happens when communication is lost. The initial pump exercise deliberately uses a smaller command model; extend the modes only after it works.

## 8. Duty/standby redundancy

A duty/standby arrangement has one normally selected unit and another available as backup. A standby unit is not guaranteed to be usable: it can be unavailable, faulted, isolated or in local mode. Changeover logic must check the required permissives and confirm the standby unit actually starts.

For the cooling system, P-101 is the normal duty pump and P-102 is the standby pump. The first milestone implements one pump only; add standby logic later.

## 9. HMI and SCADA

An HMI is the human-machine interface through which an operator sees process values and issues permitted commands. SCADA usually includes a broader supervisory system: data acquisition, alarm/event handling, trends, user access and multiple process displays.

A process mimic is a graphical representation of equipment and process connections. A good screen should make the process state and abnormal conditions easy to understand. Do not use colour alone to communicate status; include text and clear symbols.

## 10. Alarms and events

An **alarm** indicates an abnormal condition requiring operator attention. An **event** records an occurrence or state change and may not require action.

- **Acknowledge:** the operator confirms awareness of an alarm.
- **Clear/return to normal:** the underlying trigger is no longer present.
- **Reset:** a separate action that clears a latched fault only when reset conditions are satisfied.

Acknowledging an alarm must not itself clear an equipment fault or force a motor to start.

## 11. Modbus TCP

Modbus is a request/response industrial communication protocol. Modbus TCP carries Modbus messages over TCP/IP.

| Data area | Typical purpose | Access |
|---|---|---|
| Coils | Binary output points | Read/write |
| Discrete inputs | Binary input points | Read-only |
| Input registers | Analogue/process input values | Read-only |
| Holding registers | Numeric values and commands | Read/write |

Many software tools use zero-based addresses while manuals sometimes show 1-based reference numbers such as 40001. Always document which convention is used. The project register map uses zero-based addresses.

The Modbus TCP default port is 502. In this lab we use port 5020 to avoid conflicts and make the training endpoint explicit.

## 12. OPC UA

OPC UA (Open Platform Communications Unified Architecture) is an industrial interoperability framework. It can expose structured information as objects, variables and metadata, and supports authentication and secure communication.

Learn these terms:

- Client and server.
- Endpoint and namespace.
- Node and NodeId.
- Variable and data type.
- Subscription and monitored item.
- Certificate, authentication and encryption.

OPC UA is an extension milestone. Do not add it until the PLC/Modbus/HMI chain works.

## 13. Industrial networks and cybersecurity

Important concepts include IPv4 addressing, subnet masks, TCP connections, Ethernet switches, VLANs, firewalls, network segmentation and controlled engineering access.

Operational technology (OT) systems need strong attention to availability and safe operation. Use least privilege, restrict unnecessary protocols, protect credentials, maintain backups and keep experimental systems isolated.

This project runs locally. Do not connect it to a real utility, substation, corporate OT network or any live plant.

## 14. Engineering documents

- **Customer requirements specification:** what the customer expects.
- **System architecture:** major systems, boundaries and communication paths.
- **Functional Design Specification (FDS):** how the automation is intended to behave.
- **Equipment register:** list of equipment objects.
- **I/O list:** every signal, its type, direction, unit and tag.
- **Tag register:** the names and meanings used by PLC/HMI/SCADA.
- **Interface register:** information exchanged between disciplines/suppliers/systems.
- **Network design:** nodes, IP ranges, ports and permitted connections.

Requirements should be traceable to design elements and test cases.

## 15. FAT and SAT

**FAT (Factory Acceptance Test)** verifies the configured system against agreed requirements before shipment or site installation. A software-only project can simulate FAT scenarios, but should state that no physical FAT was performed.

**SAT (Site Acceptance Test)** verifies the installed system in its site context. This project performs only a simulated SAT: service restart, network reachability, communication, backup/restore and operator-view checks.

Every test records preconditions, steps, expected results, actual results, pass/fail and evidence.

## 16. Project execution

A Work Breakdown Structure (WBS) divides the project into manageable work packages. A deliverable register tracks documents and software outputs. A clarification register captures unresolved customer questions. A defect register tracks test failures through resolution. Revision control records changes and avoids ambiguity about which design or program was tested.

## 17. What this lab does not prove

Completing this project does not make the author an experienced PLC engineer and does not certify competence in production automation. It demonstrates independently developed familiarity with selected PLC, HMI/SCADA, communication, documentation and verification concepts.

The lab is not a real HVDC design, a certified safety system, a protection relay implementation or a replica of a vendor's proprietary automation platform.

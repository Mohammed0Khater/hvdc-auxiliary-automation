\
# Customer Requirements Specification (Training Example)

**Project:** HVDC-AAS-LAB-01  
**Revision:** A  
**Status:** Training baseline – not customer approved

| ID | Requirement | Priority | Verification method |
|---|---|---|---|
| REQ-001 | Monitor the duty cooling pump running state, fault and availability | High | FAT |
| REQ-002 | Accept defined operator start/stop requests through the HMI | High | FAT |
| REQ-003 | Block a start request when the equipment is unavailable | High | FAT |
| REQ-004 | Detect failure to receive running feedback within the configured simulation timeout | High | FAT |
| REQ-005 | Latch and display a start-failed alarm | High | FAT |
| REQ-006 | Permit reset only when the simulated fault condition has cleared | High | FAT |
| REQ-007 | Display cooling flow and outlet temperature | Medium | HMI inspection |
| REQ-008 | Provide a duty/standby cooling pump sequence | High | FAT |
| REQ-009 | Monitor ventilation equipment and room temperature | Medium | FAT |
| REQ-010 | Request standby ventilation after duty-fan failure when permissives allow | Medium | FAT |
| REQ-011 | Monitor normal and backup AC supply availability | High | FAT |
| REQ-012 | Simulate a transfer request to the backup AC source | High | FAT |
| REQ-013 | Monitor DC battery voltage and charger status | High | FAT |
| REQ-014 | Display external fire alarm and fire-system fault indications | High | FAT |
| REQ-015 | Display water-leak indication | Medium | FAT |
| REQ-016 | Detect loss of the PLC/SCADA communication path | High | Integration test |
| REQ-017 | Provide an operator alarm acknowledgement function | Medium | FAT |
| REQ-018 | Maintain engineering I/O, tag, alarm and interface registers | Medium | Document review |
| REQ-019 | Trace each requirement to design and verification evidence | High | Document review |
| REQ-020 | Provide FAT/SAT procedures and an as-tested handover report | High | Document review |

## Requirement clarification questions

1. What is the customer's redundancy philosophy for the cooling pumps?
2. Which system owns AC source transfer logic: local switchgear control, auxiliary PLC or another controller?
3. What alarm priority and acknowledgement philosophy does the customer require?
4. Which protocol is required for each external fire/HVAC/electrical interface?
5. What is the required behaviour on communication loss?
6. Which equipment operating modes are required (local/remote, manual/automatic)?
7. What are the FAT acceptance criteria and required evidence format?

The project author must record explicit training assumptions for unanswered questions rather than silently inventing a customer requirement.

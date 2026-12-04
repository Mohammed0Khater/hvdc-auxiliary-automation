import socket
import struct
import time
from datetime import datetime

HOST = "127.0.0.1"
PORT = 5020

class ModbusTCPClient:
    def __init__(self, host=HOST, port=PORT):
        self.sock = socket.create_connection((host, port), timeout=5.0)
        self.tid = 0

    def _req(self, pdu: bytes) -> bytes:
        self.tid = (self.tid + 1) & 0xFFFF
        mbap = struct.pack(">HHHB", self.tid, 0, len(pdu) + 1, 1)
        self.sock.sendall(mbap + pdu)
        hdr = self.sock.recv(7)
        _, _, length, _ = struct.unpack(">HHHB", hdr)
        body = b""
        while len(body) < length - 1:
            body += self.sock.recv(length - 1 - len(body))
        if body[0] & 0x80:
            raise RuntimeError(f"Modbus exception FC={body[0]:#x} code={body[1]}")
        return body

    def read_coils(self, addr: int, count: int) -> list[bool]:
        res = self._req(struct.pack(">BHH", 1, addr, count))
        data = res[2:]
        return [bool((data[i // 8] >> (i % 8)) & 1) for i in range(count)]

    def write_coil(self, addr: int, val: bool):
        self._req(struct.pack(">BHH", 5, addr, 0xFF00 if val else 0x0000))

    def read_hr(self, addr: int, count: int) -> list[int]:
        res = self._req(struct.pack(">BHH", 3, addr, count))
        return list(struct.unpack(f">{count}H", res[2:]))

    def write_hr(self, addr: int, val: int):
        self._req(struct.pack(">BHH", 6, addr, val))

    def close(self):
        self.sock.close()

def reset_plant(mb: ModbusTCPClient):
    for reg, val in [(0,0),(3,0),(4,0),(5,0),(6,260),(7,350),(8,0),(9,0),(10,0),(13,0),(15,1000),(16,0)]:
        mb.write_hr(reg, val)
    mb.write_coil(10, True)   # COOLING_AUTO_ENABLE
    mb.write_coil(32, False)  # DC_ALARM_ACK
    time.sleep(0.3)
    mb.write_hr(0, 2)         # RESET P101
    mb.write_hr(4, 2)         # RESET P102
    time.sleep(0.4)

def record(results, tid, desc, passed, actual):
    status = "PASS" if passed else "FAIL"
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {tid} | {status} | {desc} | Actual: {actual}"
    print(line)
    results.append(line)

def main():
    mb = ModbusTCPClient()
    results = []
    try:
        reset_plant(mb)
        # FAT-001: STOP command
        mb.write_hr(0, 0)
        time.sleep(0.2)
        c = mb.read_coils(0, 5)
        record(results, "FAT-001", "Issue STOP command", (not c[0] and not c[1]), f"START_OUT={c[0]}, RUN={c[1]}")

        # FAT-002: START while healthy
        mb.write_hr(0, 1)
        time.sleep(1.3)
        c = mb.read_coils(0, 5)
        hr = mb.read_hr(0, 4)
        record(results, "FAT-002", "Issue START while healthy", (c[0] and c[1]), f"START_OUT={c[0]}, RUN={c[1]}, FLOW={hr[1]}")

        # FAT-003: STOP after running
        mb.write_hr(0, 0)
        time.sleep(0.3)
        c = mb.read_coils(0, 5)
        record(results, "FAT-003", "Issue STOP after running", (not c[0] and not c[1]), f"START_OUT={c[0]}, RUN={c[1]}")

        # FAT-004: Fault mode 2 + START
        mb.write_hr(3, 2)
        mb.write_hr(0, 1)
        time.sleep(0.3)
        c = mb.read_coils(0, 5)
        record(results, "FAT-004", "Fault mode 2 + START", (not c[0] and not c[4] and c[2]), f"START_OUT={c[0]}, FAULT={c[2]}, AVAIL={c[4]}")
        reset_plant(mb)

        # FAT-005 & FAT-006: Fault mode 1 + START -> 5s timeout
        mb.write_coil(10, False) # isolate P102 auto for pure P101 check
        mb.write_hr(3, 1)
        mb.write_hr(0, 1)
        time.sleep(0.5)
        c_early = mb.read_coils(0, 5)
        record(results, "FAT-005", "Fault mode 1 + START (pre-timeout)", (c_early[0] and not c_early[1]), f"START_OUT={c_early[0]}, RUN={c_early[1]}")
        time.sleep(5.0)
        c_late = mb.read_coils(0, 5)
        record(results, "FAT-006", "Observe after 5s timeout", (not c_late[0] and c_late[3]), f"START_OUT={c_late[0]}, START_FAILED={c_late[3]}")

        # FAT-007: RESET while fault mode 1 active
        mb.write_hr(0, 2)
        time.sleep(0.3)
        c = mb.read_coils(0, 5)
        record(results, "FAT-007", "RESET while fault mode 1", c[3], f"START_FAILED={c[3]}")

        # FAT-008: Clear fault mode + RESET
        mb.write_hr(3, 0)
        mb.write_hr(0, 2)
        time.sleep(0.3)
        c = mb.read_coils(0, 5)
        record(results, "FAT-008", "Clear fault mode + RESET", (not c[3] and c[4]), f"START_FAILED={c[3]}, AVAIL={c[4]}")
        reset_plant(mb)

        # FAT-009: Process values scaling check
        mb.write_hr(0, 1)
        time.sleep(1.3)
        hr = mb.read_hr(1, 2)
        record(results, "FAT-009", "Process values scaled (FLOW=850, TEMP=325)", (hr[0] == 850 and hr[1] == 325), f"FLOW_X10={hr[0]}, TEMP_X10={hr[1]}")
        reset_plant(mb)

        # FAT-011: P101 fault mode 2 -> P102 auto changeover
        mb.write_hr(3, 2)
        mb.write_hr(0, 1)
        time.sleep(1.4)
        c = mb.read_coils(0, 12)
        record(results, "FAT-011", "P101 unavail -> P102 auto changeover", (not c[1] and c[5] and c[6]), f"P101_RUN={c[1]}, P102_OUT={c[5]}, P102_RUN={c[6]}")
        reset_plant(mb)

        # FAT-012: Auto changeover inhibited when COOLING_AUTO_ENABLE=0
        mb.write_coil(10, False)
        mb.write_hr(3, 2)
        mb.write_hr(0, 1)
        time.sleep(0.4)
        c = mb.read_coils(0, 12)
        record(results, "FAT-012", "Auto changeover inhibited", (not c[5] and c[11]), f"P102_OUT={c[5]}, COOLING_UNAVAIL={c[11]}")
        reset_plant(mb)

        # FAT-013: P101 start timeout -> P102 auto changeover
        mb.write_hr(3, 1)
        mb.write_hr(0, 1)
        time.sleep(5.5)
        c_mid = mb.read_coils(0, 12)
        time.sleep(2.0)
        c = mb.read_coils(0, 12)
        record(results, "FAT-013", "P101 timeout -> P102 changeover", (c_mid[3] and c_mid[5] and c[3] and c[6]), f"t5.5s(P101_FAIL={c_mid[3]},P102_OUT={c_mid[5]},AUTO_EN={c_mid[10]}), t7.5s(P102_RUN={c[6]})")
        reset_plant(mb)

        # FAT-014: Both pumps unavailable -> COOLING_UNAVAILABLE
        mb.write_hr(3, 2)
        mb.write_hr(5, 2)
        mb.write_hr(0, 1)
        time.sleep(0.4)
        c = mb.read_coils(0, 12)
        record(results, "FAT-014", "Both pumps unavailable", (not c[1] and not c[6] and c[11]), f"P101_RUN={c[1]}, P102_RUN={c[6]}, UNAVAIL={c[11]}")
        reset_plant(mb)

        # FAT-015: Ventilation hysteresis (300 ON, 285 hold, 279 OFF)
        mb.write_hr(6, 300)
        time.sleep(1.3)
        c_on = mb.read_coils(12, 10)
        mb.write_hr(6, 285)
        time.sleep(0.3)
        c_hold = mb.read_coils(12, 10)
        mb.write_hr(6, 279)
        time.sleep(0.3)
        c_off = mb.read_coils(12, 10)
        record(results, "FAT-015", "Vent hysteresis 30C/28C", (c_on[1] and c_hold[1] and not c_off[1]), f"30C_RUN={c_on[1]}, 28.5C_RUN={c_hold[1]}, 27.9C_RUN={c_off[1]}")
        reset_plant(mb)

        # FAT-016: High temp + FAN201 fault -> FAN202 changeover
        mb.write_hr(8, 2)
        mb.write_hr(6, 350)
        time.sleep(1.3)
        c = mb.read_coils(12, 10)
        record(results, "FAT-016", "High temp + FAN201 fault -> FAN202", (c[8] and not c[1] and c[5]), f"HIGH_TEMP={c[8]}, F201_RUN={c[1]}, F202_RUN={c[5]}")
        reset_plant(mb)

        # FAT-017: Both fans unavailable -> VENT_UNAVAILABLE
        mb.write_hr(8, 2)
        mb.write_hr(9, 2)
        mb.write_hr(6, 310)
        time.sleep(0.4)
        c = mb.read_coils(12, 10)
        record(results, "FAT-017", "Both fans unavailable", c[9], f"VENT_UNAVAIL={c[9]}")
        reset_plant(mb)

        # FAT-018: AC normal fail -> backup transfer & restore
        mb.write_hr(10, 1)
        time.sleep(0.3)
        c_tr = mb.read_coils(22, 7)
        mb.write_hr(10, 0)
        time.sleep(0.3)
        c_ok = mb.read_coils(22, 7)
        record(results, "FAT-018", "AC normal fail -> backup & restore", (c_tr[6] and c_tr[3] and c_ok[2]), f"LOSS={c_tr[6]}, BKP_SUP={c_tr[3]}, NORM_RESTORED={c_ok[2]}")

        # FAT-019: AC transfer timeout (mode 3 > 3s)
        mb.write_hr(10, 3)
        time.sleep(3.4)
        c_tf = mb.read_coils(22, 7)
        record(results, "FAT-019", "AC transfer timeout (>3s)", (c_tf[5] and not c_tf[3]), f"TRANSFER_FAILED={c_tf[5]}, BKP_SUP={c_tf[3]}")
        reset_plant(mb)

        # FAT-020: AC both fail (mode 2)
        mb.write_hr(10, 2)
        time.sleep(0.3)
        c_bf = mb.read_coils(22, 7)
        hr_ac = mb.read_hr(11, 2)
        record(results, "FAT-020", "AC both sources fail", (not c_bf[0] and not c_bf[1] and hr_ac == [0, 0]), f"NORM_OK={c_bf[0]}, BKP_OK={c_bf[1]}, VOLTS={hr_ac}")
        reset_plant(mb)

        # FAT-021: DC low voltage + alarm ack + clear
        mb.write_hr(13, 1)
        time.sleep(0.3)
        c_alm = mb.read_coils(29, 5)
        mb.write_coil(32, True) # DC_ALARM_ACK
        time.sleep(0.3)
        c_ack = mb.read_coils(29, 5)
        mb.write_hr(13, 0)
        time.sleep(0.3)
        c_clr = mb.read_coils(29, 5)
        record(results, "FAT-021", "DC low volt + ACK + clear", (c_alm[1] and c_alm[4] and c_ack[1] and not c_ack[4] and not c_clr[1]), f"ALM_UNACK={c_alm[4]}, AFTER_ACK_UNACK={c_ack[4]}, CLEARED_LOW_V={c_clr[1]}")

        # FAT-022: Fire & Water safety modes 1, 2, 3
        mb.write_hr(16, 1); time.sleep(0.2); c1 = mb.read_coils(34, 5)
        mb.write_hr(16, 2); time.sleep(0.2); c2 = mb.read_coils(34, 5)
        mb.write_hr(16, 3); time.sleep(0.2); c3 = mb.read_coils(34, 5)
        mb.write_hr(16, 0)
        ok_safety = (c1[0] and c1[3]) and c2[1] and (c3[2] and c3[4])
        record(results, "FAT-022", "Fire & Water safety modes 1/2/3", ok_safety, f"M1={c1}, M2={c2}, M3={c3}")

    finally:
        reset_plant(mb)
        mb.close()

    with open("reports/evidence/02_plc_modbus_fat.log", "w", encoding="utf-8") as f:
        f.write("\n".join(results) + "\n")

if __name__ == "__main__":
    main()



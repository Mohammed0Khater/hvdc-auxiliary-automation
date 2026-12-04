import asyncio
from pathlib import Path
from asyncua import Server, ua
from asyncua.crypto.truststore import TrustStore
from asyncua.crypto.validator import CertificateValidator, CertificateValidatorOptions
from pymodbus.client import AsyncModbusTcpClient

ENDPOINT = "opc.tcp://127.0.0.1:4840/aas/"
NAMESPACE_URI = "urn:hvdc:aas:lab"
SERVER_APP_URI = "urn:hvdc:aas:lab:server"
CERT_DIR = Path("opcua/certs")


async def main() -> None:
    trust_store = TrustStore([CERT_DIR / "trusted"], [])
    await trust_store.load()
    validator = CertificateValidator(
        options=CertificateValidatorOptions.EXT_VALIDATION | CertificateValidatorOptions.PEER_CLIENT,
        trust_store=trust_store,
    )

    server = Server()
    await server.init()
    server.set_endpoint(ENDPOINT)
    await server.set_application_uri(SERVER_APP_URI)
    server.set_server_name("HVDC Auxiliary Automation OPC UA Server (Full Plant)")
    server.set_security_policy([ua.SecurityPolicyType.Basic256Sha256_SignAndEncrypt])
    await server.load_certificate(str(CERT_DIR / "server_cert.der"))
    await server.load_private_key(str(CERT_DIR / "server_key.pem"))
    server.set_certificate_validator(validator)

    idx = await server.register_namespace(NAMESPACE_URI)
    station = await server.nodes.objects.add_folder(idx, "HVDC_Station")

    # ---------------- 8.1 COOLING ----------------
    cooling = await station.add_folder(idx, "Cooling")
    p101 = await cooling.add_folder(idx, "P101")
    p102 = await cooling.add_folder(idx, "P102")

    cw_flow = await cooling.add_variable(idx, "Flow", 0.0, ua.VariantType.Double)
    cw_temp = await cooling.add_variable(idx, "OutletTemperature", 36.0, ua.VariantType.Double)
    cw_auto = await cooling.add_variable(idx, "AutoEnable", True, ua.VariantType.Boolean)

    p101_run = await p101.add_variable(idx, "Running", False, ua.VariantType.Boolean)
    p101_avail = await p101.add_variable(idx, "Available", True, ua.VariantType.Boolean)
    p101_eq_fault = await p101.add_variable(idx, "EquipmentFault", False, ua.VariantType.Boolean)
    p101_st_fail = await p101.add_variable(idx, "StartFailed", False, ua.VariantType.Boolean)

    p102_run = await p102.add_variable(idx, "Running", False, ua.VariantType.Boolean)
    p102_avail = await p102.add_variable(idx, "Available", True, ua.VariantType.Boolean)
    p102_eq_fault = await p102.add_variable(idx, "EquipmentFault", False, ua.VariantType.Boolean)
    p102_st_fail = await p102.add_variable(idx, "StartFailed", False, ua.VariantType.Boolean)

    # ---------------- 8.2 VENTILATION ----------------
    vent = await station.add_folder(idx, "Ventilation")
    fan201 = await vent.add_folder(idx, "FAN201")
    fan202 = await vent.add_folder(idx, "FAN202")

    room_temp = await vent.add_variable(idx, "RoomTemperature", 26.0, ua.VariantType.Double)
    f201_run = await fan201.add_variable(idx, "Running", False, ua.VariantType.Boolean)
    f201_avail = await fan201.add_variable(idx, "Available", True, ua.VariantType.Boolean)
    f201_fault = await fan201.add_variable(idx, "Fault", False, ua.VariantType.Boolean)
    f202_run = await fan202.add_variable(idx, "Running", False, ua.VariantType.Boolean)
    f202_avail = await fan202.add_variable(idx, "Available", True, ua.VariantType.Boolean)
    f202_fault = await fan202.add_variable(idx, "Fault", False, ua.VariantType.Boolean)

    # ---------------- 8.3 AC AUXILIARY SUPPLY ----------------
    ac_power = await station.add_folder(idx, "Power_AC")
    ac_norm_v = await ac_power.add_variable(idx, "NormalVoltage", 400.0, ua.VariantType.Double)
    ac_back_v = await ac_power.add_variable(idx, "BackupVoltage", 400.0, ua.VariantType.Double)
    ac_norm_ok = await ac_power.add_variable(idx, "NormalHealthy", True, ua.VariantType.Boolean)
    ac_back_ok = await ac_power.add_variable(idx, "BackupHealthy", True, ua.VariantType.Boolean)
    ac_norm_sup = await ac_power.add_variable(idx, "NormalSupplied", True, ua.VariantType.Boolean)
    ac_back_sup = await ac_power.add_variable(idx, "BackupSupplied", False, ua.VariantType.Boolean)

    # ---------------- 8.4 DC AUXILIARY SUPPLY ----------------
    dc_power = await station.add_folder(idx, "Power_DC")
    dc_volt = await dc_power.add_variable(idx, "BusVoltage", 110.0, ua.VariantType.Double)
    dc_chg_ok = await dc_power.add_variable(idx, "ChargerHealthy", True, ua.VariantType.Boolean)
    dc_unacked = await dc_power.add_variable(idx, "AlarmUnacknowledged", False, ua.VariantType.Boolean)

    # ---------------- 8.5 FIRE & WATER INTERFACES ----------------
    safety = await station.add_folder(idx, "Safety_Interfaces")
    fire_sys_fault = await safety.add_variable(idx, "FireSystemFault", False, ua.VariantType.Boolean)

    # ---------------- CONSOLIDATED ALARMS ----------------
    alarms = await station.add_folder(idx, "Alarms")
    alm_cool_unavail = await alarms.add_variable(idx, "CoolingUnavailable", False, ua.VariantType.Boolean)
    alm_vent_hi_temp = await alarms.add_variable(idx, "VentHighTemp", False, ua.VariantType.Boolean)
    alm_vent_unavail = await alarms.add_variable(idx, "VentUnavailable", False, ua.VariantType.Boolean)
    alm_ac_norm_loss = await alarms.add_variable(idx, "AcNormalLoss", False, ua.VariantType.Boolean)
    alm_ac_xfer_fail = await alarms.add_variable(idx, "AcTransferFailed", False, ua.VariantType.Boolean)
    alm_dc_low_volt = await alarms.add_variable(idx, "DcLowVoltage", False, ua.VariantType.Boolean)
    alm_dc_chg_fault = await alarms.add_variable(idx, "DcChargerFault", False, ua.VariantType.Boolean)
    alm_fire = await alarms.add_variable(idx, "FireAlarm", False, ua.VariantType.Boolean)
    alm_water_leak = await alarms.add_variable(idx, "WaterLeak", False, ua.VariantType.Boolean)

    modbus = AsyncModbusTcpClient("127.0.0.1", port=5020)
    await modbus.connect()

    print(f"Full-Plant Secure OPC UA Server running at {ENDPOINT}")
    async with server:
        try:
            while True:
                if not modbus.connected:
                    await modbus.connect()

                # Bulk read all 39 coils (0..38) and 17 holding registers (0..16)
                coils_resp = await modbus.read_coils(address=0, count=39)
                regs_resp = await modbus.read_holding_registers(address=0, count=17)

                if not coils_resp.isError() and not regs_resp.isError():
                    b = coils_resp.bits
                    r = regs_resp.registers

                    # 8.1 Cooling
                    await p101_run.write_value(bool(b[1]))
                    await p101_eq_fault.write_value(bool(b[2]))
                    await p101_st_fail.write_value(bool(b[3]))
                    await p101_avail.write_value(bool(b[4]))
                    await p102_run.write_value(bool(b[6]))
                    await p102_eq_fault.write_value(bool(b[7]))
                    await p102_st_fail.write_value(bool(b[8]))
                    await p102_avail.write_value(bool(b[9]))
                    await cw_auto.write_value(bool(b[10]))
                    await alm_cool_unavail.write_value(bool(b[11]))
                    await cw_flow.write_value(float(r[1]) / 10.0)
                    await cw_temp.write_value(float(r[2]) / 10.0)

                    # 8.2 Ventilation
                    await f201_run.write_value(bool(b[13]))
                    await f201_fault.write_value(bool(b[14]))
                    await f201_avail.write_value(bool(b[15]))
                    await f202_run.write_value(bool(b[17]))
                    await f202_fault.write_value(bool(b[18]))
                    await f202_avail.write_value(bool(b[19]))
                    await alm_vent_hi_temp.write_value(bool(b[20]))
                    await alm_vent_unavail.write_value(bool(b[21]))
                    await room_temp.write_value(float(r[6]) / 10.0)

                    # 8.3 AC Supply
                    await ac_norm_ok.write_value(bool(b[22]))
                    await ac_back_ok.write_value(bool(b[23]))
                    await ac_norm_sup.write_value(bool(b[24]))
                    await ac_back_sup.write_value(bool(b[25]))
                    await alm_ac_xfer_fail.write_value(bool(b[27]))
                    await alm_ac_norm_loss.write_value(bool(b[28]))
                    await ac_norm_v.write_value(float(r[11]) / 10.0)
                    await ac_back_v.write_value(float(r[12]) / 10.0)

                    # 8.4 DC Supply
                    await dc_chg_ok.write_value(bool(b[29]))
                    await alm_dc_low_volt.write_value(bool(b[30]))
                    await alm_dc_chg_fault.write_value(bool(b[31]))
                    await dc_unacked.write_value(bool(b[33]))
                    await dc_volt.write_value(float(r[14]) / 10.0)

                    # 8.5 Fire & Water
                    await fire_sys_fault.write_value(bool(b[35]))
                    await alm_fire.write_value(bool(b[37]))
                    await alm_water_leak.write_value(bool(b[38]))

                await asyncio.sleep(1.0)
        finally:
            modbus.close()


if __name__ == "__main__":
    asyncio.run(main())


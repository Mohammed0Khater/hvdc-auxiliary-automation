import asyncio
from asyncua import Server, ua
from pymodbus.client import AsyncModbusTcpClient

ENDPOINT = "opc.tcp://127.0.0.1:4840/aas/"
NAMESPACE_URI = "urn:hvdc:aas:lab"
MODBUS_HOST = "127.0.0.1"
MODBUS_PORT = 5020


async def main() -> None:
    server = Server()
    await server.init()
    server.set_endpoint(ENDPOINT)
    server.set_server_name("HVDC Auxiliary Automation OPC UA Server (Localhost Only)")
    server.set_security_policy([ua.SecurityPolicyType.NoSecurity])

    idx = await server.register_namespace(NAMESPACE_URI)
    objects = server.nodes.objects

    # Exact hierarchy defined in opcua/README.md
    station = await objects.add_folder(idx, "HVDC_Station")
    cooling = await station.add_folder(idx, "Cooling")
    p101 = await cooling.add_folder(idx, "P101")
    alarms = await station.add_folder(idx, "Alarms")

    # Read-only telemetry & alarm variables (set_writable is omitted so clients cannot write)
    flow_node = await cooling.add_variable(idx, "Flow", 0.0, ua.VariantType.Double)
    temp_node = await cooling.add_variable(idx, "OutletTemperature", 36.0, ua.VariantType.Double)

    p101_running = await p101.add_variable(idx, "Running", False, ua.VariantType.Boolean)
    p101_available = await p101.add_variable(idx, "Available", True, ua.VariantType.Boolean)
    p101_start_failed = await p101.add_variable(idx, "StartFailed", False, ua.VariantType.Boolean)

    cooling_unavailable = await alarms.add_variable(
        idx, "CoolingUnavailable", False, ua.VariantType.Boolean
    )

    modbus = AsyncModbusTcpClient(MODBUS_HOST, port=MODBUS_PORT)
    await modbus.connect()

    print(f"OPC UA Server running at {ENDPOINT} (namespace: {NAMESPACE_URI})")
    async with server:
        try:
            while True:
                if not modbus.connected:
                    await modbus.connect()

                coils_resp = await modbus.read_coils(address=0, count=12)
                regs_resp = await modbus.read_holding_registers(address=0, count=4)

                if not coils_resp.isError() and not regs_resp.isError():
                    bits = coils_resp.bits
                    regs = regs_resp.registers

                    await p101_running.write_value(bool(bits[1]))
                    await p101_start_failed.write_value(bool(bits[3]))
                    await p101_available.write_value(bool(bits[4]))
                    await cooling_unavailable.write_value(bool(bits[11]))

                    await flow_node.write_value(float(regs[1]) / 10.0)
                    await temp_node.write_value(float(regs[2]) / 10.0)

                await asyncio.sleep(1.0)
        finally:
            modbus.close()


if __name__ == "__main__":
    asyncio.run(main())


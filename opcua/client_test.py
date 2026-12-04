import asyncio
from asyncua import Client

ENDPOINT = "opc.tcp://127.0.0.1:4840/aas/"
NAMESPACE_URI = "urn:hvdc:aas:lab"


async def main() -> None:
    async with Client(url=ENDPOINT) as client:
        idx = await client.get_namespace_index(NAMESPACE_URI)
        print(f"Connected to {ENDPOINT} | Namespace index: {idx}")

        station = await client.nodes.objects.get_child([f"{idx}:HVDC_Station"])
        cooling = await station.get_child([f"{idx}:Cooling"])
        alarms = await station.get_child([f"{idx}:Alarms"])

        flow = await cooling.get_child([f"{idx}:Flow"])
        temp = await cooling.get_child([f"{idx}:OutletTemperature"])
        p101_run = await cooling.get_child([f"{idx}:P101", f"{idx}:Running"])
        p101_avail = await cooling.get_child([f"{idx}:P101", f"{idx}:Available"])
        p101_fail = await cooling.get_child([f"{idx}:P101", f"{idx}:StartFailed"])
        cool_unavail = await alarms.get_child([f"{idx}:CoolingUnavailable"])

        print("Cooling/Flow:", await flow.read_value(), "m3/h")
        print("Cooling/OutletTemperature:", await temp.read_value(), "degC")
        print("Cooling/P101/Running:", await p101_run.read_value())
        print("Cooling/P101/Available:", await p101_avail.read_value())
        print("Cooling/P101/StartFailed:", await p101_fail.read_value())
        print("Alarms/CoolingUnavailable:", await cool_unavail.read_value())


if __name__ == "__main__":
    asyncio.run(main())


import asyncio
from asyncua import Client

ENDPOINT = "opc.tcp://127.0.0.1:4840/aas/"
NAMESPACE_URI = "urn:hvdc:aas:lab"


async def main() -> None:
    client = Client(url=ENDPOINT)
    client.application_uri = "urn:hvdc:aas:lab:client"
    await client.set_security_string(
        "Basic256Sha256,SignAndEncrypt,"
        "opcua/certs/client_cert.der,"
        "opcua/certs/client_key.pem,"
        "opcua/certs/server_cert.der"
    )

    async with client:
        idx = await client.get_namespace_index(NAMESPACE_URI)
        station = await client.nodes.objects.get_child([f"{idx}:HVDC_Station"])
        flow = await station.get_child([f"{idx}:Cooling", f"{idx}:Flow"])
        temp = await station.get_child([f"{idx}:Cooling", f"{idx}:OutletTemperature"])
        print("Encrypted read -> Flow:", await flow.read_value(), "m3/h")
        print("Encrypted read -> OutletTemperature:", await temp.read_value(), "degC")


if __name__ == "__main__":
    asyncio.run(main())


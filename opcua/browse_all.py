import asyncio
from asyncua import Client, Node, ua

ENDPOINT = "opc.tcp://127.0.0.1:4840/aas/"
NAMESPACE_URI = "urn:hvdc:aas:lab"


async def print_tree(node: Node, prefix: str = "") -> None:
    for child in await node.get_children():
        bname = await child.read_browse_name()
        node_class = await child.read_node_class()
        path = f"{prefix}/{bname.Name}" if prefix else bname.Name
        if node_class == ua.NodeClass.Variable:
            val = await child.read_value()
            print(f"  {path:<42} = {val}")
        else:
            print(f"[{path}]")
            await print_tree(child, path)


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
        await print_tree(station)


if __name__ == "__main__":
    asyncio.run(main())


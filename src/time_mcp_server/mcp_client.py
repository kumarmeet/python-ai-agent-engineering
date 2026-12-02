from fastmcp import Client


async def connect():
    """connect to the mcp server"""
    client = Client("server.py")
    await client.__aenter__()
    print("connected to mcp server")
    return client


async def disconnect(client: Client):
    """close the mcp connection"""
    await client.__aexit__(
        None,
        None,
        None
    )


async def discover_tool(client: Client):
    """retrieve the tools from the mcp server"""
    tools = await client.list_tools()
    return tools


async def execute_tool(client: Client, tool_name: str, args=None):
    """execute a tool"""

    if args is None:
        args = {}

    return await client.call_tool(tool_name, args)

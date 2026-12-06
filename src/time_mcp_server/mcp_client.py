from pathlib import Path
from typing import List

from fastmcp import Client
from fastmcp.tools import Tool


SERVER_PATH = Path(__file__).resolve().parent / "server.py"


async def connect(server_path: Path = SERVER_PATH):
    """connect to the mcp server"""
    client = Client(server_path)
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


def build_tool_description(tools: List[Tool]):
    description = ""

    for tool in tools:
        description += f"""
        Tool:
        {tool.name}
        Description:
        {tool.description}
        """
    return description


async def execute_tool(client: Client, tool_name: str, args=None):
    """execute a tool"""

    if args is None:
        args = {}

    return await client.call_tool(tool_name, args)

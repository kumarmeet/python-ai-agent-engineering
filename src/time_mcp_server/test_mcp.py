import asyncio

from mcp_client import *


async def main():
    client = await connect()
    tools = await discover_tool(client)
    print()

    print("available tool")
    print("------------------")

    for tool in tools:
        print(tool.name, " -> ", tool.description)
        result = await execute_tool(client, "roll_dice")

        print("dice result", result.content[0].text)


asyncio.run(main())

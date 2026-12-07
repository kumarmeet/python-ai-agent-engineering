from fastmcp import Client

from advance_agent_planning.state import AgentState
from time_mcp_server.mcp_client import execute_tool


class Executor:
    def __init__(self):
        pass

    @staticmethod
    async def action(action, state: AgentState, client: Client):
        result = await execute_tool(client, action)

        if hasattr(result, "content"):
            if result.content:
                return result.content[0].text

        return str(result)

import asyncio
import os

from dotenv import load_dotenv
from openai import OpenAI

from mcp_client import (connect)
from time_mcp_server.mcp_client import discover_tool, disconnect
from time_mcp_server.planner import planner_of_ai


load_dotenv()

client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


async def main():
    client = await connect()
    tools = await discover_tool(client)

    user_request = input("User: ")

    llm_response = await planner_of_ai(user_request, tools, mcp_client=client)

    print()

    print("Ai Response: ", llm_response)

    await disconnect(client)


if __name__ == "__main__":
    print(f"Available CPU cores: {os.cpu_count()}")
    asyncio.run(main())

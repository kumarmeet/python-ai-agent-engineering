import asyncio
import json
import os
import textwrap

from dotenv import load_dotenv
from openai import OpenAI

from autonomous_ai_agent.exector import Executor
from autonomous_ai_agent.loop import run_agent_loop
from autonomous_ai_agent.planner import Planner
from autonomous_ai_agent.state import AgentState
from time_mcp_server.mcp_client import connect, disconnect, discover_tool


load_dotenv()

client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


def format_answer(state: AgentState):
    observations = (
        json.dumps(state.observations, indent=2) if state.observations else "None"
    )
    prompt = textwrap.dedent(f"""
        The user asked:
        {state.user_request}

        Observations from executed actions:
        {observations}

        Answer the user naturally and directly using ONLY the results above.
        Provide all exact values (such as time and generated password) clearly.
        If date and time appear, note the format in the result is DD-MM-YYYY.
        NEVER invent, guess, or fabricate any missing value (such as a date, time, or password) that is not present in the results above.
        Do not mention internal planning, state, observations, or tools.
    """).strip()

    response = client.chat.completions.create(
        model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        reasoning_effort="none",
        max_tokens=500,
        temperature=0.2,
        presence_penalty=0,
    )

    return response.choices[0].message.content.strip()


async def main():
    mcp_client = await connect()
    try:
        tools = await discover_tool(mcp_client)

        print()
        print("Available tools")
        print("*" * 20)

        for tool in tools:
            print(tool.name)

        user_input = input("\n User: ")

        state = await run_agent_loop(
            user_input, Planner, Executor, format_answer, tools, mcp_client
        )

        print("Final Answer: ", state.final_answer)
    finally:
        await disconnect(mcp_client)


if __name__ == "__main__":
    asyncio.run(main())

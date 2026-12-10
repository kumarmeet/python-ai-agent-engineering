import asyncio
import json
import os
import textwrap

from dotenv import load_dotenv
from openai import OpenAI

from advance_agent_planning.executor import Executor
from advance_agent_planning.loop import run_agent_loop
from advance_agent_planning.planner import Planner
from advance_agent_planning.state import AgentState
from memory_engineering.connection import create_connection
from memory_engineering.memory import create_db
from time_mcp_server.mcp_client import connect, disconnect, discover_tool


load_dotenv()

client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


def format_answer(state: AgentState):
    observations, tasks, actions, results, memories = (
        json.dumps(state.observations, indent=2) if state.observations else "None",
        json.dumps(state.tasks, indent=2) if state.tasks else "None",
        json.dumps(state.actions, indent=2) if state.actions else "None",
        json.dumps(state.results, indent=2) if state.results else "None",
        json.dumps(state.memories, indent=2) if state.memories else "None"
    )

    prompt = textwrap.dedent(
        f"""
        The user asked:
        {state.user_request}
        
        Relevant previous memories:
        {memories}
        
        TASKS:
        {tasks}
        
        ACTIONS:
        {actions}

        Observations from executed actions:
        {observations}
        
        INTERMEDIATE RESULTS:
        {results}

        Answer the user naturally and directly using ONLY the results above.
        Provide all exact values (such as time and generated password) clearly.
        NEVER invent, guess, or fabricate any missing value (such as a date, time, or password) that is not present in the results above.

        DO NOT MENTION:
        - planner.
        - agent loop.
        - mcp.
        - internal state.
        - tools.
        - internal reasoning.
        
        The answer prompt should tell the model:
        Use relevant previous memory when they help answer the user's question.
    """
    ).strip()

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
        create_db(create_connection)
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

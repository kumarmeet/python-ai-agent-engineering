import json
import os
import textwrap
from typing import List

from dotenv import load_dotenv
from fastmcp.tools import Tool
from openai import OpenAI

from autonomous_ai_agent.state import AgentState
from time_mcp_server.mcp_client import build_tool_description

load_dotenv()


client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


class Planner:
    def __init__(self):
        pass

    @staticmethod
    def planner(state: AgentState, tools: List[Tool]) -> str:
        remaining_tools = [tool for tool in tools if tool.name not in state.actions]
        if not remaining_tools:
            return "FINISH"

        tools_description = textwrap.dedent(build_tool_description(remaining_tools)).strip()
        completed = ", ".join(state.actions) if state.actions else "None"
        observations = (
            json.dumps(state.observations, indent=2) if state.observations else "None"
        )
        remaining_names = ", ".join(tool.name for tool in remaining_tools)

        prompt = textwrap.dedent(f"""
            You are an AI planner. Decide ONLY the next single action.

            USER REQUEST:
            {state.user_request}

            COMPLETED ACTIONS:
            {completed}

            PREVIOUS OBSERVATIONS:
            {observations}

            REMAINING UNUSED TOOLS:
            {tools_description}

            INSTRUCTIONS:
            - Compare every part of USER REQUEST against PREVIOUS OBSERVATIONS.
            - If the user asked for multiple things (for example, time AND password), you must call a separate tool for EACH missing part before returning FINISH.
            - If ANY part of USER REQUEST does not yet have a result in PREVIOUS OBSERVATIONS and matches one of [{remaining_names}], output that tool name.
            - Only output FINISH when ALL parts of USER REQUEST are already answered in PREVIOUS OBSERVATIONS.
            - Output ONLY one exact tool name from [{remaining_names}] or FINISH. No quotes, no punctuation, no explanation.

            NEXT ACTION:
        """).strip()

        response = client.chat.completions.create(
            model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
            messages=[
                {
                    "role": "system",
                    "content": "You are a strict multi-step action planner. Check every part of the user request and output only one tool name or FINISH.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            reasoning_effort="none",
            max_tokens=30,
            temperature=0,
            presence_penalty=0,
        )

        return response.choices[0].message.content.strip().strip("`\"'.,")

import json
import os
import textwrap
from typing import List

from dotenv import load_dotenv
from fastmcp.tools import Tool
from openai import OpenAI

from advance_agent_planning.state import AgentState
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
        if state.tasks and state.all_task_completed():
            return "FINISH"

        remaining_tools = [tool for tool in tools if tool.name not in state.actions]
        if not remaining_tools:
            return "FINISH"

        tools_description = textwrap.dedent(build_tool_description(remaining_tools)).strip()
        completed = ", ".join(state.actions) if state.actions else "None"
        observations = (
            json.dumps(state.observations, indent=2) if state.observations else "None"
        )
        tasks_json = json.dumps(state.tasks, indent=2) if state.tasks else "None"
        results_json = json.dumps(state.results, indent=2) if state.results else "None"
        memories_json = json.dumps(state.memories, indent=2) if state.memories else "None"

        prompt = textwrap.dedent(
            f"""
            You are an AI planner. Your job is to select the next PENDING task and the best tool to complete it.

            USER REQUEST:
            {state.user_request}
            
            RELEVANT PREVIOUS MEMORIES:
            {memories_json}

            TASKS:
            {tasks_json}

            COMPLETED ACTIONS:
            {completed}

            PREVIOUS OBSERVATIONS:
            {observations}

            INTERMEDIATE RESULTS:
            {results_json}

            AVAILABLE TOOLS:
            {tools_description}

            INSTRUCTIONS:
            - Select only ONE task whose status is "PENDING". Copy its exact "task" string.
            - Select the best available tool name for that task.
            - NEVER select a task whose status is "COMPLETED".
            - Use previous observations and relevant memories.
            - Use previous observations and results.
            - If an action failed, reconsider the plan.
            - If ALL tasks have status "COMPLETED", return only FINISH.
            - If the requestion can be answered directly using conversational memory, standard knowledge or if task list is empty/None, respond only with FINISH.
            - If a tool is required to complete a pending task, respond strictly in this format:
            TASK: <task description>
            TOOL: <exact tool name from Available Tools>
            - Never output "TOOL:none" or invent tool names. If no valid tool from available tools is needed, return FINISH.
            - Otherwise return exactly:
            TASK: <exact task string>
            TOOL: <exact tool name>
            - Do not explain anything.

            NEXT ACTION:
        """
        ).strip()

        response = client.chat.completions.create(
            model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
            messages=[
                {
                    "role": "system",
                    "content": "You are a strict multi-step task planner. Either output FINISH or output exactly two lines: TASK: <task> and TOOL: <tool>.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            reasoning_effort="none",
            max_tokens=100,
            temperature=0,
            presence_penalty=0,
        )

        result = response.choices[0].message.content.strip().strip("`\"'.,")

        print("AGENT PLANNER ->>>>", result)

        return result

from typing import Callable, List, Tuple

from fastmcp import Client
from fastmcp.tools import Tool

from advance_agent_planning.executor import Executor
from advance_agent_planning.memory_extractor import extract_memory
from advance_agent_planning.planner import Planner
from advance_agent_planning.state import AgentState
from advance_agent_planning.task_planner import decompose
from memory_engineering.connection import create_connection
from memory_engineering.memory import (
    add_semantic_memory,
    search_semantic_memories,
)


def parse_decision(action: str) -> Tuple[str | None, str | None]:
    task = None
    tool = None

    for line in action.splitlines():
        line = line.strip()

        if line.upper().startswith("TASK:"):
            task = line.split(":", 1)[1].strip().strip("`\"'")
        elif line.upper().startswith("TOOL:"):
            tool = line.split(":", 1)[1].strip().strip("`\"'.,")

    return task, tool


async def run_agent_loop(
    user_request,
    planner_func: type[Planner],
    exe_action: type[Executor],
    format_ans: Callable,
    tools: List[Tool],
    client: Client,
) -> AgentState:
    state = AgentState(user_request=user_request)

    memories = search_semantic_memories(create_connection, user_request, top_k=3)

    for memory in memories:
        state.add_memory(memory)

    valid_tool_names = {tool.name for tool in tools}

    planned_tasks = decompose(user_request)

    for task in planned_tasks:
        state.add_task(task)

    print("Task plan: ", state.tasks)

    while state.can_continue():
        action = planner_func.planner(state, tools)
        print("planner selected: ", action)

        if action.upper() == "FINISH":
            answer = format_ans(state)
            state.finish(answer)
            break

        task, tool = parse_decision(action)

        if not task or not tool:
            state.add_result("Invalid planner decision.")
            state.next_step()
            continue

        state.set_current_task(task)

        if tool not in valid_tool_names:
            observation = f"Invalid tool '{tool}'. Valid tools are: {sorted(valid_tool_names)}"
        else:
            observation = await exe_action.action(tool, state, client)

        state.add_action(tool)
        state.record_observation(tool, observation)
        state.add_result(observation)

        if not observation.lower().startswith("invalid"):
            state.complete_task(task)
        else:
            state.add_result("The previous action failed. The planner must reconsider.")

        state.next_step()

    if not state.is_finished:
        answer = format_ans(state)
        state.finish(answer)

    extracted_memories = extract_memory(state.user_request, state.final_answer)
    if extracted_memories:
        for memory in extracted_memories:
            add_semantic_memory(create_connection, memory)

    print("final state -> ", state.to_dict())
    return state

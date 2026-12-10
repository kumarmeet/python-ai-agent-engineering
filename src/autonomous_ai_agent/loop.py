from typing import Callable, List

from fastmcp import Client
from fastmcp.tools import Tool

from autonomous_ai_agent.exector import Executor
from autonomous_ai_agent.planner import Planner
from autonomous_ai_agent.state import AgentState


async def run_agent_loop(
    user_request,
    planner_func: type[Planner],
    exe_action: type[Executor],
    format_ans: Callable,
    tools: List[Tool],
    client: Client,
) -> AgentState:
    state = AgentState(user_request=user_request)
    valid_tool_names = {tool.name for tool in tools}

    while state.can_continue():
        action = planner_func.planner(state, tools)
        print("planner selected: ", action)

        if action.upper() == "FINISH":
            answer = format_ans(state)
            state.finish(answer)
            break

        if action not in valid_tool_names:
            observation = f"Invalid action '{action}'. Valid tools are: {sorted(valid_tool_names)}"
        else:
            observation = await exe_action.action(action, state, client)

        state.add_action(action)
        state.record_observation(action, observation)
        state.next_step()

    if not state.is_finished:
        answer = format_ans(state)
        state.finish(answer)

    print("final state -> ", state.to_dict())
    return state

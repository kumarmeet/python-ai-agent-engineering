# `run_agent_loop` Execution Walkthrough

Reference documentation for [`run_agent_loop`](loop.py#L11-L45) in [`src/autonomous_ai_agent/loop.py`](loop.py).

---

## Flow Overview

```text
user_request
     │
     ▼
AgentState(user_request) + valid_tool_names
     │
     ▼
while state.can_continue():   (not is_finished and current_step < max_steps)
     │
     ├─► action = Planner.planner(state, tools)
     │
     ├─► if action.upper() == "FINISH":
     │       answer = format_ans(state)
     │       state.finish(answer)
     │       break
     │
     ├─► validate action in valid_tool_names
     │       ├─ valid   -> observation = await Executor.action(action, state, client)
     │       └─ invalid -> observation = error message string
     │
     └─► state.add_action(action)
         state.record_observation(action, observation)
         state.next_step()
     │
     ▼ (loop exited)
if not state.is_finished:      (max_steps fallback)
    answer = format_ans(state)
    state.finish(answer)
     │
     ▼
print("final state -> ", state.to_dict())
return state
```

---

## Line-by-Line Breakdown

### 1. Function Signature (Lines 11–18)

```python
async def run_agent_loop(
    user_request,
    planner_func: type[Planner],
    exe_action: type[Executor],
    format_ans: Callable,
    tools: List[Tool],
    client: Client,
) -> AgentState:
```

- **`async def`**: Declares an asynchronous coroutine because executing MCP tools (`exe_action.action(...)`) uses `await` to communicate with the MCP server.
- **`user_request`**: The string typed by the user (e.g., `"get current time and generate password"`).
- **`planner_func: type[Planner]`**: Expects the [`Planner`](planner.py#L22) class itself (not an instance), so `planner_func.planner(...)` invokes its `@staticmethod`.
- **`exe_action: type[Executor]`**: Expects the [`Executor`](exector.py#L7) class itself, so `exe_action.action(...)` invokes its async `@staticmethod`.
- **`format_ans: Callable`**: A function ([`format_answer`](main.py#L24-L56)) that turns the accumulated `state` into the final natural-language answer.
- **`tools: List[Tool]`**: List of MCP `Tool` objects discovered from the server.
- **`client: Client`**: Active FastMCP client connected to [`src/time_mcp_server/server.py`](../time_mcp_server/server.py).
- **`-> AgentState`**: Returns the completed [`AgentState`](state.py#L16) object.

---

### 2. Initialization (Lines 19–20)

```python
    state = AgentState(user_request=user_request)
    valid_tool_names = {tool.name for tool in tools}
```

- **Line 19**: Creates a fresh [`AgentState`](state.py#L17-L24) with:
  - `user_request`: the input string
  - `max_steps = 5`, `current_step = 0`
  - `actions = []`, `observations = []`
  - `is_finished = False`, `final_answer = ""`
- **Line 20**: Builds a `set` of valid tool names (e.g., `{"current_time", "generate_password", "roll_dice"}`) using a set comprehension for fast `O(1)` membership checks later.

---

### 3. The Agent Decision–Execution Loop (Lines 22–38)

```python
    while state.can_continue():
```

- **Line 22**: Calls [`state.can_continue()`](state.py#L42-L43), which returns `not self.is_finished and self.current_step < self.max_steps`. The loop runs while the agent is not finished **and** has not reached `max_steps` (`5`).

#### Step A: Plan the next action (Lines 23–24)

```python
        action = planner_func.planner(state, tools)
        print("planner selected: ", action)
```

- **Line 23**: Calls [`Planner.planner(state, tools)`](planner.py#L27-L82). It passes the user request, completed actions, previous observations, and remaining unused tools to the LLM, returning either a tool name string or `"FINISH"`.
- **Line 24**: Logs the selected action to the console.

#### Step B: Check if the planner is done (Lines 26–29)

```python
        if action.upper() == "FINISH":
            answer = format_ans(state)
            state.finish(answer)
            break
```

- **Line 26**: Normalizes `action` to uppercase so `"finish"`, `"Finish"`, and `"FINISH"` all trigger completion.
- **Line 27**: Calls [`format_answer(state)`](main.py#L24-L56), which passes `state.user_request` and `state.observations` to the LLM to synthesize the final answer.
- **Line 28**: Calls [`state.finish(answer)`](state.py#L45-L47), setting `state.final_answer = answer` and `state.is_finished = True`.
- **Line 29**: Exits the `while` loop immediately (skipping lines 31–38 on this final iteration).

#### Step C: Validate and execute the tool (Lines 31–34)

```python
        if action not in valid_tool_names:
            observation = f"Invalid action '{action}'. Valid tools are: {sorted(valid_tool_names)}"
        else:
            observation = await exe_action.action(action, state, client)
```

- **Lines 31–32**: Guardrail in case the LLM outputs a non-existent tool name. Instead of crashing on the MCP server call, it records an error string as `observation` so the planner can recover on the next step.
- **Lines 33–34**: If `action` is valid, awaits [`Executor.action(action, state, client)`](exector.py#L12-L19), which calls the tool over MCP via [`execute_tool`](../time_mcp_server/mcp_client.py#L47-L53) and extracts the text output into `observation`.

#### Step D: Update state for the next iteration (Lines 36–38)

```python
        state.add_action(action)
        state.record_observation(action, observation)
        state.next_step()
```

- **Line 36**: Appends `action` to `state.actions` (e.g., `["generate_password"]`).
- **Line 37**: Calls [`state.record_observation(action, observation)`](state.py#L34-L37), appending `{"step": self.current_step, "action": action, "observation": observation}` to `state.observations`.
- **Line 38**: Increments `state.current_step` by `1` via [`state.next_step()`](state.py#L39-L40), then returns to line 22 (`while state.can_continue():`).

---

### 4. Fallback When `max_steps` Is Reached (Lines 40–42)

```python
    if not state.is_finished:
        answer = format_ans(state)
        state.finish(answer)
```

- **Line 40**: Executes only if the `while` loop terminated because `current_step == max_steps` (`5`) without the planner ever returning `"FINISH"`.
- **Lines 41–42**: Formats a final answer from whatever observations were collected and sets `state.is_finished = True`, ensuring `state.final_answer` is never left blank.

---

### 5. Print Final State & Return (Lines 44–45)

```python
    print("final state -> ", state.to_dict())
    return state
```

- **Line 44**: Prints a shallow copy of all attributes of `state` (`vars(self).copy()` via [`to_dict()`](state.py#L50-L51)), now including `is_finished=True` and the populated `final_answer`.
- **Line 45**: Returns `state` to [`main()`](main.py#L73-L77), which prints `state.final_answer`.

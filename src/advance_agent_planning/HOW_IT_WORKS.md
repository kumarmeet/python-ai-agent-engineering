# How `advance_agent_planning` Works

This guide explains how the files in [`src/advance_agent_planning/`](.) work together in plain, easy-to-understand language.

---

## 1. The Simple Mental Model (Team Analogy)

Think of this agent like a small team handling your request:

| File | Team Role | What It Does in Plain English |
| --- | --- | --- |
| [`main.py`](main.py) | **Front Desk & Final Reporter** | Connects to the MCP tool server, takes your question, starts the loop, and writes the final human-friendly reply. |
| [`task_planner.py`](task_planner.py) | **Project Manager** | Breaks one big request (e.g., *"generate password and give me current time"*) into small individual tasks. |
| [`state.py`](state.py) | **Shared Notebook (`AgentState`)** | Keeps track of everything: your request, the task checklist (`PENDING` / `COMPLETED`), actions taken, tool outputs, and the final answer. |
| [`planner.py`](planner.py) | **Decision Maker (`Planner`)** | Looks at the Shared Notebook and picks **one** `PENDING` task + **which tool** should handle it (or says `FINISH` when all tasks are done). |
| [`executor.py`](executor.py) | **Worker (`Executor`)** | Actually runs the selected tool on the MCP server and brings back the result. |
| [`loop.py`](loop.py) | **Coordinator (`run_agent_loop`)** | Connects everyone together in a `while` loop until all tasks are finished or `max_steps` is reached. |

---

## 2. End-to-End Flow Chart

```mermaid
flowchart TD
    A["Start: main.py connects to MCP server"] --> B["Discover available tools<br/>(current_time, generate_password, roll_dice)"]
    B --> C["Get user_request from user"]
    C --> D["loop.py creates AgentState notebook"]
    D --> E["task_planner.decompose splits request into tasks"]
    E --> F["Add each task to state.tasks as PENDING"]
    F --> G{"state.can_continue?<br/>(not finished & step < max_steps)"}

    G -- No --> M{"state.is_finished?"}
    G -- Yes --> H["Planner.planner reads state & remaining tools"]
    H --> I{"Decision == FINISH?"}

    I -- Yes --> J["format_answer writes Final Answer"]
    J --> K["state.finish(answer) -> is_finished = True"]
    K --> M

    I -- No --> L["parse_decision extracts (task, tool)"]
    L --> L1{"Valid task & tool format?"}
    L1 -- No --> L2["Record 'Invalid planner decision.' & next_step()"]
    L2 --> G

    L1 -- Yes --> N{"tool in valid_tool_names?"}
    N -- No --> O["Record Invalid tool message"]
    N -- Yes --> P["Executor.action runs tool via MCP Client"]
    P --> Q["Save tool, observation, and result to state"]
    O --> Q

    Q --> R{"Did tool succeed?"}
    R -- Yes --> S["Mark task as COMPLETED in state.tasks"]
    R -- No --> T["Record failure message so Planner reconsiders"]
    S --> U["state.next_step() (step + 1)"]
    T --> U
    U --> G

    M -- No --> N1["Fallback: format_answer & state.finish()"]
    N1 --> Z["Print final state & return to main.py"]
    M -- Yes --> Z["Print final state & return to main.py"]
    Z --> Z1["main.py prints Final Answer & disconnects MCP"]
```

---

## 3. How the Pieces Interact (Sequence Diagram)

```mermaid
sequenceDiagram
    actor User
    participant Main as main.py
    participant MCP as MCP Server (server.py)
    participant Loop as loop.py
    participant Decomp as task_planner.py
    participant State as state.py (AgentState)
    participant Plan as planner.py (Planner)
    participant Exec as executor.py (Executor)

    User->>Main: "generate password and give me current time"
    Main->>MCP: connect() & discover_tools()
    MCP-->>Main: [current_time, generate_password, roll_dice]
    Main->>Loop: run_agent_loop(...)

    Loop->>State: Create AgentState(user_request)
    Loop->>Decomp: decompose(user_request)
    Decomp-->>Loop: ["1. Generate a random password.", "2. Display the current time."]
    Loop->>State: add_task() for each task (status = PENDING)

    loop while state.can_continue()
        Loop->>Plan: planner(state, tools)
        Plan-->>Loop: "TASK: ... \nTOOL: ..." or "FINISH"

        alt Decision is FINISH
            Loop->>Main: format_answer(state)
            Main-->>Loop: Final natural-language answer
            Loop->>State: finish(answer)
        else Decision has TASK & TOOL
            Loop->>Loop: parse_decision() -> (task, tool)
            Loop->>Exec: action(tool, state, mcp_client)
            Exec->>MCP: call_tool(tool)
            MCP-->>Exec: tool result text
            Exec-->>Loop: observation
            Loop->>State: add_action(tool), record_observation(), add_result()
            Loop->>State: complete_task(task) & next_step()
        end
    end

    Loop-->>Main: return state
    Main->>User: Print Final Answer
    Main->>MCP: disconnect()
```

---

## 4. Step-by-Step Walkthrough with a Real Example

Suppose you type:
**`"generate password and give me current time"`**

### Step 1: Startup ([`main.py`](main.py))
1. `connect()` starts [`src/time_mcp_server/server.py`](../time_mcp_server/server.py) and connects over `stdio`.
2. `discover_tool()` fetches the available tools:
   - `current_time`
   - `generate_password`
   - `roll_dice`
3. You enter your prompt, and `main()` calls `run_agent_loop(...)`.

### Step 2: Task Decomposition ([`task_planner.py`](task_planner.py) + [`state.py`](state.py))
`run_agent_loop` calls [`decompose(user_request)`](task_planner.py#L17-L62). The LLM splits your sentence into two clear tasks, and `state.add_task(...)` stores them:

```python
state.tasks = [
    {"task": "1. Generate a random password.", "status": "PENDING"},
    {"task": "2. Display the current time.", "status": "PENDING"},
]
```

### Step 3: Loop Iteration 1 (`current_step = 0`)
1. [`Planner.planner`](planner.py#L27-L97) checks `state.tasks` and `remaining_tools`, then picks the first pending task and its matching tool:
   ```text
   TASK: 1. Generate a random password.
   TOOL: generate_password
   ```
2. [`parse_decision`](loop.py#L12-L24) splits those two lines into:
   - `task = "1. Generate a random password."`
   - `tool = "generate_password"`
3. [`loop.py`](loop.py#L62-L65) checks that `"generate_password"` is in `valid_tool_names`, then calls [`Executor.action`](executor.py#L12-L19).
4. The MCP server runs `generate_password()` and returns, for example, `wU`}ment?c>p`.
5. `state` is updated:
   - `state.actions` -> `["generate_password"]`
   - `state.observations` -> `[{"step": 0, "action": "generate_password", "observation": "wU`}ment?c>p"}]`
   - `state.results` -> `["wU`}ment?c>p"]`
   - `state.tasks[0]["status"]` -> `"COMPLETED"`
   - `state.current_step` -> `1`

### Step 4: Loop Iteration 2 (`current_step = 1`)
1. [`Planner.planner`](planner.py#L27-L97) sees task 1 is `"COMPLETED"` and `generate_password` was already used. It picks the remaining `"PENDING"` task:
   ```text
   TASK: 2. Display the current time.
   TOOL: current_time
   ```
2. `Executor.action("current_time", ...)` runs on the MCP server and returns `"08-12-2026 12:20:20 AM"`.
3. `state` updates again: task 2 becomes `"COMPLETED"`, and `state.current_step` becomes `2`.

### Step 5: Loop Iteration 3 (`current_step = 2`) & Finishing
1. [`Planner.planner`](planner.py#L27-L30) checks `state.all_task_completed()` -> `True` -> immediately returns `"FINISH"`.
2. [`loop.py`](loop.py#L49-L52) sees `"FINISH"`, calls [`format_answer(state)`](main.py#L24-L77) to write a clean response using only the real recorded results, saves it with `state.finish(answer)`, and breaks out of the loop.
3. [`main.py`](main.py#L96-L98) prints `Final Answer:` and cleanly closes the MCP connection in the `finally:` block.

---

## 5. Key Rules That Keep Everything Working

1. **Always execute `tool`, not `action`**: `Planner` returns two lines (`TASK:` and `TOOL:`), so [`parse_decision`](loop.py#L12-L24) separates them before [`Executor`](executor.py#L12-L19) runs the tool.
2. **Track both `tasks` and `actions`**: Marking a task `"COMPLETED"` stops the planner from repeating the same task, and tracking `actions` stops it from reusing the same tool needlessly.
3. **Never let `format_answer` guess**: By passing the exact `observations` and `results` and forbidding fabrication, the final reply always uses real tool outputs instead of made-up values.
4. **Safety limit (`max_steps = 5`)**: Even if the LLM gets stuck, `state.can_continue()` stops the loop after 5 steps and the fallback block still builds a final answer.

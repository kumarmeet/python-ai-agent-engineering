import os
from typing import Any, Dict, List, Callable

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


class AgentState:
    def __init__(self, user_request: str, max_steps: int = 5) -> None:
        self.user_request = user_request
        self.max_steps = max_steps
        self.current_step = 0
        self.actions: List[str] = []
        self.observations: List[Dict[str, Any]] = []
        self.is_finished = False
        self.final_answer = ""
        self.tasks: List[str | Dict[str, Any]] = []
        self.current_tasks: str | None = None
        self.results: List[str] = []

    @staticmethod
    def __build_observation(step: int, action: str, observation: str) -> Dict[str, Any]:
        # Pure function: uses no instance data, so it can be static.
        return {"step": step, "action": action, "observation": observation}

    def add_action(self, action: str) -> None:
        self.actions.append(action)

    def record_observation(self, action: str, observation: str) -> None:
        self.observations.append(
            AgentState.__build_observation(self.current_step, action, observation)
        )

    def next_step(self) -> None:
        self.current_step += 1

    def can_continue(self) -> bool:
        return not self.is_finished and self.current_step < self.max_steps

    def finish(self, answer: str) -> None:
        self.final_answer = answer
        self.is_finished = True

    def set_current_task(self, task):
        self.current_tasks = task

    def to_dict(self) -> Dict[str, Any]:
        return vars(self).copy()

    def add_result(self, result: str) -> None:
        self.results.append(result)

    def add_task(self, task: str) -> None:
        self.tasks.append({"task": task, "status": "PENDING"})

    def complete_task(self, task: str) -> None:
        normalized = task.strip().strip("\"'")
        for item in self.tasks:
            if item["task"].strip() == normalized:
                item["status"] = "COMPLETED"
                return

    def all_task_completed(self) -> bool:
        return all(task["status"] == "COMPLETED" for task in self.tasks)

    def get_pending_tasks(self):
        # return [task for task in self.tasks if task["status"] == "PENDING"]
        task_filter: Callable[[Dict[str, Any]], bool] = (
            lambda task: task["status"] == "PENDING"
        )
        return list(filter(task_filter, self.tasks))


## testing object
if __name__ == "__main__":
    state = AgentState("What is 2 + 2?")

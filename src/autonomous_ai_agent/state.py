import os
from typing import Any, Dict, List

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


    def to_dict(self) -> Dict[str, Any]:
        return vars(self).copy()


## testing object
if __name__ == "__main__":
    state = AgentState("What is 2 + 2?", max_steps=3)
    # while state.can_continue():
    state.add_action("calculate")
    state.record_observation("calculate", "4")
    state.next_step()
    state.finish("4")

    # while state.can_continue():
    state.add_action("calculate22")
    state.record_observation("calculate", "4")
    state.next_step()
    state.finish("4")

    print(state.to_dict())

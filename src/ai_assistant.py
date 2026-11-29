import json
import os
from typing import Dict


class AIAssistant:
    def __init__(self, system_prompt):
        self.store_context = [
            {
                "role": "system",
                "content": f"{AIAssistant.get_sys_prompt(system_prompt, "you are a helpful ai assistant")}"
                           f"Give response only 50 words."
                           f"Be specific and easy to understand response."
                           f"If things are going beyond your system prompt, then tell user you don't know",
            },
        ]

    @staticmethod
    def system_prompt() -> Dict[str, str]:
        return {
            "1": "You are a teacher",
            "2": "You are a python advance developer",
            "3": "You are a power lifting coach",
            "4": "Exit"
        }

    @staticmethod
    def menu():
        print("Choose your assistant\n")

        for role, prompt in AIAssistant.system_prompt().items():
            print(f"{role} -> {prompt}")

    @staticmethod
    def get_sys_prompt(key, default):
        return AIAssistant.system_prompt().get(key, default)

    @staticmethod
    def write_to_file(file_name, content):
        try:
            with open(file_name, "a", encoding="utf-8") as file:
                file.write(json.dumps(content) + "\n")

        except OSError as error:
            print(f"File error: {error}")

    def conversation_loop(self, store_context, client):
        while True:
            user_input = input("Please enter your command. Enter 4 to exit: ")

            if user_input.lower() == "4":
                break

            self.store_context.append({
                "role": "user",
                "content": user_input
            })

            response = client.chat.completions.create(
                max_tokens=1000,
                model=os.getenv("AI_MODEL_NAME"),
                messages=store_context
            )

            assistant_reply = response.choices[0].message.content

            store_context.append({
                "role": "assistant",
                "content": assistant_reply
            })

            print("\nAssistant:", assistant_reply)

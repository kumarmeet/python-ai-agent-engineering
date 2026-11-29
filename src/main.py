import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from tools import Tools

load_dotenv()

envs = {
    "key": os.getenv("GROQ_API_KEY"),
    "base_url": os.getenv("OPENAI_URL"),
    "model_name": os.getenv("AI_MODEL_NAME"),
}

system_prompt_roles = {
    "1": "You are a teacher",
    "2": "You are a python advance developer",
    "3": "You are a power lifting coach",
    "4": "Exit"
}

client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=os.getenv("OPENAI_URL"))


def write_to_file(file_name, content):
    try:
        with open(file_name, "a", encoding="utf-8") as file:
            file.write(json.dumps(content) + "\n")

    except FileNotFoundError as error:
        print(f"File error: {error}")


if __name__ == "__main__":

    print("Choose your assistant\n")

    for role, prompt in system_prompt_roles.items():
        print(f"{role} -> {prompt}")

    system_prompt = input("\nEnter your role of the assistant choice: ")

    if system_prompt.lower() == "4":
        sys.exit(0)

    store_context = [
        {
            "role": "system",
            "content": f"{system_prompt_roles.get(system_prompt, "you are a helpful ai assistant")}\n"
                       f"Give response only 50 words.\n"
                       f"Be specific and easy to understand response.\n"
                       f"If things are going beyond your system prompt, then tell user you don't know\n",
        },
    ]

    while True:
        user_input = input("Please enter your command. Enter 4 to exit: ")

        tool_result = Tools.tool_execute(user_input)

        if tool_result:
            print(tool_result)
            continue

        if user_input.lower() == "4":
            break

        text = user_input.lower()
        file_name = None
        file_content = None

        if "summarize" in text and ".txt" in text:
            content, file_ext, _ = text.partition(".txt")
            content = content.split()
            file_name = content[len(content) - 1] + file_ext
            print("file name -> ", file_name)
            file_content = Tools.read_from_file(f"../data/{file_name}")

        store_context.append(
            {
                "role": "user",
                "content": file_content or user_input.lower()
            }
        )

        response = client.chat.completions.create(
            max_tokens=1000,
            model=os.getenv("AI_MODEL_NAME"),
            messages=store_context
        )

        assistant_reply = response.choices[0].message.content

        store_context.append(
            {
                "role": "assistant",
                "content": assistant_reply
            }
        )

        print("\nAssistant:", assistant_reply)

    print(json.dumps(store_context, indent=4))
    # print(response.model_dump_json(indent=4))

    # write_to_file("assistant.json", store_context)

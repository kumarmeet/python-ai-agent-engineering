import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from planner_ai import choose_tool
from rag import retrieve
from tools import Tools

load_dotenv()

system_prompt_roles = {
    "1": "You are a teacher",
    "2": "You are a python advance developer",
    "3": "You are a power lifting coach",
    "4": "Exit",
}

MAX_HISTORY = 10  # last N user/assistant messages kept (system prompt always kept)

# client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=os.getenv("OPENAI_URL"))
client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


def write_to_file(file_name, content):
    try:
        with open(file_name, "a", encoding="utf-8") as file:
            file.write(json.dumps(content) + "\n")
    except OSError as error:
        print(f"File error: {error}")


if __name__ == "__main__":

    print("Choose your assistant\n")

    for role, prompt in system_prompt_roles.items():
        print(f"{role} -> {prompt}")

    choice = input("\nEnter your role of the assistant choice: ").strip()

    if choice == "4":
        sys.exit(0)

    role_prompt = system_prompt_roles.get(choice, "You are a helpful AI assistant")

    system_message = {
        "role": "system",
        "content": (
            f"{role_prompt}\n"
            "Give response only 50 words.\n"
            "Be specific and easy to understand.\n"
            "If a TOOL RESULT is provided, it is correct and safe to share. "
            "Always include it exactly as given in your answer.\n"
            "For other questions outside your role, say you don't know.\n"
        ),
    }

    store_context = [system_message]

    while True:
        user_input = input("Please enter your command. Enter 4 to exit: ").strip()

        # if not user_input:
        #     continue
        #
        if user_input == "4":
            break
        #
        # tool_result = Tools.tool_execute(user_input)
        # if tool_result:
        #     print(tool_result)
        #     continue

        tool = choose_tool(user_input)
        tool_ans = None

        if tool == "get_current_time":
            tool_ans = Tools.get_current_time()
        elif tool == "generate_password":
            tool_ans = Tools.generate_password()
        elif tool == "roll_dice":
            tool_ans = Tools.roll_dice()


        tool_prompt = f"""
        The user asked: {user_input}
        The tool returned: {tool_ans}
        Ans the user naturally
        """

        print(tool_prompt)

        score, document_name, context = retrieve(user_input)

        if tool_ans:
            message_content = (
                f"User question: {user_input}\n"
                f"TOOL RESULT: {tool_ans}\n"
                "Reply to the user and include the TOOL RESULT exactly."
            )
        else:
            message_content = (
                f"User question: {user_input}\n"
                f"Context:\n{context}\n"
                "Answer using the context if relevant. Don't invent information."
            )

        store_context.append({"role": "user", "content": message_content})

        # keep system prompt + recent history so requests stay fast
        store_context = [system_message] + store_context[1:][-MAX_HISTORY:]

        try:
            response = client.chat.completions.create(
                model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
                messages=store_context,
                reasoning_effort="none",
                max_tokens=500,
                temperature=0.7,
                top_p=0.8,
                presence_penalty=1.5,  # Qwen's recommendation to reduce repetition
            )
        except Exception as error:
            print(f"\nRequest failed: {error}")
            store_context.pop()  # drop the unanswered user message
            continue

        assistant_reply = response.choices[0].message.content or ""

        if not assistant_reply.strip():
            print("\nAssistant: (empty reply, the model ran out of tokens while thinking)")
            store_context.pop()
            continue

        store_context.append({"role": "assistant", "content": assistant_reply})

        print("\nAssistant:", assistant_reply)

    print(json.dumps(store_context, indent=4))
    # write_to_file("assistant.json", store_context)

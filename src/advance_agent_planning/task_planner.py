import os

from dotenv import load_dotenv
from openai import OpenAI

# import re

load_dotenv()


client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


def decompose(user_request: str):
    prompt = f"""
        You are an AI task planner. Break the user's request into smaller tasks.
        
        RULES:
        1. Create only the tasks necessary to complete the request.
        2. Put the tasks in the current execution orders.
        3. Each task should be a short action.
        4. Return one task per line.
        5. Do not put numbering beginning on the tasks.
        6. Do not explain anything.
        
        USER REQUEST:
        {user_request} 
        
        CRITICAL RULE:
        Return NO tasks (or "NONE") if the user request belongs to any of the following categories:
        1. Greetings or casual conversation (e.g., "hi", "hello", "how are you?")
        2. Introductions or personal details (e.g., "my name is meet", "I live in Madhya Pradesh")
        3. Memory questions about past interactions (e.g., "what is my name?", "what did we discuss earlier?")
        4. General knowledge/Q&A questions that can be answered directly without tools (e.g., "what is machine learning?", "explain gravity")
    """

    response = client.chat.completions.create(
        model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
        messages=[
            {
                "role": "system",
                "content": "You are an AI task planner.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        reasoning_effort="none",
        max_tokens=150,
        temperature=0,
        presence_penalty=0,
    )

    result = response.choices[0].message.content.strip()

    tasks = []

    for line in result.splitlines():
        line = line.strip()

        if line:
            # modified_line = re.sub(r"[0-9.]", "", "".join(line)).strip()
            tasks.append(line)

    return tasks


## test
if __name__ == "__main__":
    tasks = decompose(
        "Generate the password and show me the current time. Along with explain python and python history"
    )

    print(tasks)

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


def choose_tool(user_request):
    planner_prompt = f"""
    You are an Ai planner.
    1. Tool Name: "get_current_time" -> use when the user asks for current time.
    2. Tool Name: "roll_dice" -> use when user asks for dice roll and anything related to roll surrounding with dice.
    3. Tool Name: "generate_password" -> use when user asks for generate password.
    
    if no tool has above in the point 1,2,3 then, return -> "None". 
    Other wise return only the tool name.
    
    USER REQUEST: {user_request}
    """

    messages = [
        {"role": "system", "content": "You are an AI planner"},
        {"role": "user", "content": planner_prompt}
    ]

    response = client.chat.completions.create(
        model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
        messages=messages,
        reasoning_effort="none",
        max_tokens=500,
        temperature=0.7,
        top_p=0.8,
        presence_penalty=1.5,
    )

    return response.choices[0].message.content.strip()


# print(choose_tool("dice roll"))
# print(choose_tool("generate password"))
# print(choose_tool("current time"))
# print(choose_tool("what time it is?"))
# print(choose_tool("explain python"))
# print(choose_tool("read pdf"))

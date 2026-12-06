import os
from typing import List

from dotenv import load_dotenv
from fastmcp import Client
from fastmcp.tools import Tool
from openai import OpenAI

from time_mcp_server.mcp_client import build_tool_description, execute_tool

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


def generate_response(user_input: str, tool_result: str):
    prompt = f"""
        The user asked: {user_input}.
        The tool returned: {tool_result}
        
        You have to answer what you get in naturally, and don't suggest by yourself anything. 
        If date and time appears, then it is DD-MM-YYYY format.
    """

    print(prompt)

    response = client.chat.completions.create(
        model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
        messages=[
            {"role": "user",
             "content": prompt
             }
        ],
        reasoning_effort="none",
        max_tokens=500,
        temperature=0.7,
        top_p=0.8,
        presence_penalty=1.5,
    )

    return response.choices[0].message.content


async def planner_of_ai(user_input: str, tools: List[Tool], *, mcp_client: Client):
    tools_description = build_tool_description(tools)

    prompt = f"""
        You are an AI planner.
        Available tools:
        {tools_description}
        
        Instructions:
        1. Select the best tool.
        2. Reply only with the tool name.
        3. Do not explain.
        
        User Request:
        {user_input}
    """

    response = client.chat.completions.create(
        model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
        messages=[
            {"role": "user",
             "content": prompt
             }
        ],
        reasoning_effort="none",
        max_tokens=500,
        temperature=0.7,
        top_p=0.8,
        presence_penalty=1.5,
    )


    tool_name = response.choices[0].message.content

    tool_result = await execute_tool(client=mcp_client, tool_name=tool_name.strip())

    text = tool_result.content[0].text

    result = generate_response(user_input, text)

    return result

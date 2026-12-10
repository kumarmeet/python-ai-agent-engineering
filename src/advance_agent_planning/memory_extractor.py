import json
import os
import textwrap
from typing import List

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


def extract_memory(user_message: str, assistant_message: str) -> List[str]:
    """Extract durable, reusable facts/preferences from a conversation turn."""
    prompt = textwrap.dedent(
        f"""
        You are a memory extraction system. Analyze the conversation turn below and extract ONLY important, long-term facts worth remembering about the user or ongoing context.

        USER MESSAGE:
        {user_message}

        ASSISTANT MESSAGE:
        {assistant_message}

        RULES:
        1. Extract durable facts such as user's name, role, skills, preferences, goals, projects, or recurring constraints.
        2. IGNORE temporary/one-off values such as current time, random passwords, dice rolls, greetings, or generic small talk.
        3. Keep each memory short, self-contained, and factual (e.g., "User's name is Meet", "User primarily works with Python and Go").
        4. Do NOT invent or assume anything not explicitly stated.
        5. Return ONLY a valid JSON array of strings. If nothing is worth remembering, return [].
        
        USEFUL INFORMATION INCLUDES:
        1. Preferences
        2. Goals
        3. Science
        4. Important user facts
        5. Skills
        6. Software Engineering
        
        MEMORIES:
        """
    ).strip()

    response = client.chat.completions.create(
        model=os.getenv("OLLAMA_LLM_MODEL_NAME"),
        messages=[
            {
                "role": "system",
                "content": "You extract concise long-term memories and return only a JSON array of strings.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        reasoning_effort="none",
        max_tokens=200,
        temperature=0,
        presence_penalty=0,
    )

    raw = response.choices[0].message.content.strip()

    # Strip markdown code fences if the model wraps the JSON output
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    try:
        memories = json.loads(raw)
        if isinstance(memories, list):
            return [str(m).strip() for m in memories if str(m).strip()]
    except json.JSONDecodeError:
        pass

    return []

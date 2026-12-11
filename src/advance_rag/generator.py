import os
from typing import List, Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OLLAMA_BASE_URL"),
    api_key=os.getenv("OLLAMA_KEY")
)


def generate_answer(query: str, results: List[Any]):
    context = "\n\n".join(result["text"] for result in results)

    prompt = f"""
        Answer the user's question using only the provided context.
        
        Context:
        {context}
        
        Question:
        {query}
        
        Rules:
        1. Use only the provided context.
        2. Do not invent information.
        3. If the answer is not present, say the information is not available.
        4. Give a clean and concise answer.
    """

    response = client.chat.completions.create(
        messages=[{
            "role": "user",
            "content": prompt
        }],
        reasoning_effort="none",
        max_tokens=1000,
        temperature=0,
        presence_penalty=0,
    )

    return response.choices[0].message.content.strip()

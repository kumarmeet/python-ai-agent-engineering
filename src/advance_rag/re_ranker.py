import os
from typing import List, Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OLLAMA_BASE_URL"),
    api_key=os.getenv("OLLAMA_KEY")
)


def rerank(query: str, candidates: List[Any], top_k=3):
    scored = []

    for candidate in candidates:
        prompt = f"""
            You are a document relevance evaluator.
            
            User Query:
            {query}
            
            Document:
            {candidate["text"]}
            
            Give a relevance score from 1 to 100.
            When you find 100 directly answer the query and 0 means completely irrelevant.
            You have only return number.
        """

        response = client.chat.completions.create(
            messages=[{
                "role": "user",
                "content": prompt
            }],
            reasoning_effort="none",
            max_tokens=30,
            temperature=0,
            presence_penalty=0,
        )

        score_text = response.choices[0].message.content.strip()

        try:
            score = float(score_text)
        except ValueError:
            score = 0


        scored.append(
            {
                **candidate,
                "rerank_score": score

            }
        )

    
    scored.sort(key=lambda item: item["rerank_score"], reverse=True)

    return scored[:top_k]

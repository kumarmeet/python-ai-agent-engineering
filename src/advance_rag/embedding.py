import os
from typing import List, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OLLAMA_BASE_URL"),
    api_key=os.getenv("OLLAMA_KEY")
)


def create_embedding(text: str):
    response = client.embeddings.create(
        model=os.getenv("OLLAMA_EMBEDDINGS_MODEL"),
        input=text
    )

    return response.data[0].embedding


def embed_chunks(chunks: List[Dict[str, Any]]):
    embedded_chunks = []

    for chunk in chunks:
        embedding = create_embedding(chunk["text"])

        embedded_chunks.append(
            {
                "text": chunk["text"],
                "src": chunk["src"],
                "chunk_id": chunk["chunk_id"],
                "embedding": embedding
            }
        )

    return embedded_chunks

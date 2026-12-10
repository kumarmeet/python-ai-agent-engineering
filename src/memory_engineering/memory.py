import json
import os

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from memory_engineering.connection import create_connection

load_dotenv()


DB = "memory.db"


embedding_client = OpenAI(
    api_key=os.getenv("OLLAMA_KEY", "ollama"),  # Ollama ignores the key, but the SDK needs one
    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
)


def create_db(fn):
    connection, cursor = fn()
    cursor.execute(
        """
            CREATE TABLE IF NOT EXISTS memories(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT,
                assistant_message TEXT,
                embeddings TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )        
        """
    )

    connection.commit()
    connection.close()


def cosine_similarity(vec_1, vec_2):
    v1 = np.array(vec_1)
    v2 = np.array(vec_2)

    if v1.shape != v2.shape:
        raise ValueError("Vectors must have the same dimensions")

    denominator = np.linalg.norm(v1) * np.linalg.norm(v2)

    if denominator == 0:
        raise ValueError("Zero vectors are not valid")

    return np.clip(np.dot(v1, v2) / denominator, -1.0, 1.0)


def create_embedding(text: str):
    response = embedding_client.embeddings.create(
        model=os.getenv("OLLAMA_EMBEDDINGS_MODEL"),
        input=text
    )

    return response.data[0].embedding


def save_memory(fn, user_input: str, assistant_response: str):
    text = user_input + "\n" + assistant_response
    embedding = create_embedding(text)

    connection, cursor = fn()

    cursor.execute(
        """
            INSERT INTO memories
            (user_message, assistant_message, embeddings) 
            VALUES
            (?, ?, ?)   
        """,
        (user_input, assistant_response, json.dumps(embedding))
    )

    connection.commit()
    connection.close()


def search_semantic_memories(fn, query: str, top_k: int = 3, threshold: float = 0.60, ):
    query_embedding = create_embedding(query)

    connection, cursor = fn()

    cursor.execute(
        """
            SELECT id, user_message, assistant_message, embeddings, created_at FROM memories  
        """,
    )

    rows = cursor.fetchall()
    connection.close()

    results = []

    for (id, user_message, assistant_message, embeddings_json, created_at) in rows:
        convert_embeddings_into_array = json.loads(embeddings_json)
        score = cosine_similarity(query_embedding, convert_embeddings_into_array)

        if score >= threshold:
            results.append(
                {
                    "user_id": id,
                    "user_message": user_message,
                    "assistant_message": assistant_message,
                    "created_at": created_at,
                    "score": score,
                }
            )

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:top_k]


def add_semantic_memory(fn, fact: str):
    connection, cursor = fn()

    embedding = create_embedding(fact)

    cursor.execute(
        """
            INSERT INTO memories
            (user_message, assistant_message, embeddings) 
            VALUES
            (?, ?, ?)   
        """,
        (fact, "", json.dumps(embedding))
    )

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_db(create_connection)
    save_memory(
        create_connection,
        "I am a Software Developer.",
        "Great! Let's discuss software development.",
    )
    save_memory(
        create_connection,
        "I primarily work with Python and Go.",
        "Those are great languages for backend development.",
    )
    result = search_semantic_memories(create_connection, "meet kumar vishwakarma.")
    print(result)

from typing import List, Dict, Any

import numpy as np

from advance_rag.embedding import create_embedding


def cosine_similarity(vec_1, vec_2):
    v1 = np.array(vec_1)
    v2 = np.array(vec_2)

    if v1.shape != v2.shape:
        raise ValueError("Vectors must have the same dimensions")

    denominator = np.linalg.norm(v1) * np.linalg.norm(v2)

    if denominator == 0:
        raise ValueError("Zero vectors are not valid")

    return np.clip(np.dot(v1, v2) / denominator, -1.0, 1.0)


def semantic_search(query: str, chunks: List[Dict[str, Any]], top_k=5):
    query_embedding = create_embedding(query)

    results = []

    for chunk in chunks:
        score = cosine_similarity(query_embedding, chunk["embedding"])

        results.append(
            {
                "text": chunk["text"],
                "src": chunk["src"],
                "chunk_id": chunk["chunk_id"],
                "semantic_score": score
            }
        )

    results.sort(key=lambda item: item["semantic_score"], reverse=True)

    return results[:top_k]

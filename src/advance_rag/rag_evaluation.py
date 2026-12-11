from typing import List, Any


def evaluate_retrival(results: List[Any], expected_chunk_id):
    retrieved_ids = [result["chunk_id"] for result in results]

    return expected_chunk_id in retrieved_ids

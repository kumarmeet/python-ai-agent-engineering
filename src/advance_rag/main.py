import os
import sys
from functools import partial
from pathlib import Path

from dotenv import load_dotenv

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR))
sys.path.insert(0, str(APP_DIR.parent))

load_dotenv()

import generator
import re_ranker
from advance_rag.chroma_db import collection
from advance_rag.rag import build_rag, retrieve
from advance_rag.rag_evaluation import evaluate_retrival

# re_ranker.py and generator.py omit `model=` in client.chat.completions.create(),
# so bind OLLAMA_LLM_MODEL_NAME here without editing those files.
LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL_NAME")
re_ranker.client.chat.completions.create = partial(
    re_ranker.client.chat.completions.create, model=LLM_MODEL
)
generator.client.chat.completions.create = partial(
    generator.client.chat.completions.create, model=LLM_MODEL
)


def load_kb_into_rag():
    kb_folder = APP_DIR / "kb"

    if collection.count() == 0:
        for file in sorted(kb_folder.glob("*.txt")):
            text = file.read_text(encoding="utf-8")
            chunks = build_rag(text, src=file.name)
            print(f"Indexed {file.name} -> {len(chunks)} chunks")

    print(f"Total chunks in ChromaDB: {collection.count()}")


def test_rag_pipeline(query: str, expected_chunk_id: int | None = None):
    print(f"\nQuery: {query}")

    # 1. Retrieve (Chroma semantic + keyword hybrid + LLM reranker)
    results = retrieve(query, top_k=5)

    print("\nTop Retrieved Chunks:")
    for item in results:
        print(
            f"- {item['src']} (chunk {item['chunk_id']}) | "
            f"combined={item['combined_score']:.3f} | rerank={item['rerank_score']}"
        )

    # 2. Evaluate retrieval if an expected chunk_id is given
    if expected_chunk_id is not None:
        hit = evaluate_retrival(results, expected_chunk_id)
        print(f"\nEvaluation (expected chunk_id={expected_chunk_id}): {hit}")

    # 3. Generate final answer from retrieved context
    answer = generator.generate_answer(query, results)
    print(f"\nAnswer:\n{answer}")


if __name__ == "__main__":
    load_kb_into_rag()

    # Quick end-to-end check on a sample query
    test_rag_pipeline("How did Apollo 11 land on the Moon?", expected_chunk_id=2)

    # Interactive testing loop
    while True:
        user_query = input("\nEnter your question (or 'exit' to quit): ").strip()
        if not user_query or user_query.lower() == "exit":
            break
        test_rag_pipeline(user_query)

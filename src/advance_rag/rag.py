from advance_rag.chroma_db import add_chunks, search as chroma_search
from advance_rag.chucker import create_chunk
from advance_rag.embedding import create_embedding
from advance_rag.embedding import embed_chunks
from re_ranker import rerank
from retriver import keyword_search_score


def build_rag(text: str, src: str):
    chunks = create_chunk(text, src=src, size=200, overlap=50)

    embedded_chunks = embed_chunks(chunks)

    add_chunks(embedded_chunks)

    return embedded_chunks


def retrieve(query: str, top_k=5):
    query_embedding = create_embedding(query)

    semantic_results = chroma_search(query_embedding, top_k)

    candidates = []

    documents = semantic_results["documents"][0]
    meta_datas = semantic_results["metadatas"][0]
    distances = semantic_results["distances"][0]

    for i in range(len(documents)):
        text = documents[i]
        metadata = meta_datas[i]
        distance = distances[i]

        semantic = 1 / (1 + distance)

        keyword = keyword_search_score(query, text)

        combined = (0.7 * semantic) + (0.3 * keyword)

        candidates.append(
            {
                "text": text,
                "src": metadata["src"],
                "chunk_id": metadata["chunk_id"],
                "semantic_score": semantic,
                "keyword_score": keyword,
                "combined_score": combined
            }
        )

    candidates.sort(key=lambda item: item["combined_score"], reverse=True)
    candidates = candidates[:top_k]

    return rerank(query, candidates, top_k=3)

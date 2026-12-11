from typing import List, Any

import chromadb

client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_or_create_collection(name="documents")


def add_chunks(chunks: List[Any]):
    documents = []
    embeddings = []
    ids = []
    meta_datas = []

    for chunk in chunks:
        documents.append(chunk["text"])
        embeddings.append(chunk["embedding"])
        ids.append(f"{chunk["src"]}_{chunk["chunk_id"]}")
        meta_datas.append(
            {
                "src": chunk["src"],
                "chunk_id": chunk["chunk_id"]
            }
        )

    collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=meta_datas)


def search(query_embedding, top_k=5):
    return collection.query(query_embeddings=[query_embedding], n_results=top_k)

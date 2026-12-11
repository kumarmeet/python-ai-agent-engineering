def create_chunk(text: str, src: str, size=200, overlap=50):
    words = text.split()

    chunks = []

    start = 0
    chunk_id = 0

    while start < len(words):
        end = start + size

        chunk_text = " ".join(words[start:end])

        chunks.append(
            {
                "text": chunk_text,
                "src": src,
                "chunk_id": chunk_id
            }
        )

        chunk_id += 1

        start += size - overlap
        
    return chunks

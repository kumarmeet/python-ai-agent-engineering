import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from similiarity import cosine_similarity

load_dotenv()

envs = {
    "base_url": os.getenv("OLLAMA_BASE_URL"),
    "ollama_key": os.getenv("OLLAMA_KEY"),
    "embeddings_model_name": os.getenv("OLLAMA_EMBEDDINGS_MODEL")
}

client = OpenAI(
    base_url=envs.get("base_url"),
    api_key=envs.get("ollama_key")
)


def load_document():
    document = dict()
    folder = Path("../knowledge")
    for file in folder.glob("*.txt"):
        document[file.name] = file.read_text(encoding="utf-8")

    return document


def document_embeddings():
    documents = load_document()
    document_embedding = {}

    for file_name, content in documents.items():
        document_embedding[file_name] = client.embeddings.create(
            model=envs.get("embeddings_model_name"),
            input=content
        )

    return document_embedding


def retrieve(question: str):
    documents = document_embeddings()
    question = question.lower()
    context = load_document()

    question_embedding = client.embeddings.create(
        model=envs.get("embeddings_model_name"),
        input=question
    )

    best_score = -1
    best_document = None

    for filename, embedding in documents.items():
        score = cosine_similarity(
            question_embedding.data[0].embedding,
            embedding.data[0].embedding
        )

        if score > best_score:
            best_score = score
            best_document = filename

    # return best_score, best_document, context[best_document]

    return best_score, best_document, f"""
    Answer the questions only the following information.
    
    Context: {context[best_document]}
    question: {question}
    """


# score, document, document_context = retrieve("programming is hard")

# print(score, document, document_context)

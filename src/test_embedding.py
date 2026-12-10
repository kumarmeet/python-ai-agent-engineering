import os

from dotenv import load_dotenv
from openai import OpenAI

from similiarity import cosine_similarity

load_dotenv()

envs = {
    "base_url": os.getenv("OLLAMA_BASE_URL"),
    "ollama_key": os.getenv("OLLAMA_KEY"),
    "embeddings_model_name": os.getenv("OLLAMA_EMBEDDINGS_MODEL")
}

print(envs)

client = OpenAI(
    base_url=envs.get("base_url"),
    api_key=envs.get("ollama_key")
)

text_1 = "python is a programming language"
text_2 = "python is used for software development"

response = client.embeddings.create(
    model=envs.get("embeddings_model_name"),
    input=text_1
)

embedding_text_1 = response.data[0].embedding

print(type(embedding_text_1))
print(len(embedding_text_1))

response = client.embeddings.create(
    model=envs.get("embeddings_model_name"),
    input=text_2
)

embedding_text_2 = response.data[0].embedding

print(type(embedding_text_2))
print(len(embedding_text_2))

similar_score = cosine_similarity(embedding_text_1, embedding_text_2)
print("similar score -> ", similar_score)

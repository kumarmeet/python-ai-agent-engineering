import os

from dotenv import load_dotenv
from openai import OpenAI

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

response = client.embeddings.create(
    model=envs.get("embeddings_model_name"),
    input="recursion in a dsa topic"
)

embedding = response.data[0].embedding

print(type(embedding))
print(embedding)
print(len(embedding))

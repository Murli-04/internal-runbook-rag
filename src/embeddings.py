import requests


OLLAMA_URL = "http://localhost:11434/api/embeddings"
EMBEDDING_MODEL = "nomic-embed-text"


def get_embedding(text):
    """Convert text into embedding numbers using Ollama."""
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": EMBEDDING_MODEL,
            "prompt": text,
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["embedding"]


if __name__ == "__main__":
    embedding = get_embedding("VPN is not connecting")
    print("Embedding length:", len(embedding))
    print("First 5 numbers:", embedding[:5])

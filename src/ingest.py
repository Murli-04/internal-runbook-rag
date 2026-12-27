from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from chunking import chunk_all_runbooks
from embeddings import get_embedding


QDRANT_PATH = "qdrant_db"
COLLECTION_NAME = "runbooks"
VECTOR_SIZE = 768


def get_client():
    """Open Qdrant local database folder."""
    return QdrantClient(path=QDRANT_PATH)


def ingest_runbooks():
    """Read runbooks, create embeddings, and save them in Qdrant."""
    chunks = chunk_all_runbooks("data/runbooks")
    client = get_client()

    # Delete old collection first so running ingest again
    # does not create duplicate chunks.
    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=VECTOR_SIZE,
            distance=Distance.COSINE,
        ),
    )

    points = []
    for index, chunk in enumerate(chunks):
        print(f"Embedding chunk {index + 1}/{len(chunks)}: {chunk['source']}")
        points.append(
            PointStruct(
                id=index,
                vector=get_embedding(chunk["text"]),
                payload={
                    "text": chunk["text"],
                    "source": chunk["source"],
                    "heading": chunk["heading"],
                },
            )
        )

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    count = client.count(collection_name=COLLECTION_NAME).count
    print(f"Saved {count} chunks in Qdrant.")


if __name__ == "__main__":
    ingest_runbooks()

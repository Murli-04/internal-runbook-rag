import sys
import time

from embeddings import get_embedding
from ingest import COLLECTION_NAME, get_client


def search_runbooks(question, top_k=4):
    """Search Qdrant for chunks closest to the question meaning."""
    client = get_client()
    question_embedding = get_embedding(question)

    result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=question_embedding,
        limit=top_k,
        with_payload=True,
    )

    chunks = []
    for point in result.points:
        chunks.append(
            {
                "text": point.payload["text"],
                "source": point.payload["source"],
                "heading": point.payload["heading"],
                "score": point.score,
            }
        )

    return chunks


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "VPN is not connecting"

    start = time.time()
    results = search_runbooks(question, top_k=4)
    elapsed = time.time() - start

    print("Question:", question)
    print(f"Search time: {elapsed:.2f} seconds")

    for index, chunk in enumerate(results, start=1):
        print(f"\n{index}. {chunk['source']} -> {chunk['heading']}")
        print(f"Score: {chunk['score']:.4f}")
        print(chunk["text"][:300])

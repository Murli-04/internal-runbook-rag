import sys
import time

import requests

from search import search_runbooks


OLLAMA_URL = "http://localhost:11434/api/generate"
CHAT_MODEL = "llama3.2:3b"
MIN_SCORE = 0.64


def build_prompt(question, chunks):
    """Make one prompt with only the retrieved runbook chunks."""
    context_parts = []

    for index, chunk in enumerate(chunks, start=1):
        context_parts.append(
            f"[{index}] Source: {chunk['source']} | Heading: {chunk['heading']}\n"
            f"{chunk['text']}"
        )

    context = "\n\n".join(context_parts)

    return f"""You are an internal IT runbook assistant.
Answer the question using only the context below.
Keep the answer short and clear, maximum 4 sentences.
Every sentence must end with a source number like [1] or [2].
Example: Disconnect and reconnect once [1].
Do not write any sentence without a source number.
If the context does not contain the answer, say: I do not know from the runbooks.

Context:
{context}

Question: {question}

Answer:"""


def ask_llama(prompt):
    """Send the prompt to the small local Llama model."""
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": CHAT_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": 160,
            },
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["response"].strip()


def answer_question(question):
    """Search first, then ask Llama to answer from the chunks."""
    total_start = time.time()

    search_start = time.time()
    chunks = search_runbooks(question, top_k=4)
    search_time = time.time() - search_start

    if not chunks or chunks[0]["score"] < MIN_SCORE:
        return {
            "answer": "I do not know from the runbooks.",
            "sources": [],
            "search_time": search_time,
            "answer_time": 0,
            "total_time": time.time() - total_start,
        }

    prompt = build_prompt(question, chunks)

    answer_start = time.time()
    answer = ask_llama(prompt)
    answer_time = time.time() - answer_start

    if answer.lower().startswith("i do not know"):
        return {
            "answer": "I do not know from the runbooks.",
            "sources": [],
            "search_time": search_time,
            "answer_time": answer_time,
            "total_time": time.time() - total_start,
        }

    sources = []
    for index, chunk in enumerate(chunks, start=1):
        sources.append(
            {
                "number": index,
                "source": chunk["source"],
                "heading": chunk["heading"],
                "score": round(chunk["score"], 4),
            }
        )

    return {
        "answer": answer,
        "sources": sources,
        "search_time": search_time,
        "answer_time": answer_time,
        "total_time": time.time() - total_start,
    }


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "VPN is not connecting"
    result = answer_question(question)

    print("Question:", question)
    print("\nAnswer:")
    print(result["answer"])

    print("\nSources:")
    for source in result["sources"]:
        print(
            f"[{source['number']}] {source['source']} -> "
            f"{source['heading']} (score {source['score']})"
        )

    print(f"\nSearch time: {result['search_time']:.2f} seconds")
    print(f"Answer time: {result['answer_time']:.2f} seconds")
    print(f"Total time: {result['total_time']:.2f} seconds")

# Internal Runbook RAG Assistant

A small RAG assistant for internal IT runbooks. It searches Markdown runbooks, finds the most relevant parts, and uses a small local Llama model to answer with source citations.

I built this to learn how a practical RAG system works: document chunking, embeddings, vector search, answer generation, no-answer handling, and evaluation.

![Terminal demo](docs/terminal.png)

## What it does

- Reads Markdown runbooks from `data/runbooks`
- Splits documents by headings into small chunks
- Creates embeddings with Ollama `nomic-embed-text`
- Stores chunks and vectors in Qdrant local mode
- Searches top 4 relevant chunks for a question
- Answers with local Llama 3.2 3B through Ollama
- Adds source citations like `[1]`, `[2]`
- Says `I do not know from the runbooks.` when the answer is not present
- Provides a FastAPI endpoint so other internal tools can call it

The sample runbooks in this repo are demo documents created for this project. They are not real company documents. New Markdown runbooks can be added to `data/runbooks` and indexed again.

## Architecture

```text
Markdown runbooks
      |
      v
Heading-based chunking
      |
      v
Ollama nomic-embed-text embeddings (768 dimensions)
      |
      v
Qdrant local vector database
      |
      v
Question -> embedding -> top 4 chunks
      |
      v
Llama 3.2 3B answer with citations
      |
      v
Terminal output / FastAPI POST /ask
```

## Tech stack

- Python
- Ollama
- `nomic-embed-text` for embeddings
- Llama 3.2 3B for answers
- Qdrant local mode for vector search
- FastAPI for the question API
- Pytest and GitHub Actions for tests and CI

I first tried ChromaDB, but it crashed on my Windows setup during a small test. I switched to Qdrant local mode because it worked reliably and still keeps the project simple without a separate server.

## How to run

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Pull the Ollama models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

Create the search index:

```bash
python src/ingest.py
```

Ask a question in terminal:

```bash
python src/answer.py "VPN is not connecting"
```

Run the API:

```bash
set PYTHONPATH=src
uvicorn api:app --app-dir src --reload --port 8000
```

Then open `http://127.0.0.1:8000/docs` and use `POST /ask`.

I did not build a frontend because my focus was the RAG pipeline, not UI. FastAPI is kept so tools like Slack, Teams, or a helpdesk system could call the assistant later. A simple web UI can be added without changing the RAG logic.

## Evaluation

I tested the system with two question sets.

Normal evaluation: 50 questions, 42 answerable and 8 no-answer.

| Metric | Result |
|---|---:|
| Top-1 source accuracy | 100.0% |
| Top-4 source accuracy | 100.0% |
| Top-1 heading accuracy | 90.5% |
| Answers with citations | 100.0% |
| Keyword match | 94.0% |
| No-answer accuracy | 100.0% |
| Average search time | 0.08 seconds |
| Average total answer time | 4.78 seconds |

Hard evaluation: 24 questions with paraphrases, typos, confusing similar topics, and tricky no-answer questions.

| Metric | Result |
|---|---:|
| Top-1 source accuracy | 100.0% |
| Top-4 source accuracy | 100.0% |
| Top-1 heading accuracy | 72.2% |
| Answers with citations | 94.4% |
| Keyword match | 85.0% |
| No-answer accuracy | 100.0% |
| Average search time | 0.16 seconds |
| Average total answer time | 6.33 seconds |

Run evaluation:

```bash
python src/evaluate.py --answers
python src/evaluate.py --hard --answers
```

The no-answer threshold was chosen from evaluation scores. In the normal set, the lowest answerable top score was 0.6623 and the highest no-answer top score was 0.6139, so I used `MIN_SCORE = 0.64`. In the hard set, scores overlapped, so the Llama prompt is also used as a second check to refuse unknown answers.

## Tests

```bash
pytest -q
```

Current result: 5 tests passed.

## Limitations

- Evaluation is on 6 sample runbooks and 24 chunks, so results are from a controlled test.
- Real company documents will be larger, messier, and may contain duplicate or old information.
- Keyword match is a simple automatic check, not full human evaluation.
- The project uses local Ollama models, so answer speed depends on the laptop.
- No frontend or Docker setup is included in this version.

## Future work

- Add a simple web UI
- Support PDF and Word documents
- Add hybrid keyword + vector search
- Test with more and messier documents
- Add streaming answers
- Containerize the API for production use with a hosted model service

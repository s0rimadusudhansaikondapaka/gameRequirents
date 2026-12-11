# RAG Game Requirements Chatbot

Flask app using **Waitress** as the WSGI server, with a RAG pipeline built on **LangChain** and a **CrewAI** agent crew that answers questions about game requirements.

## Project Structure

```
.
├── app.py                 # Flask app + Waitress server
├── rag/
│   ├── __init__.py
│   ├── ingest.py          # Load + embed documents into a vector store
│   └── chain.py           # LangChain RAG retriever + QA chain
├── crew/
│   ├── __init__.py
│   └── crew.py            # CrewAI agents + tasks (game requirements analyst)
├── data/
│   └── docs/              # Put your game requirement documents here (.txt/.md/.pdf)
├── templates/
│   └── index.html
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # then edit with your API keys
```

Required environment variables (see `.env.example`):

- `OPENAI_API_KEY` — used by LangChain embeddings/LLM and CrewAI agents
- (optional) `SERPER_API_KEY` — if you add web-search tooling to the crew

## Run

```bash
python app.py
```

The app starts with **Waitress** on `http://0.0.0.0:8000`.

## API

- `GET /` — simple chat UI
- `POST /ask` — JSON body `{"question": "Can I run Cyberpunk 2077 on 8GB RAM?"}` → `{"answer": ...}`
- `GET /health` — health check

## How it works

1. `rag/ingest.py` loads documents from `data/docs`, splits them into chunks, and indexes them in a Chroma vector store.
2. `rag/chain.py` builds a LangChain retrieval QA chain over that vector store.
3. `crew/crew.py` defines a CrewAI crew (Requirements Analyst + Reviewer agents) that uses the RAG chain as a tool to produce grounded answers.
4. `app.py` exposes the pipeline over HTTP and serves it via Waitress (production-ready WSGI).

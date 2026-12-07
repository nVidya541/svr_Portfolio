# Agentic Sales Operations Copilot

A portfolio project demonstrating the core architecture of an enterprise agent:

- grounded RAG retrieval
- LangGraph-ready state and routing design
- MCP-style tool contracts
- confidence thresholds and human review
- trace IDs and source attribution
- FastAPI service, Docker, tests, and evaluation cases

## Run locally

```bash
cd project
python -m pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Test

```bash
python -m pip install pytest httpx
pytest project/test_app.py -q
```

## Docker

```bash
docker build -t sales-agent ./project
docker run --rm -p 8000:8000 sales-agent
```

## Production integration path

1. Replace the in-memory knowledge corpus with a vector database or search index.
2. Use LangChain document loaders, chunking, embeddings, and retrievers for ingestion.
3. Replace the routing function with a LangGraph state graph.
4. Add real MCP tool servers for CRM, tickets, calendar, and knowledge.
5. Store conversation state in Redis/PostgreSQL and secrets in a managed secret store.
6. Add OpenTelemetry traces, LangSmith/Langfuse spans, RAGAS-style evaluation, and feedback capture.
7. Require approval for mutating tools and add authorization, audit, rate limits, and PII filtering.

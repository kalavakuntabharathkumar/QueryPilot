# QueryPilot

QueryPilot is a small text-to-SQL agent for a local sales database. A LangGraph workflow generates SQL with an Ollama chat model, validates it, executes read-only queries against SQLite, and returns a concise result. It includes a deterministic demo mode so the API and database can be tested without a model running.

## Requirements

- Python 3.10+
- Ollama installed locally with a model pulled, e.g. `ollama pull qwen2.5:3b`
- Docker (optional)

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python scripts/seed_database.py
set OLLAMA_MODEL=qwen2.5:3b   # PowerShell: $env:OLLAMA_MODEL="qwen2.5:3b"
uvicorn querypilot.api:app --reload
```

Open `/docs`, then POST `/ask` with `{"question":"Which five products had the highest sales?"}`. If Ollama is unavailable, set `DEMO_MODE=true` for a safe, fixed demonstration response. The model-backed path is the default.

## Safety model

The database connection uses SQLite read-only URI mode. The SQL validator accepts one SELECT or WITH statement, rejects write/DDL/pragma/attach operations, blocks multiple statements, and applies a row limit. This is defense in depth, not a substitute for isolating the service in production. Never expose an unrestricted SQL endpoint to untrusted users.

## Workflow

1. Build a schema-aware prompt from the allow-listed database schema.
2. Ask Ollama to produce SQL only.
3. Validate the statement before execution.
4. Execute with a read-only connection and timeout.
5. On a validation or database error, send a bounded correction request (maximum two attempts).
6. Return SQL, rows, and execution metadata for traceability.

## Evaluation

`evaluation/questions.json` contains a small starter set. `scripts/evaluate.py` records exact-match execution success for configured questions; it does not assert an 80% score. Expand the benchmark to 50 independently reviewed questions before reporting a 50-question result. Model quality varies with the Ollama model and prompt.

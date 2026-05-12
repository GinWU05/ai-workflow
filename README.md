# AI Workflow

Ticket Intelligent Query Platform — migrating from Dify low-code to a **LangChain + LangGraph** pure-code implementation.

Small iterations. Each version runs independently and is demo-ready.

[中文](README-zh.md) | English

## Tech Stack

- **Backend**: FastAPI + Python 3.14.4
- **LLM Orchestration**: LangChain (chat model, embeddings, output parser)
- **Workflow Engine**: LangGraph (replaces Dify workflows — core highlight)
- **Vector Store**: PostgreSQL + pgvector
- **Embeddings**: OpenAI-compatible API
- **Frontend**: React + Vite (v0.6+)

## Current Version: v0.1

Minimum viable version — FastAPI + LangChain + SSE streaming chat.

```
User → POST /api/chat → LangChain ChatOpenAI → SSE streaming response
```

What's implemented:
- FastAPI project skeleton + CORS middleware
- LangChain ChatOpenAI wrapper (supports OpenAI-compatible APIs)
- SSE streaming chat endpoint
- Pydantic Settings configuration management
- Health check endpoint

## Quick Start

Prerequisite: [uv](https://docs.astral.sh/uv/)

### First Run

```bash
# 1. Clone
git clone git@github.com:GinWU05/ai-workflow.git
cd ai-workflow

# 2. Install Python and sync dependencies
PYTHON_VERSION=3.14.4
uv python install $PYTHON_VERSION
uv sync

# 3. Configure environment variables
cp .env.example .env
# Edit .env, fill in your LLM_API_KEY

# 4. Start
uv run uvicorn app.main:app --host 0.0.0.0 --reload
```

### Every Time You Start

```bash
cd ai-workflow
uv run uvicorn app.main:app --host 0.0.0.0 --reload
```

### Reset Project

```bash
rm -rf .venv app/__pycache__
uv sync

# Optionally remove uv-managed Python 3.14
# uv python uninstall 3.14
```

### Verify

```bash
curl -N -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "你好，回复：1"}'
```

Health check: `curl http://localhost:8000/health`

## Dependency Management

This project uses uv as the primary dependency manager.

- `pyproject.toml` is the source of truth for direct dependencies.
- `uv.lock` locks the full dependency tree for reproducible installs.
- `requirements.txt` is not used. Use `uv export` only if a deployment platform requires it.

Common commands:

```bash
uv add <package>
uv add --dev <package>
uv remove <package>
uv sync
uv lock --check
uv sync --locked
```

If a platform requires `requirements.txt`, generate it instead of editing it manually:

```bash
uv export --format requirements.txt --no-hashes -o requirements.txt
```

## Environment Variables

- `LLM_API_KEY` — LLM API key (required)
- `LLM_BASE_URL` — LLM API base URL, default `https://api.openai.com/v1`
- `LLM_MODEL` — Model name, default `gpt-4o-mini`

## Project Structure

```
ai-workflow/
├── app/
│   ├── main.py              # FastAPI entry
│   ├── config.py            # Pydantic Settings config
│   ├── api/
│   │   └── chat.py          # Chat endpoint (SSE)
│   ├── core/
│   │   └── llm.py           # LLM wrapper (ChatOpenAI)
│   ├── models/
│   │   └── schemas.py       # Pydantic request/response models
├── docs/
│   └── plan.md              # Iteration plan (LangChain + LangGraph + pgvector)
├── pyproject.toml          # Project metadata and direct dependencies
├── uv.lock                 # Locked dependency tree
├── .python-version         # Project Python version
├── .env.example
├── README.md
└── README-zh.md
```

## Roadmap

- **v0.1** — Chat works ✅ (current)
- **v0.2** — Conversational memory (ConversationBufferMemory + session management)
- **v0.3** — RAG knowledge base (doc chunking → Embedding → pgvector retrieval)
- **v0.4** — LangGraph workflow engine (conditional branching, follow-up nodes)
- **v0.5** — Agent mode (ReAct + Tool Calling)
- **v0.6** — React frontend workbench
- **v0.7** — Docker deployment + full docs

See `docs/plan.md` for detailed plans.

## API Endpoints

- `POST /api/chat` — Streaming chat (SSE)
- `GET /health` — Health check

## Design Principles

- Each version runs independently, no dependency on unfinished features
- LangChain components used per official recommendations — easy to explain the internals
- Configuration externalized (.env), no hardcoded API keys
- Clean code structure, single-responsibility modules

## Out of Scope

- User authentication
- Distributed database
- Horizontal scaling
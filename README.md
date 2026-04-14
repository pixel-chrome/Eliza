# Technical Consultant Dashboard + API Bridge

This repository contains two applications:

- `frontend/`: Single Page Application in Next.js (React) with a dark dashboard UI.
- `backend/`: FastAPI service bridging GitHub repository ingestion and a Pole 3 style RAG chat flow.

## Features

### Frontend (Next.js)

- URL input + `Analyser` button to ingest a GitHub project.
- Split-screen dashboard:
	- left: chatbot with message bubbles,
	- right: dynamic display panel.
- Mermaid integration:
	- if the assistant message contains Mermaid code (for example `graph TD`), it is rendered as a visual diagram.
- Code blocks with syntax highlighting (Prism via `react-syntax-highlighter`).
- Dark mode visual style tailored for technical/SaaS workflows.

### Backend (FastAPI)

- `POST /ingest`
	- accepts a GitHub URL,
	- clones repository with GitPython into a temporary session folder,
	- filters non-source artifacts (`.git`, `node_modules`, images, binaries),
	- indexes source files for retrieval.
- `POST /chat`
	- receives user question + `session_id`,
	- retrieves relevant code chunks (RAG step),
	- generates an answer from retrieved context,
	- can emit Mermaid blocks for architecture-oriented questions.
- Session memory:
	- each session keeps the active repository context across messages.
- Safety constraints:
	- max cloned repo size,
	- max source files,
	- max total source payload,
	- max file size,
	- TTL-based session cleanup.

## Run Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5-coder:3b
ollama serve
PYTHONPATH="$(pwd)/.." python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Optional environment variables:

- `MAX_REPO_SIZE_MB` (default `75`)
- `MAX_SOURCE_FILES` (default `2000`)
- `MAX_SOURCE_BYTES_MB` (default `30`)
- `MAX_SINGLE_FILE_MB` (default `3`)
- `SESSION_TTL_MINUTES` (default `180`)
- `RAG_TOP_K` (default `3`)
- `CORS_ORIGINS` (default `http://localhost:3000,http://127.0.0.1:3000`)
- `OLLAMA_BASE_URL` (default `http://127.0.0.1:11434`)
- `OLLAMA_MODEL` (default `qwen2.5-coder:3b`)
- `OLLAMA_TIMEOUT_SECONDS` (default `120`)
- `OLLAMA_TEMPERATURE` (default `0.5`)

## Run Frontend

```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

Open `http://localhost:3000`.

## API Contracts

### `POST /ingest`

Request:

```json
{
	"github_url": "https://github.com/owner/repo",
	"session_id": null
}
```

Response:

```json
{
	"session_id": "uuid",
	"github_url": "https://github.com/owner/repo",
	"file_count": 125,
	"total_bytes": 893412,
	"message": "Repository ingested successfully"
}
```

### `POST /chat`

Request:

```json
{
	"session_id": "uuid",
	"question": "Show me the architecture"
}
```

Response:

```json
{
	"session_id": "uuid",
	"project_url": "https://github.com/owner/repo",
	"answer": "... potentially includes ```mermaid ... ``` blocks ...",
	"relevant_chunks": [
		{
			"file_path": "backend/app/main.py",
			"start_line": 1,
			"end_line": 40,
			"content_preview": "...",
			"score": 12.0
		}
	]
}
```


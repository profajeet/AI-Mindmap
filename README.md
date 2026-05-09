# AI MindMap

Upload a document or paste text and get an interactive, AI-generated mind map in seconds. Supports Excel, Word, PDF, and plain text. The LLM provider is swappable at runtime — no code changes required.

---

## Features

- **File upload** — Excel (`.xlsx`), Word (`.docx`), PDF, plain text
- **Text paste** — paste any text directly into the app
- **AI-powered extraction** — key topics, points, and details pulled out automatically
- **Interactive SVG mind map** — zoom, pan, drag nodes, expand/collapse branches
- **Dark / Light mode** toggle
- **Session export/import** — save as `.mindmap` JSON, reload later with full node positions
- **SVG export** — download the map as a vector image
- **Runtime model switching** — change LLM provider/model from the toolbar without restarting

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, SVG |
| Backend | FastAPI, Pydantic v2 |
| LLM | LiteLLM (100+ providers via one interface) |
| Parsers | pandas/openpyxl, python-docx, pdfplumber |
| Containerisation | Docker + docker-compose |

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- An API key for your chosen LLM provider

### 1. Clone and configure

```bash
git clone <repo-url>
cd ai-mindmap
cp .env.example .env
```

Edit `.env` and set your provider key:

```env
# Pick one model — LiteLLM resolves the right SDK automatically
LLM_MODEL=anthropic/claude-opus-4-5   # or openai/gpt-4o, gemini/gemini-1.5-pro, ollama/llama3 …

ANTHROPIC_API_KEY=sk-ant-...           # only the key for your active provider is needed
```

### 2. Run with Docker (recommended)

```bash
docker-compose up --build
```

- Frontend → [http://localhost](http://localhost)
- Backend API → [http://localhost:8000](http://localhost:8000)

### 3. Run locally (dev)

**Backend**

```bash
cd ai-mindmap          # project root
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
# API available at http://localhost:8000
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
# UI available at http://localhost:5173
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_MODEL` | `anthropic/claude-opus-4-5` | LiteLLM model string (`provider/model`) |
| `LLM_API_BASE` | _(empty)_ | Base URL for local providers (Ollama, vLLM). Leave blank for cloud providers. |
| `ANTHROPIC_API_KEY` | _(empty)_ | Anthropic API key |
| `OPENAI_API_KEY` | _(empty)_ | OpenAI API key |
| `GEMINI_API_KEY` | _(empty)_ | Google Gemini API key |
| `MAX_FILE_SIZE_MB` | `20` | Maximum upload size in MB |
| `MAX_TEXT_CHARS` | `50000` | Maximum characters for text input |
| `CORS_ORIGIN` | `http://localhost:5173` | Allowed CORS origin |

### Example provider strings

```env
LLM_MODEL=anthropic/claude-opus-4-5   # Anthropic
LLM_MODEL=openai/gpt-4o               # OpenAI
LLM_MODEL=gemini/gemini-1.5-pro       # Google Gemini
LLM_MODEL=ollama/llama3               # Ollama (local) — also set LLM_API_BASE=http://localhost:11434
LLM_MODEL=openai/mistral-7b           # vLLM — set LLM_API_BASE to your vLLM endpoint
```

---

## Project Structure

```
ai-mindmap/
├── backend/
│   ├── main.py                  # FastAPI app, router registration
│   ├── settings.py              # Pydantic-settings config (env → typed attrs)
│   ├── models/
│   │   └── schemas.py           # All Pydantic request/response models
│   ├── routers/
│   │   ├── upload.py            # POST /upload  — parse + LLM → mind map
│   │   ├── export_router.py     # POST /export  — save session as .mindmap
│   │   ├── import_router.py     # POST /import  — reload .mindmap session
│   │   ├── settings_router.py   # PUT  /settings — hot-swap LLM at runtime
│   │   └── health.py            # GET  /health
│   ├── services/
│   │   ├── llm_service.py       # LiteLLM wrapper (singleton via lru_cache)
│   │   ├── prompt_builder.py    # All prompts live here
│   │   ├── parser.py            # Routes files to the right parser
│   │   └── parsers/             # xlsx / docx / pdf / text parsers
│   └── tests/                   # pytest suite (23 tests)
├── frontend/
│   └── src/
│       ├── App.jsx              # Stage machine: upload → loading → map
│       ├── components/
│       │   ├── MindMapCanvas.jsx  # SVG canvas, zoom/pan via Pointer Events API
│       │   ├── MindNode.jsx       # Individual node, drag + collapse toggle
│       │   ├── Toolbar.jsx        # Zoom, reset, export, theme, model switcher
│       │   └── InputPanel.jsx     # Upload / text / import tabs
│       └── hooks/
│           ├── useMindMap.js      # Tree state, radial layout, drag/toggle
│           ├── useInputHandler.js # File/text submit logic
│           └── useMapSession.js   # Export/import session logic
├── docker-compose.yml
└── .env.example
```

---

## API Reference

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/upload` | Upload file or text, returns mind map JSON |
| `POST` | `/export` | Accepts session JSON, returns `.mindmap` file download |
| `POST` | `/import` | Accepts `.mindmap` file, returns validated session |
| `PUT` | `/settings` | Update `llm_model` / `llm_api_base` at runtime |
| `GET` | `/health` | Returns provider, model, and reachability status |

---

## Running Tests

```bash
cd ai-mindmap          # run from the project root
pytest                 # runs all 23 backend tests
```

---

## .mindmap File Format

Sessions are saved as JSON with version gating:

```json
{
  "version": "1.0",
  "createdAt": "2025-05-09T14:32:00Z",
  "updatedAt": "2025-05-09T14:45:00Z",
  "sourceInfo": { "filename": "report.xlsx", "source_type": "xlsx", "char_count": 3421 },
  "provider": "anthropic",
  "model": "claude-opus-4-5",
  "mapData": {
    "rootLabel": "Sales Report 2024",
    "topics": [{ "title": "Revenue Trends", "color": "#7C6AF7", "points": [] }]
  },
  "nodeStates": [{ "id": "node-0", "collapsed": false, "x": 0, "y": 0 }]
}
```

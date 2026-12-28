# Rail Assistant

Rail Assistant is a read-only Indian Railways travel assistant for discovering trains,
checking seat availability and fares, looking up PNR status, finding nearby stations,
and estimating road transit routes. The project provides a React chat interface backed
by a FastAPI service.

The application is mock-first: deterministic sample data is used by default, so it can
run locally without live rail API credentials. Live IRCTC API access and Google ADK
mode can be enabled through environment configuration.

## Features

- Natural-language chat for train and journey queries
- Train search between stations for a journey date
- Seat availability and fare/Tatkal estimates
- PNR status lookup
- Station name and code autocomplete
- Nearest-station lookup using the bundled station index
- Mock geocoding and road-route estimates
- Server-Sent Events (SSE) trace updates for active agents
- SQLite-backed response caching
- Optional Google ADK multi-agent routing

## Technology Stack

### Backend

- Python 3.11+
- FastAPI and Uvicorn
- Pydantic
- HTTPX
- SQLite TTL cache
- Optional Google ADK and Gemini
- python-dotenv

### Frontend

- React 18
- TypeScript
- Vite
- Server-Sent Events and Fetch API
- CSS

### Development and tooling

- `uv` for Python dependencies and commands
- Node.js and npm
- Python `unittest`

## Architecture

```text
Browser / React UI
       |
       | HTTP + SSE
       v
FastAPI API
       |
       +--> MockAssistant or Google ADK agents
       |           |
       |           +--> Rail discovery agent
       |           +--> Availability / Tatkal agent
       |           +--> PNR status agent
       |           +--> Geo / transit agent
       |
       +--> IRCTC client
       |       |
       |       +--> Mock provider (default)
       |       +--> Live IRCTC API (optional)
       |
       +--> SQLite TTL cache
       +--> Bundled station data
```

The chat endpoint uses one of two assistant implementations:

- **Mock mode**: `MockAssistant` parses the request and delegates to specialized tools.
- **ADK mode**: a supervisor agent routes work to specialized Google ADK sub-agents.

The backend returns structured UI payloads together with a conversational reply and
trace information. PNR responses are intentionally not cached. Regular rail responses
can be cached in SQLite for the configured TTL.

## API Overview

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Health and active assistant mode |
| `GET` | `/api/v1/stations?q=...` | Search station names or codes |
| `GET` | `/api/v1/stations/nearest?latitude=...&longitude=...&limit=5` | Find nearby indexed stations |
| `GET` | `/api/v1/pnr/{pnr}` | Check PNR status |
| `POST` | `/api/v1/chat` | Send a chat request |

The chat endpoint accepts:

```json
{
  "message": "Find trains from Delhi to Mumbai on 2026-12-28",
  "user_id": "demo-user",
  "session_id": "session-1"
}
```

Send `Accept: text/event-stream` to receive trace and message events. Interactive API
documentation is available at `http://127.0.0.1:8000/docs` while the backend is running.

## Prerequisites

- Python 3.11 or newer
- `uv`
- Node.js 18 or newer
- npm

## Installation

From the project root:

```powershell
uv sync
```

Install the frontend dependencies:

```powershell
Set-Location frontend
npm install
Set-Location ..
```

For Google ADK support, install the optional dependencies:

```powershell
uv sync --extra adk
```

## Run Locally

Start the backend:

```powershell
uv run python main.py
```

The backend is available at `http://127.0.0.1:8000`.

In a second terminal, start the frontend:

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` and `/health` requests to the backend
on port 8000.

## Configuration

Settings can be placed in a `.env` file in the project root or supplied as environment
variables.

| Variable | Default | Purpose |
| --- | --- | --- |
| `ASSISTANT_MODE` | `mock` | `mock` or `adk` |
| `MOCK_EXTERNAL_APIS` | `true` | Use deterministic mock rail data |
| `CACHE_TTL_SECONDS` | `300` | Response cache lifetime in seconds |
| `CACHE_PATH` | `backend/data/cache.sqlite3` | SQLite cache location |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed browser origins |
| `GOOGLE_API_KEY` | unset | Google AI API key for ADK mode |
| `GOOGLE_GENAI_USE_VERTEXAI` | `false` | Enable Vertex AI credentials |
| `GOOGLE_CLOUD_PROJECT` | unset | Vertex AI project |
| `GOOGLE_CLOUD_LOCATION` | `us-central1` | Vertex AI location |
| `GOOGLE_MODEL` | `gemini-2.5-flash-lite` | Gemini model name |
| `IRCTC_DEV_API_KEY` | unset | API key for the live IRCTC provider |
| `IRCTC_BASE_URL` | `https://api.irctc.dev/api/v1` | Live IRCTC API base URL |

Example mock configuration:

```dotenv
ASSISTANT_MODE=mock
MOCK_EXTERNAL_APIS=true
```

Example ADK configuration:

```dotenv
ASSISTANT_MODE=adk
MOCK_EXTERNAL_APIS=true
GOOGLE_API_KEY=your_google_api_key
GOOGLE_MODEL=gemini-2.5-flash-lite
```

For live rail data:

```dotenv
MOCK_EXTERNAL_APIS=false
IRCTC_DEV_API_KEY=your_irctc_api_key
```

Do not commit API keys or credentials to source control.

## Example Queries

- `Find trains from Delhi to Mumbai on 2026-12-28`
- `Check PNR 1234567890`
- `Check Tatkal fare for train 12951 3A tomorrow`
- `Check availability for train 12951 3A on 2026-12-28`
- `Find nearest stations near Mumbai`
- `Get a road route from Mumbai to Pune`

Journey dates can be written as `YYYY-MM-DD`, or as `today`, `tomorrow`, or
`day after tomorrow`.

## Testing

Run the backend test suite:

```powershell
uv run python -m unittest discover -s backend\tests -v
```

Build the frontend to verify TypeScript and the production bundle:

```powershell
cd frontend
npm run build
```

## Project Structure

```text
.
|-- main.py                         # Uvicorn entry point
|-- pyproject.toml                  # Python dependencies and package metadata
|-- backend/
|   |-- app/
|   |   |-- main.py                 # FastAPI application and API routes
|   |   |-- assistant.py            # Mock assistant orchestration
|   |   |-- config.py               # Environment settings
|   |   |-- session_store.py        # In-memory mock session store
|   |   |-- adk/                    # Google ADK agents and tools
|   |   |-- cache/                  # SQLite TTL cache
|   |   |-- data/                   # Bundled station index
|   |   +-- schemas/                # API and rail Pydantic models
|   +-- tests/                      # API and integration tests
|-- frontend/
|   |-- src/
|   |   |-- api/                    # Browser API client and SSE handling
|   |   |-- components/             # React chat and result components
|   |   +-- types/                  # Shared frontend TypeScript types
|   |-- index.html
|   +-- package.json
`-- README.md
```

## Production and Safety Notes

- Mock geocoding and route results are estimates and must not be used for real travel
  decisions.
- The bundled station list is a small sample rather than a complete Indian Railways
  directory.
- The app is read-only and does not support booking or payment.
- Sessions use an in-memory demo session store in the current implementation.
- Add real authentication, authorization, durable session storage, deployment secrets,
  rate limiting, and provider-specific reliability checks before production use.

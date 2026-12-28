# Spec-Driven Development Workspace

This workspace separates product decisions, implementation planning, and executable
work into a repeatable sequence:

1. Write or refine the specification.
2. Create a technical plan from that specification.
3. Break the plan into independently verifiable tasks.
4. Implement one task at a time.
5. Record decisions and validation evidence.

## Workflow

```text
spec.md -> plan.md -> tasks.md -> implementation -> verification
```

- Start a feature under `specs/features/<feature-name>/`.
- Copy the templates from `specs/templates/`.
- Keep specifications implementation-neutral.
- Put technology choices and architecture in `plan.md`.
- Keep granular, dependency-ordered work in `tasks.md`.

## Folder map

```text
specs/
  constitution.md
  README.md
  features/
    000-example/
      spec.md
      plan.md
      tasks.md
  templates/
    spec-template.md
    plan-template.md
    tasks-template.md
  checklists/
    requirements.md
    implementation.md
```

## Working rules

- Every requirement must be testable.
- Every uncertain requirement must be listed in `Open questions`.
- No implementation begins until required open questions are resolved.
- Plans and tasks must be traceable to specification requirement IDs.
- Update docs and tests as part of the implementation work, not afterward.

## IRCTC assistant prototype

The implementation follows the IRCTC assistant architecture in
`specs/features/000-example/plan.md`. External rail and geo responses are mocked by
default, so the application runs without API credentials.

### Run the backend

```powershell
uv sync
uv run python main.py
```

The API is available at `http://127.0.0.1:8000`; interactive API documentation is at
`http://127.0.0.1:8000/docs`.

### Run the frontend

```powershell
Set-Location frontend
npm install
npm run dev
```

The Vite development server proxies API requests to the backend on port 8000.

### Configuration

Copy `.env.example` to `.env` and set environment variables in the shell or deployment
environment. Mock mode is the default:

- `MOCK_EXTERNAL_APIS=true` uses deterministic mock IRCTC data and zero live API credits.
- `ASSISTANT_MODE=adk` enables the Google ADK agents; install with
  `uv sync --extra adk` and configure `GOOGLE_API_KEY`, or Vertex AI
  environment/credentials.
- `GOOGLE_MODEL` defaults to `gemini-2.5-flash-lite`. Set it only to a model
  available to your Google AI/Vertex project and quota.
- Set `MOCK_EXTERNAL_APIS=false` and `IRCTC_DEV_API_KEY` only when ready to call the
  live IRCTC API.

Mock geocoding and road routes are estimates and should not be used for travel decisions.
The bundled station index is a small sample, not a complete Indian Railways directory.
The prototype uses in-memory sessions and a demo user ID; add real authentication and a
durable session store before production use.

### Test

```powershell
uv run python -m unittest discover -s backend\tests -v
```

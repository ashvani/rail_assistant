# Implementation Plan: Add a saved search

> Source specification: `spec.md`
>
> Status: draft


## Repository Layout   

irctc-adk-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py                      # FastAPI app, CORS, SSE & JSON /api/v1/chat
│   │   ├── config.py                    # Env vars (Gemini/Vertex, IRCTC_DEV_API_KEY, Redis URL)
│   │   ├── schemas/
│   │   │   ├── api.py                   # ChatRequest, ChatResponse, UiPayload
│   │   │   └── rail.py                  # Train, Availability, Fare, Pnr, Transit models
│   │   ├── adk/
│   │   │   ├── root_agent.py            # irctc_supervisor LlmAgent wiring
│   │   │   ├── agents/
│   │   │   │   ├── rail_discovery.py    # rail_discovery_agent
│   │   │   │   ├── availability.py      # availability_tatkal_agent
│   │   │   │   ├── pnr_status.py        # pnr_status_agent
│   │   │   │   └── geo_transit.py       # geo_transit_agent
│   │   │   ├── tools/
│   │   │   │   ├── irctc_client.py      # Async httpx wrapper + credit meter
│   │   │   │   ├── rail_tools.py        # search_stations, find_trains, schedule
│   │   │   │   ├── fare_tools.py        # get_availability, get_fare
│   │   │   │   ├── pnr_tools.py         # check_pnr (regex guard)
│   │   │   │   └── geo_tools.py         # geocode, haversine, OSRM route
│   │   │   └── callbacks.py             # before/after tool & agent hooks, cache, audit
│   │   ├── cache/
│   │   │   └── ttl_cache.py             # Redis async cache + SQLite/disk fallback
│   │   └── data/
│   │       └── stations_lat_lng.json    # Static Indian Railway station index
│   └── pyproject.toml
└── frontend/
    └── src/
        ├── types/rail.ts                # Mirrors backend/app/schemas/rail.py
        ├── api/client.ts                # /api/v1/chat, SSE stream, autocomplete, PNR
        └── components/
            ├── ChatWorkspace.tsx
            ├── QuickActionForm.tsx
            ├── TrainResultsList.tsx
            ├── AvailabilityFareCard.tsx
            ├── PnrStatusCard.tsx
            └── NearestStationCard.tsx

## 1. Updated Architecture Design (Google ADK)

In Google ADK, orchestration shifts from a manual graph `TypedDict` + conditional edges to **hierarchical `LlmAgent` delegation (`sub_agents`)**, **workflow agents** (`SequentialAgent` / `ParallelAgent` where appropriate), **function tools**, and **event-driven `Runner` + `SessionService` state**.

```text
+-----------------------------------------------------------------------+
|                         REACT FRONTEND (UI)                           |
|  Chat / Hybrid Form Input  |  Train Cards  |  Route/Map Widget  | PNR |
+----------------------------------+------------------------------------+
                                   | REST / SSE (/api/v1/chat)
                                   v
+-----------------------------------------------------------------------+
|                       PYTHON BACKEND (FastAPI)                        |
|                                                                       |
|   adk.runners.Runner (app_name="irctc_assistant")                     |
|     ├── SessionService (persistent state / conversation history)      |
|     ├── ArtifactService (optional structured UI JSON snapshots)      |
|     └── root_agent: LlmAgent ("irctc_supervisor")                     |
|           ├── sub_agents / tools:                                     |
|           │     ├── rail_discovery_agent (LlmAgent)                   |
|           │     ├── availability_tatkal_agent (LlmAgent)              |
|           │     ├── pnr_status_agent (LlmAgent)                     |
|           │     ├── geo_transit_agent (LlmAgent)                    |
|           │     └── fare_availability_parallel (ParallelAgent)*       |
|           └── Callbacks (credit meter, PII/PNR guardrails, logging)   |
+------------------+----------------------------------+-----------------+
                   |                                  |
                   v                                  v
+----------------------------------+   +--------------------------------+
|  External: irctc.dev API         |   |  External: Maps / Geo Layer    |
|  (api.irctc.dev/api/v1/*)       |   |  - Nominatim (geocoding)       |
|  - /trains/stations              |   |  - OSRM (road distance km)     |
|  - /trains/search                |   |  - Local Station Lat/Lng Index |
|  - /trains/:no/availability      |   +--------------------------------+
|  - /trains/:no/fare              |   +--------------------------------+
|  - /pnr/:pnr                    |   |  Cache Layer (Redis / SQLite)  |
+----------------------------------+   +--------------------------------+

```

## 2. Updated Assumptions (ADK-Specific)

1. **Runtime & Auth:** Backend runs Python 3.11+ with `google-adk` (2.x) using either Gemini API Studio (`GOOGLE_API_KEY`) or Vertex AI credentials, plus `IRCTC_DEV_API_KEY`.
2. **Session Persistence:** `InMemorySessionService` is acceptable for local prototypes, but production FastAPI deployments should use a durable `SessionService` (and `ArtifactService` if storing large JSON payloads) so `session_id` survives restarts.
3. **No State Key Collisions:** Under `ParallelAgent` or multi-agent transfers, every agent uses a unique `output_key` and credit increments happen inside idempotent tool/callback hooks.
4. **Read-Only IRCTC Scope & Geo Stack:** Unchanged—no booking/payments; `irctc.dev` handles rail queries while Nominatim/OSRM + local station coordinates handle road distances in km and last-mile transit.

---

## 3. Agent Specifications (ADK)

| ADK Agent `name` | Type | `output_key` | Tools & Responsibilities |
| --- | --- | --- | --- |
| `irctc_supervisor` | `LlmAgent` (root) | `final_summary` | Parses intent, normalizes IST dates, enforces missing-field clarification (e.g., journey date), delegates to sub-agents, merges UI payload. |
| `rail_discovery_agent` | `LlmAgent` | `trains_data` | `search_stations`, `get_station_info`, `find_trains`, `get_train_schedule`. Flags missing station/direct-train fallback. |
| `availability_tatkal_agent` | `LlmAgent` | `availability_data` | `get_availability` (`GN`/`TQ`), `get_fare` (with Tatkal surcharge breakup), attaches 10:00 AM / 11:00 AM IST Tatkal window notes. |
| `pnr_status_agent` | `LlmAgent` | `pnr_data` | Regex-validates 10-digit PNR before calling `check_pnr` (0 credits wasted on invalid input). |
| `geo_transit_agent` | `LlmAgent` | `transit_data` | `geocode_place`, `find_nearest_stations_haversine`, `get_road_route` (km + drive time + metro/bus/cab advice). |

### Orchestration Flow Rules

* **Clarification first:** If `date` is missing for train search/availability/Tatkal, `irctc_supervisor` asks directly without calling `irctc.dev`.
* **Fallback chaining:** If `rail_discovery_agent` finds no station or no direct trains, `irctc_supervisor` delegates to `geo_transit_agent` for nearest stations in km, then optionally re-runs `rail_discovery_agent` on top candidates.
* **Parallel enrichment:** When checking multiple classes (`3A`, `2A`, `SL`) or `GN` + `TQ` for a chosen train, fan out tool/agent calls concurrently and aggregate into `ui_payload.availability`.

---

## 4. Backend & Frontend Spec Deltas

### FastAPI Integration (`POST /api/v1/chat`)

* Accepts `{ "message": string, "user_id": string, "session_id": string }`.
* Ensures a session exists in `SessionService`, invokes `runner.run_async(...)` (or streams SSE events as ADK emits them), and extracts:
* `reply`: final assistant text event.
* `ui_payload`: assembled from `session.state` (`trains_data`, `availability_data`, `pnr_data`, `transit_data`).
* `credits_used`: counter stored in `session.state["credits_used_turn"]` via tool/callback hooks.



### React UI Contract

* Keep `QuickActionForm.tsx`, `TrainResultsList.tsx`, `AvailabilityFareCard.tsx`, `PnrStatusCard.tsx`, and `NearestStationCard.tsx` unchanged.
* Add a small **ADK Trace / Credits pill** in `ChatWorkspace.tsx` showing `session_id`, active agent delegation (from SSE/event metadata), and cached vs. live `irctc.dev` credit usage.
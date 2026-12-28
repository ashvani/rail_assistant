import json
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.adk.tools.geo_tools import find_nearest_stations_haversine
from app.adk.tools.irctc_client import IRCTCClient, TurnMetrics
from app.adk.tools.pnr_tools import check_pnr
from app.adk.tools.rail_tools import search_stations
from app.assistant import MockAssistant, payload_from_adk_state
from app.cache.ttl_cache import SqliteTTLCache
from app.config import Settings, get_settings
from app.schemas.api import ChatRequest, ChatResponse, TraceInfo
from app.schemas.rail import Pnr
from app.session_store import MockSessionStore


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or get_settings()
    cache = SqliteTTLCache(config.cache_path)
    irctc_client = IRCTCClient(config, cache)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        application.state.irctc_client = irctc_client
        application.state.mock_assistant = MockAssistant(irctc_client)
        application.state.runner = None
        application.state.session_service = None
        application.state.mock_sessions = MockSessionStore()
        if config.assistant_mode == "adk":
            try:
                from google.adk.runners import Runner
                from google.adk.sessions import InMemorySessionService

                from app.adk.root_agent import create_root_agent
            except ImportError as error:
                raise RuntimeError(
                    "ASSISTANT_MODE=adk requires Google ADK. "
                    "Install it with `uv sync --extra adk`, then start with "
                    "`uv run python main.py`."
                ) from error

            session_service = InMemorySessionService()
            application.state.session_service = session_service
            application.state.runner = Runner(
                app_name=config.app_name,
                agent=create_root_agent(config, irctc_client),
                session_service=session_service,
            )
        yield

    application = FastAPI(
        title="IRCTC ADK Assistant",
        version="0.1.0",
        description="Read-only rail travel assistant. Mock external data is enabled by default.",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Authorization"],
    )
    application.state.irctc_client = irctc_client
    application.state.mock_assistant = MockAssistant(irctc_client)
    application.state.runner = None
    application.state.session_service = None
    application.state.mock_sessions = MockSessionStore()

    @application.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "assistant_mode": config.assistant_mode}

    @application.get("/api/v1/stations")
    async def stations(q: str = Query(min_length=1, max_length=100)) -> list[dict]:
        return [station.model_dump() for station in search_stations(q)]

    @application.get("/api/v1/stations/nearest")
    async def nearest_stations(
        latitude: float = Query(ge=-90, le=90),
        longitude: float = Query(ge=-180, le=180),
        limit: int = Query(default=5, ge=1, le=20),
    ) -> list[dict[str, float | str]]:
        try:
            return find_nearest_stations_haversine(latitude, longitude, limit)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    @application.get("/api/v1/pnr/{pnr}", response_model=Pnr)
    async def pnr_status(pnr: str) -> Pnr:
        try:
            async with irctc_client.track_turn():
                return await check_pnr(irctc_client, pnr)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        except RuntimeError as error:
            raise HTTPException(status_code=502, detail=str(error)) from error

    async def create_chat_response(
        request: ChatRequest, metrics: TurnMetrics
    ) -> ChatResponse:
        agents = ["irctc_supervisor"]
        if config.assistant_mode == "adk":
            session_service = application.state.session_service
            runner = application.state.runner
            session = await session_service.get_session(
                app_name=config.app_name,
                user_id=request.user_id,
                session_id=request.session_id,
            )
            if session is None:
                await session_service.create_session(
                    app_name=config.app_name,
                    user_id=request.user_id,
                    session_id=request.session_id,
                )
            from google.genai import types

            events = []
            async for event in runner.run_async(
                user_id=request.user_id,
                session_id=request.session_id,
                new_message=types.Content(
                    role="user", parts=[types.Part(text=request.message)]
                ),
            ):
                events.append(event)
            reply = ""
            for event in events:
                author = getattr(event, "author", "")
                if author and author not in agents:
                    agents.append(author)
                content = getattr(event, "content", None)
                if content is not None and getattr(event, "is_final_response", lambda: False)():
                    reply = "".join(
                        part.text
                        for part in getattr(content, "parts", [])
                        if getattr(part, "text", None)
                    )
            session = await session_service.get_session(
                app_name=config.app_name,
                user_id=request.user_id,
                session_id=request.session_id,
            )
            state = getattr(session, "state", {}) if session else {}
            payload = payload_from_adk_state(state)
        else:
            result = await application.state.mock_assistant.respond(request)
            reply, payload, agents = result.reply, result.ui_payload, result.agents
            application.state.mock_sessions.record_turn(
                request.user_id, request.session_id, request.message, reply
            )

        return ChatResponse(
            session_id=request.session_id,
            reply=reply,
            ui_payload=payload,
            credits_used=metrics.credits_used,
            trace=TraceInfo(
                session_id=request.session_id,
                agents=agents,
                api_mode="mock" if config.mock_external_apis else "live",
                cached_calls=metrics.cached_calls,
                mock_calls=metrics.mock_calls,
                live_calls=metrics.live_calls,
            ),
        )

    async def event_stream(response: ChatResponse):
        for agent in response.trace.agents:
            payload = {"agent": agent, "session_id": response.session_id}
            yield f"event: trace\ndata: {json.dumps(payload)}\n\n"
        yield f"event: message\ndata: {response.model_dump_json()}\n\n"
        yield "event: done\ndata: {}\n\n"

    @application.post("/api/v1/chat")
    async def chat(
        request: ChatRequest,
        accept: str | None = Header(default=None),
    ):
        async with irctc_client.track_turn() as metrics:
            response = await create_chat_response(request, metrics)
        if accept and "text/event-stream" in accept:
            return StreamingResponse(
                event_stream(response),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )
        return response

    return application


app = create_app()

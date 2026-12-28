def create_root_agent(settings, client):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    if settings.assistant_mode != "adk":
        raise RuntimeError("Google ADK agent requested while ASSISTANT_MODE is not 'adk'")
    if not settings.google_api_key and not settings.google_genai_use_vertexai:
        raise RuntimeError("Set GOOGLE_API_KEY or enable Vertex AI to use ADK mode")
    try:
        from google.adk.agents import LlmAgent
    except ImportError as error:
        raise RuntimeError(
            "Install the optional ADK dependencies with `uv sync --extra adk`"
        ) from error

    from app.adk.agents.availability import create_agent as create_availability_agent
    from app.adk.agents.geo_transit import create_agent as create_geo_agent
    from app.adk.agents.pnr_status import create_agent as create_pnr_agent
    from app.adk.agents.rail_discovery import create_agent as create_rail_agent
    from app.adk.callbacks import after_tool_callback, before_tool_callback

    def current_ist_date() -> str:
        """Return today's calendar date in the Asia/Kolkata timezone."""
        return datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()

    return LlmAgent(
        name="irctc_supervisor",
        model=settings.google_model,
        output_key="final_summary",
        instruction=(
            "You are a read-only Indian Railways travel assistant. Never book or pay. "
            "For train search, availability, or Tatkal requests, ask for a journey date "
            "before calling tools if it is missing. Interpret relative dates using the "
            "Asia/Kolkata timezone and use current_ist_date for relative dates. If a station "
            "cannot be found or no direct train is available, delegate to geo_transit_agent "
            "to suggest nearby stations before concluding. Delegate to the specialized sub-agent. "
            "Do not invent train, fare, PNR, or transit data. Explain that mock results are "
            "demonstration data when the connected API is mocked."
        ),
        tools=[current_ist_date],
        sub_agents=[
            create_rail_agent(settings.google_model, client),
            create_availability_agent(settings.google_model, client),
            create_pnr_agent(settings.google_model, client),
            create_geo_agent(settings.google_model),
        ],
        before_tool_callback=before_tool_callback,
        after_tool_callback=after_tool_callback,
    )

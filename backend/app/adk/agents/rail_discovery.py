def create_agent(model: str, client):
    from google.adk.agents import LlmAgent
    from google.adk.tools import ToolContext

    async def find_trains_tool(
        from_station: str, to_station: str, date: str, tool_context: ToolContext
    ) -> list[dict]:
        """Find trains between two station codes for an ISO journey date."""
        from app.adk.tools.rail_tools import find_trains

        trains = await find_trains(client, from_station, to_station, date)
        result = [train.model_dump() for train in trains]
        tool_context.state["ui_trains"] = result
        return result

    async def search_stations_tool(query: str, tool_context: ToolContext) -> list[dict]:
        """Search Indian Railway stations by code, name, or city."""
        from app.adk.tools.rail_tools import search_stations

        result = [station.model_dump() for station in search_stations(query)]
        tool_context.state["ui_stations"] = result
        return result

    async def get_station_info_tool(station_code: str) -> dict | None:
        """Get details and coordinates for a station code from the local index."""
        from app.adk.tools.rail_tools import get_station_info

        station = get_station_info(station_code)
        return station.model_dump() if station else None

    async def get_train_schedule_tool(train_number: str) -> dict:
        """Get the stop schedule for a train number."""
        from app.adk.tools.rail_tools import get_train_schedule

        return await get_train_schedule(client, train_number)

    return LlmAgent(
        name="rail_discovery_agent",
        model=model,
        output_key="trains_data",
        instruction=(
            "Help with Indian train discovery. Confirm station codes from search results. "
            "Never search for a train without a journey date. State clearly when no direct "
            "train is found; do not invent results."
        ),
        tools=[
            search_stations_tool,
            get_station_info_tool,
            find_trains_tool,
            get_train_schedule_tool,
        ],
    )

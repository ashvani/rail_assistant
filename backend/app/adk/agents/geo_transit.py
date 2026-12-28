def create_agent(model: str):
    from google.adk.agents import LlmAgent
    from google.adk.tools import ToolContext

    def nearest_stations_tool(
        latitude: float,
        longitude: float,
        tool_context: ToolContext,
        limit: int = 5,
    ) -> list[dict]:
        """Find nearby indexed stations using straight-line distance in kilometers."""
        from app.adk.tools.geo_tools import find_nearest_stations_haversine

        result = find_nearest_stations_haversine(latitude, longitude, limit)
        tool_context.state["ui_nearest_stations"] = result
        return result

    def geocode_place_tool(place: str) -> dict | None:
        """Look up a place in the bundled mock station index."""
        from app.adk.tools.geo_tools import geocode_place

        point = geocode_place(place)
        return {"latitude": point[0], "longitude": point[1]} if point else None

    def route_tool(origin: str, destination: str, tool_context: ToolContext) -> dict:
        """Estimate road distance and travel time using mock geocoding and routing."""
        from app.adk.tools.geo_tools import get_road_route

        result = get_road_route(origin, destination).model_dump()
        tool_context.state["ui_transit"] = result
        return result

    return LlmAgent(
        name="geo_transit_agent",
        model=model,
        output_key="transit_data",
        instruction=(
            "Help users find indexed nearby stations and approximate transit routes. "
            "Clearly label the bundled station index and route estimates as mock data."
        ),
        tools=[geocode_place_tool, nearest_stations_tool, route_tool],
    )

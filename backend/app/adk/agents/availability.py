def create_agent(model: str, client):
    from google.adk.agents import LlmAgent
    from google.adk.tools import ToolContext

    async def check_availability_tool(
        train_number: str,
        journey_date: str,
        travel_classes: list[str],
        tool_context: ToolContext,
        quota: str = "GN",
    ) -> list[dict]:
        """Check seat availability for one or more classes; quota is GN or TQ."""
        from app.adk.tools.fare_tools import get_multi_class_availability

        results = await get_multi_class_availability(
            client, train_number, journey_date, travel_classes, quota
        )
        serialized = [result.model_dump() for result in results]
        tool_context.state["ui_availability"] = serialized
        return serialized

    async def get_fare_tool(
        train_number: str,
        travel_class: str,
        tool_context: ToolContext,
        quota: str = "GN",
    ) -> dict:
        """Get fare and show any Tatkal surcharge separately."""
        from app.adk.tools.fare_tools import get_fare

        result = (await get_fare(client, train_number, travel_class, quota)).model_dump()
        tool_context.state["ui_fares"] = [result]
        return result

    return LlmAgent(
        name="availability_tatkal_agent",
        model=model,
        output_key="availability_data",
        instruction=(
            "Check availability and fares only for a supplied train and journey date. "
            "Explain that Tatkal generally opens at 10:00 AM IST for AC classes and "
            "11:00 AM IST for non-AC classes on the day before travel; availability is "
            "not a booking or guarantee."
        ),
        tools=[check_availability_tool, get_fare_tool],
    )

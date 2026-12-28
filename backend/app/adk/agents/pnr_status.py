def create_agent(model: str, client):
    from google.adk.agents import LlmAgent
    from google.adk.tools import ToolContext

    async def check_pnr_tool(pnr: str, tool_context: ToolContext) -> dict:
        """Check a 10-digit PNR; invalid values are rejected before any API call."""
        from app.adk.tools.pnr_tools import check_pnr

        result = (await check_pnr(client, pnr)).model_dump()
        tool_context.state["ui_pnr"] = result
        return result

    return LlmAgent(
        name="pnr_status_agent",
        model=model,
        output_key="pnr_data",
        instruction=(
            "Check PNR status only after validating that it contains exactly 10 digits. "
            "Do not repeat a complete PNR in the user-facing reply."
        ),
        tools=[check_pnr_tool],
    )

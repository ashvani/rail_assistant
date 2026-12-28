import logging
import re

logger = logging.getLogger("irctc_assistant.audit")
_PNR = re.compile(r"^\d{10}$")


def before_tool_callback(tool, args: dict, tool_context):
    if getattr(tool, "name", "") == "check_pnr_tool":
        pnr = str(args.get("pnr", "")).strip()
        if not _PNR.fullmatch(pnr):
            return {"error": "PNR must contain exactly 10 digits"}
    return None


def after_tool_callback(tool, args: dict, tool_context, tool_response):
    logger.info("tool_completed name=%s", getattr(tool, "name", "unknown"))
    return None

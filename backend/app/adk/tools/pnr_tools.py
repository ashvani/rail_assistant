import re

from app.adk.tools.irctc_client import IRCTCClient
from app.schemas.rail import Pnr

PNR_PATTERN = re.compile(r"^\d{10}$")


async def check_pnr(client: IRCTCClient, pnr: str) -> Pnr:
    normalized = pnr.strip()
    if not PNR_PATTERN.fullmatch(normalized):
        raise ValueError("PNR must contain exactly 10 digits")
    result = await client.request(f"/pnr/{normalized}")
    if isinstance(result, dict) and isinstance(result.get("data"), dict):
        data = result["data"]
        if "pnr" not in data:
            data = {**data, "pnr": normalized}
        return Pnr.model_validate({
            "pnr": data.get("pnr", normalized),
            "status": data.get("status", data.get("pnrStatus", "UNKNOWN")),
            "train_number": str(data.get("trainNumber", data.get("train_number", ""))),
            "train_name": str(data.get("trainName", data.get("train_name", ""))),
            "journey_date": str(data.get("journeyDate", data.get("journey_date", ""))),
            "from_station": str(data.get("fromStation", data.get("from_station", ""))),
            "to_station": str(data.get("toStation", data.get("to_station", ""))),
            "passengers": data.get("passengers", []),
        })
    return Pnr.model_validate(result)

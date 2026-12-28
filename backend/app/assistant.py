import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from app.adk.tools.fare_tools import get_availability, get_fare
from app.adk.tools.geo_tools import (
    find_nearest_stations_haversine,
    geocode_place,
    get_road_route,
)
from app.adk.tools.irctc_client import IRCTCClient
from app.adk.tools.pnr_tools import check_pnr
from app.adk.tools.rail_tools import find_trains, get_station_info, search_stations
from app.schemas.api import ChatRequest
from app.schemas.rail import Pnr, UiPayload

_DATE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
_PNR = re.compile(r"(?<!\d)(\d{10})(?!\d)")
_TRAIN_NUMBER = re.compile(r"\b(\d{5})\b")
_ROUTE = re.compile(r"\bfrom\s+(.+?)\s+to\s+(.+?)(?:\s+on\b|\s+for\b|[?.!,]|$)", re.I)
_CLASS = re.compile(r"\b(1A|2A|3A|3E|SL|CC|EC|2S)\b", re.I)


def normalize_journey_date(message: str) -> str | None:
    date_match = _DATE.search(message)
    if date_match:
        try:
            return date.fromisoformat(date_match.group(1)).isoformat()
        except ValueError:
            return None
    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    normalized = message.casefold()
    if "day after tomorrow" in normalized:
        return (today + timedelta(days=2)).isoformat()
    if "tomorrow" in normalized:
        return (today + timedelta(days=1)).isoformat()
    if "today" in normalized:
        return today.isoformat()
    return None


@dataclass
class AssistantResult:
    reply: str
    ui_payload: UiPayload = field(default_factory=UiPayload)
    agents: list[str] = field(default_factory=lambda: ["irctc_supervisor"])


class MockAssistant:
    def __init__(self, client: IRCTCClient) -> None:
        self.client = client

    async def respond(self, request: ChatRequest) -> AssistantResult:
        message = request.message
        pnr_match = _PNR.search(message)
        if pnr_match:
            pnr = await check_pnr(self.client, pnr_match.group(1))
            mode_text = "Live PNR result" if not self.client.settings.mock_external_apis else "Mock PNR status"
            return AssistantResult(
                reply=(
                    f"{mode_text}: {pnr.status} for {pnr.train_name} "
                    f"({pnr.train_number}), {pnr.journey_date}. "
                    + (
                        "PNR data is provided by the live IRCTC API."
                        if not self.client.settings.mock_external_apis
                        else "The PNR is demonstration data."
                    )
                ),
                ui_payload=UiPayload(pnr=pnr),
                agents=["irctc_supervisor", "pnr_status_agent"],
            )

        if "nearest" in message.casefold() or "near me" in message.casefold():
            place_match = re.search(r"\bnear(?:\s+me)?\s+(.+?)(?:[?.!,]|$)", message, re.I)
            place = place_match.group(1).strip() if place_match else ""
            point = geocode_place(place) if place else None
            if point is None:
                return AssistantResult(
                    "Tell me a supported city or station so I can find nearby stations.",
                    agents=["irctc_supervisor", "geo_transit_agent"],
                )
            nearest = find_nearest_stations_haversine(*point)
            return AssistantResult(
                f"Here are the nearest indexed stations to {place}. Distances are mock estimates.",
                ui_payload=UiPayload(nearest_stations=nearest),
                agents=["irctc_supervisor", "geo_transit_agent"],
            )

        route_match = _ROUTE.search(message)
        if route_match and any(word in message.casefold() for word in ("route", "road", "drive")):
            origin, destination = (part.strip() for part in route_match.groups())
            route = get_road_route(origin, destination)
            return AssistantResult(
                f"Mock route estimate: {route.distance_km} km, about "
                f"{route.duration_minutes} minutes. {route.advice}",
                ui_payload=UiPayload(transit=route),
                agents=["irctc_supervisor", "geo_transit_agent"],
            )

        if "availability" in message.casefold() or "fare" in message.casefold():
            number = _TRAIN_NUMBER.search(message)
            journey_date = normalize_journey_date(message)
            if journey_date is None:
                return AssistantResult(
                    "What is your journey date? Please provide it as YYYY-MM-DD.",
                    agents=["irctc_supervisor", "availability_tatkal_agent"],
                )
            if number is None:
                return AssistantResult(
                    "Which train number should I check?",
                    agents=["irctc_supervisor", "availability_tatkal_agent"],
                )
            train_number = number.group(1)
            travel_class = (_CLASS.search(message).group(1).upper()
                            if _CLASS.search(message) else "SL")
            quota = "TQ" if "tatkal" in message.casefold() else "GN"
            from_station = None
            to_station = None
            if route_match:
                from_text, to_text = (part.strip() for part in route_match.groups())
                from_match = get_station_info(from_text) or next(iter(search_stations(from_text)), None)
                to_match = get_station_info(to_text) or next(iter(search_stations(to_text)), None)
                if from_match:
                    from_station = from_match.code
                if to_match:
                    to_station = to_match.code
            payload = UiPayload()
            if "availability" in message.casefold():
                payload.availability = [
                    await get_availability(
                        self.client,
                        train_number,
                        journey_date,
                        travel_class,
                        quota,
                        from_station,
                        to_station,
                    )
                ]
            if "fare" in message.casefold():
                payload.fares = [
                    await get_fare(
                        self.client,
                        train_number,
                        travel_class,
                        quota,
                        from_station,
                        to_station,
                    )
                ]
            tatkal_note = (
                " Tatkal generally opens at 10:00 AM IST for AC classes and 11:00 AM IST "
                "for non-AC classes on the day before travel."
                if quota == "TQ"
                else ""
            )
            return AssistantResult(
                (
                    "These are live IRCTC API results; availability is not a booking "
                    f"guarantee.{tatkal_note}"
                    if not self.client.settings.mock_external_apis
                    else "These are mock results for demonstration; availability is not a booking "
                    f"guarantee.{tatkal_note}"
                ),
                ui_payload=payload,
                agents=["irctc_supervisor", "availability_tatkal_agent"],
            )

        if route_match:
            from_text, to_text = (part.strip() for part in route_match.groups())
            from_station = get_station_info(from_text) or next(
                iter(search_stations(from_text)), None
            )
            to_station = get_station_info(to_text) or next(iter(search_stations(to_text)), None)
            if from_station is None or to_station is None:
                return AssistantResult(
                    "I couldn't identify one of those stations. Try a station name or station code.",
                    agents=["irctc_supervisor", "rail_discovery_agent"],
                )
            journey_date = normalize_journey_date(message)
            if journey_date is None:
                return AssistantResult(
                    "What is your journey date? Please provide it as YYYY-MM-DD.",
                    agents=["irctc_supervisor", "rail_discovery_agent"],
                )
            trains = await find_trains(
                self.client, from_station.code, to_station.code, journey_date
            )
            nearest = []
            agents = ["irctc_supervisor", "rail_discovery_agent"]
            if not trains:
                nearest = find_nearest_stations_haversine(
                    to_station.latitude, to_station.longitude, limit=3
                )
                agents.append("geo_transit_agent")
            reply = (
                f"I found {len(trains)} "
                + ("live " if not self.client.settings.mock_external_apis else "mock ")
                + f"train(s) from {from_station.name} "
                f"to {to_station.name} for {journey_date}."
                if trains
                else f"No direct "
                + ("live " if not self.client.settings.mock_external_apis else "mock ")
                + f"trains found from {from_station.name} "
                f"to {to_station.name} for {journey_date}. Here are nearby station "
                "alternatives around your destination."
            )
            return AssistantResult(
                reply,
                ui_payload=UiPayload(trains=trains, nearest_stations=nearest),
                agents=agents,
            )

        return AssistantResult(
            "I can help find trains, check a train's availability or fare, look up a PNR, "
            "or find nearby stations. Mock data is enabled."
        )


def payload_from_adk_state(state: dict) -> UiPayload:
    values = {}
    for key, target in (
        ("ui_trains", "trains"),
        ("ui_stations", "stations"),
        ("ui_availability", "availability"),
        ("ui_fares", "fares"),
        ("ui_pnr", "pnr"),
        ("ui_nearest_stations", "nearest_stations"),
        ("ui_transit", "transit"),
    ):
        value = state.get(key)
        if value:
            values[target] = value
    return UiPayload.model_validate(values)

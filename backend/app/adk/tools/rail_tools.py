import json
from pathlib import Path

from app.adk.tools.irctc_client import IRCTCClient
from app.schemas.rail import Station, Train

STATIONS_PATH = Path(__file__).resolve().parents[2] / "data" / "stations_lat_lng.json"
TRAINS = [
    Train(
        number="12951",
        name="Mumbai Rajdhani Express",
        source="NDLS",
        destination="MMCT",
        departure="16:55",
        arrival="08:35",
        duration="15h 40m",
        runs_on=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    ),
    Train(
        number="12002",
        name="Bhopal Shatabdi Express",
        source="NDLS",
        destination="BPL",
        departure="06:00",
        arrival="14:25",
        duration="8h 25m",
        runs_on=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    ),
    Train(
        number="12627",
        name="Karnataka Express",
        source="NDLS",
        destination="SBC",
        departure="20:20",
        arrival="06:40",
        duration="34h 20m",
        runs_on=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    ),
    Train(
        number="12007",
        name="Mysuru Shatabdi Express",
        source="SBC",
        destination="MAS",
        departure="06:00",
        arrival="13:00",
        duration="7h",
        runs_on=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    ),
]


def load_stations() -> list[Station]:
    return [Station.model_validate(item) for item in json.loads(STATIONS_PATH.read_text())]


def search_stations(query: str) -> list[Station]:
    normalized = query.strip().casefold()
    if not normalized:
        return []
    return [
        station
        for station in load_stations()
        if normalized in station.code.casefold()
        or normalized in station.name.casefold()
        or normalized in station.city.casefold()
    ][:10]


def get_station_info(station_code: str) -> Station | None:
    code = station_code.strip().upper()
    return next((station for station in load_stations() if station.code == code), None)


async def find_trains(
    client: IRCTCClient, from_station: str, to_station: str, date: str
) -> list[Train]:
    result = await client.request(
        "/trains/search",
        {"from": from_station.upper(), "to": to_station.upper(), "date": date},
    )
    if client.settings.mock_external_apis:
        return [
            train
            for train in TRAINS
            if train.source == from_station.upper() and train.destination == to_station.upper()
        ]

    data = result.get("data", []) if isinstance(result, dict) else result
    if not isinstance(data, list):
        return []

    trains: list[Train] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        duration = item.get("durationStr")
        if isinstance(duration, str) and ":" in duration:
            hours, minutes = duration.split(":", 1)
            duration = f"{int(hours)}h {int(minutes)}m"
        trains.append(
            Train(
                number=str(item.get("trainNo", "")),
                name=str(item.get("trainName", "")),
                source=str(item.get("fromStation", from_station)).upper(),
                destination=str(item.get("toStation", to_station)).upper(),
                departure=str(item.get("departure", "")),
                arrival=str(item.get("arrival", "")),
                duration=str(duration or ""),
                runs_on=[str(day) for day in item.get("runningDays", [])],
            )
        )
    return trains


async def get_train_schedule(client: IRCTCClient, train_number: str) -> dict:
    return await client.request(f"/trains/{train_number}/schedule")

import asyncio

from app.adk.tools.irctc_client import IRCTCClient
from app.schemas.rail import Availability, Fare


async def get_availability(
    client: IRCTCClient,
    train_number: str,
    journey_date: str,
    travel_class: str,
    quota: str = "GN",
    from_station: str | None = None,
    to_station: str | None = None,
) -> Availability:
    params: dict[str, str] = {
        "date": journey_date,
        "class": travel_class,
        "quota": quota,
    }
    if from_station:
        params["from"] = from_station
    if to_station:
        params["to"] = to_station
    result = await client.request(
        f"/trains/{train_number}/availability",
        params,
    )
    data = result.get("data", result) if isinstance(result, dict) else result
    if isinstance(data, list) and data:
        data = data[0]
    if not isinstance(data, dict):
        data = {}
    return Availability(
        train_number=train_number,
        journey_date=journey_date,
        travel_class=travel_class,
        quota=quota,
        status=str(data.get("status", data.get("availability", "AVAILABLE"))),
        seats=data.get("seats", data.get("availableSeats")),
    )


async def get_fare(
    client: IRCTCClient,
    train_number: str,
    travel_class: str,
    quota: str = "GN",
    from_station: str | None = None,
    to_station: str | None = None,
) -> Fare:
    params: dict[str, str] = {"class": travel_class, "quota": quota}
    if from_station:
        params["from"] = from_station
    if to_station:
        params["to"] = to_station
    result = await client.request(
        f"/trains/{train_number}/fare", params
    )
    data = result.get("data", result) if isinstance(result, dict) else result
    if not isinstance(data, dict):
        data = {}
    base = float(data.get("base_fare", data.get("baseFare", data.get("fare", 0))))
    reservation = float(data.get("reservation_charge", data.get("reservationCharge", 0)))
    tatkal = float(data.get("tatkal_surcharge", data.get("tatkalSurcharge", 0))) if quota == "TQ" else 0
    return Fare(
        train_number=train_number,
        travel_class=travel_class,
        quota=quota,
        base_fare=base,
        reservation_charge=reservation,
        tatkal_surcharge=tatkal,
        total=base + reservation + tatkal,
    )


async def get_multi_class_availability(
    client: IRCTCClient,
    train_number: str,
    journey_date: str,
    travel_classes: list[str],
    quota: str = "GN",
) -> list[Availability]:
    return await asyncio.gather(
        *(
            get_availability(client, train_number, journey_date, travel_class, quota)
            for travel_class in travel_classes
        )
    )

import math

from app.adk.tools.rail_tools import load_stations
from app.schemas.rail import Station, TransitRoute


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_km = 6371.0088
    lat1_rad, lat2_rad = math.radians(lat1), math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    value = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
    )
    return 2 * radius_km * math.asin(math.sqrt(value))


def find_nearest_stations_haversine(
    latitude: float, longitude: float, limit: int = 5
) -> list[dict[str, float | str]]:
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise ValueError("Latitude or longitude is out of range")
    if not 1 <= limit <= 20:
        raise ValueError("Limit must be between 1 and 20")
    stations = load_stations()
    ordered = sorted(
        stations,
        key=lambda station: haversine_km(
            latitude, longitude, station.latitude, station.longitude
        ),
    )
    return [
        {
            "code": station.code,
            "name": station.name,
            "distance_km": round(
                haversine_km(latitude, longitude, station.latitude, station.longitude), 2
            ),
        }
        for station in ordered[:limit]
    ]


def geocode_place(place: str) -> tuple[float, float] | None:
    query = place.strip().casefold()
    station = next(
        (
            item
            for item in load_stations()
            if query in {item.name.casefold(), item.city.casefold(), item.code.casefold()}
        ),
        None,
    )
    return (station.latitude, station.longitude) if station else None


def get_road_route(origin: str, destination: str) -> TransitRoute:
    origin_point = geocode_place(origin)
    destination_point = geocode_place(destination)
    if origin_point is None or destination_point is None:
        raise ValueError("Mock geocoder could not find one or both places")
    distance_km = haversine_km(*origin_point, *destination_point) * 1.25
    duration_minutes = round(distance_km / 35 * 60)
    return TransitRoute(
        origin=origin,
        destination=destination,
        distance_km=round(distance_km, 1),
        duration_minutes=duration_minutes,
        advice="Mock estimate only. Check local metro, bus, and cab options before travel.",
    )

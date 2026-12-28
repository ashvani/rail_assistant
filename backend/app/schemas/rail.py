from pydantic import BaseModel, Field


class Station(BaseModel):
    code: str
    name: str
    city: str
    latitude: float
    longitude: float


class Train(BaseModel):
    number: str
    name: str
    source: str
    destination: str
    departure: str
    arrival: str
    duration: str
    runs_on: list[str] = Field(default_factory=list)


class Availability(BaseModel):
    train_number: str
    journey_date: str
    travel_class: str
    quota: str
    status: str
    seats: int | None = None


class Fare(BaseModel):
    train_number: str
    travel_class: str
    quota: str
    base_fare: float
    reservation_charge: float
    tatkal_surcharge: float = 0
    total: float
    currency: str = "INR"


class Pnr(BaseModel):
    pnr: str
    status: str
    train_number: str
    train_name: str
    journey_date: str
    from_station: str
    to_station: str
    passengers: list[dict[str, str]]


class TransitRoute(BaseModel):
    origin: str
    destination: str
    distance_km: float
    duration_minutes: int
    advice: str


class UiPayload(BaseModel):
    trains: list[Train] = Field(default_factory=list)
    availability: list[Availability] = Field(default_factory=list)
    fares: list[Fare] = Field(default_factory=list)
    pnr: Pnr | None = None
    stations: list[Station] = Field(default_factory=list)
    nearest_stations: list[dict[str, float | str]] = Field(default_factory=list)
    transit: TransitRoute | None = None

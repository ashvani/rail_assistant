export interface Station {
  code: string;
  name: string;
  city: string;
  latitude: number;
  longitude: number;
}

export interface Train {
  number: string;
  name: string;
  source: string;
  destination: string;
  departure: string;
  arrival: string;
  duration: string;
  runs_on: string[];
}

export interface Availability {
  train_number: string;
  journey_date: string;
  travel_class: string;
  quota: string;
  status: string;
  seats: number | null;
}

export interface Fare {
  train_number: string;
  travel_class: string;
  quota: string;
  base_fare: number;
  reservation_charge: number;
  tatkal_surcharge: number;
  total: number;
  currency: string;
}

export interface Pnr {
  pnr: string;
  status: string;
  train_number: string;
  train_name: string;
  journey_date: string;
  from_station: string;
  to_station: string;
  passengers: Array<Record<string, string>>;
}

export interface TransitRoute {
  origin: string;
  destination: string;
  distance_km: number;
  duration_minutes: number;
  advice: string;
}

export interface UiPayload {
  trains: Train[];
  availability: Availability[];
  fares: Fare[];
  pnr: Pnr | null;
  stations: Station[];
  nearest_stations: Array<{ code: string; name: string; distance_km: number }>;
  transit: TransitRoute | null;
}

export interface ChatResponse {
  session_id: string;
  reply: string;
  ui_payload: UiPayload;
  credits_used: number;
  trace: {
    session_id: string;
    agents: string[];
    api_mode: "mock" | "live";
    cached_calls: number;
    mock_calls: number;
    live_calls: number;
  };
}

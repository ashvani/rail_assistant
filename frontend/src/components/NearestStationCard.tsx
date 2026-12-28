import type { TransitRoute, UiPayload } from "../types/rail";

interface Props {
  stations: UiPayload["nearest_stations"];
  transit: TransitRoute | null;
}

export function NearestStationCard({ stations, transit }: Props) {
  if (!stations.length && !transit) return null;
  return (
    <section className="result-card" aria-label="Nearby stations and transit">
      <h2>Nearby stations &amp; transit</h2>
      {stations.map((station) => (
        <p key={station.code}>
          {station.name} ({station.code}) · {station.distance_km} km
        </p>
      ))}
      {transit && (
        <p>
          {transit.origin} to {transit.destination}: {transit.distance_km} km, about{" "}
          {transit.duration_minutes} minutes.
        </p>
      )}
      <p className="mock-note">Station index and route estimates are mock data.</p>
    </section>
  );
}

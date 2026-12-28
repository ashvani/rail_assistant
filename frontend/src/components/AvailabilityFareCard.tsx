import type { Availability, Fare } from "../types/rail";

interface Props {
  availability: Availability[];
  fares: Fare[];
}

export function AvailabilityFareCard({ availability, fares }: Props) {
  if (!availability.length && !fares.length) return null;
  return (
    <section className="result-card" aria-label="Availability and fare">
      <h2>Availability &amp; fare</h2>
      {availability.map((item) => (
        <p key={`${item.train_number}-${item.travel_class}-${item.quota}`}>
          Train {item.train_number} · {item.travel_class} · {item.quota}:{" "}
          <strong>{item.status}</strong>
          {item.seats !== null ? ` (${item.seats} seats)` : ""}
        </p>
      ))}
      {fares.map((fare) => (
        <p key={`${fare.train_number}-${fare.travel_class}-${fare.quota}`}>
          Train {fare.train_number} · {fare.travel_class} total:{" "}
          <strong>
            {fare.currency} {fare.total.toFixed(2)}
          </strong>
          {fare.tatkal_surcharge > 0
            ? ` (includes ${fare.tatkal_surcharge.toFixed(2)} Tatkal surcharge)`
            : ""}
        </p>
      ))}
      <p className="mock-note">Mock values only; availability is not a booking guarantee.</p>
    </section>
  );
}

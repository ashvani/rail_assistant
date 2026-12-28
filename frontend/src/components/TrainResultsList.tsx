import type { Train } from "../types/rail";

export function TrainResultsList({ trains }: { trains: Train[] }) {
  if (!trains.length) return null;
  return (
    <section className="result-card" aria-label="Train results">
      <h2>Trains</h2>
      {trains.map((train) => (
        <article className="train-row" key={train.number}>
          <div>
            <strong>{train.name}</strong>
            <span>{train.number}</span>
          </div>
          <div>
            <span>{train.source}</span>
            <strong>{train.departure}</strong>
          </div>
          <div>
            <span>{train.destination}</span>
            <strong>{train.arrival}</strong>
          </div>
          <span className="muted">{train.duration}</span>
        </article>
      ))}
      <p className="mock-note">Demonstration train data.</p>
    </section>
  );
}

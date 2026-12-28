import type { Pnr } from "../types/rail";

export function PnrStatusCard({ pnr }: { pnr: Pnr | null }) {
  if (!pnr) return null;
  return (
    <section className="result-card" aria-label="PNR status">
      <h2>PNR status</h2>
      <p>
        <strong>{pnr.status}</strong> · {pnr.train_name} ({pnr.train_number})
      </p>
      <p>
        {pnr.from_station} to {pnr.to_station} · {pnr.journey_date}
      </p>
      <p className="mock-note">Mock PNR response. The PNR is not shown in this summary.</p>
    </section>
  );
}

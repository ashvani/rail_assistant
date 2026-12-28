import { useMemo, useState } from "react";

import { sendChatMessage } from "../api/client";
import type { ChatResponse } from "../types/rail";
import { AvailabilityFareCard } from "./AvailabilityFareCard";
import { NearestStationCard } from "./NearestStationCard";
import { PnrStatusCard } from "./PnrStatusCard";
import { QuickActionForm } from "./QuickActionForm";
import { TrainResultsList } from "./TrainResultsList";

interface Message {
  role: "user" | "assistant";
  text: string;
}

export function ChatWorkspace() {
  const sessionId = useMemo(() => crypto.randomUUID(), []);
  const [messages, setMessages] = useState<Message[]>([]);
  const [response, setResponse] = useState<ChatResponse | null>(null);
  const [activeAgent, setActiveAgent] = useState("idle");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function send(message: string) {
    setBusy(true);
    setError(null);
    setActiveAgent("irctc_supervisor");
    setMessages((current) => [...current, { role: "user", text: message }]);
    try {
      const result = await sendChatMessage(
        { message, user_id: "demo-user", session_id: sessionId },
        { onAgent: setActiveAgent },
      );
      setResponse(result);
      setMessages((current) => [...current, { role: "assistant", text: result.reply }]);
      setActiveAgent(result.trace.agents[result.trace.agents.length - 1] ?? "irctc_supervisor");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "The request failed.");
      setActiveAgent("error");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="workspace">
      <header className="topbar">
        <div>
          <p className="eyebrow">IRCTC ADK ASSISTANT</p>
          <h1>Plan your rail journey</h1>
          <p className="subtitle">Train discovery, fares, PNR status, and nearby stations.</p>
        </div>
        <div className="trace-pill" aria-live="polite">
          <span className="status-dot" />
          <span>Session {sessionId.slice(0, 8)}</span>
          <span>Agent: {activeAgent}</span>
          <span>Credits: {response?.credits_used ?? 0}</span>
          <span>
            {response?.trace.cached_calls ?? 0} cached ·{" "}
            {response?.trace.live_calls ?? 0} live
          </span>
        </div>
      </header>

      <div className="content">
        <section className="conversation" aria-label="Conversation">
          {messages.length === 0 && (
            <div className="welcome-card">
              <span className="welcome-icon" aria-hidden="true">
                ↗
              </span>
              <h2>Where would you like to go?</h2>
              <p>
                Ask for trains with a journey date, check a PNR, or explore nearby
                stations. This prototype uses mock external API responses.
              </p>
            </div>
          )}
          {messages.map((message, index) => (
            <article className={`message ${message.role}`} key={`${index}-${message.role}`}>
              <span className="message-role">
                {message.role === "user" ? "You" : "Assistant"}
              </span>
              <p>{message.text}</p>
            </article>
          ))}
          {busy && <p className="loading" role="status">Checking mock rail data…</p>}
          {error && <p className="error-message" role="alert">{error}</p>}
        </section>

        {response && (
          <aside className="results" aria-label="Journey results">
            <TrainResultsList trains={response.ui_payload.trains} />
            <AvailabilityFareCard
              availability={response.ui_payload.availability}
              fares={response.ui_payload.fares}
            />
            <PnrStatusCard pnr={response.ui_payload.pnr} />
            <NearestStationCard
              stations={response.ui_payload.nearest_stations}
              transit={response.ui_payload.transit}
            />
          </aside>
        )}

        <QuickActionForm disabled={busy} onSend={send} />
      </div>
    </main>
  );
}

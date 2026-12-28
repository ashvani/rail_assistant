import { useState, type FormEvent } from "react";

interface QuickActionFormProps {
  disabled: boolean;
  onSend: (message: string) => void;
}

const examples = [
  "Find trains from Delhi to Mumbai tomorrow",
  "Check availability for train 12951 tomorrow 3A",
  "Check PNR 1234567890",
];

export function QuickActionForm({ disabled, onSend }: QuickActionFormProps) {
  const [message, setMessage] = useState("");

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = message.trim();
    if (!value || disabled) return;
    onSend(value);
    setMessage("");
  }

  return (
    <section className="composer">
      <div className="quick-actions" aria-label="Example requests">
        {examples.map((example) => (
          <button
            className="quick-action"
            disabled={disabled}
            key={example}
            onClick={() => onSend(example)}
            type="button"
          >
            {example}
          </button>
        ))}
      </div>
      <form className="message-form" onSubmit={submit}>
        <label className="sr-only" htmlFor="message">
          Ask about your rail journey
        </label>
        <input
          autoComplete="off"
          id="message"
          maxLength={4000}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Ask about trains, availability, fares, or PNR"
          value={message}
        />
        <button disabled={disabled || !message.trim()} type="submit">
          Send
        </button>
      </form>
      <p className="disclaimer">Read-only demo. Booking and payments are not supported.</p>
    </section>
  );
}

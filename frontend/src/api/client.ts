import type { ChatResponse, Station } from "../types/rail";

export interface ChatRequest {
  message: string;
  user_id: string;
  session_id: string;
}

export interface ChatStreamHandlers {
  onAgent?: (agent: string) => void;
}

async function responseError(response: Response): Promise<Error> {
  const body = await response.json().catch(() => null);
  const detail =
    body && typeof body.detail === "string" ? body.detail : response.statusText;
  return new Error(detail || `Request failed (${response.status})`);
}

export async function sendChatMessage(
  request: ChatRequest,
  handlers: ChatStreamHandlers = {},
): Promise<ChatResponse> {
  const response = await fetch("/api/v1/chat", {
    method: "POST",
    headers: {
      Accept: "text/event-stream",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
  });
  if (!response.ok) throw await responseError(response);
  if (!response.body) throw new Error("The server returned an empty response stream.");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let eventName = "";
  let result: ChatResponse | undefined;

  const handleLine = (line: string) => {
    if (line.startsWith("event:")) {
      eventName = line.slice(6).trim();
      return;
    }
    if (!line.startsWith("data:")) return;
    const data = line.slice(5).trim();
    if (eventName === "trace") {
      const event = JSON.parse(data) as { agent?: string };
      if (event.agent) handlers.onAgent?.(event.agent);
    } else if (eventName === "message") {
      result = JSON.parse(data) as ChatResponse;
    }
    eventName = "";
  };

  while (true) {
    const { value, done } = await reader.read();
    buffer += decoder.decode(value, { stream: !done });
    const lines = buffer.split(/\r?\n/);
    buffer = lines.pop() ?? "";
    lines.forEach(handleLine);
    if (done) break;
  }
  if (!result) throw new Error("The server stream ended without a chat response.");
  return result;
}

export async function autocompleteStations(query: string): Promise<Station[]> {
  const response = await fetch(`/api/v1/stations?q=${encodeURIComponent(query)}`);
  if (!response.ok) throw await responseError(response);
  return (await response.json()) as Station[];
}

export async function checkPnr(pnr: string) {
  const response = await fetch(`/api/v1/pnr/${encodeURIComponent(pnr)}`);
  if (!response.ok) throw await responseError(response);
  return response.json();
}

import re


class MockSessionStore:
    def __init__(self, max_messages: int = 40) -> None:
        self.max_messages = max_messages
        self._sessions: dict[tuple[str, str], list[dict[str, str]]] = {}

    def record_turn(
        self, user_id: str, session_id: str, user_message: str, assistant_message: str
    ) -> None:
        history = self._sessions.setdefault((user_id, session_id), [])
        history.extend(
            [
                {"role": "user", "content": self._redact_pnr(user_message)},
                {"role": "assistant", "content": assistant_message},
            ]
        )
        del history[:-self.max_messages]

    @staticmethod
    def _redact_pnr(message: str) -> str:
        return re.sub(r"(?<!\d)\d{10}(?!\d)", "[REDACTED PNR]", message)

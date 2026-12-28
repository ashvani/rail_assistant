import hashlib
import json
from contextlib import asynccontextmanager
from contextvars import ContextVar, Token
from dataclasses import dataclass
from typing import Any, AsyncIterator

import httpx

from app.cache.ttl_cache import SqliteTTLCache
from app.config import Settings


@dataclass
class TurnMetrics:
    cached_calls: int = 0
    mock_calls: int = 0
    live_calls: int = 0

    @property
    def credits_used(self) -> int:
        return self.live_calls


class IRCTCClient:
    def __init__(self, settings: Settings, cache: SqliteTTLCache) -> None:
        self.settings = settings
        self.cache = cache
        self._metrics: ContextVar[TurnMetrics | None] = ContextVar(
            "irctc_turn_metrics", default=None
        )

    @asynccontextmanager
    async def track_turn(self) -> AsyncIterator[TurnMetrics]:
        metrics = TurnMetrics()
        token: Token[TurnMetrics | None] = self._metrics.set(metrics)
        try:
            yield metrics
        finally:
            self._metrics.reset(token)

    async def request(
        self, endpoint: str, params: dict[str, str] | None = None
    ) -> Any:
        params = params or {}
        cache_material = json.dumps(
            {
                "mode": "mock" if self.settings.mock_external_apis else "live",
                "base_url": self.settings.irctc_base_url.rstrip("/"),
                "endpoint": endpoint,
                "params": params,
            },
            sort_keys=True,
        )
        cache_key = hashlib.sha256(cache_material.encode()).hexdigest()
        cacheable = not endpoint.startswith("/pnr/")
        if cacheable:
            cached = await self.cache.get(cache_key)
            if cached is not None:
                metrics = self._metrics.get()
                if metrics is not None:
                    metrics.cached_calls += 1
                return cached

        if self.settings.mock_external_apis:
            result = self._mock_response(endpoint, params)
            metrics = self._metrics.get()
            if metrics is not None:
                metrics.mock_calls += 1
        else:
            if not self.settings.irctc_dev_api_key:
                raise RuntimeError(
                    "IRCTC_DEV_API_KEY is required when MOCK_EXTERNAL_APIS=false"
                )
            async with httpx.AsyncClient(
                base_url=self.settings.irctc_base_url.rstrip("/") + "/", timeout=10
            ) as client:
                response = await client.get(
                    endpoint.lstrip("/"),
                    params=params,
                    headers={"Authorization": f"Bearer {self.settings.irctc_dev_api_key}"},
                )
                try:
                    response.raise_for_status()
                except httpx.HTTPStatusError as error:
                    try:
                        payload = error.response.json()
                    except json.JSONDecodeError:
                        payload = {}
                    message = (
                        payload.get("message")
                        or payload.get("error")
                        or f"IRCTC API returned HTTP {error.response.status_code}"
                    )
                    raise RuntimeError(str(message)) from error
                result = response.json()
                if isinstance(result, dict) and result.get("success") is False:
                    raise RuntimeError(
                        str(result.get("message") or result.get("error") or "IRCTC API request failed")
                    )
            metrics = self._metrics.get()
            if metrics is not None:
                metrics.live_calls += 1

        if cacheable:
            await self.cache.set(cache_key, result, self.settings.cache_ttl_seconds)
        return result

    @staticmethod
    def _mock_response(endpoint: str, params: dict[str, str]) -> Any:
        if endpoint == "/trains/stations":
            return {"stations": []}
        if endpoint == "/trains/search":
            return {"trains": []}
        if endpoint.endswith("/availability"):
            return {"status": "AVAILABLE", "seats": 42}
        if endpoint.endswith("/fare"):
            return {
                "base_fare": 640,
                "reservation_charge": 40,
                "tatkal_surcharge": 100 if params.get("quota") == "TQ" else 0,
            }
        if endpoint.startswith("/pnr/"):
            pnr = endpoint.rsplit("/", 1)[-1]
            return {
                "pnr": pnr,
                "status": "CNF",
                "train_number": "12951",
                "train_name": "Mumbai Rajdhani Express",
                "journey_date": params.get("date", "2026-12-28"),
                "from_station": "NDLS",
                "to_station": "MMCT",
                "passengers": [{"number": "1", "booking_status": "CNF/B2/21"}],
            }
        if endpoint.endswith("/schedule"):
            return {"stops": []}
        raise ValueError(f"No mock response is defined for endpoint {endpoint!r}")

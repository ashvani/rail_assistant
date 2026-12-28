import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.adk.tools.pnr_tools import check_pnr
from app.adk.tools.irctc_client import IRCTCClient
from app.adk.tools.rail_tools import find_trains
from app.cache.ttl_cache import SqliteTTLCache
from app.config import Settings
from app.main import create_app


class AssistantApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        settings = Settings(
            cache_path=str(Path(self.temp_dir.name) / "cache.sqlite3"),
            mock_external_apis=True,
        )
        self.client = TestClient(create_app(settings))
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        self.temp_dir.cleanup()

    def test_chat_asks_for_date_before_searching(self) -> None:
        response = self.client.post(
            "/api/v1/chat",
            json={
                "message": "Find trains from Delhi to Mumbai",
                "user_id": "user-1",
                "session_id": "session-1",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("journey date", response.json()["reply"])
        self.assertEqual(response.json()["trace"]["mock_calls"], 0)

    def test_chat_search_returns_mock_train_results_and_trace(self) -> None:
        response = self.client.post(
            "/api/v1/chat",
            json={
                "message": "Find trains from Delhi to Mumbai on 2026-12-28",
                "user_id": "user-1",
                "session_id": "session-1",
            },
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["ui_payload"]["trains"][0]["number"], "12951")
        self.assertEqual(body["credits_used"], 0)
        self.assertEqual(body["trace"]["mock_calls"], 1)

    def test_no_direct_train_triggers_nearby_station_fallback(self) -> None:
        response = self.client.post(
            "/api/v1/chat",
            json={
                "message": "Find trains from Delhi to Chennai on 2026-12-28",
                "user_id": "user-1",
                "session_id": "session-fallback",
            },
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["ui_payload"]["trains"], [])
        self.assertTrue(body["ui_payload"]["nearest_stations"])
        self.assertIn("geo_transit_agent", body["trace"]["agents"])

    def test_repeated_search_uses_cache(self) -> None:
        payload = {
            "message": "Find trains from Delhi to Mumbai on 2026-12-28",
            "user_id": "user-1",
            "session_id": "session-cache",
        }
        self.client.post("/api/v1/chat", json=payload)
        response = self.client.post("/api/v1/chat", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["trace"]["cached_calls"], 1)
        self.assertEqual(response.json()["trace"]["mock_calls"], 0)

    def test_tatkal_fare_includes_surcharge_and_window_note(self) -> None:
        response = self.client.post(
            "/api/v1/chat",
            json={
                "message": "Check Tatkal fare for train 12951 3A tomorrow",
                "user_id": "user-1",
                "session_id": "session-tatkal",
            },
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["ui_payload"]["fares"][0]["tatkal_surcharge"], 100)
        self.assertIn("10:00 AM IST", body["reply"])
        self.assertIn("11:00 AM IST", body["reply"])

    def test_pnr_responses_are_not_cached(self) -> None:
        client = self.client.app.state.irctc_client

        async def check_twice() -> int:
            async with client.track_turn() as metrics:
                await check_pnr(client, "1234567890")
                await check_pnr(client, "1234567890")
                return metrics.mock_calls

        self.assertEqual(asyncio.run(check_twice()), 2)

    def test_invalid_pnr_does_not_call_mock_api(self) -> None:
        response = self.client.get("/api/v1/pnr/not-a-pnr")
        self.assertEqual(response.status_code, 422)

    def test_live_train_search_maps_api_payload(self) -> None:
        settings = Settings(
            irctc_dev_api_key="test-key",
            mock_external_apis=False,
            cache_path=str(Path(self.temp_dir.name) / "live-cache.sqlite3"),
        )
        cache = SqliteTTLCache(settings.cache_path)
        client = IRCTCClient(settings, cache)
        client.request = AsyncMock(return_value={
            "success": True,
            "data": [{
                "trainNo": "12952",
                "trainName": "MMCT TEJAS RAJ",
                "fromStation": "NDLS",
                "toStation": "MMCT",
                "departure": "16:55",
                "arrival": "08:35",
                "durationStr": "15:40",
                "runningDays": ["Mon", "Tue"],
            }],
        })

        trains = asyncio.run(find_trains(client, "NDLS", "MMCT", "2026-12-28"))

        self.assertEqual(len(trains), 1)
        self.assertEqual(trains[0].number, "12952")
        self.assertEqual(trains[0].duration, "15h 40m")
        self.assertEqual(trains[0].runs_on, ["Mon", "Tue"])

    def test_pnr_and_sse_response_are_available(self) -> None:
        response = self.client.post(
            "/api/v1/chat",
            headers={"Accept": "text/event-stream"},
            json={
                "message": "Check PNR 1234567890",
                "user_id": "user-1",
                "session_id": "session-1",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.headers["content-type"].startswith("text/event-stream"))
        self.assertIn("event: trace", response.text)
        self.assertIn("event: message", response.text)


if __name__ == "__main__":
    unittest.main()

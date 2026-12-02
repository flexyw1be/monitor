from typing import Any

from backend.api.routers.pulse import get_pulse_statistics
from backend.codeforces.sendler import CodeforcesClient, CodeforcesFetcher
from backend.interfaces.kv_storage import KVStorage


class MemoryStorage(KVStorage):
    def __init__(self) -> None:
        self.values: dict[str, str] = {}

    async def get(self, key: str) -> str | None:
        return self.values.get(key)

    async def set(self, key: str, value: str, ttl_seconds: int | None = None) -> None:
        self.values[key] = value

    async def delete(self, key: str) -> None:
        self.values.pop(key, None)

    async def close(self) -> None:
        return None


class FakeCodeforcesClient:
    async def get_submissions(self, contest_id: int, count: int = 20) -> list[dict[str, Any]]:
        assert contest_id == 42
        return [{"id": 1, "teamHandle": "team"}]

    async def get_standings(self, contest_id: int, count: int = 50) -> dict[str, Any]:
        assert contest_id == 42
        return {
            "result": {
                "rows": [
                    {
                        "problemResults": [
                            {"points": 1, "rejectedAttemptCount": 2},
                            {"points": 0, "rejectedAttemptCount": 1},
                        ]
                    }
                ]
            }
        }


async def test_refresh_caches_data_and_statistics() -> None:
    fetcher = CodeforcesFetcher(MemoryStorage(), FakeCodeforcesClient())

    assert await get_pulse_statistics(fetcher) == {"status": "warming_up", "data": None}
    await fetcher.refresh_all(42)

    assert await fetcher.get_cached_submissions() == [{"id": 1, "teamHandle": "team"}]
    stats = await fetcher.get_cached_statistics()
    assert stats is not None
    assert stats["problemsSolved"] == 1
    assert stats["submissionsMade"] == 4
    assert stats["totalSubmissions"] == 4
    assert stats["verdicts"]["accepted"] == 1
    assert stats["verdicts"]["rejected"] == 3
    assert stats["verdicts"]["acceptedPercentage"] == 25.0
    assert stats["verdicts"]["rejectedPercentage"] == 75.0
    assert len(stats["problems"]) == 2
    assert await get_pulse_statistics(fetcher) == {"status": "ok", "data": stats}


async def test_refresh_skips_an_unconfigured_contest() -> None:
    storage = MemoryStorage()
    fetcher = CodeforcesFetcher(storage, FakeCodeforcesClient())

    await fetcher.refresh_all(0)

    assert storage.values == {}


async def test_submissions_request_includes_earliest_entries_by_default(monkeypatch) -> None:
    client = CodeforcesClient()
    requests = []

    async def request(method, params):
        requests.append((method, params))
        return {"status": "OK", "result": []}

    monkeypatch.setattr(client, "_request", request)

    assert await client.get_submissions(42) == []
    assert await client.get_submissions(42, count=10) == []
    assert requests == [
        ("contest.status", {"contestId": 42}),
        ("contest.status", {"contestId": 42, "from": 1, "count": 10}),
    ]

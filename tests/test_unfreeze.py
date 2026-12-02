import json

import pytest
from backend.api.routers.unfreeze import (
    get_unfreeze_logs,
    get_unfreeze_standings,
    load_log_for_unfreeze,
)
from backend.services.staff_state import StaffStateStorage
from fastapi import HTTPException

from tests.test_codeforces_fetcher import MemoryStorage

CODEFORCES_LOG = """\
@contest Demo contest
@p A,Example problem,20,0
@RTN g123=demo Real Team Name
@t 1,0,0,g123=demo
@s 1,A,3,11820,OK
@s 1,A,1,11280,CE
@s 1,A,2,11410,RJ
"""


async def test_unfreeze_upload_converts_codeforces_log_and_saves_freeze_time() -> None:
    storage = StaffStateStorage(MemoryStorage())
    assert await get_unfreeze_standings(storage) == {"data": None}

    await load_log_for_unfreeze("\ufeff\x1a\n" + CODEFORCES_LOG, storage, freeze_minutes=180)

    saved = json.loads((await get_unfreeze_logs(storage))["data"])
    log = (await get_unfreeze_standings(storage))["data"]
    assert log is not None
    assert log.model_dump() == saved
    assert log.freezeTimeMinutesFromStart == 180
    assert log.contestants == ["Real Team Name"]
    assert [(run.timeMinutesFromStart, run.success) for run in log.runs] == [
        (190, False),
        (197, True),
    ]


async def test_unfreeze_preserves_json_freeze_time_and_rejects_bad_replacements() -> None:
    storage = StaffStateStorage(MemoryStorage())
    log = {
        "contestName": "Demo contest",
        "freezeTimeMinutesFromStart": 120,
        "problemLetters": ["A"],
        "contestants": ["Team"],
        "runs": [],
    }
    await load_log_for_unfreeze(json.dumps(log), storage, freeze_minutes=180)

    bad_log = {**log, "runs": [{
        "contestant": "Team", "problemLetter": "B", "timeMinutesFromStart": 20, "success": True,
    }]}
    for data in (json.dumps(bad_log), CODEFORCES_LOG, ""):
        with pytest.raises(HTTPException) as error:
            await load_log_for_unfreeze(data, storage)
        assert error.value.status_code == 422

    assert json.loads((await get_unfreeze_logs(storage))["data"]) == log


async def test_unfreeze_reads_a_legacy_codeforces_log() -> None:
    storage = StaffStateStorage(MemoryStorage())
    await storage.save_unfreeze_logs(CODEFORCES_LOG)

    log = (await get_unfreeze_standings(storage))["data"]

    assert log is not None
    assert log.freezeTimeMinutesFromStart == 90
    assert log.problemLetters == ["A"]

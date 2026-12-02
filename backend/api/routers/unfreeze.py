import hashlib
from typing import Annotated

from backend.api.dependencies import get_staff_storage
from backend.api.routers.admin import require_admin
from backend.codeforces.utils.parse_codeforces_log_into_saris import (
    LEGACY_FREEZE_MINUTES,
    parse_unfreeze_log,
)
from backend.schemas.saris_log import SarisLog
from backend.schemas.server import SuccessResponse
from backend.services.staff_state import StaffStateStorage
from fastapi import APIRouter, Body, Depends, HTTPException, Query

router = APIRouter(prefix="/api/unfreeze", tags=["unfreeze"])
StaffStorage = Annotated[StaffStateStorage, Depends(get_staff_storage)]


@router.post("/load-logs", dependencies=[Depends(require_admin)])
async def load_log_for_unfreeze(
    data: Annotated[str, Body(media_type="text/plain")],
    staff_storage: StaffStorage,
    freeze_minutes: Annotated[int | None, Query(ge=0)] = None,
) -> SuccessResponse:
    log = decode_log(data, freeze_minutes).model_dump_json()
    await staff_storage.save_unfreeze_logs(log)
    return SuccessResponse(message=hashlib.sha256(log.encode("utf-8")).hexdigest())


@router.get("/get-logs")
async def get_unfreeze_logs(
    staff_storage: StaffStorage,
) -> dict[str, str]:
    return {"data": await staff_storage.get_unfreeze_logs()}


@router.get("/standings")
async def get_unfreeze_standings(
    staff_storage: StaffStorage,
) -> dict[str, SarisLog | None]:
    saved = await staff_storage.get_unfreeze_logs()
    log = decode_log(saved, LEGACY_FREEZE_MINUTES) if saved.strip() else None
    return {"data": log}


def decode_log(data: str, freeze_minutes: int | None) -> SarisLog:
    try:
        return parse_unfreeze_log(data, freeze_minutes)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

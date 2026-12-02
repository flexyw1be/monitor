from typing import Annotated

from backend.api.routers.admin import require_admin
from backend.api.routers.unfreeze import decode_log
from fastapi import APIRouter, Body, Depends, Query

router = APIRouter(prefix="/api/utils", tags=["utils"])


@router.post("/map-codeforces-log-into-saris", dependencies=[Depends(require_admin)])
async def convert_codeforces_log_to_saris(
    data: Annotated[str, Body(media_type="text/plain")],
    freeze_minutes: Annotated[int | None, Query(ge=0)] = None,
):
    return decode_log(data, freeze_minutes)

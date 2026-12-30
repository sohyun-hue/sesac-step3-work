import re
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.api.schemas import ErrorResponse
from app.core.database import get_db
from app.services import schedules as schedule_service

router = APIRouter(prefix="/schedules", tags=["일정"])
Db = Annotated[sqlite3.Connection, Depends(get_db)]


class Schedule(BaseModel):
    schedule_number: int
    idol_number: int
    title: str
    kind: str
    starts_at: str


@router.get(
    "",
    response_model=list[Schedule],
    responses={422: {"model": ErrorResponse, "description": "번호 또는 월 형식 오류"}},
)
def list_schedules(
    db: Db,
    idol_number: Annotated[int | None, Query(gt=0)] = None,
    month: Annotated[
        str | None, Query(description="조회할 월. 실제 존재하는 YYYY-MM 형식", examples=["2027-01"])
    ] = None,
):
    if month is not None:
        month = month.strip()
        if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month) or month.startswith("0000-"):
            raise HTTPException(status_code=422, detail="월은 YYYY-MM 형식이어야 합니다")
    return schedule_service.list_schedules(db, idol_number, month)

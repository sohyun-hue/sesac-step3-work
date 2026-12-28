import re
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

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


@router.get("", response_model=list[Schedule])
def list_schedules(db: Db, idol_number: Annotated[int | None, Query(gt=0)] = None, month: str | None = None):
    if month is not None:
        month = month.strip()
        if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month) or month.startswith("0000-"):
            raise HTTPException(status_code=422, detail="월은 YYYY-MM 형식이어야 합니다")
    return schedule_service.list_schedules(db, idol_number, month)

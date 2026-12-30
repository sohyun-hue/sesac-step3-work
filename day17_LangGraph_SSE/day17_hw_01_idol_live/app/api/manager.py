import re
import sqlite3
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator

from app.api.schedules import Schedule
from app.api.schemas import ErrorResponse
from app.core.auth import require_manager
from app.core.database import get_db
from app.services import manager as manager_service

router = APIRouter(prefix="/manager", tags=["매니저"], dependencies=[Depends(require_manager)])
Db = Annotated[sqlite3.Connection, Depends(get_db)]


class ScheduleRequest(BaseModel):
    idol_number: int = Field(gt=0)
    title: str
    kind: str
    starts_at: str

    @field_validator("title", "kind")
    @classmethod
    def not_blank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("빈 값은 허용하지 않습니다")
        return value

    @field_validator("starts_at")
    @classmethod
    def valid_datetime(cls, value):
        value = value.strip()
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}", value):
            raise ValueError("시각은 YYYY-MM-DDTHH:mm 형식이어야 합니다")
        datetime.strptime(value, "%Y-%m-%dT%H:%M")
        return value


@router.post(
    "/schedules",
    status_code=201,
    response_model=Schedule,
    responses={
        401: {"model": ErrorResponse, "description": "인증 실패"},
        403: {"model": ErrorResponse, "description": "매니저 권한 없음"},
        404: {"model": ErrorResponse, "description": "없는 아이돌"},
        409: {"model": ErrorResponse, "description": "같은 아이돌의 같은 시각 일정"},
        422: {"model": ErrorResponse, "description": "빈 값 또는 시각 형식 오류"},
    },
)
def create_schedule(request: ScheduleRequest, db: Db):
    return manager_service.create_schedule(db, request.idol_number, request.title, request.kind, request.starts_at)

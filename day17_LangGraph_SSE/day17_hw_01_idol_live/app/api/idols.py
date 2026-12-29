import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel

from app.api.schemas import ErrorResponse
from app.core.database import get_db
from app.services import idols as idol_service

router = APIRouter(prefix="/idols", tags=["아이돌"])
Db = Annotated[sqlite3.Connection, Depends(get_db)]


class IdolSummary(BaseModel):
    idol_number: int
    name: str
    image_url: str


class IdolProfile(IdolSummary):
    age: int
    personality: str
    speaking_style: str
    world: str
    look: str
    likes: list[str]
    catchphrase: str


@router.get("", response_model=list[IdolSummary])
def list_idols(db: Db):
    return idol_service.list_idols(db)


@router.get(
    "/{idol_number}",
    response_model=IdolProfile,
    responses={
        404: {"model": ErrorResponse, "description": "없는 아이돌"},
        422: {"model": ErrorResponse, "description": "번호 형식 오류"},
    },
)
def get_idol(idol_number: Annotated[int, Path(gt=0)], db: Db):
    idol = idol_service.get_idol(db, idol_number)
    if idol is None:
        raise HTTPException(status_code=404, detail="아이돌을 찾을 수 없습니다")
    return idol

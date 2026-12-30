import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Response
from pydantic import BaseModel

from app.api.schemas import ErrorResponse
from app.core.auth import get_current_user
from app.core.database import get_db
from app.services import memories as memory_service

router = APIRouter(prefix="/memories", tags=["메모"])
Db = Annotated[sqlite3.Connection, Depends(get_db)]
error_401 = {"model": ErrorResponse, "description": "인증 실패"}


class Memory(BaseModel):
    memory_number: int
    idol_number: int
    content: str


@router.get("", response_model=list[Memory], responses={401: error_401})
def list_memories(db: Db, user=Depends(get_current_user)):
    return memory_service.list_memories(db, user["user_number"])


@router.delete(
    "/{memory_number}",
    status_code=204,
    responses={
        401: error_401,
        404: {"model": ErrorResponse, "description": "없거나 다른 팬의 메모"},
        422: {"model": ErrorResponse, "description": "번호 형식 오류"},
    },
)
def delete_memory(memory_number: Annotated[int, Path(gt=0)], db: Db, user=Depends(get_current_user)):
    memory_service.delete_memory(db, memory_number, user["user_number"])
    return Response(status_code=204)

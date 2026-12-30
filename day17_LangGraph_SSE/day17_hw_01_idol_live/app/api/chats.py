import json
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, Path
from fastapi.sse import EventSourceResponse, format_sse_event
from pydantic import BaseModel, field_validator

from app.api.schemas import ErrorResponse
from app.core.agent import AgentDep
from app.core.auth import get_current_user
from app.core.database import get_db
from app.services import chats as chat_service

router = APIRouter(prefix="/idols", tags=["대화"])
Db = Annotated[sqlite3.Connection, Depends(get_db)]
errors = {
    401: {"model": ErrorResponse, "description": "인증 실패"},
    404: {"model": ErrorResponse, "description": "없는 아이돌"},
    422: {"model": ErrorResponse, "description": "번호 또는 메시지 형식 오류"},
}


class ChatRequest(BaseModel):
    message: str

    @field_validator("message")
    @classmethod
    def message_not_blank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("메시지는 비어 있을 수 없습니다")
        return value


class ChatResponse(BaseModel):
    reply: str
    photo_url: str | None


class Message(BaseModel):
    role: str
    content: str
    photo_url: str | None


@router.post("/{idol_number}/messages", response_model=ChatResponse, responses=errors)
def send_message(
    idol_number: Annotated[int, Path(gt=0)],
    request: ChatRequest,
    db: Db,
    agent: AgentDep,
    user=Depends(get_current_user),
):
    return chat_service.send_message(db, user["user_number"], idol_number, request.message, agent)


@router.post("/{idol_number}/messages/stream", responses=errors)
def stream_message(
    idol_number: Annotated[int, Path(gt=0)],
    request: ChatRequest,
    db: Db,
    agent: AgentDep,
    user=Depends(get_current_user),
):
    chat_service.require_idol(db, idol_number)

    def events():
        for name, data in chat_service.stream_message(user["user_number"], idol_number, request.message, agent):
            if name is None:
                yield format_sse_event(comment="ping")
            else:
                yield format_sse_event(event=name, data_str=json.dumps(data, ensure_ascii=False))

    return EventSourceResponse(events(), headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.get("/{idol_number}/messages", response_model=list[Message], responses=errors)
def list_messages(idol_number: Annotated[int, Path(gt=0)], db: Db, user=Depends(get_current_user)):
    return chat_service.list_messages(db, user["user_number"], idol_number)

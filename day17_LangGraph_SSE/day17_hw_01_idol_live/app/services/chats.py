import logging
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from queue import Empty, Queue
from threading import Event, Thread
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import AIMessage, HumanMessage

from app.agents.context import ChatContext
from app.agents.photo import PHOTO_DIR
from app.agents.tools import prepare_photo, prepare_schedules
from app.core.database import connect_db
from app.db import agent_tools, chats, idols
from app.db.memories import list_memories

logger = logging.getLogger(__name__)
BLOCKED = (
    "수영복",
    "비키니",
    "속옷",
    "노출",
    "나체",
    "알몸",
    "야한",
    "야하게",
    "야동",
    "포르노",
    "성관계",
    "섹스",
    "선정적",
    "몸매",
    "란제리",
    "흐트러진옷",
    "옷이흐트러진",
)


def require_idol(connection, idol_number):
    idol = idols.get_idol(connection, idol_number)
    if idol is None:
        raise HTTPException(status_code=404, detail="아이돌을 찾을 수 없습니다")
    return idol


def list_messages(connection, user_number, idol_number):
    require_idol(connection, idol_number)
    return chats.list_messages(connection, user_number, idol_number)


def discard_photo(context):
    if context.photo_url:
        filename = Path(context.photo_url).name
        if re.fullmatch(r"[A-Za-z0-9_-]+\.png", filename):
            (PHOTO_DIR / filename).unlink(missing_ok=True)
    if context.photo_number is not None:
        agent_tools.cancel_photo(context.photo_number)
    context.photo_url = None
    context.photo_number = None


def next_schedule_reply(context, live_only, on_status=None):
    if context.schedules is None and on_status:
        on_status("일정을 찾고 있습니다")
    schedules = context.schedules if context.schedules is not None else prepare_schedules(context)
    if live_only:
        schedules = [item for item in schedules if item["kind"] == "라이브 방송"]
    label = "라이브" if live_only else "일정"
    style = context.idol["speaking_style"]
    polite = "존댓말" in style and ("반말" not in style or style.index("존댓말") < style.index("반말"))
    if not schedules:
        return f"예정된 {label}이 없습니다." if polite else f"아직 예정된 {label}이 없어."
    item = schedules[0]
    starts_at = item["starts_at"].replace("T", " ")
    if polite:
        return f"다음 {label}는 ‘{item['title']}’이며, {starts_at} (한국 시각)입니다."
    return f"다음 {label}는 ‘{item['title']}’야! {starts_at} (한국 시각)에 만나자!"


def send_message(connection, user_number, idol_number, message, agent, on_status=None):
    idol = require_idol(connection, idol_number)
    context = ChatContext(
        user_number=user_number,
        idol_number=idol_number,
        idol=idol,
        request=message,
        now=datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%dT%H:%M:%S"),
        memories=[item for item in list_memories(connection, user_number) if item["idol_number"] == idol_number],
    )
    normalized = unicodedata.normalize("NFKC", message).lower().replace(" ", "")
    photo_requested = any(word in normalized for word in ("사진", "그림", "셀카", "포토", "이미지"))
    schedule_requested = (
        not photo_requested
        and any(word in normalized for word in ("라이브", "방송", "일정", "스케줄"))
        and any(word in normalized for word in ("다음", "언제"))
    )
    if any(term in normalized for term in BLOCKED):
        reply = "그런 부탁은 들어줄 수 없어. 포근하고 즐거운 이야기로 함께하자!"
    elif photo_requested and agent_tools.photo_limit_reached(user_number, context.now[:10]):
        reply = "오늘은 사진을 세 장 모두 보냈어. 내일 다시 부탁해!"
    elif agent is None:
        reply = "지금은 대답하기 어려워. 조금 뒤에 다시 이야기하자!"
    else:
        history = chats.recent_messages(connection, user_number, idol_number)
        messages = [
            HumanMessage(content=item["content"]) if item["role"] == "user" else AIMessage(content=item["content"])
            for item in history
        ]
        messages.append(HumanMessage(content=message))
        try:
            config = {"callbacks": [ToolStatusCallback(on_status)]} if on_status else None
            result = (
                agent.invoke({"messages": messages}, context=context, config=config)
                if config
                else agent.invoke({"messages": messages}, context=context)
            )
            content = result["messages"][-1].content
            if not isinstance(content, str) or not content.strip():
                raise ValueError("에이전트 답변이 비어 있습니다")
            reply = content.strip()
            if schedule_requested:
                reply = next_schedule_reply(
                    context, live_only=any(word in normalized for word in ("라이브", "방송")), on_status=on_status
                )
            if context.photo_error:
                reply = context.photo_error
            elif photo_requested and context.photo_url is None:
                refusal = (
                    "안 돼",
                    "안돼",
                    "못 해",
                    "못해",
                    "수 없어",
                    "수 없",
                    "안 될",
                    "어렵",
                    "거절",
                    "불가능",
                    "죄송",
                )
                if not any(word in reply for word in refusal):
                    if on_status:
                        on_status("사진을 그리고 있습니다")
                    prepare_photo(context)
                    if context.photo_url:
                        reply = "사진 준비했어! 포근한 순간을 함께 보자!"
                    elif context.photo_error:
                        reply = context.photo_error
                    else:
                        reply = "사진을 준비하지 못했어. 잠시 뒤 다시 부탁해!"
        except Exception as exc:
            logger.warning("대화 생성 실패: %s", type(exc).__name__)
            discard_photo(context)
            reply = "지금은 대답하기 어려워. 조금 뒤에 다시 이야기하자!"
    try:
        chats.save_exchange(connection, user_number, idol_number, message, reply, context.photo_url)
    except Exception:
        discard_photo(context)
        raise
    return {"reply": reply, "photo_url": context.photo_url}


class ToolStatusCallback(BaseCallbackHandler):
    """도구 내부 결과를 노출하지 않고 실행 직전에 안내합니다."""

    def __init__(self, on_status):
        self.on_status = on_status

    def on_tool_start(self, serialized, input_str, *, name=None, **kwargs):
        tool_name = name or (serialized or {}).get("name", "")
        labels = {
            "find_schedule": "일정을 찾고 있습니다",
            "send_photo": "사진을 그리고 있습니다",
            "remember_fan": "메모를 남기고 있습니다",
        }
        self.on_status(labels.get(tool_name, "도구를 사용하고 있습니다"))


def stream_message(user_number, idol_number, message, agent):
    """동기 에이전트는 별도 스레드에서 실행하고 확정된 답만 전송합니다."""
    events = Queue()
    closed = Event()

    def status(text):
        acknowledged = Event()
        events.put(("status", {"message": text}, acknowledged))
        while not closed.is_set() and not acknowledged.wait(0.1):
            pass
        if closed.is_set():
            raise RuntimeError("대화 연결이 종료되었습니다")

    def run():
        connection = None
        try:
            connection = connect_db()
            result = send_message(connection, user_number, idol_number, message, agent, on_status=status)
            events.put(("text", {"content": result["reply"]}, None))
            events.put(("done", {"photo_url": result["photo_url"]}, None))
        except Exception:
            logger.exception("실시간 대화 실패")
        finally:
            if connection is not None:
                connection.close()
            events.put((None, None, None))

    Thread(target=run, daemon=True).start()
    try:
        while True:
            try:
                name, data, acknowledged = events.get(timeout=15)
            except Empty:
                yield None, None
                continue
            if name is None:
                break
            try:
                yield name, data
            finally:
                if acknowledged:
                    acknowledged.set()
    finally:
        closed.set()

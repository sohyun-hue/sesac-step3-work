import json
import logging
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from langchain.tools import ToolRuntime, tool

from app.agents.context import ChatContext
from app.agents.photo import PHOTO_DIR, PhotoError, generate_photo
from app.db import agent_tools

logger = logging.getLogger(__name__)


def prepare_schedules(context: ChatContext) -> list[dict]:
    logger.info("도구 호출: 일정 찾기")
    context.schedules = agent_tools.upcoming_schedules(context.idol_number, context.now)
    return context.schedules


@tool
def find_schedule(runtime: ToolRuntime[ChatContext]) -> str:
    """팬이 일정이나 다음 방송을 물으면 답하기 전에 반드시 호출해 현재 이후 일정을 확인합니다."""
    schedules = prepare_schedules(runtime.context)
    return json.dumps(schedules, ensure_ascii=False) if schedules else "예정된 일정이 없습니다."


@tool
def remember_fan(content: str, runtime: ToolRuntime[ChatContext]) -> str:
    """팬이 근황, 계획이나 취향을 말하면 기억해 달라고 하지 않아도 답하기 전에 호출해 짧게 저장합니다."""
    logger.info("도구 호출: 기억하기")
    content = content.strip()[:500]
    if not content:
        return "빈 내용은 저장하지 않았습니다."
    agent_tools.remember(runtime.context.user_number, runtime.context.idol_number, content)
    return "현재 팬의 메모를 저장했습니다."


def prepare_photo(context: ChatContext) -> str:
    logger.info("도구 호출: 사진 보내기")
    with context.photo_lock:
        if not any(word in context.request for word in ("사진", "그림", "셀카", "포토", "이미지")):
            return "팬이 사진을 요청하지 않았습니다."
        if context.photo_url:
            return "이번 답변의 사진이 이미 준비되었습니다."
        if context.photo_error:
            return context.photo_error
        today = datetime.now(ZoneInfo("Asia/Seoul")).date().isoformat()
        photo_number = agent_tools.reserve_photo(context.user_number, today)
        if photo_number is None:
            context.photo_error = "오늘은 사진을 세 장 모두 보냈어. 내일 다시 부탁해!"
            return context.photo_error
        photo_url = None
        try:
            photo_url = generate_photo(context.idol["image"], context.idol["look"], context.request)
            agent_tools.finish_photo(photo_number, photo_url)
        except Exception as exc:
            if photo_url:
                (PHOTO_DIR / Path(photo_url).name).unlink(missing_ok=True)
            agent_tools.cancel_photo(photo_number)
            if isinstance(exc, PhotoError):
                logger.warning("사진 생성 실패: %s", exc)
            else:
                logger.warning("사진 생성 실패: %s", type(exc).__name__)
            context.photo_error = "사진을 만드는 데 실패했어. 잠시 뒤 다시 부탁해!"
            return context.photo_error
        context.photo_number = photo_number
        context.photo_url = photo_url
        return "사진이 준비되었습니다. 사진 주소는 응답의 별도 값으로 전달됩니다."


@tool
def send_photo(runtime: ToolRuntime[ChatContext]) -> str:
    """팬이 사진이나 그림을 부탁하면 답하기 전에 반드시 호출해 안전한 장면의 사진을 만듭니다."""
    return prepare_photo(runtime.context)

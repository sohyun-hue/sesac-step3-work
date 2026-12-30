"""서비스 계층: 프로필, 메모, 지난 대화를 모아 에이전트에 보내고, 답을 저장하는 순서입니다.

answer: 답을 다 만든 뒤 한 번에 돌려줍니다
stream: 답을 만드는 대로 (이벤트 이름, 내용) 을 돌려줍니다
"""

import asyncio
import logging
from collections.abc import AsyncIterator
from typing import Any

from app.agents.idol_agent import Agent, ChatContext
from app.agents.prompts import build_prompt
from app.core.clock import korea_now
from app.db import idol_store

logger = logging.getLogger(__name__)
HISTORY_LIMIT = 10  # 에이전트에 보내는 지난 메시지 수
TOOL_STATUS = {  # 도구를 쓰기 시작할 때 팬에게 보낼 안내
    "find_schedules": "일정을 찾고 있습니다",
    "save_memo": "이야기를 기억하고 있습니다",
    "send_photo": "사진을 그리고 있습니다. 1분쯤 걸립니다",
}


def prepare(
    fan: dict[str, Any], idol_number: int, message: str, asked_at: str, photo_limit: int
) -> tuple[list[dict[str, str]], ChatContext]:
    """에이전트에 보낼 메시지와 실행 컨텍스트를 만듭니다. 아이돌이 있는지는 API 계층의 의존성이 먼저 확인합니다."""
    idol = idol_store.get_idol(idol_number)
    if idol is None:
        raise ValueError(f"{idol_number}번 아이돌이 없습니다.")
    fan_number = fan["user_number"]
    prompt = build_prompt(idol, fan["nickname"], idol_store.find_memos(fan_number, idol_number), asked_at)
    # 모델에는 말만 보냅니다
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in idol_store.find_messages(fan_number, idol_number, HISTORY_LIMIT)
    ]
    return [{"role": "system", "content": prompt}, *history, {"role": "user", "content": message}], ChatContext(
        fan_number=fan_number, idol=idol, photo_limit=photo_limit
    )


def answer(agent: Agent, fan: dict[str, Any], idol_number: int, message: str, photo_limit: int) -> dict[str, Any]:
    """아이돌의 답과, 사진을 보냈으면 사진의 주소를 돌려줍니다."""
    asked_at = korea_now()
    messages, context = prepare(fan, idol_number, message, asked_at, photo_limit)
    result = agent.invoke({"messages": messages}, context=context)["messages"]
    tool_results = [m for m in result if m.type == "tool"]
    logger.info("에이전트가 부른 도구 순서: %s", " -> ".join(str(m.name) for m in tool_results) or "없음")
    # 도구가 만든 사진의 주소
    image_url = next((m.artifact for m in reversed(tool_results) if m.name == "send_photo" and m.artifact), None)
    reply = str(result[-1].text)
    idol_store.add_messages(fan["user_number"], idol_number, message, asked_at, reply, image_url, korea_now())
    return {"answer": reply, "image_url": image_url}


async def stream(
    agent: Agent, fan: dict[str, Any], idol_number: int, message: str, photo_limit: int
) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """도구를 쓰기 시작하면 status, 글이 나오면 token, 끝나면 사진 주소를 담은 done 을 돌려줍니다."""
    asked_at = korea_now()
    # asyncio.to_thread: 동기 함수를 다른 스레드에서 실행합니다. DB 를 읽고 쓰는 동안에도 다른 팬의 요청을 처리합니다
    messages, context = await asyncio.to_thread(prepare, fan, idol_number, message, asked_at, photo_limit)
    reply, image_url = "", None
    events: AsyncIterator[Any] = agent.astream(
        {"messages": messages}, context=context, stream_mode=["messages", "updates"]
    )
    async for mode, value in events:
        if mode == "messages":
            chunk, info = value
            if info["langgraph_node"] == "model" and chunk.text:  # 도구가 돌려준 글은 보내지 않습니다
                reply += chunk.text
                yield "token", {"text": chunk.text}
            continue
        for update in value.values():
            for new_message in (update or {}).get("messages", []):
                # 모델이 도구를 골랐고, 도구는 아직 실행되기 전입니다
                for call in getattr(new_message, "tool_calls", []):
                    logger.info("도구를 씁니다: %s", call["name"])
                    yield "status", {"text": TOOL_STATUS.get(call["name"], "답을 준비하고 있습니다")}
                if new_message.type == "tool" and new_message.name == "send_photo" and new_message.artifact:
                    image_url = new_message.artifact
    # done 을 받은 화면이 바로 다시 읽을 수 있게 먼저 저장합니다
    await asyncio.to_thread(
        idol_store.add_messages, fan["user_number"], idol_number, message, asked_at, reply, image_url, korea_now()
    )
    yield "done", {"image_url": image_url}

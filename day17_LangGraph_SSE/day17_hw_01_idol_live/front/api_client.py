import json
import os
from urllib.parse import urljoin, urlsplit

import httpx
import streamlit as st

API_URL = os.environ.get("IDOL_API_URL", "http://127.0.0.1:8000").rstrip("/")


class ApiError(Exception):
    def __init__(self, message, status=None, timed_out=False):
        super().__init__(message)
        self.message = message
        self.status = status
        self.timed_out = timed_out


def request(method, path, *, token=None, body=None, params=None, chat=False):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    timeout = httpx.Timeout(600.0 if chat else 10.0, connect=5.0)
    try:
        response = httpx.request(
            method, f"{API_URL}{path}", headers=headers, json=body, params=params, timeout=timeout, trust_env=False
        )
    except httpx.TimeoutException as exc:
        message = (
            "응답이 늦어지고 있어요. 다시 보내기 전에 대화 기록을 확인해 주세요."
            if chat
            else "서버 응답 시간이 초과됐어요. 잠시 뒤 다시 시도해 주세요."
        )
        raise ApiError(message, timed_out=True) from exc
    except httpx.RequestError as exc:
        raise ApiError("API 서버에 연결할 수 없어요. 서버가 켜져 있는지 확인해 주세요.") from exc
    if response.is_error:
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None
        message = detail if isinstance(detail, str) else "요청을 처리하지 못했어요. 잠시 뒤 다시 시도해 주세요."
        raise ApiError(message, status=response.status_code)
    if response.status_code == 204:
        return None
    try:
        return response.json()
    except ValueError as exc:
        raise ApiError("서버 응답을 읽을 수 없어요.") from exc


def stream_chat(idol_number, message, token):
    """SSE의 빈 줄을 기준으로 이벤트를 읽습니다."""
    headers = {"Authorization": f"Bearer {token}"}
    try:
        with httpx.stream(
            "POST",
            f"{API_URL}/idols/{idol_number}/messages/stream",
            headers=headers,
            json={"message": message},
            timeout=httpx.Timeout(600.0, connect=5.0),
            trust_env=False,
        ) as response:
            if response.is_error:
                response.read()
                try:
                    detail = response.json().get("detail")
                except (ValueError, AttributeError):
                    detail = None
                raise ApiError(
                    detail if isinstance(detail, str) else "요청을 처리하지 못했어요.", status=response.status_code
                )
            if not response.headers.get("content-type", "").lower().startswith("text/event-stream"):
                raise ApiError("실시간 응답 형식이 올바르지 않아요.")
            event_name, data_lines = None, []
            completed = False
            for line in response.iter_lines():
                if not line:
                    if event_name and data_lines:
                        try:
                            data = json.loads("\n".join(data_lines))
                        except ValueError as exc:
                            raise ApiError("실시간 응답을 읽을 수 없어요.") from exc
                        if not isinstance(data, dict):
                            raise ApiError("실시간 응답 형식이 올바르지 않아요.")
                        yield event_name, data
                        if event_name == "done":
                            completed = True
                            break
                    event_name, data_lines = None, []
                elif line.startswith("event:"):
                    event_name = line[6:].lstrip(" ")
                elif line.startswith("data:"):
                    data_lines.append(line[5:].removeprefix(" "))
            if not completed:
                raise ApiError("응답이 끝나기 전에 연결이 끊겼어요. 다시 보내기 전에 대화 기록을 확인해 주세요.")
    except httpx.TimeoutException as exc:
        raise ApiError("응답이 늦어지고 있어요. 다시 보내기 전에 대화 기록을 확인해 주세요.", timed_out=True) from exc
    except httpx.RequestError as exc:
        raise ApiError("API 서버에 연결할 수 없어요. 서버가 켜져 있는지 확인해 주세요.") from exc


def image_url(path):
    if not isinstance(path, str) or not path.startswith("/") or path.startswith("//"):
        return None
    url = urljoin(API_URL + "/", path.lstrip("/"))
    if urlsplit(url).netloc != urlsplit(API_URL).netloc:
        return None
    return url


def clear_session():
    for key in (
        "token",
        "user",
        "selected_idol",
        "manager_idol",
        "schedule_filter_date",
        "pending_chat",
        "chat_error",
        "history_boundaries",
    ):
        st.session_state.pop(key, None)


def show_error(error):
    if error.status == 401 and st.session_state.get("token"):
        clear_session()
        st.session_state["notice"] = "로그인이 만료되었어요. 다시 로그인해 주세요."
        st.rerun()
    if error.status == 403:
        st.error("이 작업을 할 권한이 없어요.")
    elif error.status == 409:
        st.error(error.message)
    elif error.status == 422:
        st.error(f"입력 내용을 확인해 주세요. {error.message}")
    else:
        st.error(error.message)

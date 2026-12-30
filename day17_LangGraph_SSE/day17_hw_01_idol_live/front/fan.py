from datetime import datetime
from zoneinfo import ZoneInfo

import api_client as api
import streamlit as st

if not st.session_state.get("token"):
    st.info("로그인해 주세요.")
    st.stop()
token = st.session_state.token

st.markdown(
    '<div class="idol-hero"><div class="eyebrow">YOUR LITTLE GALAXY</div><h1>오늘의 별빛 대화 💌</h1><p>마음에 담아 둔 이야기를 아이돌에게 건네 보세요.</p></div>',
    unsafe_allow_html=True,
)

try:
    idols = api.request("GET", "/idols")
except api.ApiError as error:
    api.show_error(error)
    st.stop()
if not idols:
    st.info("아직 등록된 아이돌이 없어요.")
    st.stop()

by_number = {idol["idol_number"]: idol for idol in idols}
pending = st.session_state.get("pending_chat")
selected = st.selectbox(
    "함께 이야기할 아이돌",
    list(by_number),
    format_func=lambda number: by_number[number]["name"],
    key="selected_idol",
    disabled=bool(pending),
)
try:
    profile = api.request("GET", f"/idols/{selected}")
    history = api.request("GET", f"/idols/{selected}/messages", token=token)
except api.ApiError as error:
    api.show_error(error)
    st.stop()

# 각 아이돌을 이번 화면 세션에서 처음 열었을 때의 기록을 이전 대화로 구분합니다.
history_boundaries = st.session_state.setdefault("history_boundaries", {})
history_boundaries.setdefault(selected, len(history))
boundary = min(history_boundaries[selected], len(history))
previous_history = history[:boundary]
current_history = history[boundary:]

with st.sidebar:
    with st.expander(f"📚 {profile['name']}의 이전 대화", expanded=False):
        if not previous_history:
            st.caption("이전에 나눈 대화가 없어요.")
        for item in previous_history:
            st.write(f"**{'나' if item['role'] == 'user' else profile['name']}**: {item['content']}")
            if url := api.image_url(item.get("photo_url")):
                st.image(url, width="stretch")

picture, intro = st.columns([1, 3], vertical_alignment="center")
with picture:
    if url := api.image_url(profile.get("image_url")):
        st.image(url, width=170)
with intro:
    st.subheader(profile["name"])
    st.write(profile["world"])
    st.caption(f"{profile['age']}세 · {profile['personality']}")
    st.caption(f"좋아하는 것: {', '.join(profile['likes'])}")

with st.expander("🗓️ 이달의 일정", expanded=False):
    month = datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m")
    try:
        schedules = api.request("GET", "/schedules", params={"idol_number": selected, "month": month})
        st.caption(f"{month} · 한국 시각")
        if not schedules:
            st.write("이번 달에 등록된 일정이 없어요.")
        for schedule in schedules:
            st.write(f"**{schedule['starts_at'].replace('T', ' ')}**  ·  {schedule['title']} ({schedule['kind']})")
    except api.ApiError as error:
        api.show_error(error)

with st.expander("⭐ 나에 대한 메모", expanded=False):
    try:
        memories = api.request("GET", "/memories", token=token)
        memories = [memory for memory in memories if memory["idol_number"] == selected]
        if not memories:
            st.write("아직 남겨 둔 메모가 없어요.")
        for memory in memories:
            text, action = st.columns([5, 1], vertical_alignment="center")
            text.write(memory["content"])
            if action.button("삭제", key=f"delete_memory_{memory['memory_number']}"):
                try:
                    api.request("DELETE", f"/memories/{memory['memory_number']}", token=token)
                    st.rerun()
                except api.ApiError as error:
                    api.show_error(error)
    except api.ApiError as error:
        api.show_error(error)

st.markdown("### 우리들의 이야기")
if not current_history:
    st.caption("첫 인사를 건네 볼까요? 작은 이야기도 좋아요.")
for message in current_history:
    with st.chat_message("user" if message["role"] == "user" else "assistant"):
        st.write(message["content"])
        if url := api.image_url(message.get("photo_url")):
            st.image(url, width="stretch")

if error_message := st.session_state.pop("chat_error", None):
    st.error(error_message)

message = st.chat_input(f"{profile['name']}에게 이야기해 주세요", disabled=bool(pending))
if message:
    if not message.strip():
        st.warning("내용을 입력해 주세요.")
    else:
        st.session_state.pending_chat = {"idol_number": selected, "message": message}
        st.rerun()

if pending:
    with st.chat_message("user"):
        st.write(pending["message"])
    try:
        with st.chat_message("assistant"):
            progress = st.empty()
            answer = st.empty()
            progress.caption(f"{profile['name']}이 답을 준비하고 있어요 ✨")
            reply = ""
            for event, data in api.stream_chat(pending["idol_number"], pending["message"], token):
                if event == "status" and isinstance(data.get("message"), str):
                    status_message = data["message"]
                    if status_message == "사진을 그리고 있습니다":
                        status_message += (
                            "\n\n1분 이상 걸릴 수 있어요. 기다리는 동안 새로 고침하면 요청이 끊길 수 있어요."
                        )
                    progress.caption(status_message)
                elif event == "text" and isinstance(data.get("content"), str):
                    reply += data["content"]
                    answer.write(reply)
                elif event == "done":
                    progress.empty()
                    if url := api.image_url(data.get("photo_url")):
                        st.image(url, width="stretch")
    except api.ApiError as error:
        if error.status == 401:
            api.show_error(error)
        st.session_state.chat_error = error.message
    st.session_state.pop("pending_chat", None)
    st.rerun()

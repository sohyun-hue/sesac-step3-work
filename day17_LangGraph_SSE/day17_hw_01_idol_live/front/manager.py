from datetime import datetime, time
from zoneinfo import ZoneInfo

import api_client as api
import streamlit as st

if not st.session_state.get("token") or (st.session_state.get("user") or {}).get("role") != "manager":
    st.error("매니저로 로그인해 주세요.")
    st.stop()
token = st.session_state.token

st.markdown(
    '<div class="idol-hero"><div class="eyebrow">STARLIGHT SCHEDULE</div><h1>매니저 일정 관리 🗓️</h1><p>아이돌의 반짝이는 순간을 팬들에게 알려 주세요.</p></div>',
    unsafe_allow_html=True,
)
try:
    idols = api.request("GET", "/idols")
except api.ApiError as error:
    api.show_error(error)
    st.stop()
if not idols:
    st.info("등록된 아이돌이 없어요.")
    st.stop()
by_number = {idol["idol_number"]: idol for idol in idols}
selected = st.selectbox(
    "아이돌 선택", list(by_number), format_func=lambda number: by_number[number]["name"], key="manager_idol"
)
today = datetime.now(ZoneInfo("Asia/Seoul")).date()

st.markdown("### 새 일정 등록")
with st.form("schedule_form", clear_on_submit=True):
    title = st.text_input("일정 이름")
    kind = st.text_input("일정 종류", value="라이브 방송")
    date_col, time_col = st.columns(2)
    date_value = date_col.date_input("날짜", value=today)
    time_value = time_col.time_input("시각", value=time(20, 0), step=60)
    st.caption("입력하는 날짜와 시각은 한국 시각입니다.")
    submitted = st.form_submit_button("일정 등록", type="primary", use_container_width=True)
if submitted:
    starts_at = datetime.combine(date_value, time_value).strftime("%Y-%m-%dT%H:%M")
    try:
        api.request(
            "POST",
            "/manager/schedules",
            token=token,
            body={"idol_number": selected, "title": title, "kind": kind, "starts_at": starts_at},
        )
        st.session_state["schedule_filter_date"] = date_value
        st.success("일정을 등록했어요.")
    except api.ApiError as error:
        api.show_error(error)

st.markdown("### 일정 목록")
st.session_state.setdefault("schedule_filter_date", today)
filter_date = st.date_input("조회할 달", key="schedule_filter_date", help="선택한 날짜가 속한 달의 일정을 보여 줍니다.")
month = filter_date.strftime("%Y-%m")
try:
    schedules = api.request("GET", "/schedules", params={"idol_number": selected, "month": month})
    st.caption(f"{by_number[selected]['name']} · {month} · 한국 시각")
    if not schedules:
        st.info("이 달에는 등록된 일정이 없어요.")
    for schedule in schedules:
        with st.container(border=True):
            st.write(f"**{schedule['title']}**  ·  {schedule['kind']}")
            st.caption(schedule["starts_at"].replace("T", " "))
except api.ApiError as error:
    api.show_error(error)

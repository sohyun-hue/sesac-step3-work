"""버추얼 아이돌 팬·매니저 화면의 공통 로그인과 내비게이션입니다."""

import api_client as api
import streamlit as st

st.set_page_config(page_title="별빛 우체국", page_icon="✨", layout="wide")
st.markdown(
    """
<style>
.stApp { background: #faf8ff; color: #302845; }
[data-testid="stSidebar"] { background: #f2eefb; }
.block-container { max-width: 1120px; padding-top: 2rem; padding-bottom: 4rem; }
.idol-hero { background: linear-gradient(115deg, #f1e9ff, #fceef7); border: 1px solid #e5d9f7; border-radius: 22px; padding: 1.5rem 1.8rem; margin-bottom: 1.2rem; }
.idol-hero .eyebrow { color: #8064a7; font-weight: 700; font-size: .78rem; letter-spacing: .12em; }
.idol-hero h1 { color: #3f315c; margin: .35rem 0; padding: 0; }
.idol-hero p { color: #6d5c82; margin: 0; }
[data-testid="stChatMessage"] { border: 1px solid #eee8f7; border-radius: 16px; }
</style>
""",
    unsafe_allow_html=True,
)

st.session_state.setdefault("token", None)
st.session_state.setdefault("user", None)

if not st.session_state.token:
    st.markdown(
        '<div class="idol-hero"><div class="eyebrow">A LITTLE PLACE FOR STARS</div><h1>별빛 우체국 ✨</h1><p>오늘도 반짝이는 이야기를 기다리고 있어요.</p></div>',
        unsafe_allow_html=True,
    )
    if notice := st.session_state.pop("notice", None):
        st.info(notice)
    login_tab, signup_tab = st.tabs(["로그인", "회원 가입"])
    with login_tab:
        with st.form("login_form", clear_on_submit=True):
            username = st.text_input("아이디", key="login_username")
            password = st.text_input("비밀번호", type="password", key="login_password")
            submitted = st.form_submit_button("로그인", type="primary", use_container_width=True)
        if submitted:
            try:
                login = api.request("POST", "/auth/login", body={"username": username, "password": password})
                token = login["access_token"]
                user = api.request("GET", "/auth/me", token=token)
                api.clear_session()
                st.session_state.token = token
                st.session_state.user = user
                st.rerun()
            except api.ApiError as error:
                if error.status == 401:
                    st.error("아이디 또는 비밀번호를 확인해 주세요.")
                else:
                    api.show_error(error)
    with signup_tab:
        with st.form("signup_form", clear_on_submit=True):
            new_username = st.text_input("아이디", key="signup_username")
            new_password = st.text_input("비밀번호", type="password", key="signup_password")
            nickname = st.text_input("닉네임", key="signup_nickname")
            signup = st.form_submit_button("회원 가입", use_container_width=True)
        if signup:
            try:
                api.request(
                    "POST",
                    "/auth/signup",
                    body={"username": new_username, "password": new_password, "nickname": nickname},
                )
                st.success("가입했어요! 로그인 탭에서 만나 주세요.")
            except api.ApiError as error:
                api.show_error(error)
    st.stop()

try:
    st.session_state.user = api.request("GET", "/auth/me", token=st.session_state.token)
except api.ApiError as error:
    api.show_error(error)
    st.stop()

with st.sidebar:
    st.markdown("### ✨ 별빛 우체국")
    user = st.session_state.user or {}
    st.caption(f"{user.get('nickname', '')} 님 · {'매니저' if user.get('role') == 'manager' else '팬'}")
    if st.button("로그아웃", use_container_width=True):
        api.clear_session()
        st.rerun()

pages = [st.Page("fan.py", title="팬 페이지", icon="💌")]
if st.session_state.user and st.session_state.user.get("role") == "manager":
    pages.append(st.Page("manager.py", title="매니저 페이지", icon="🗓️"))
page = st.navigation(pages)
page.run()

import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, field_validator

from app.api.schemas import ErrorResponse
from app.core.auth import get_current_user
from app.core.database import get_db
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["회원과 로그인"])
Db = Annotated[sqlite3.Connection, Depends(get_db)]
error_401 = {"model": ErrorResponse, "description": "인증 실패"}
error_422 = {"model": ErrorResponse, "description": "필수 값 누락 또는 빈 값"}


class LoginRequest(BaseModel):
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def username_not_blank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("아이디를 입력해 주세요")
        return value

    @field_validator("password")
    @classmethod
    def password_not_blank(cls, value):
        if not value.strip():
            raise ValueError("비밀번호를 입력해 주세요")
        return value


class SignupRequest(LoginRequest):
    nickname: str

    @field_validator("nickname")
    @classmethod
    def nickname_not_blank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("닉네임을 입력해 주세요")
        return value


class UserCreated(BaseModel):
    user_number: int
    username: str
    nickname: str
    role: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str


class CurrentUser(BaseModel):
    nickname: str
    role: str


@router.post(
    "/signup",
    status_code=201,
    response_model=UserCreated,
    responses={409: {"model": ErrorResponse, "description": "중복 아이디"}, 422: error_422},
)
def signup(request: SignupRequest, db: Db):
    return auth_service.signup(db, request.username, request.password, request.nickname)


@router.post("/login", response_model=LoginResponse, responses={401: error_401, 422: error_422})
def login(request: LoginRequest, db: Db):
    return auth_service.login(db, request.username, request.password)


@router.get("/me", response_model=CurrentUser, responses={401: error_401})
def me(user=Depends(get_current_user)):
    return {"nickname": user["nickname"], "role": user["role"]}

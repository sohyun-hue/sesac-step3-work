import sqlite3
import time

from fastapi import HTTPException

from app.core.security import create_token, hash_password, token_digest, verify_password
from app.db import tokens, users


def signup(connection, username, password, nickname):
    password_hash = hash_password(password)
    try:
        return users.create_user(connection, username, password_hash, nickname)
    except sqlite3.IntegrityError as exc:
        connection.rollback()
        if "users.username" in str(exc):
            raise HTTPException(status_code=409, detail="이미 사용 중인 아이디입니다") from exc
        raise


def login(connection, username, password):
    user = users.find_by_username(connection, username)
    if user is None or not verify_password(password, user["password_hash"]):
        raise HTTPException(
            status_code=401, detail="아이디 또는 비밀번호가 올바르지 않습니다", headers={"WWW-Authenticate": "Bearer"}
        )
    token = create_token()
    tokens.create_token(connection, token_digest(token), user["user_number"], int(time.time()) + 3600)
    return {"access_token": token, "token_type": "bearer"}

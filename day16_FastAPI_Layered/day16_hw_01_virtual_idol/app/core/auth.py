import sqlite3
import time
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.database import get_db
from app.core.security import token_digest
from app.db import tokens

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    connection: Annotated[sqlite3.Connection, Depends(get_db)],
):
    if credentials is not None:
        user = tokens.find_user(connection, token_digest(credentials.credentials), int(time.time()))
        if user is not None:
            return user
    raise HTTPException(
        status_code=401, detail="인증 정보가 없거나 유효하지 않습니다", headers={"WWW-Authenticate": "Bearer"}
    )


def require_manager(user=Depends(get_current_user)):
    if user["role"] != "manager":
        raise HTTPException(status_code=403, detail="매니저 권한이 필요합니다")
    return user

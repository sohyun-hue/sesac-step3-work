import sqlite3

from fastapi import HTTPException

from app.db import idols, schedules


def create_schedule(connection, idol_number, title, kind, starts_at):
    if idols.get_idol(connection, idol_number) is None:
        raise HTTPException(status_code=404, detail="아이돌을 찾을 수 없습니다")
    try:
        return schedules.create_schedule(connection, idol_number, title, kind, starts_at)
    except sqlite3.IntegrityError as exc:
        connection.rollback()
        if "schedules.idol_number, schedules.starts_at" in str(exc):
            raise HTTPException(status_code=409, detail="같은 시각에 이미 일정이 있습니다") from exc
        raise

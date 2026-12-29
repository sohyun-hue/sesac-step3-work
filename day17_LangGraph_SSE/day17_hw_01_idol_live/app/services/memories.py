from fastapi import HTTPException

from app.db import memories as memory_db


def list_memories(connection, user_number):
    return memory_db.list_memories(connection, user_number)


def delete_memory(connection, memory_number, user_number):
    if not memory_db.delete_memory(connection, memory_number, user_number):
        raise HTTPException(status_code=404, detail="메모를 찾을 수 없습니다")

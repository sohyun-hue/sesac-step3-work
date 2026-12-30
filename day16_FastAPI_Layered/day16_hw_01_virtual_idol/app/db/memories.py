def list_memories(connection, user_number):
    return [
        dict(row)
        for row in connection.execute(
            "SELECT memory_number, idol_number, content FROM memories WHERE user_number = ? ORDER BY memory_number",
            (user_number,),
        ).fetchall()
    ]


def delete_memory(connection, memory_number, user_number):
    cursor = connection.execute(
        "DELETE FROM memories WHERE memory_number = ? AND user_number = ?", (memory_number, user_number)
    )
    connection.commit()
    return cursor.rowcount > 0

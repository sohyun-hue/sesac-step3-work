def list_messages(connection, user_number, idol_number):
    return [
        dict(row)
        for row in connection.execute(
            """SELECT role, content, photo_url FROM messages
           WHERE user_number = ? AND idol_number = ? ORDER BY message_number""",
            (user_number, idol_number),
        ).fetchall()
    ]


def recent_messages(connection, user_number, idol_number):
    rows = connection.execute(
        """SELECT role, content FROM messages WHERE user_number = ? AND idol_number = ?
           ORDER BY message_number DESC LIMIT 10""",
        (user_number, idol_number),
    ).fetchall()
    return [dict(row) for row in reversed(rows)]


def save_exchange(connection, user_number, idol_number, message, reply, photo_url):
    try:
        connection.execute(
            "INSERT INTO messages (user_number, idol_number, role, content) VALUES (?, ?, 'user', ?)",
            (user_number, idol_number, message),
        )
        connection.execute(
            "INSERT INTO messages (user_number, idol_number, role, content, photo_url) VALUES (?, ?, 'assistant', ?, ?)",
            (user_number, idol_number, reply, photo_url),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise

def find_by_username(connection, username):
    return connection.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()


def create_user(connection, username, password_hash, nickname):
    cursor = connection.execute(
        "INSERT INTO users (username, password_hash, nickname, role) VALUES (?, ?, ?, 'fan')",
        (username, password_hash, nickname),
    )
    connection.commit()
    return {"user_number": cursor.lastrowid, "username": username, "nickname": nickname, "role": "fan"}

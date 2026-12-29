def create_token(connection, token_hash, user_number, expires_at):
    connection.execute(
        "INSERT INTO tokens (token_hash, user_number, expires_at) VALUES (?, ?, ?)",
        (token_hash, user_number, expires_at),
    )
    connection.commit()


def find_user(connection, token_hash, now):
    return connection.execute(
        """SELECT users.user_number, users.username, users.nickname, users.role
           FROM tokens JOIN users ON tokens.user_number = users.user_number
           WHERE tokens.token_hash = ? AND tokens.expires_at > ?""",
        (token_hash, now),
    ).fetchone()

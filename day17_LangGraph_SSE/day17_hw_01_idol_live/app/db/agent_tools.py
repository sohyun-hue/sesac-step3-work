import time

from app.core.database import connect_db


def upcoming_schedules(idol_number, now):
    connection = connect_db()
    try:
        rows = connection.execute(
            "SELECT title, kind, starts_at FROM schedules WHERE idol_number = ? AND datetime(starts_at) >= datetime(?) ORDER BY starts_at, schedule_number",
            (idol_number, now),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def remember(user_number, idol_number, content):
    connection = connect_db()
    try:
        connection.execute(
            "INSERT INTO memories (user_number, idol_number, content) VALUES (?, ?, ?)",
            (user_number, idol_number, content),
        )
        connection.commit()
    finally:
        connection.close()


def reserve_photo(user_number, photo_day):
    connection = connect_db()
    try:
        connection.execute("BEGIN IMMEDIATE")
        now = int(time.time())
        connection.execute("DELETE FROM photo_requests WHERE status = 'pending' AND created_at < ?", (now - 600,))
        count = connection.execute(
            "SELECT COUNT(*) FROM photo_requests WHERE user_number = ? AND photo_day = ?",
            (user_number, photo_day),
        ).fetchone()[0]
        if count >= 3:
            connection.rollback()
            return None
        cursor = connection.execute(
            "INSERT INTO photo_requests (user_number, photo_day, status, created_at) VALUES (?, ?, 'pending', ?)",
            (user_number, photo_day, now),
        )
        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def finish_photo(photo_number, photo_url):
    connection = connect_db()
    try:
        connection.execute(
            "UPDATE photo_requests SET status = 'completed', photo_url = ? WHERE photo_number = ?",
            (photo_url, photo_number),
        )
        connection.commit()
    finally:
        connection.close()


def cancel_photo(photo_number):
    connection = connect_db()
    try:
        connection.execute("DELETE FROM photo_requests WHERE photo_number = ?", (photo_number,))
        connection.commit()
    finally:
        connection.close()


def photo_limit_reached(user_number, photo_day):
    connection = connect_db()
    try:
        now = int(time.time())
        count = connection.execute(
            """SELECT COUNT(*) FROM photo_requests
               WHERE user_number = ? AND photo_day = ?
                 AND (status = 'completed' OR created_at >= ?)""",
            (user_number, photo_day, now - 600),
        ).fetchone()[0]
        return count >= 3
    finally:
        connection.close()

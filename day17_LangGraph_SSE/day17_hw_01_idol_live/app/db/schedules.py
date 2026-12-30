def list_schedules(connection, idol_number=None, month=None):
    query = "SELECT schedule_number, idol_number, title, kind, starts_at FROM schedules WHERE 1=1"
    values = []
    if idol_number is not None:
        query += " AND idol_number = ?"
        values.append(idol_number)
    if month is not None:
        query += " AND substr(starts_at, 1, 7) = ?"
        values.append(month)
    query += " ORDER BY starts_at, schedule_number"
    return [dict(row) for row in connection.execute(query, values).fetchall()]


def create_schedule(connection, idol_number, title, kind, starts_at):
    cursor = connection.execute(
        "INSERT INTO schedules (idol_number, title, kind, starts_at) VALUES (?, ?, ?, ?)",
        (idol_number, title, kind, starts_at),
    )
    connection.commit()
    return {
        "schedule_number": cursor.lastrowid,
        "idol_number": idol_number,
        "title": title,
        "kind": kind,
        "starts_at": starts_at,
    }

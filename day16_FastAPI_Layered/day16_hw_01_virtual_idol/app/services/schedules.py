from app.db import schedules as schedule_db


def list_schedules(connection, idol_number, month):
    return schedule_db.list_schedules(connection, idol_number, month)

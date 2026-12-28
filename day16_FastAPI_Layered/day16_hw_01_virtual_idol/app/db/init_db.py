import json

from app.core.database import DATA_DIR, connect_db


def initialize_db():
    connection = connect_db()
    try:
        connection.execute("BEGIN IMMEDIATE")
        tables = {
            row["name"] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name IN ('idols', 'schedules')"
            )
        }
        if tables == {"idols", "schedules"}:
            connection.commit()
            return
        if tables:
            raise RuntimeError("아이돌 DB에 필요한 테이블이 일부만 있습니다.")

        idols = json.loads((DATA_DIR / "idols.json").read_text(encoding="utf-8"))
        schedules = json.loads((DATA_DIR / "schedules.json").read_text(encoding="utf-8"))
        connection.execute("""
            CREATE TABLE idols (
                idol_number INTEGER PRIMARY KEY, name TEXT NOT NULL, image TEXT NOT NULL,
                age INTEGER NOT NULL, personality TEXT NOT NULL, speaking_style TEXT NOT NULL,
                world TEXT NOT NULL, look TEXT NOT NULL, likes TEXT NOT NULL, catchphrase TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE schedules (
                schedule_number INTEGER PRIMARY KEY, idol_number INTEGER NOT NULL,
                title TEXT NOT NULL, kind TEXT NOT NULL, starts_at TEXT NOT NULL,
                FOREIGN KEY (idol_number) REFERENCES idols(idol_number),
                UNIQUE (idol_number, starts_at)
            )
        """)
        connection.executemany(
            "INSERT INTO idols VALUES (:idol_number, :name, :image, :age, :personality, :speaking_style, :world, :look, :likes, :catchphrase)",
            [{**idol, "likes": json.dumps(idol["likes"], ensure_ascii=False)} for idol in idols],
        )
        connection.executemany(
            "INSERT INTO schedules VALUES (:schedule_number, :idol_number, :title, :kind, :starts_at)",
            schedules,
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

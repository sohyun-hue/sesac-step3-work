import json

from app.core.database import DATA_DIR, connect_db
from app.core.security import hash_password


def initialize_db():
    connection = connect_db()
    try:
        connection.execute("BEGIN IMMEDIATE")
        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name IN ('idols', 'schedules')"
            )
        }
        if tables not in (set(), {"idols", "schedules"}):
            raise RuntimeError("아이돌 DB에 필요한 테이블이 일부만 있습니다.")
        if not tables:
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
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_number INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL, nickname TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('fan', 'manager'))
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tokens (
                token_hash TEXT PRIMARY KEY, user_number INTEGER NOT NULL, expires_at INTEGER NOT NULL,
                FOREIGN KEY (user_number) REFERENCES users(user_number)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                memory_number INTEGER PRIMARY KEY, user_number INTEGER NOT NULL,
                idol_number INTEGER NOT NULL, content TEXT NOT NULL,
                FOREIGN KEY (user_number) REFERENCES users(user_number),
                FOREIGN KEY (idol_number) REFERENCES idols(idol_number)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                message_number INTEGER PRIMARY KEY AUTOINCREMENT,
                user_number INTEGER NOT NULL, idol_number INTEGER NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL, photo_url TEXT,
                FOREIGN KEY (user_number) REFERENCES users(user_number),
                FOREIGN KEY (idol_number) REFERENCES idols(idol_number)
            )
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS messages_owner_order
            ON messages (user_number, idol_number, message_number)
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS photo_requests (
                photo_number INTEGER PRIMARY KEY AUTOINCREMENT,
                user_number INTEGER NOT NULL, photo_day TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('pending', 'completed')),
                created_at INTEGER NOT NULL, photo_url TEXT,
                FOREIGN KEY (user_number) REFERENCES users(user_number)
            )
        """)
        manager = connection.execute("SELECT role FROM users WHERE username = ?", ("manager",)).fetchone()
        if manager is None:
            connection.execute(
                "INSERT INTO users (username, password_hash, nickname, role) VALUES (?, ?, ?, ?)",
                ("manager", hash_password("manager1234"), "매니저", "manager"),
            )
        elif manager["role"] != "manager":
            raise RuntimeError("manager 아이디가 일반 회원으로 존재합니다. 계정을 확인해 주세요.")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

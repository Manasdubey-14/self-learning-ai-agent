import sqlite3
from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "local_memory.db"


class LocalMemory:
    def __init__(self):
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def _get_connection(self):
        return sqlite3.connect(DB_PATH)

    def _initialize_database(self):
        with self._get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    memory TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def add(self, lesson, user_id="demo_user"):
        if not lesson or not lesson.strip():
            return None

        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO memories (user_id, memory, created_at)
                VALUES (?, ?, ?)
                """,
                (
                    user_id,
                    lesson.strip(),
                    datetime.now(timezone.utc).isoformat()
                )
            )

            return cursor.lastrowid

    def search(self, query, user_id="demo_user", limit=5):
        words = [
            word.lower()
            for word in query.split()
            if len(word) > 2
        ]

        if not words:
            return []

        conditions = " OR ".join(
            ["LOWER(memory) LIKE ?" for _ in words]
        )

        parameters = [f"%{word}%" for word in words]

        with self._get_connection() as connection:
            rows = connection.execute(
                f"""
                SELECT id, memory, created_at
                FROM memories
                WHERE user_id = ? AND ({conditions})
                ORDER BY id DESC
                LIMIT ?
                """,
                [user_id, *parameters, limit]
            ).fetchall()

        return [
            {
                "id": row[0],
                "memory": row[1],
                "created_at": row[2]
            }
            for row in rows
        ]
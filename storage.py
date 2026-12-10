import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("data/tasks.db")


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                source_url TEXT,
                question TEXT,
                response TEXT,
                status TEXT NOT NULL
            )
        """)


def add_task(source_url: str, question: str, response: str = "", status: str = "DETECTED"):
    init_db()
    with sqlite3.connect(DB_PATH) as con:
        cur = con.execute(
            "INSERT INTO tasks(created_at, source_url, question, response, status) VALUES(?,?,?,?,?)",
            (datetime.now().isoformat(timespec="seconds"), source_url, question, response, status)
        )
        return cur.lastrowid


def update_task(task_id: int, response: str, status: str):
    init_db()
    with sqlite3.connect(DB_PATH) as con:
        con.execute("UPDATE tasks SET response=?, status=? WHERE id=?",
                    (response, status, task_id))


def get_tasks(limit: int = 30):
    init_db()
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        return [dict(row) for row in con.execute(
            "SELECT * FROM tasks ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()]

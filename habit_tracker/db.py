from __future__ import annotations

import os
import sqlite3
from pathlib import Path

DEFAULT_DB_NAME = "habits.db"


def get_db_path() -> Path:
    """
    DB location:
    - If HABIT_DB_PATH env var is set, use it.
    - Else, create/use ./habits.db in the current working directory.
    """
    env_path = os.getenv("HABIT_DB_PATH")
    if env_path:
        return Path(env_path).expanduser().resolve()
    return (Path.cwd() / DEFAULT_DB_NAME).resolve()


def connect() -> sqlite3.Connection:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS habit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                done_date TEXT NOT NULL,
                FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE,
                UNIQUE (habit_id, done_date)
            );

            CREATE INDEX IF NOT EXISTS idx_logs_habit_date
                ON habit_logs(habit_id, done_date);
            """
        )

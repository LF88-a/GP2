import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "activity.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_activity_store():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_time TEXT NOT NULL,
                event_type TEXT NOT NULL,
                classification TEXT NOT NULL,
                action TEXT NOT NULL,
                filename TEXT,
                details TEXT
            )
        """)


def log_activity(
    event_type: str,
    classification: str,
    action: str,
    filename: str = None,
    details: str = None,
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO activity_logs (
                event_time,
                event_type,
                classification,
                action,
                filename,
                details
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                event_type,
                classification,
                action,
                filename,
                details,
            ),
        )


def get_activity_logs(limit: int = 100):
    limit = max(1, min(limit, 500))

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, event_time, event_type, classification,
                   action, filename, details
            FROM activity_logs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]
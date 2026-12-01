import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "activity.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row
    return connection


def initialize_activity_store():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS admin_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(admin_accounts)"
            ).fetchall()
        }

        if "full_name" not in columns:
            connection.execute(
                "ALTER TABLE admin_accounts ADD COLUMN full_name TEXT"
            )

        if "email" not in columns:
            connection.execute(
                "ALTER TABLE admin_accounts ADD COLUMN email TEXT"
            )

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_admin_email
            ON admin_accounts(email COLLATE NOCASE)
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                username TEXT,
                email TEXT,
                role TEXT
            )
        """)


        connection.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_time TEXT NOT NULL,
                event_type TEXT NOT NULL,
                classification TEXT NOT NULL,
                action TEXT NOT NULL,
                filename TEXT,
                details TEXT,
                user_id TEXT REFERENCES users(user_id)
            )
        """)
        columns = [
            row["name"]
            for row in connection.execute("PRAGMA table_info(activity_logs)")
        ]

        if "user_id" not in columns:
            connection.execute(
                "ALTER TABLE activity_logs "
                "ADD COLUMN user_id TEXT REFERENCES users(user_id)"
            )

def log_activity(
    event_type: str,
    classification: str,
    action: str,
    filename: str = None,
    details: str = None,
    user_id: str = None,
):
    with get_connection() as connection:
            if user_id:
             connection.execute(
                "INSERT INTO users (user_id, role) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO NOTHING",
                (user_id, "user"),
            )
            connection.execute(
            """
            INSERT INTO activity_logs (
                event_time,
                event_type,
                classification,
                action,
                filename,
                details,
                user_id

            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                event_type,
                classification,
                action,
                filename,
                details,
                user_id,
            ),
        )


def get_activity_logs(limit: int = 100):
    limit = max(1, min(limit, 500))

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, event_time, event_type, classification,
                   action, filename, details, user_id
            FROM activity_logs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]
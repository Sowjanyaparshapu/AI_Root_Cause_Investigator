import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

DB_PATH = Path("outputs/history.db")
RESOLVED_DIR = Path("data/resolved")


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.execute(
        "CREATE TABLE IF NOT EXISTS investigations ("
        "id INTEGER PRIMARY KEY, created TEXT, error TEXT, mode TEXT, "
        "report TEXT, cause TEXT, fix TEXT)"
    )
    return db


def save_investigation(error, mode, report):
    """Store one investigation and return its id."""
    with closing(_connect()) as db, db:
        cursor = db.execute(
            "INSERT INTO investigations (created, error, mode, report) VALUES (?, ?, ?, ?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M"), error, mode, report),
        )
        return cursor.lastrowid


def list_investigations():
    """Return past investigations, newest first."""
    with closing(_connect()) as db:
        db.row_factory = sqlite3.Row
        return db.execute("SELECT * FROM investigations ORDER BY id DESC").fetchall()


def save_resolution(investigation_id, error, cause, fix):
    """Record the confirmed cause and fix, and add them to the knowledge base."""
    RESOLVED_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RESOLVED_DIR / f"RESOLVED_{stamp}_{investigation_id}.txt"
    path.write_text(
        f"Error message:\n{error}\n\nRoot cause:\n{cause}\n\nResolution:\n{fix}\n",
        encoding="utf-8",
    )
    with closing(_connect()) as db, db:
        db.execute(
            "UPDATE investigations SET cause = ?, fix = ? WHERE id = ?",
            (cause, fix, investigation_id),
        )
"""Health events stored in local SQLite."""

import sqlite3
from contextlib import closing
from datetime import datetime, timezone

import pandas as pd


class HistoryError(Exception):
    """The history database cannot be read or written."""


SCHEMA = "CREATE TABLE IF NOT EXISTS events (time TEXT, source TEXT, state TEXT, detail TEXT)"


def save(path: str, source: str, state: str, detail: str) -> None:
    try:
        with closing(sqlite3.connect(path)) as db, db:
            db.execute(SCHEMA)
            now = datetime.now(timezone.utc).isoformat(timespec="seconds")
            db.execute("INSERT INTO events VALUES (?,?,?,?)", (now, source, state, detail))
    except sqlite3.Error as error:
        raise HistoryError(str(error)) from error


def recent(path: str, limit: int = 50) -> pd.DataFrame:
    try:
        with closing(sqlite3.connect(path)) as db, db:
            db.execute(SCHEMA)
            query = "SELECT * FROM events ORDER BY rowid DESC LIMIT ?"
            return pd.read_sql(query, db, params=(limit,))
    except (sqlite3.Error, pd.errors.DatabaseError) as error:
        raise HistoryError(str(error)) from error

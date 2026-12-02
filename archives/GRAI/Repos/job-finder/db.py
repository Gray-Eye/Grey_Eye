# ponytail: replaced SQLAlchemy with stdlib sqlite3; merged schema + connection
import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


def _ensure_dir(path: str | Path) -> None:
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)


def get_connection(db_path: str | Path = ":memory:") -> sqlite3.Connection:
    _ensure_dir(db_path)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=5000")
    _create_tables(conn)
    return conn


@contextmanager
def get_db(db_path: str | Path = ":memory:") -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS raw_offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_url TEXT NOT NULL UNIQUE,
            board TEXT NOT NULL,
            raw_html TEXT,
            raw_text TEXT,
            scraped_at TEXT DEFAULT (datetime('now')),
            status TEXT DEFAULT 'pending'
        );
        CREATE TABLE IF NOT EXISTS offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_id INTEGER NOT NULL REFERENCES raw_offers(id) ON DELETE CASCADE,
            title TEXT,
            company TEXT,
            location TEXT,
            salary_min INTEGER,
            salary_max INTEGER,
            currency TEXT DEFAULT 'EUR',
            description_clean TEXT,
            skills TEXT,
            preferred_skills TEXT,
            seniority TEXT,
            employment_type TEXT,
            embedding BLOB,
            features TEXT,
            score REAL,
            tfidf_score REAL,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS applied (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            offer_id INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
            cv_variant TEXT,
            cover_letter_path TEXT,
            match_score REAL,
            tfidf_score REAL,
            applied_at TEXT,
            status TEXT DEFAULT 'pending',
            outcome TEXT
        );
    """)


if __name__ == "__main__":
    conn = get_connection(":memory:")
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [r[0] for r in cursor.fetchall()]
    assert "raw_offers" in tables, f"missing raw_offers: {tables}"
    assert "offers" in tables
    assert "applied" in tables
    conn.close()
    print("db.py: ok")

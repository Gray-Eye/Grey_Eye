"""bronze_to_ge.py — Silver SQLite → GE_light session_dumps table.

Reads unprocessed events from the silver transcript store,
inserts full content into GE_light's session_dumps table.

Usage:
    python scripts/bronze_to_ge.py --process
    python scripts/bronze_to_ge.py --status
    python scripts/bronze_to_ge.py --dry-run
"""

import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime

# Silver DB path candidates (try relative first, then absolute)
SILVER_CANDIDATES = [
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "transcripts", "silver"),
    os.path.join(os.path.expanduser("~"), "Active", "transcripts", "silver"),
]

# GE_light auto-detect paths (same as gold_bridge.py)
GE_LIGHT_PATHS = [
    os.path.join(os.path.expanduser("~"), "Documents", "Grey Eye", "Repos", "GE_light"),
    os.path.join(os.path.expanduser("~"), "GE_light"),
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "GE_light"),
]

TRACKING_SQL = """
CREATE TABLE IF NOT EXISTS ge_dump_log (
    event_id    INTEGER PRIMARY KEY,
    dumped_at   TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def _find_silver_db() -> str | None:
    for candidate in SILVER_CANDIDATES:
        path = os.path.join(candidate, "transcript_store.db")
        if os.path.isfile(path):
            return path
    return None


def _find_ge_light() -> str | None:
    for p in GE_LIGHT_PATHS:
        if os.path.isdir(os.path.join(p, "ge_core")):
            return p
    return None


def _load_memory_engine(ge_path: str):
    sys.path.insert(0, ge_path)
    from ge_core.memory_engine import MemoryEngine
    return MemoryEngine()


def _ensure_tracking(conn: sqlite3.Connection):
    conn.executescript(TRACKING_SQL)
    conn.commit()


def _get_unprocessed(conn: sqlite3.Connection, limit: int = 200) -> list[dict]:
    rows = conn.execute(
        """SELECT e.id, e.agent, e.session_id, e.event_type, e.ts, e.content
           FROM events e
           LEFT JOIN ge_dump_log g ON e.id = g.event_id
           WHERE g.event_id IS NULL
           ORDER BY e.id ASC
           LIMIT ?""",
        (limit,),
    ).fetchall()
    return [
        {"id": r[0], "agent": r[1], "session_id": r[2],
         "event_type": r[3], "ts": r[4], "content": r[5]}
        for r in rows
    ]


def _parse_date(ts: str) -> str:
    try:
        return datetime.fromisoformat(ts).strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return datetime.now().strftime("%Y-%m-%d")


def process(conn: sqlite3.Connection, ge_path: str, dry_run: bool = False) -> dict:
    _ensure_tracking(conn)

    events = _get_unprocessed(conn)
    if not events:
        return {"status": "idle", "reason": "No unprocessed events", "events_processed": 0}

    memory = None if dry_run else _load_memory_engine(ge_path)
    processed_ids = []

    for ev in events:
        date = _parse_date(ev["ts"])

        if not dry_run and memory is not None:
            memory.dump_session(
                agent=ev["agent"],
                session_id=ev["session_id"],
                date=date,
                full_content=ev["content"],
                source="silver_events",
            )

        processed_ids.append(ev["id"])

    if not dry_run and memory is not None:
        memory.conn.commit()
        memory.close()

        for eid in processed_ids:
            conn.execute(
                "INSERT OR IGNORE INTO ge_dump_log (event_id) VALUES (?)",
                (eid,),
            )
        conn.commit()

    return {
        "status": "ok",
        "events_processed": len(processed_ids),
        "ids": processed_ids,
        "dry_run": dry_run,
    }


def status(conn: sqlite3.Connection) -> dict:
    total = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    dumped = conn.execute("SELECT COUNT(*) FROM ge_dump_log").fetchone()[0]
    pending = total - dumped
    return {"total_events": total, "dumped": dumped, "pending": pending}


def main():
    parser = argparse.ArgumentParser(
        description="Bronze-to-GE bridge: silver SQLite events → GE_light session_dumps"
    )
    parser.add_argument("--process", action="store_true", help="Run ingestion to GE_light")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing to GE_light")
    parser.add_argument("--status", action="store_true", help="Show GE dump status")
    parser.add_argument("--ge-path", default=None, help="GE_light path (auto-detect if omitted)")
    args = parser.parse_args()

    if args.dry_run:
        args.process = True
    if not args.process and not args.status:
        parser.print_help()
        return

    silver_db = _find_silver_db()
    if not silver_db:
        print("ERROR: Silver transcript store not found at any known location.", file=sys.stderr)
        print("       Expected transcript_store.db in:", file=sys.stderr)
        for c in SILVER_CANDIDATES:
            print(f"         {os.path.join(c, 'transcript_store.db')}", file=sys.stderr)
        print("       Run silver_processor.py --process first to populate it.", file=sys.stderr)
        sys.exit(1)

    conn = sqlite3.connect(silver_db)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")

    if args.status:
        st = status(conn)
        print(json.dumps(st, indent=2))
        conn.close()
        return

    ge_path = args.ge_path or _find_ge_light()
    if not ge_path:
        print("ERROR: GE_light not found. Provide --ge-path or check install.", file=sys.stderr)
        conn.close()
        sys.exit(1)

    print(f"Silver DB: {silver_db}")
    print(f"GE_light : {ge_path}")

    result = process(conn, ge_path, dry_run=args.dry_run)
    print(json.dumps(result, indent=2))
    conn.close()


if __name__ == "__main__":
    main()

# ponytail: replaced SQLAlchemy with sqlite3; kept same generate_report signature
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from ponytail.db import get_connection


def generate_report(db_path: str | Path) -> str:
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT a.id, o.title, o.company, o.score, a.status, a.applied_at, r.source_url "
        "FROM applied a JOIN offers o ON a.offer_id = o.id "
        "JOIN raw_offers r ON o.raw_id = r.id ORDER BY a.id"
    ).fetchall()
    conn.close()
    if not rows:
        return "No applications prepared yet."
    lines = ["# HITL Application Report", f"Total: {len(rows)}", ""]
    for row in rows:
        lines.append(f"## {row['title'] or 'Unknown'} at {row['company'] or 'Unknown'}")
        lines.append(f"  Status: {row['status']}")
        lines.append(f"  Score: {row['score'] or 0.0:.2f}")
        lines.append(f"  URL: {row['source_url']}")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    assert generate_report(":memory:") == "No applications prepared yet."
    print("apply.py: ok")

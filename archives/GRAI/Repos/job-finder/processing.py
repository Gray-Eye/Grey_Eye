# ponytail: replaced SQLAlchemy with sqlite3; kept extract_job_posting signature
from pathlib import Path

from ponytail.db import get_connection
from ponytail.models_extractor import extract_job_posting


def extract_offers(db_path: str | Path, client, model: str = "phi3") -> int:
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT o.id, r.raw_text FROM offers o JOIN raw_offers r ON o.raw_id = r.id WHERE o.title IS NULL AND r.raw_text IS NOT NULL"
    ).fetchall()
    count = 0
    for row in rows:
        result = extract_job_posting(text=row["raw_text"], client=client, model=model)
        conn.execute(
            "UPDATE offers SET title=?, company=?, location=?, salary_min=?, salary_max=?, skills=?, seniority=?, employment_type=? WHERE id=?",
            (
                result.title or None,
                result.company or None,
                result.location or None,
                int(result.salary_min) if result.salary_min else None,
                int(result.salary_max) if result.salary_max else None,
                None,
                result.seniority or None,
                result.employment_type or None,
                row["id"],
            ),
        )
        count += 1
    conn.commit()
    conn.close()
    return count


if __name__ == "__main__":
    import tempfile, os
    from ponytail.db import get_connection
    db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    db.close()
    try:
        conn = get_connection(db.name)
        conn.execute("INSERT INTO raw_offers (source_url, board, raw_text) VALUES ('https://a.com/1', 'test', 'Python developer')")
        conn.execute("INSERT INTO offers (raw_id) VALUES (1)")
        conn.commit()
        conn.close()

        class MockClient:
            def generate(self, prompt, model="", temperature=0.3, max_tokens=1024):
                return '{"title": "Engineer", "company": "Acme"}'

        n = extract_offers(db.name, MockClient())
        assert n == 1, f"expected 1 got {n}"
        conn2 = get_connection(db.name)
        row = conn2.execute("SELECT title, company FROM offers WHERE id=1").fetchone()
        assert row["title"] == "Engineer"
        assert row["company"] == "Acme"
        conn2.close()
        print("processing.py: ok")
    finally:
        os.unlink(db.name)

# ponytail: sklearn TfidfVectorizer is already a dep — using it directly is shorter than reimplementing
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ponytail.db import get_connection


def score_offers(db_path: str | Path, profile_text: str) -> int:
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT o.id, r.raw_text FROM offers o JOIN raw_offers r ON o.raw_id = r.id WHERE r.raw_text IS NOT NULL"
    ).fetchall()
    if not rows:
        conn.close()
        return 0
    ids = [r["id"] for r in rows]
    texts = [r["raw_text"] for r in rows]
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform(texts + [profile_text])
    scores = cosine_similarity(tfidf[:-1], tfidf[-1:]).flatten()
    for oid, sc in zip(ids, scores):
        conn.execute("UPDATE offers SET tfidf_score = ?, score = ? WHERE id = ?", (float(sc), float(sc), oid))
    conn.commit()
    conn.close()
    return len(ids)


if __name__ == "__main__":
    import tempfile, os
    db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    db.close()
    try:
        conn = get_connection(db.name)
        conn.execute("INSERT INTO raw_offers (source_url, board, raw_text) VALUES ('https://a.com/1', 'test', 'Python developer role')")
        conn.execute("INSERT INTO offers (raw_id) VALUES (1)")
        conn.commit()
        conn.close()
        n = score_offers(db.name, "Python developer")
        assert n == 1, f"expected 1, got {n}"
        conn2 = get_connection(db.name)
        row = conn2.execute("SELECT score FROM offers WHERE id = 1").fetchone()
        assert row["score"] is not None and row["score"] > 0
        conn2.close()
        print("classify_score.py: ok")
    finally:
        os.unlink(db.name)

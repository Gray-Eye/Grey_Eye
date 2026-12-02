# ponytail: replaced FAISS + SQLAlchemy with SimpleIndex + sqlite3; merged build_index + search_offers
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ponytail.db import get_connection
from ponytail.models_embeddings import SimpleIndex


@dataclass
class SearchResult:
    id: int
    title: str | None
    company: str | None
    location: str | None
    score: float
    source_url: str


def build_index(db_path: str | Path, index_path: str | Path, embedder, dim: int = 384) -> int:
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT r.id, r.raw_text FROM raw_offers r LEFT JOIN offers o ON r.id = o.raw_id WHERE o.id IS NULL AND r.raw_text IS NOT NULL"
    ).fetchall()
    if not rows:
        conn.close()
        return 0
    index = SimpleIndex(dim=dim)
    count = 0
    for row in rows:
        vec = embedder.encode(row["raw_text"]).astype(np.float32)
        conn.execute("INSERT INTO offers (raw_id, embedding) VALUES (?, ?)", (row["id"], vec.tobytes()))
        offer_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        index.add(vec, offer_id)
        count += 1
    if count:
        index.save(index_path)
    conn.commit()
    conn.close()
    return count


def search_offers(query: str, db_path: str | Path, index_path: str | Path, embedder, k: int = 20, dim: int = 384) -> list[SearchResult]:
    index_path = Path(index_path)
    if not index_path.exists():
        cnt = build_index(db_path=db_path, index_path=index_path, embedder=embedder, dim=dim)
        if cnt == 0:
            return []
    index = SimpleIndex(dim=dim)
    try:
        index.load(index_path)
    except FileNotFoundError:
        return []
    query_vec = embedder.encode(query).astype(np.float32)
    results = index.search(query_vec, k=k)
    if not results:
        return []
    offer_ids = [r[0] for r in results]
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT o.id, o.title, o.company, o.location, r.source_url FROM offers o JOIN raw_offers r ON o.raw_id = r.id WHERE o.id IN ({})".format(",".join("?" * len(offer_ids))),
        offer_ids,
    ).fetchall()
    id_map = {r["id"]: r for r in rows}
    conn.close()
    output = []
    for offer_id, distance in results:
        row = id_map.get(offer_id)
        if row is None:
            continue
        output.append(SearchResult(id=row["id"], title=row["title"], company=row["company"], location=row["location"], score=distance, source_url=row["source_url"]))
    return output


if __name__ == "__main__":
    # inline check: index + search with stub embedder
    class StubEmbed:
        def encode(self, text):
            return np.zeros(384, dtype=np.float32)
    conn = get_connection(":memory:")
    conn.execute("INSERT INTO raw_offers (source_url, board, raw_text) VALUES ('https://a.com/1', 'test', 'Python developer')")
    conn.commit()
    conn.close()
    cnt = build_index(":memory:", "NUL" if __import__("os").name == "nt" else "/dev/null", StubEmbed())
    assert cnt == 1
    print("search.py: ok")

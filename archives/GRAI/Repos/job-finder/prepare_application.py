# ponytail: replaced SQLAlchemy with sqlite3; sklearn TfidfVectorizer kept (existing dep)
from datetime import datetime, timezone
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ponytail.db import get_connection


class PrivacyError(Exception):
    def __init__(self, destination: str):
        super().__init__(f"Refusing to send data to external destination: {destination}")


def render_template(template_path: Path, context: dict) -> str:
    content = template_path.read_text()
    for key, value in context.items():
        content = content.replace(f"{{{key}}}", str(value) if value else "")
    return content


def discover_templates(template_dir: Path) -> list[Path]:
    return sorted(template_dir.glob("*.md")) if template_dir.exists() else []


def _load_cv_texts(cv_dir: Path) -> list[tuple[Path, str]]:
    return [(p, p.read_text()) for p in sorted(cv_dir.glob("*.md"))]


def select_cv_variant(cv_dir: Path, offer_text: str) -> Path | None:
    cvs = _load_cv_texts(cv_dir)
    if not cvs:
        return None
    paths = [p for p, _ in cvs]
    texts = [t for _, t in cvs]
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform(texts + [offer_text])
    scores = cosine_similarity(tfidf[:-1], tfidf[-1:]).flatten()
    return paths[int(scores.argmax())]


def _get_offer_context(db_path: str | Path, offer_id: int) -> dict:
    conn = get_connection(db_path)
    row = conn.execute(
        "SELECT o.title, o.company, o.location, o.score, r.raw_text, r.board "
        "FROM offers o JOIN raw_offers r ON o.raw_id = r.id WHERE o.id = ?", (offer_id,)
    ).fetchone()
    conn.close()
    if row is None:
        raise ValueError(f"Offer {offer_id} not found")
    return {"company": row["company"] or "", "role": row["title"] or "", "skills_highlight": "", "experience_relevant": "", "raw_text": row["raw_text"] or "", "score": row["score"] or 0.0, "board": row["board"] or "unknown"}


def prepare_application(db_path: str | Path, offer_id: int, template_path: Path, output_dir: Path, cv_dir: Path | None = None) -> dict | None:
    context = _get_offer_context(db_path, offer_id)
    offer_board = context["board"]
    offer_output_dir = output_dir / offer_board / str(offer_id)
    offer_output_dir.mkdir(parents=True, exist_ok=True)
    cover_path = offer_output_dir / "cover_letter.md"
    cover_path.write_text(render_template(template_path, context))
    selected_cv = None
    if cv_dir:
        found = select_cv_variant(cv_dir, context["raw_text"])
        if found:
            selected_cv = str(found)
            (offer_output_dir / found.name).write_text(found.read_text())
    context["cv_path"] = selected_cv
    context["cover_letter_path"] = str(cover_path)
    conn = get_connection(db_path)
    conn.execute(
        "INSERT INTO applied (offer_id, cv_variant, cover_letter_path, match_score, status, applied_at) VALUES (?, ?, ?, ?, 'pending', ?)",
        (offer_id, selected_cv, str(cover_path), context["score"], datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()
    return context


if __name__ == "__main__":
    t = render_template(Path(".") / "nonexistent", {})
    assert not discover_templates(Path("/nonexistent"))
    print("prepare_application.py: ok")

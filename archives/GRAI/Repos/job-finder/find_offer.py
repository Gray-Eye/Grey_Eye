# ponytail: replaced SQLAlchemy with stdlib sqlite3; simplified store + scan
from pathlib import Path

from ponytail.boards import BOARD_REGISTRY, RawOffer
from ponytail.db import get_connection


def store_offer(offer: RawOffer, conn) -> bool:
    try:
        conn.execute(
            "INSERT INTO raw_offers (source_url, board, raw_html, raw_text, status) VALUES (?, ?, ?, ?, 'pending')",
            (offer.source_url, offer.board, offer.raw_html, offer.raw_text),
        )
        return True
    except Exception:
        return False


def scan_all_boards(query: str, location: str = "", db_path: str | Path = ":memory:") -> int:
    conn = get_connection(db_path)
    total = 0
    for name, scraper_cls in BOARD_REGISTRY.items():
        scraper = scraper_cls()
        offers = scraper.search(query=query, location=location)
        for offer in offers:
            if store_offer(offer, conn):
                total += 1
    conn.commit()
    conn.close()
    return total


if __name__ == "__main__":
    from ponytail.boards import BoardScraper, RawOffer

    _saved = {}
    import ponytail.boards
    _saved.update(ponytail.boards.BOARD_REGISTRY)
    ponytail.boards.BOARD_REGISTRY.clear()

    class DummyScraper(BoardScraper):
        board_name = "dummy"
        base_url = "https://dummy.com"
        def search(self, query, location=""):
            return [RawOffer(source_url="https://dummy.com/job/1", board="dummy", raw_text="test")]
        def get_detail(self, url):
            return RawOffer(source_url=url, board="dummy")

    ponytail.boards.register_board(DummyScraper)
    total = scan_all_boards(query="test", db_path=":memory:")
    assert total == 1, f"expected 1, got {total}"
    ponytail.boards.BOARD_REGISTRY.clear()
    ponytail.boards.BOARD_REGISTRY.update(_saved)
    print("find_offer.py: ok")

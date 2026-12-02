# ponytail: merged base.py + __init__.py + indeed.py into one module; removed ABC decorator
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup


@dataclass
class RawOffer:
    source_url: str
    board: str
    raw_html: str | None = None
    raw_text: str | None = field(default=None)


class BoardScraper(ABC):
    board_name: str = ""
    base_url: str = ""

    @abstractmethod
    def search(self, query: str, location: str = "") -> list[RawOffer]: ...

    @abstractmethod
    def get_detail(self, url: str) -> RawOffer: ...


BOARD_REGISTRY: dict[str, type[BoardScraper]] = {}


def register_board(cls: type[BoardScraper]) -> type[BoardScraper]:
    BOARD_REGISTRY[cls.board_name] = cls
    return cls


def get_scraper(name: str) -> BoardScraper:
    if name not in BOARD_REGISTRY:
        raise KeyError(f"Unknown board: {name}. Available: {list(BOARD_REGISTRY)}")
    return BOARD_REGISTRY[name]()


@register_board
class Indeed(BoardScraper):
    board_name = "indeed"
    base_url = "https://www.indeed.com"

    def __init__(self):
        self._robots = RobotFileParser()
        self._robots.set_url(urljoin(self.base_url, "/robots.txt"))
        try:
            self._robots.read()
        except Exception:
            pass

    def robots_check(self, url: str) -> bool:
        return self._robots.can_fetch("*", url)

    def search(self, query: str, location: str = "", max_pages: int = 5) -> list[RawOffer]:
        results: list[RawOffer] = []
        for page in range(max_pages):
            resp = requests.get(f"{self.base_url}/jobs", params={"q": query, "l": location, "start": page * 10}, timeout=30)
            if not resp.ok:
                raise ConnectionError(f"Indeed returned {resp.status_code}")
            offers = self._parse_search_results(resp.text)
            if not offers:
                break
            results.extend(offers)
            if page < max_pages - 1:
                import random, time
                time.sleep(random.uniform(2, 5))
        return results

    def _parse_search_results(self, html: str) -> list[RawOffer]:
        soup = BeautifulSoup(html, "html.parser")
        offers = []
        for card in soup.select("[data-jk]"):
            jk = card.get("data-jk")
            if not jk:
                continue
            get = lambda sel, attr="": (el := card.select_one(sel)) and (el.get_text(strip=True) if not attr else el.get(attr))
            title = card.select_one("h2.jobTitle a")
            company = card.select_one("[data-testid='company-name']")
            location_el = card.select_one("[data-testid='text-location']")
            snippet = card.select_one(".job-snippet")
            raw_text = f"{title.get_text(strip=True) if title else ''} at {company.get_text(strip=True) if company else ''} in {location_el.get_text(strip=True) if location_el else ''}. {snippet.get_text(strip=True) if snippet else ''}"
            offers.append(RawOffer(source_url=f"{self.base_url}/viewjob?jk={jk}", board=self.board_name, raw_html=str(card), raw_text=raw_text.strip()))
        return offers

    def get_detail(self, url: str) -> RawOffer:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        title = soup.select_one("h1.jobsearch-JobInfoHeader-title")
        company = soup.select_one(".jobsearch-JobInfoHeader-company")
        desc = soup.select_one("#jobDescriptionText")
        raw_text = f"{title.get_text(strip=True) if title else ''} at {company.get_text(strip=True) if company else ''}. {desc.get_text(strip=True) if desc else ''}".strip()
        return RawOffer(source_url=url, board=self.board_name, raw_html=resp.text, raw_text=raw_text)


if __name__ == "__main__":
    offer = RawOffer(source_url="https://example.com/job", board="test")
    assert offer.source_url == "https://example.com/job"
    assert offer.board == "test"
    assert offer.raw_html is None
    assert offer.raw_text is None
    assert get_scraper("indeed").board_name == "indeed"
    try:
        get_scraper("nonexistent")
        assert False, "should raise"
    except KeyError:
        pass
    print("boards.py: ok")

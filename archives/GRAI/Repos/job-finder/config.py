# ponytail: replaced pydantic-settings + pydantic with plain os.environ + dataclass
import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "gemma3:4b"
    data_dir: Path = Path.home() / ".job-finder"
    embedding_dim: int = 384
    board_credentials: dict = field(default_factory=dict)

    @property
    def db_path(self) -> Path:
        return self.data_dir / "job-finder.db"

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            ollama_url=os.environ.get("OLLAMA_URL", "http://localhost:11434"),
            ollama_model=os.environ.get("OLLAMA_MODEL", "gemma3:4b"),
            data_dir=Path(os.environ.get("JOB_FINDER_DATA_DIR", Path.home() / ".job-finder")),
            embedding_dim=int(os.environ.get("EMBEDDING_DIM", "384")),
            board_credentials=_parse_board_credentials(),
        )


def _parse_board_credentials() -> dict:
    creds: dict = {}
    for key, value in os.environ.items():
        parts = key.split("_", 2)
        if len(parts) == 3 and parts[0] == "BOARD" and value:
            board, field = parts[1].lower(), parts[2].lower()
            creds.setdefault(board, {})[field] = value
    return creds


if __name__ == "__main__":
    s = Settings.from_env()
    assert s.ollama_url == "http://localhost:11434"
    assert s.db_path == Path.home() / ".job-finder" / "job-finder.db"
    assert s.embedding_dim == 384
    print("config.py: ok")

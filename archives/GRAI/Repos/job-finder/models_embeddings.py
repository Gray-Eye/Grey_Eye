# ponytail: replaced FAISS (native dep) with pure-numpy L2 brute-force index; kept MiniLMEmbedder wrapper
from pathlib import Path

import numpy as np


class SimpleIndex:
    """Brute-force L2 distance index. Replaces FAISS for small-scale search."""

    def __init__(self, dim: int = 384):
        self.dim = dim
        self._vectors: list[np.ndarray] = []
        self._ids: list[int] = []

    @property
    def size(self) -> int:
        return len(self._ids)

    def add(self, embedding: np.ndarray, offer_id: int) -> None:
        emb = embedding.flatten()
        assert emb.shape[0] == self.dim, f"dim mismatch: {emb.shape[0]} != {self.dim}"
        self._vectors.append(emb)
        self._ids.append(offer_id)

    def search(self, query_embedding: np.ndarray, k: int = 20) -> list[tuple[int, float]]:
        if not self._vectors:
            return []
        q = query_embedding.flatten()
        matrix = np.array(self._vectors)
        distances = np.linalg.norm(matrix - q, axis=1)
        top_k = min(k, len(distances))
        indices = np.argpartition(distances, top_k - 1)[:top_k]
        sorted_idx = indices[np.argsort(distances[indices])]
        return [(self._ids[i], float(distances[i])) for i in sorted_idx]

    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(str(path), vectors=np.array(self._vectors), ids=np.array(self._ids))

    def load(self, path: str | Path) -> None:
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Index not found: {path}")
        data = np.load(str(path))
        self._vectors = list(data["vectors"])
        self._ids = list(data["ids"])


class MiniLMEmbedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", cache_dir: str | Path | None = None):
        self.model_name = model_name
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self._model = None

    def _load(self):
        from sentence_transformers import SentenceTransformer
        self._model = SentenceTransformer(self.model_name) if not (self.cache_dir and self.cache_dir.exists()) else SentenceTransformer(str(self.cache_dir))

    def encode(self, text: str) -> np.ndarray:
        if self._model is None:
            self._load()
        return self._model.encode(text)

    def encode_batch(self, texts: list[str]) -> np.ndarray:
        if self._model is None:
            self._load()
        return self._model.encode(texts)


if __name__ == "__main__":
    idx = SimpleIndex(dim=4)
    assert idx.size == 0
    assert idx.search(np.zeros(4)) == []
    idx.add(np.array([1.0, 0.0, 0.0, 0.0]), 1)
    assert idx.size == 1
    r = idx.search(np.array([1.0, 0.0, 0.0, 0.0]), k=5)
    assert r[0][0] == 1
    assert r[0][1] < 1e-6
    print("models_embeddings.py: ok")

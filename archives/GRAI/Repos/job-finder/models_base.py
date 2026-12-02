# ponytail: replaced httpx with urllib.request (stdlib); replaced tenacity with manual retry loop
import json
import time
import urllib.error
import urllib.request


class ModelUnavailableError(Exception):
    pass


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", timeout_generate: int = 30, timeout_embed: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout_generate = timeout_generate
        self.timeout_embed = timeout_embed

    def _request(self, path: str, data: dict | None = None, timeout: int = 10) -> dict:
        url = f"{self.base_url}/{path.lstrip('/')}"
        body = json.dumps(data).encode() if data else None
        try:
            resp = urllib.request.urlopen(urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}), timeout=timeout)
            return json.loads(resp.read().decode())
        except (urllib.error.URLError, urllib.error.HTTPError, OSError) as e:
            raise ModelUnavailableError(f"Request failed: {e}") from e

    def ping(self) -> bool:
        try:
            self._request("", timeout=5)
            return True
        except Exception:
            return False

    def _retry(self, fn, max_retries: int = 3) -> any:
        last_exc = None
        for attempt in range(max_retries):
            try:
                return fn()
            except (ModelUnavailableError, OSError) as e:
                last_exc = e
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
        raise last_exc

    def generate(self, prompt: str, model: str | None = None, temperature: float = 0.3, max_tokens: int = 1024) -> str:
        if not model:
            model = "gemma3:4b"
        payload = {"model": model, "prompt": prompt, "stream": False, "options": {"temperature": temperature, "num_predict": max_tokens}}

        def _call():
            data = self._request("api/generate", payload, timeout=self.timeout_generate)
            return data.get("response", "")

        return self._retry(_call)

    def embed(self, text: str, model: str | None = None) -> list[float]:
        if not model:
            model = "gemma3:4b"
        payload = {"model": model, "prompt": text}

        def _call():
            data = self._request("api/embeddings", payload, timeout=self.timeout_embed)
            return data.get("embedding", [])

        return self._retry(_call)


if __name__ == "__main__":
    client = OllamaClient()
    assert client.base_url == "http://localhost:11434"
    assert not client.ping()  # no Ollama running in CI
    print("models_base.py: ok")

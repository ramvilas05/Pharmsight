import httpx

from app.core.observability import log_event
from app.services.providers.deterministic import DeterministicLLMProvider


class OpenAICompatibleEmbeddingProvider:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model_name: str,
        dimensions: int,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model_name = model_name
        self.dimensions = dimensions

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        try:
            response = httpx.post(
                f"{self.base_url}/embeddings",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": self.model_name, "input": texts},
                timeout=60.0,
            )
            response.raise_for_status()
        except Exception as exc:
            log_event(
                "provider.embedding_failed",
                provider="openai-compatible",
                model_name=self.model_name,
                input_count=len(texts),
                error_type=type(exc).__name__,
            )
            raise
        log_event(
            "provider.embedding_completed",
            provider="openai-compatible",
            model_name=self.model_name,
            input_count=len(texts),
            status_code=response.status_code,
        )
        payload = response.json()
        items = sorted(payload["data"], key=lambda row: row["index"])
        return [item["embedding"] for item in items]


class OpenAICompatibleLLMProvider:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model_name: str,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model_name = model_name
        self._fallback = DeterministicLLMProvider(model_name="deterministic-fallback")

    def complete(self, *, system: str, user: str) -> str:
        try:
            response = httpx.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model_name,
                    "temperature": 0,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                },
                timeout=60.0,
            )
            response.raise_for_status()
            log_event(
                "provider.llm_completed",
                provider="openai-compatible",
                model_name=self.model_name,
                status_code=response.status_code,
            )
            return response.json()["choices"][0]["message"]["content"]
        except Exception as exc:
            log_event(
                "provider.llm_failed_fallback",
                provider="openai-compatible",
                model_name=self.model_name,
                error_type=type(exc).__name__,
            )
            return self._fallback.complete(system=system, user=user)

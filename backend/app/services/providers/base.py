from typing import Protocol


class EmbeddingProvider(Protocol):
    model_name: str
    dimensions: int

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Return one embedding vector per input text."""


class LLMProvider(Protocol):
    model_name: str

    def complete(self, *, system: str, user: str) -> str:
        """Return a completion string for the given prompts."""

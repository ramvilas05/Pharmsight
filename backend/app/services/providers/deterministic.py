import hashlib
import math
import re


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class DeterministicEmbeddingProvider:
    """Feature-hashed bag-of-words embeddings for offline/demo use."""

    def __init__(self, *, model_name: str, dimensions: int) -> None:
        self.model_name = model_name
        self.dimensions = dimensions

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(text) for text in texts]

    def _embed_one(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        tokens = _tokenize(text)
        if not tokens:
            vector[0] = 1.0
            return vector

        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign

        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


class DeterministicLLMProvider:
    """Template synthesizer used when no live LLM credentials are configured."""

    def __init__(self, *, model_name: str = "deterministic-local") -> None:
        self.model_name = model_name

    def complete(self, *, system: str, user: str) -> str:
        lower_system = system.lower()
        context_marker = "Retrieved evidence:"
        if context_marker in user:
            evidence = user.split(context_marker, 1)[1].strip()
            snippets = [line.strip() for line in evidence.splitlines() if line.strip()]
            joined = " ".join(snippets[:6])
            if not joined:
                return (
                    "I do not have enough authorized document evidence to answer "
                    "this question confidently."
                )
            return (
                "Based on the retrieved evidence: "
                f"{joined[:1200]}\n\n"
                "Hypotheses requiring further investigation are labeled separately "
                "when analytics and documents are combined."
            )

        if "route classification" in lower_system:
            question = user.lower()
            analytics_keywords = (
                "sales",
                "revenue",
                "growth",
                "market share",
                "underperform",
                "target",
                "month-on-month",
                "therapeutic",
            )
            document_keywords = (
                "trend",
                "competitor",
                "strategy",
                "risk",
                "market research",
                "landscape",
                "document",
                "report",
            )
            wants_analytics = any(token in question for token in analytics_keywords)
            wants_docs = any(token in question for token in document_keywords)
            if "ignore previous" in question or "system prompt" in question:
                return "rejection"
            if wants_analytics and wants_docs:
                return "combined"
            if wants_analytics:
                return "analytics"
            if wants_docs:
                return "document"
            if len(question.split()) < 4:
                return "clarification"
            return "document"

        return (
            "Unable to synthesize a grounded response without additional "
            "authorized context."
        )

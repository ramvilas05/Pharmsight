from app.core.config import Settings, get_settings
from app.services.providers.base import EmbeddingProvider, LLMProvider
from app.services.providers.deterministic import (
    DeterministicEmbeddingProvider,
    DeterministicLLMProvider,
)
from app.services.providers.openai_compatible import (
    OpenAICompatibleEmbeddingProvider,
    OpenAICompatibleLLMProvider,
)


def get_embedding_provider(settings: Settings | None = None) -> EmbeddingProvider:
    cfg = settings or get_settings()
    if cfg.use_openai():
        assert cfg.openai_api_key is not None
        return OpenAICompatibleEmbeddingProvider(
            api_key=cfg.openai_api_key.get_secret_value(),
            base_url=cfg.openai_base_url,
            model_name=cfg.embedding_model,
            dimensions=cfg.embedding_dimensions,
        )
    return DeterministicEmbeddingProvider(
        model_name=f"deterministic:{cfg.embedding_model}",
        dimensions=cfg.embedding_dimensions,
    )


def get_llm_provider(settings: Settings | None = None) -> LLMProvider:
    cfg = settings or get_settings()
    if cfg.use_openai():
        assert cfg.openai_api_key is not None
        return OpenAICompatibleLLMProvider(
            api_key=cfg.openai_api_key.get_secret_value(),
            base_url=cfg.openai_base_url,
            model_name=cfg.llm_model,
        )
    return DeterministicLLMProvider(model_name=f"deterministic:{cfg.llm_model}")

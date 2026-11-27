from functools import lru_cache

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Pharmsight"
    app_environment: str = "development"
    database_url: SecretStr
    jwt_secret_key: SecretStr = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = Field(default=30, gt=0, le=1440)
    jwt_issuer: str = "pharmsight-mvp"
    demo_password_tenant_a_admin: SecretStr
    demo_password_tenant_a_user: SecretStr
    demo_password_tenant_b_admin: SecretStr
    demo_password_tenant_b_user: SecretStr

    openai_api_key: SecretStr | None = None

    @field_validator("openai_api_key", mode="before")
    @classmethod
    def blank_openai_key_is_unset(cls, value: object) -> object:
        if value == "":
            return None
        return value
    openai_base_url: str = "https://api.openai.com/v1"
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536
    llm_model: str = "gpt-4o-mini"
    provider_mode: str = "auto"
    chunk_size: int = 800
    chunk_overlap: int = 120
    retrieval_top_k: int = 4
    retrieval_min_score: float = 0.15
    ingestion_max_retries: int = 3

    @field_validator("jwt_algorithm")
    @classmethod
    def validate_jwt_algorithm(cls, value: str) -> str:
        if value not in {"HS256", "HS384", "HS512"}:
            raise ValueError("JWT_ALGORITHM must be HS256, HS384, or HS512")
        return value

    @field_validator("provider_mode")
    @classmethod
    def validate_provider_mode(cls, value: str) -> str:
        allowed = {"auto", "openai", "deterministic"}
        if value not in allowed:
            raise ValueError(f"PROVIDER_MODE must be one of {allowed}")
        return value

    def use_openai(self) -> bool:
        if self.provider_mode == "deterministic":
            return False
        if self.provider_mode == "openai":
            return bool(self.openai_api_key)
        return bool(self.openai_api_key and self.openai_api_key.get_secret_value())


@lru_cache
def get_settings() -> Settings:
    return Settings()

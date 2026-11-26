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

    @field_validator("jwt_algorithm")
    @classmethod
    def validate_jwt_algorithm(cls, value: str) -> str:
        if value not in {"HS256", "HS384", "HS512"}:
            raise ValueError("JWT_ALGORITHM must be HS256, HS384, or HS512")
        return value

def get_settings() -> Settings:
    return Settings()

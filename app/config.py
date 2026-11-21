from functools import lru_cache

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Cosmetic Shop API"
    app_version: str = "0.1.0"
    environment: str = "development"
    docs_enabled: bool = True
    database_url: str | None = None
    database_read_url: str | None = None
    redis_url: str | None = None
    cors_origins: list[str] = Field(default_factory=list)
    health_check_timeout_seconds: float = Field(default=2.0, gt=0)
    jwt_secret: str = "local-development-secret-change-me"
    jwt_issuer: str = "cosmetic-shop"
    jwt_audience: str = "cosmetic-shop-api"
    administrator_jwt_audience: str = "cosmetic-shop-admin-api"
    access_token_minutes: int = Field(default=15, gt=0)
    refresh_token_days: int = Field(default=7, gt=0)
    initial_admin_email: str | None = None
    initial_admin_password: str | None = None

    @field_validator("cors_origins")
    @classmethod
    def reject_wildcard_cors_origin(cls, origins: list[str]) -> list[str]:
        if "*" in origins:
            raise ValueError("CORS origins must be explicit.")
        return origins

    @model_validator(mode="after")
    def require_primary_for_read_database(self) -> Settings:
        if self.database_read_url and not self.database_url:
            raise ValueError("DATABASE_URL is required with DATABASE_READ_URL.")
        return self

    @model_validator(mode="after")
    def require_production_jwt_secret(self) -> Settings:
        if (
            self.environment.lower() == "production"
            and self.jwt_secret == "local-development-secret-change-me"
        ):
            raise ValueError("JWT_SECRET is required outside development.")
        if len(self.jwt_secret) < 32:
            raise ValueError("JWT_SECRET must contain at least 32 characters.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()

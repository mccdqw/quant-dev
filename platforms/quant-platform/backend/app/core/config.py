"""Application configuration using pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    environment: str = "development"
    database_url: str = "postgresql+psycopg2://quant:quant@localhost:5432/quantdb"
    redis_url: str = "redis://localhost:6379/0"
    mlflow_tracking_uri: str = "http://localhost:5000"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    api_v1_prefix: str = "/api/v1"


settings = Settings()

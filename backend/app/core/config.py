
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    # Application configuration
    app_name: str = "SkillMirror 2.0"
    app_version: str = "0.1.0"

    app_env: Literal[
        "development",
        "testing",
        "production"
    ] = "development"

    app_debug: bool = False

    # Database connection configuration
    db_host: str = "localhost"
    db_port: int = Field(default=5433, ge=1, le=65535)
    db_name: str = "skillmirror_dev"
    db_user: str = "skillmirror_dev_app"
    db_password: SecretStr | None = None

    # Database connection pool configuration
    db_pool_size: int = Field(default=5, ge=1)
    db_max_overflow: int = Field(default=5, ge=0)
    db_pool_timeout: int = Field(default=30, gt=0)
    db_pool_recycle: int = Field(default=1800, gt=0)

    # Database behaviour
    db_echo: bool = False
    db_schema: str = "skillmirror"

    # External job market API configuration
    adzuna_app_id: str | None = None
    adzuna_app_key: SecretStr | None = None

    job_api_timeout: float = Field(
        default=15.0,
        gt=0,
        le=60
    )

    job_api_cache_ttl: int = Field(
        default=300,
        ge=0,
        le=86400
    )

    job_api_cache_max_entries: int = Field(
        default=128,
        ge=1,
        le=1024
    )

    job_provider: Literal["mock", "adzuna"] = "mock"

    # AI Career Copilot configuration

    copilot_provider: Literal["local", "groq"] = "local"

    groq_api_key: SecretStr | None = None

    groq_model: str = "openai/gpt-oss-20b"

    groq_timeout: float = Field(
        default=30.0,
        gt=0,
        le=120,
    )

    groq_max_tokens: int = Field(
        default=2048,
        ge=128,
        le=8192
    )

    @property
    def database_url(self) -> URL:

        if (
            self.db_password is None
            or not self.db_password.get_secret_value()
        ):
            raise ValueError(
                "DB_PASSWORD must be configured."
            )

        if self.app_env == "testing" and (
            self.db_name != "skillmirror_test"
            or self.db_user != "skillmirror_test_app"
        ):
            raise ValueError(
                "Testing requires dedicated test database credentials."
            )

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name
        )

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    jwt_secret_key: SecretStr
    jwt_access_token_expire_minutes: int = Field(
        default=30,
        ge=1,
        le=1440,
)


@lru_cache
def get_settings() -> Settings:
    return Settings()

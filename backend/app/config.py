"""Configuracoes do aplicativo carregadas a partir de variaveis de ambiente."""

from functools import lru_cache

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuracoes centrais do AdsPilot."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database — Railway injeta DATABASE_URL automaticamente
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/adspilot"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # Auth
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Encriptacao de tokens do Meta
    ENCRYPTION_KEY: str = ""

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL_PRIMARY: str = "gpt-4.1"
    OPENAI_MODEL_MINI: str = "gpt-4.1-mini"

    # Meta Ads
    META_APP_ID: str = ""
    META_APP_SECRET: str = ""
    META_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/meta/callback"

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"
    ALLOWED_ORIGINS: str = "http://localhost:3000"

    @computed_field
    @property
    def DATABASE_URL_ASYNC(self) -> str:
        """Deriva a URL async (asyncpg) a partir da DATABASE_URL."""
        url = self._ensure_ssl(self.DATABASE_URL)
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+asyncpg://", 1)
        return url

    @computed_field
    @property
    def DATABASE_URL_SYNC(self) -> str:
        """Deriva a URL sync (psycopg2) a partir da DATABASE_URL."""
        url = self._ensure_ssl(self.DATABASE_URL)
        if url.startswith("postgresql+asyncpg://"):
            return url.replace("postgresql+asyncpg://", "postgresql://", 1)
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql://", 1)
        return url

    @computed_field
    @property
    def CORS_ORIGINS(self) -> list[str]:
        """Converte a string ALLOWED_ORIGINS em lista, separando por virgula."""
        origins = [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]
        if self.FRONTEND_URL and self.FRONTEND_URL not in origins:
            origins.append(self.FRONTEND_URL)
        return origins

    @staticmethod
    def _ensure_ssl(url: str) -> str:
        """Adiciona sslmode=require se nao estiver presente (Railway exige SSL)."""
        if "railway.app" in url or "railway.internal" in url:
            if "sslmode=" not in url:
                separator = "&" if "?" in url else "?"
                return f"{url}{separator}sslmode=require"
        return url


@lru_cache
def get_settings() -> Settings:
    """Retorna instancia singleton das configuracoes."""
    return Settings()

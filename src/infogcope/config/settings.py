"""Configurações centralizadas carregadas a partir de variáveis de ambiente (.env)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Parâmetros globais do InfoGcope validados via Pydantic."""

    bot_token: str = Field(..., alias="BOT_TOKEN", description="Token do Bot do Telegram")
    database_url: str = Field(
        default=f"sqlite+aiosqlite:///{(BASE_DIR / 'data' / 'infogcope.db').as_posix()}",
        alias="DATABASE_URL",
        description="URL assíncrona do banco de dados SQLAlchemy",
    )
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    db_echo: bool = Field(default=False, alias="DB_ECHO")

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Retorna instância singleton das configurações."""
    return Settings()

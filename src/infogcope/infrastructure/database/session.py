"""Fábrica de Engine e Sessões Assíncronas do SQLAlchemy 2.0."""

from __future__ import annotations

from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from infogcope.config.settings import Settings


def create_engine_and_sessionmaker(
    settings: Settings,
) -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    """Inicializa a AsyncEngine e o sessionmaker da aplicação.

    Para migrar do SQLite para PostgreSQL no futuro, basta alterar DATABASE_URL
    no `.env` para `postgresql+asyncpg://usuario:senha@host:5432/infogcope`.
    """
    engine = create_async_engine(
        settings.database_url,
        echo=settings.db_echo,
        future=True,
    )

    # Ativa integridade referencial e modo WAL quando operando em SQLite
    if settings.database_url.startswith("sqlite"):
        @event.listens_for(engine.sync_engine, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.close()

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
    return engine, session_factory

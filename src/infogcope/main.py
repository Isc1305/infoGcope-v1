"""Composition Root: inicializa Bot, Dispatcher, Middlewares, Banco e Polling."""

from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from infogcope.config.settings import get_settings
from infogcope.infrastructure.database.session import create_engine_and_sessionmaker
from infogcope.presentation.telegram.middlewares.db_session import DbSessionMiddleware
from infogcope.presentation.telegram.routers import register_routers


def configure_logging(level: str) -> None:
    """Configura logging estruturado para observabilidade em produção."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )


async def run_bot() -> None:
    """Monta todas as dependências e inicia o long-polling do Telegram."""
    settings = get_settings()
    configure_logging(settings.log_level)
    logger = logging.getLogger("infogcope")

    engine, session_factory = create_engine_and_sessionmaker(settings)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Middleware global: injeta `session: AsyncSession` em todos os handlers
    dp.update.middleware(DbSessionMiddleware(session_factory))

    # Registro modular dos routers de domínio
    register_routers(dp)

    logger.info("Iniciando InfoGcope Bot...")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        await engine.dispose()
        logger.info("Recursos de rede e banco liberados com sucesso.")


if __name__ == "__main__":
    asyncio.run(run_bot())

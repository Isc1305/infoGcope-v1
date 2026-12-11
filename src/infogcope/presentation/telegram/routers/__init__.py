"""Agregador central de Routers do InfoGcope.

Para plugar uma nova Coordenação, basta criar a pasta em `routers/<coordenacao>/`
e incluí-la em `register_routers(dp)` abaixo.
"""

from __future__ import annotations

from aiogram import Dispatcher

from infogcope.presentation.telegram.routers.obras import router as obras_router
from infogcope.presentation.telegram.routers.perdas import router as perdas_router
from infogcope.presentation.telegram.routers.planejamento import router as planejamento_router
from infogcope.presentation.telegram.routers.start import router as start_router


def register_routers(dp: Dispatcher) -> None:
    """Registra todos os routers de domínio no Dispatcher principal."""
    dp.include_router(start_router)
    dp.include_router(perdas_router)
    dp.include_router(obras_router)
    dp.include_router(planejamento_router)

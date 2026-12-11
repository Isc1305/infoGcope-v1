"""Router agregador da Coordenação de Planejamento."""

from __future__ import annotations

from aiogram import Router

from infogcope.presentation.telegram.routers.planejamento.menu import (
    router as planejamento_menu_router,
)

router = Router(name="planejamento_root_router")
router.include_router(planejamento_menu_router)

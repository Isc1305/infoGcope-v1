"""Router agregador da Coordenação de Obras."""

from __future__ import annotations

from aiogram import Router

from infogcope.presentation.telegram.routers.obras.menu import router as obras_menu_router

router = Router(name="obras_root_router")
router.include_router(obras_menu_router)

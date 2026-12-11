"""Router agregador da Coordenação de Perdas.

Para adicionar um novo tópico dentro de Coordenação de Perdas (ex: Macromedição):
1. Crie o arquivo `routers/perdas/macromedicao.py` com seu próprio `Router()`.
2. Importe-o aqui e adicione `router.include_router(macromedicao_router)`.
Zero conflito com os tópicos já existentes.
"""

from __future__ import annotations

from aiogram import Router

from infogcope.presentation.telegram.routers.perdas.consumo_irregular import (
    router as consumo_irregular_router,
)
from infogcope.presentation.telegram.routers.perdas.indicadores import (
    router as indicadores_router,
)
from infogcope.presentation.telegram.routers.perdas.menu import router as perdas_menu_router

router = Router(name="perdas_root_router")
router.include_router(perdas_menu_router)
router.include_router(consumo_irregular_router)
router.include_router(indicadores_router)

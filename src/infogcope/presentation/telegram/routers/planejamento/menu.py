"""Router inicial isolado da Coordenação de Planejamento."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from infogcope.application.planejamento.placeholder_planejamento import PlanejamentoUseCase
from infogcope.presentation.telegram.callbacks import MainMenuCB
from infogcope.presentation.telegram.keyboards.main_menu import build_back_to_home_kb

router = Router(name="planejamento_menu_router")


@router.callback_query(MainMenuCB.filter(F.action == "planejamento"))
async def abrir_menu_planejamento(callback: CallbackQuery, state: FSMContext) -> None:
    """[PLUGAR SUBMENU DE PLANEJAMENTO AQUI]."""
    await state.clear()
    texto = await PlanejamentoUseCase().obter_status_modulo()
    if isinstance(callback.message, Message):
        try:
            await callback.message.edit_text(
                text=texto,
                reply_markup=build_back_to_home_kb(),
            )
        except TelegramBadRequest:
            pass
    await callback.answer()

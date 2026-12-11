"""Submenu principal da Coordenação de Perdas."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from infogcope.presentation.telegram.callbacks import MainMenuCB
from infogcope.presentation.telegram.keyboards.perdas_kb import build_perdas_submenu_kb

router = Router(name="perdas_menu_router")


@router.callback_query(MainMenuCB.filter(F.action == "perdas"))
async def abrir_menu_perdas(callback: CallbackQuery, state: FSMContext) -> None:
    """Exibe os tópicos da Coordenação de Perdas: Área de Consumo Irregular e Indicadores."""
    await state.clear()
    if isinstance(callback.message, Message):
        try:
            await callback.message.edit_text(
                text=(
                    "💧 <b>Coordenação de Perdas</b>\n\n"
                    "Escolha o módulo que deseja consultar:"
                ),
                reply_markup=build_perdas_submenu_kb(),
            )
        except TelegramBadRequest:
            pass
    await callback.answer()

"""Router raiz: comando /start, /cancelar e retorno ao Menu Principal."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from infogcope.presentation.telegram.callbacks import MainMenuCB
from infogcope.presentation.telegram.keyboards.main_menu import build_main_menu_kb

router = Router(name="start_router")

TEXTO_MENU_PRINCIPAL = (
    "👋 <b>Bem-vindo ao InfoGcope</b>\n"
    "<i>Portal gerencial instantâneo da GCOPE / CAGECE</i>\n\n"
    "Selecione a coordenação desejada abaixo:"
)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """Exibe o Menu Principal e limpa qualquer estado FSM anterior."""
    await state.clear()
    await message.answer(
        text=TEXTO_MENU_PRINCIPAL,
        reply_markup=build_main_menu_kb(),
    )


@router.message(Command("cancelar"))
async def cmd_cancelar(message: Message, state: FSMContext) -> None:
    """Cancela qualquer fluxo de digitação em andamento e volta ao Menu Principal."""
    await state.clear()
    await message.answer(
        text="❌ Operação cancelada.\n\n" + TEXTO_MENU_PRINCIPAL,
        reply_markup=build_main_menu_kb(),
    )


@router.callback_query(MainMenuCB.filter(F.action == "home"))
async def cb_voltar_home(callback: CallbackQuery, state: FSMContext) -> None:
    """Retorna ao Menu Principal via botão Inline."""
    await state.clear()
    if isinstance(callback.message, Message):
        try:
            await callback.message.edit_text(
                text=TEXTO_MENU_PRINCIPAL,
                reply_markup=build_main_menu_kb(),
            )
        except TelegramBadRequest:
            pass
    await callback.answer()

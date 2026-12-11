"""[ESQUELETO PLUGÁVEL] Router do tópico 'Indicadores' da Coordenação de Perdas."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from infogcope.application.perdas.consultar_indicadores import (
    ConsultarIndicadoresPerdasUseCase,
)
from infogcope.presentation.telegram.callbacks import IndicadoresScopeCB, PerdasMenuCB
from infogcope.presentation.telegram.keyboards.perdas_kb import (
    build_indicadores_scope_kb,
    build_perdas_submenu_kb,
)

router = Router(name="perdas_indicadores_router")


@router.callback_query(PerdasMenuCB.filter(F.topic == "indicadores"))
async def abrir_indicadores_perdas(callback: CallbackQuery, state: FSMContext) -> None:
    """Exibe opções de abrangência para Indicadores de Perdas."""
    await state.clear()
    if isinstance(callback.message, Message):
        try:
            await callback.message.edit_text(
                text=(
                    "📊 <b>Coordenação de Perdas — Indicadores</b>\n\n"
                    "Selecione a abrangência desejada:"
                ),
                reply_markup=build_indicadores_scope_kb(),
            )
        except TelegramBadRequest:
            pass
    await callback.answer()


@router.callback_query(IndicadoresScopeCB.filter())
async def consultar_indicadores_stub(
    callback: CallbackQuery,
    callback_data: IndicadoresScopeCB,
) -> None:
    """[PLUGAR CONSULTA AQUI]: Substitua este stub pela injeção do repositório real."""
    use_case = ConsultarIndicadoresPerdasUseCase()
    texto = await use_case.executar_preview(escopo=callback_data.scope.upper())
    if isinstance(callback.message, Message):
        try:
            await callback.message.edit_text(
                text=texto,
                reply_markup=build_perdas_submenu_kb(),
            )
        except TelegramBadRequest:
            pass
    await callback.answer()

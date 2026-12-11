"""Teclados do Menu Principal do InfoGcope."""

from __future__ import annotations

from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from infogcope.presentation.telegram.callbacks import MainMenuCB


def build_main_menu_kb() -> InlineKeyboardMarkup:
    """Menu Principal: Coordenação de Perdas, Obras e Planejamento."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text="💧 Coordenação de Perdas",
        callback_data=MainMenuCB(action="perdas"),
    )
    builder.button(
        text="🏗️ Coordenação de Obras",
        callback_data=MainMenuCB(action="obras"),
    )
    builder.button(
        text="📐 Coordenação de Planejamento",
        callback_data=MainMenuCB(action="planejamento"),
    )
    builder.adjust(1)  # 1 botão por linha para leitura gerencial limpa no celular
    return builder.as_markup()


def build_back_to_home_kb() -> InlineKeyboardMarkup:
    """Botão padrão de retorno ao Menu Principal."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text="⬅️ Menu Principal",
        callback_data=MainMenuCB(action="home"),
    )
    return builder.as_markup()

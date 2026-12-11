"""Teclados Inline da Coordenação de Perdas."""

from __future__ import annotations

from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from infogcope.domain.entities.consumo_irregular import SistemaHidricoInfo
from infogcope.presentation.telegram.callbacks import (
    ConsumoIrregularScopeCB,
    ConsumoIrregularSHCB,
    ConsumoIrregularUnidadeCB,
    IndicadoresScopeCB,
    MainMenuCB,
    PerdasMenuCB,
)

# Mapeamento (Rótulo do Botão, sigla na tabela `unidades` do SQLite)
# No banco SQLite anexado, as 6 unidades possuem sigla: MTS, MTN, MTO, MTL, BMO, BML.
UNIDADES_GCOPE: tuple[tuple[str, str], ...] = (
    ("UNMTS", "MTS"),
    ("UNMTN", "MTN"),
    ("UNMTO", "MTO"),
    ("UNMTL", "MTL"),
    ("BMO", "BMO"),
    ("BML", "BML"),
)


def build_perdas_submenu_kb() -> InlineKeyboardMarkup:
    """Submenu da Coordenação de Perdas."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text="🏘️ Área de consumo irregular",
        callback_data=PerdasMenuCB(topic="consumo_irregular"),
    )
    builder.button(
        text="📊 Indicadores",
        callback_data=PerdasMenuCB(topic="indicadores"),
    )
    builder.button(
        text="⬅️ Menu Principal",
        callback_data=MainMenuCB(action="home"),
    )
    builder.adjust(1)
    return builder.as_markup()


def build_consumo_irregular_scope_kb() -> InlineKeyboardMarkup:
    """Escolha de abrangência: CAGECE (Global), UNIDADES ou SETOR HIDRÁULICO (SH)."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text="🌐 CAGECE (Global)",
        callback_data=ConsumoIrregularScopeCB(scope="cagece"),
    )
    builder.button(
        text="🏢 UNIDADES",
        callback_data=ConsumoIrregularScopeCB(scope="unidades"),
    )
    builder.button(
        text="🗺️ SETOR HIDRÁULICO (SH)",
        callback_data=ConsumoIrregularScopeCB(scope="sh"),
    )
    builder.button(
        text="⬅️ Voltar para Perdas",
        callback_data=MainMenuCB(action="perdas"),
    )
    builder.adjust(1)
    return builder.as_markup()


def build_unidades_kb() -> InlineKeyboardMarkup:
    """Grade de botões das Unidades (2 por linha) + navegação de retorno."""
    builder = InlineKeyboardBuilder()
    for rotulo, sigla in UNIDADES_GCOPE:
        builder.button(
            text=f"🏢 {rotulo}",
            callback_data=ConsumoIrregularUnidadeCB(sigla=sigla),
        )
    builder.adjust(2)

    nav = InlineKeyboardBuilder()
    nav.button(
        text="⬅️ Abrangência",
        callback_data=PerdasMenuCB(topic="consumo_irregular"),
    )
    nav.button(
        text="🏠 Início",
        callback_data=MainMenuCB(action="home"),
    )
    nav.adjust(2)
    builder.attach(nav)
    return builder.as_markup()


def build_sh_candidates_kb(candidatos: list[SistemaHidricoInfo]) -> InlineKeyboardMarkup:
    """Exibe botões de desambiguação quando a busca textual retorna vários SHs."""
    builder = InlineKeyboardBuilder()
    for sh in candidatos:
        builder.button(
            text=f"📍 {sh.nome} ({sh.unidade_sigla})",
            callback_data=ConsumoIrregularSHCB(sh_id=sh.id),
        )
    builder.button(
        text="🔎 Digitar outro SH",
        callback_data=ConsumoIrregularScopeCB(scope="sh"),
    )
    builder.button(
        text="⬅️ Voltar",
        callback_data=PerdasMenuCB(topic="consumo_irregular"),
    )
    builder.adjust(1)
    return builder.as_markup()


def build_consumo_irregular_result_kb(origem: str = "scope") -> InlineKeyboardMarkup:
    """Botões de ação rápida abaixo do cartão de indicadores."""
    builder = InlineKeyboardBuilder()
    if origem == "unidades":
        builder.button(
            text="🏢 Outra Unidade",
            callback_data=ConsumoIrregularScopeCB(scope="unidades"),
        )
    elif origem == "sh":
        builder.button(
            text="🔎 Consultar outro SH",
            callback_data=ConsumoIrregularScopeCB(scope="sh"),
        )
    builder.button(
        text="⬅️ Abrangência",
        callback_data=PerdasMenuCB(topic="consumo_irregular"),
    )
    builder.button(
        text="🏠 Menu Principal",
        callback_data=MainMenuCB(action="home"),
    )
    builder.adjust(1)
    return builder.as_markup()


def build_indicadores_scope_kb() -> InlineKeyboardMarkup:
    """[ESQUELETO] Abrangência para o tópico 'Indicadores' da Coordenação de Perdas."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🌐 CAGECE (Global)", callback_data=IndicadoresScopeCB(scope="cagece"))
    builder.button(text="🏢 UNIDADES", callback_data=IndicadoresScopeCB(scope="unidades"))
    builder.button(text="🗺️ SETOR HIDRÁULICO (SH)", callback_data=IndicadoresScopeCB(scope="sh"))
    builder.button(text="⬅️ Voltar para Perdas", callback_data=MainMenuCB(action="perdas"))
    builder.adjust(1)
    return builder.as_markup()

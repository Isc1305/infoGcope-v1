"""Fábricas tipadas de CallbackData para navegação segura pelos Inline Keyboards.

Usar CallbackData (baseado em Pydantic v2) elimina erros de string splitting
e garante validação automática dos payloads recebidos do Telegram.
"""

from __future__ import annotations

from aiogram.filters.callback_data import CallbackData


class MainMenuCB(CallbackData, prefix="menu"):
    """Navegação do Menu Principal (Coordenações)."""

    action: str  # "home" | "perdas" | "obras" | "planejamento"


class PerdasMenuCB(CallbackData, prefix="prd"):
    """Submenu da Coordenação de Perdas."""

    topic: str   # "consumo_irregular" | "indicadores"


class ConsumoIrregularScopeCB(CallbackData, prefix="ci_sc"):
    """Escolha de abrangência dentro de 'Área de Consumo Irregular'."""

    scope: str   # "cagece" | "unidades" | "sh"


class ConsumoIrregularCageceCB(CallbackData, prefix="ci_cg"):
    """Submenu de CAGECE (Global): Resumo da Companhia ou Rankings."""

    action: str  # "resumo" | "rankings"


class ConsumoIrregularRankingCB(CallbackData, prefix="ci_rk"):
    """Escolha do tipo de ranking dentro de CAGECE (Global) -> Rankings."""

    tipo: str    # "volume" | "imoveis" | "areas"


class ConsumoIrregularUnidadeCB(CallbackData, prefix="ci_un"):
    """Seleção de Unidade específica (mapeada para `unidades.sigla` no banco)."""

    sigla: str   # "MTS" | "MTN" | "MTO" | "MTL" | "BMO" | "BML"


class ConsumoIrregularSHCB(CallbackData, prefix="ci_sh"):
    """Seleção direta de um Sistema/Setor Hidráulico (quando há múltiplos candidatos)."""

    sh_id: int


class IndicadoresScopeCB(CallbackData, prefix="ind_sc"):
    """[ESQUELETO] Escolha de abrangência para o tópico 'Indicadores' de Perdas."""

    scope: str   # "cagece" | "unidades" | "sh"

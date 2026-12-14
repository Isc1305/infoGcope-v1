"""Formatadores de mensagens HTML para exibição executiva no Telegram."""

from __future__ import annotations

from infogcope.core.formatters import (
    formatar_decimal_br,
    formatar_inteiro_br,
    formatar_percentual_br,
)
from infogcope.domain.entities.consumo_irregular import (
    RankingConsumoIrregular,
    ResumoConsumoIrregular,
)


def renderizar_resumo_consumo_irregular(resumo: ResumoConsumoIrregular) -> str:
    """Transforma o DTO ResumoConsumoIrregular em um card limpo em HTML para o Telegram."""
    linhas_tipos = "\n".join(
        f"  • {item.tipo_area.title()}: <b>{formatar_inteiro_br(item.quantidade_areas)}</b> "
        f"({formatar_percentual_br(item.quantidade_areas, resumo.qtd_areas_totais)})"
        for item in resumo.areas_por_tipo
    )
    if not linhas_tipos:
        linhas_tipos = "  • Sem detalhamento por tipo"

    pct_medidas = formatar_percentual_br(resumo.qtd_areas_medidas, resumo.qtd_areas_totais)
    pct_estimadas = formatar_percentual_br(resumo.qtd_areas_estimadas, resumo.qtd_areas_totais)

    return (
        f"💧 <b>ÁREA DE CONSUMO IRREGULAR — {resumo.escopo_titulo}</b>\n"
        f"📅 <i>Competência de referência: {resumo.competencia_br}</i>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📦 <b>Volume Irregular:</b>\n"
        f"  • <code>{formatar_decimal_br(resumo.volume_irregular_m3)} m³</code>\n\n"
        f"🏠 <b>Imóveis Irregulares:</b>\n"
        f"  • <code>{formatar_inteiro_br(resumo.qtd_imoveis_int)}</code> imóveis\n\n"
        f"📍 <b>Áreas por Tipo (Total: {formatar_inteiro_br(resumo.qtd_areas_totais)}):</b>\n"
        f"{linhas_tipos}\n\n"
        f"📏 <b>Tipo de Apontamento:</b>\n"
        f"  • Medidas: <b>{formatar_inteiro_br(resumo.qtd_areas_medidas)}</b> ({pct_medidas})\n"
        f"  • Estimadas: <b>{formatar_inteiro_br(resumo.qtd_areas_estimadas)}</b> ({pct_estimadas})"
    )


_MEDALHAS_POSICAO = {1: "🥇", 2: "🥈", 3: "🥉"}

_CONFIG_RANKING = {
    "volume": (
        "VOLUME IRREGULAR (m³)",
        "📦",
        ("m³", "m³"),
        lambda item: item.volume_irregular_m3,
        formatar_decimal_br,
    ),
    "imoveis": (
        "IMÓVEIS IRREGULARES",
        "🏠",
        ("imóvel", "imóveis"),
        lambda item: item.qtd_imoveis_int,
        formatar_inteiro_br,
    ),
    "areas": (
        "QUANTIDADE DE ÁREAS",
        "📍",
        ("área", "áreas"),
        lambda item: item.qtd_areas,
        formatar_inteiro_br,
    ),
}


def _rotulo_unidade(valor: float | int, singular: str, plural: str) -> str:
    return singular if valor == 1 else plural


def renderizar_ranking_unidades(ranking: RankingConsumoIrregular) -> str:
    """Formata o ranking decrescente por Unidade em HTML para o Telegram."""
    titulo, icone_total, (sufixo_sg, sufixo_pl), extrair_valor, formatar_valor = _CONFIG_RANKING[
        ranking.criterio
    ]
    total_geral = sum(extrair_valor(item) for item in ranking.itens)

    linhas: list[str] = []
    for item in ranking.itens:
        valor = extrair_valor(item)
        prefixo = _MEDALHAS_POSICAO.get(item.posicao, "▫️")
        pct = formatar_percentual_br(valor, total_geral)
        unidade_txt = _rotulo_unidade(valor, sufixo_sg, sufixo_pl)
        linhas.append(
            f"{prefixo} <b>{item.posicao}º {item.unidade_codigo}</b> — "
            f"<code>{formatar_valor(valor)} {unidade_txt}</code> ({pct})"
        )

    corpo = "\n".join(linhas) if linhas else "  • Sem dados para a competência."
    total_txt = _rotulo_unidade(total_geral, sufixo_sg, sufixo_pl)

    return (
        f"🏆 <b>RANKING POR {titulo}</b>\n"
        f"📅 <i>Competência de referência: {ranking.competencia_br}</i>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{corpo}\n\n"
        f"{icone_total} <b>Total CAGECE:</b> <code>{formatar_valor(total_geral)} {total_txt}</code>"
    )

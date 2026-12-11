"""Formatadores de mensagens HTML para exibição executiva no Telegram."""

from __future__ import annotations

from infogcope.core.formatters import (
    formatar_decimal_br,
    formatar_inteiro_br,
    formatar_percentual_br,
)
from infogcope.domain.entities.consumo_irregular import ResumoConsumoIrregular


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

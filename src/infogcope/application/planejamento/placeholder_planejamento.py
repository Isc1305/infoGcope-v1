"""[ESQUELETO] Espaço reservado para casos de uso da Coordenação de Planejamento.

[PLUGAR REGRA DE NEGÓCIO AQUI]:
Adicione aqui os casos de uso de planejamento orçamentário, metas anuais,
acompanhamento de contratos e planos de ação da GCOPE.
"""

from __future__ import annotations


class PlanejamentoUseCase:
    """Stub inicial da Coordenação de Planejamento."""

    async def obter_status_modulo(self) -> str:
        return (
            "📐 <b>Coordenação de Planejamento</b>\n\n"
            "Módulo isolado e pronto para receber novos submenus e consultas.\n"
            "<i>Arquivos correspondentes:</i>\n"
            "• Router: <code>presentation/telegram/routers/planejamento/</code>\n"
            "• Use Case: <code>application/planejamento/</code>"
        )

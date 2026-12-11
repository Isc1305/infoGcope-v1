"""[ESQUELETO] Espaço reservado para casos de uso da Coordenação de Obras.

[PLUGAR REGRA DE NEGÓCIO AQUI]:
Quando iniciar os indicadores da Coordenação de Obras (ex: contratos,
execução físico-financeira, cronograma de setorização), crie aqui os
Use Cases dedicados sem tocar nos módulos de Perdas ou Planejamento.
"""

from __future__ import annotations


class ObrasUseCase:
    """Stub inicial da Coordenação de Obras."""

    async def obter_status_modulo(self) -> str:
        return (
            "🏗️ <b>Coordenação de Obras</b>\n\n"
            "Módulo isolado e pronto para receber novos submenus e consultas.\n"
            "<i>Arquivos correspondentes:</i>\n"
            "• Router: <code>presentation/telegram/routers/obras/</code>\n"
            "• Use Case: <code>application/obras/</code>"
        )

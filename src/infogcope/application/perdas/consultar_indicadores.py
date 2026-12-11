"""[ESQUELETO] Caso de Uso para o submenu 'Indicadores' da Coordenação de Perdas."""

from __future__ import annotations


class ConsultarIndicadoresPerdasUseCase:
    """Template pronto para plugar as regras de negócio de Indicadores de Perdas.

    [PLUGAR REGRA DE NEGÓCIO AQUI]:
    1. Injete um `IndicadoresPerdasRepository` no `__init__`.
    2. Crie os métodos `executar_global()`, `executar_por_unidade(sigla)` e
       `executar_por_sh_nome(termo)` espelhando `ConsultarConsumoIrregularUseCase`.
    3. Retorne um DTO tipado da camada `domain/entities/`.
    """

    async def executar_preview(self, escopo: str) -> str:
        """Retorna mensagem de placeholder enquanto as tabelas de indicadores não são plugadas."""
        return (
            f"📊 <b>Indicadores — {escopo}</b>\n\n"
            "Módulo estruturado e pronto para integração.\n"
            "<i>Plugar consulta em:</i> <code>application/perdas/consultar_indicadores.py</code>"
        )

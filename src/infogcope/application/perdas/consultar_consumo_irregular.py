"""Caso de Uso unificado para consulta de Áreas de Consumo Irregular."""

from __future__ import annotations

from dataclasses import dataclass

from infogcope.core.text_utils import normalizar_texto
from infogcope.domain.entities.consumo_irregular import (
    RankingConsumoIrregular,
    ResumoConsumoIrregular,
    SistemaHidricoInfo,
)
from infogcope.domain.repositories.perdas_repository import ConsumoIrregularRepository

CRITERIOS_RANKING_VALIDOS = frozenset({"volume", "imoveis", "areas"})


@dataclass(frozen=True, slots=True)
class ResultadoBuscaSH:
    """Resultado estruturado da busca textual por Setor Hidráulico (SH)."""

    encontrado_unico: ResumoConsumoIrregular | None = None
    candidatos: list[SistemaHidricoInfo] | None = None
    sugestoes_disponiveis: list[SistemaHidricoInfo] | None = None


class ConsultarConsumoIrregularUseCase:
    """Orquestra as consultas de Consumo Irregular para CAGECE, UNIDADES e SH.

    Centraliza a regra de negócio para que os três caminhos de navegação
    executem exatamente o mesmo contrato de consulta e devolvam o mesmo DTO.
    """

    def __init__(self, repository: ConsumoIrregularRepository) -> None:
        self._repository = repository

    async def executar_global(
        self, competencia: str | None = None
    ) -> ResumoConsumoIrregular | None:
        """Consulta global (CAGECE) sem filtro de unidade ou SH."""
        return await self._repository.consultar_resumo(competencia=competencia)

    async def executar_ranking_unidades(
        self,
        criterio: str,
        competencia: str | None = None,
    ) -> RankingConsumoIrregular | None:
        """Consulta o ranking decrescente de Unidades pelo critério informado."""
        criterio_norm = criterio.strip().lower()
        if criterio_norm not in CRITERIOS_RANKING_VALIDOS:
            raise ValueError(f"Critério de ranking não suportado: {criterio!r}")
        return await self._repository.consultar_ranking_unidades(
            criterio_norm,
            competencia=competencia,
        )

    async def executar_por_unidade(
        self, unidade_sigla: str, competencia: str | None = None
    ) -> ResumoConsumoIrregular | None:
        """Consulta filtrada por sigla da Unidade (ex: 'MTS', 'MTN', 'MTO', 'MTL', 'BMO', 'BML')."""
        sigla_normalizada = unidade_sigla.strip().upper().replace("UN-", "").replace("UN", "")
        return await self._repository.consultar_resumo(
            unidade_sigla=sigla_normalizada,
            competencia=competencia,
        )

    async def executar_por_sh_id(
        self, sh_id: int, competencia: str | None = None
    ) -> ResumoConsumoIrregular | None:
        """Consulta filtrada diretamente pelo ID do Sistema/Setor Hidráulico."""
        return await self._repository.consultar_resumo(
            sh_id=sh_id,
            competencia=competencia,
        )

    async def executar_por_nome_sh(
        self, termo_digitado: str, competencia: str | None = None
    ) -> ResultadoBuscaSH:
        """Resolve a busca digitada pelo usuário para Setor Hidráulico (SH).

        Fluxo inteligente:
        1. Normaliza acentos/espaços/caixa.
        2. Se houver 1 correspondência (ou correspondência exata), já retorna o resumo completo.
        3. Se houver múltiplas correspondências parciais, retorna candidatos para seleção por botão.
        4. Se não houver nenhuma, retorna os SHs cadastrados como sugestão.
        """
        termo_norm = normalizar_texto(termo_digitado)
        if not termo_norm:
            todos = await self._repository.listar_todos_sh()
            return ResultadoBuscaSH(sugestoes_disponiveis=todos)

        encontrados = await self._repository.buscar_sh_por_nome(termo_norm)

        if not encontrados:
            todos = await self._repository.listar_todos_sh()
            return ResultadoBuscaSH(sugestoes_disponiveis=todos)

        # Prioriza correspondência exata se o usuário digitou o nome completo
        exato = next((sh for sh in encontrados if sh.nome_normalizado == termo_norm), None)
        if exato is not None:
            resumo = await self._repository.consultar_resumo(
                sh_id=exato.id, competencia=competencia
            )
            return ResultadoBuscaSH(encontrado_unico=resumo)

        if len(encontrados) == 1:
            resumo = await self._repository.consultar_resumo(
                sh_id=encontrados[0].id, competencia=competencia
            )
            return ResultadoBuscaSH(encontrado_unico=resumo)

        return ResultadoBuscaSH(candidatos=encontrados)

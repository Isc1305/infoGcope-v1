"""Contrato de repositório do domínio de Perdas (Inversão de Dependência - DIP)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from infogcope.domain.entities.consumo_irregular import (
    RankingConsumoIrregular,
    ResumoConsumoIrregular,
    SistemaHidricoInfo,
)


class ConsumoIrregularRepository(ABC):
    """Interface abstrata para consultas de Áreas de Consumo Irregular.

    A camada de Application depende apenas desta abstração — nunca diretamente
    do SQLAlchemy ou SQLite. Isso permite trocar o banco ou mockar testes
    sem alterar nenhuma regra de negócio.
    """

    @abstractmethod
    async def obter_competencia_atual(self) -> tuple[str, str] | None:
        """Retorna a competência mais recente no formato (competencia_iso, competencia_br)."""

    @abstractmethod
    async def consultar_resumo(
        self,
        *,
        unidade_sigla: str | None = None,
        sh_id: int | None = None,
        competencia: str | None = None,
    ) -> ResumoConsumoIrregular | None:
        """Executa a consulta unificada dos 4 indicadores de Consumo Irregular.

        - Sem filtros -> consulta global (CAGECE)
        - Com unidade_sigla -> consulta filtrada por Unidade (ex: 'MTN', 'MTS', 'MTO', 'MTL', 'BMO', 'BML')
        - Com sh_id -> consulta filtrada por Sistema/Setor Hidráulico específico
        """

    @abstractmethod
    async def buscar_sh_por_nome(self, termo_normalizado: str) -> list[SistemaHidricoInfo]:
        """Busca SHs por correspondência exata ou parcial em `nome_normalizado`."""

    @abstractmethod
    async def listar_todos_sh(self) -> list[SistemaHidricoInfo]:
        """Lista todos os SHs cadastrados (útil para sugestões quando o termo não é encontrado)."""

    @abstractmethod
    async def consultar_ranking_unidades(
        self,
        criterio: str,
        *,
        competencia: str | None = None,
    ) -> RankingConsumoIrregular | None:
        """Retorna o ranking de Unidades ordenado do maior para o menor pelo critério."""


class IndicadoresPerdasRepository(ABC):
    """[ESQUELETO] Contrato futuro para o submenu 'Indicadores' da Coordenação de Perdas.

    [PLUGAR AQUI]: Defina os métodos abstratos de consulta assim que as tabelas
    de indicadores (ex: IAF, IPD, IPL, macromedição) forem incorporadas ao SQLite.
    """

    @abstractmethod
    async def consultar_indicadores_gerais(
        self,
        *,
        unidade_sigla: str | None = None,
        sh_id: int | None = None,
    ) -> dict[str, str]:
        """Retorna dicionário de indicadores (mockup para extensão futura)."""

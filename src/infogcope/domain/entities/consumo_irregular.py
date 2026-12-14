"""Entidades de domínio do módulo de Consumo Irregular (Coordenação de Perdas)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class AreaPorTipo:
    """Agrupamento de áreas irregulares por classificação (ex: Área de Risco)."""

    tipo_area: str
    quantidade_areas: int
    volume_m3: float = 0.0
    quantidade_imoveis: float = 0.0


@dataclass(frozen=True, slots=True)
class SistemaHidricoInfo:
    """Representação leve de um Sistema/Setor Hidráulico (SH) para busca e seleção."""

    id: int
    nome: str
    nome_normalizado: str
    unidade_sigla: str
    unidade_codigo: str


@dataclass(frozen=True, slots=True)
class ResumoConsumoIrregular:
    """DTO unificado retornado para CAGECE (global), UNIDADE ou SH.

    Contém exatamente os 4 blocos gerenciais exigidos pela GCOPE:
    1. Volume Irregular (m³)
    2. Quantidade de imóveis irregulares
    3. Quantidade de áreas totais e detalhadas por tipo
    4. Quantidade de áreas medidas e estimadas
    """

    escopo_titulo: str              # Ex: "CAGECE (Visão Global)", "Unidade UN-MTN", "SH ÁGUA FRIA (UN-MTL)"
    competencia: str                # ISO: "2026-10"
    competencia_br: str             # Exibição: "10/2026"
    volume_irregular_m3: float
    qtd_imoveis_irregulares: float
    qtd_areas_totais: int
    qtd_areas_medidas: int
    qtd_areas_estimadas: int
    areas_por_tipo: list[AreaPorTipo] = field(default_factory=list)

    @property
    def qtd_imoveis_int(self) -> int:
        """Retorna quantidade de imóveis arredondada para inteiro."""
        return int(round(self.qtd_imoveis_irregulares))


@dataclass(frozen=True, slots=True)
class ItemRankingUnidade:
    """Posição de uma Unidade em um ranking de Consumo Irregular."""

    posicao: int
    unidade_codigo: str
    unidade_sigla: str
    volume_irregular_m3: float
    qtd_imoveis_irregulares: float
    qtd_areas: int

    @property
    def qtd_imoveis_int(self) -> int:
        """Retorna quantidade de imóveis arredondada para inteiro."""
        return int(round(self.qtd_imoveis_irregulares))


@dataclass(frozen=True, slots=True)
class RankingConsumoIrregular:
    """DTO unificado de ranking por Unidade para um indicador de Consumo Irregular."""

    criterio: str               # "volume" | "imoveis" | "areas"
    competencia: str            # ISO: "2026-10"
    competencia_br: str         # Exibição: "10/2026"
    itens: list[ItemRankingUnidade] = field(default_factory=list)

"""Implementação SQLAlchemy 2.0 Async do repositório de Consumo Irregular.

Executa consultas ORM portáveis (funcionam em SQLite e PostgreSQL sem alterar SQL)
diretamente sobre as tabelas reais do seu banco `infogcope.db`, reproduzindo com
exatidão as agregações das views `vw_resumo_*` e `vw_areas_por_tipo_*`.
"""

from __future__ import annotations

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from infogcope.domain.entities.consumo_irregular import (
    AreaPorTipo,
    ResumoConsumoIrregular,
    SistemaHidricoInfo,
)
from infogcope.domain.repositories.perdas_repository import ConsumoIrregularRepository
from infogcope.infrastructure.database.models import (
    ApontamentoConsumoIrregularModel,
    AreaConsumoIrregularModel,
    SetorAbastecimentoModel,
    SistemaHidricoModel,
    TipoAreaModel,
    UnidadeModel,
)


class SQLAlchemyConsumoIrregularRepository(ConsumoIrregularRepository):
    """Repositório concreto de Áreas de Consumo Irregular usando SQLAlchemy 2.0 Async."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def obter_competencia_atual(self) -> tuple[str, str] | None:
        """Retorna a competência mais recente cadastrada (ex: ('2026-10', '10/2026'))."""
        stmt = (
            select(
                ApontamentoConsumoIrregularModel.competencia,
                ApontamentoConsumoIrregularModel.competencia_br,
            )
            .order_by(ApontamentoConsumoIrregularModel.competencia.desc())
            .limit(1)
        )
        result = await self._session.execute(stmt)
        row = result.first()
        if not row:
            return None
        return row.competencia, row.competencia_br

    async def consultar_resumo(
        self,
        *,
        unidade_sigla: str | None = None,
        sh_id: int | None = None,
        competencia: str | None = None,
    ) -> ResumoConsumoIrregular | None:
        """Consulta unificada das 4 regras gerenciais (com ou sem filtros).

        Regras aplicadas no ORM:
        1. Volume Irregular -> SUM(volume_m3)
        2. Quantidade de imóveis irregulares -> SUM(qtd_imoveis)
        3. Quantidade de áreas totais e por tipo -> COUNT(area_id) agrupado por tipos_area.descricao
        4. Quantidade de áreas medidas e estimadas -> SUM(CASE WHEN tipo_apontamento = ...)
        """
        # Resolve competência alvo (padrão: mês mais recente do banco)
        if competencia is None:
            comp_atual = await self.obter_competencia_atual()
            if comp_atual is None:
                return None
            competencia_iso, competencia_br = comp_atual
        else:
            competencia_iso = competencia
            ano, mes = competencia.split("-")
            competencia_br = f"{mes}/{ano}"

        # Monta filtros dinâmicos compartilhados entre as duas queries
        filtros = [ApontamentoConsumoIrregularModel.competencia == competencia_iso]
        escopo_titulo = "CAGECE (Visão Global)"

        if unidade_sigla is not None:
            filtros.append(UnidadeModel.sigla == unidade_sigla.upper())
            unidade_codigo = await self._obter_codigo_unidade(unidade_sigla.upper())
            escopo_titulo = f"Unidade {unidade_codigo or unidade_sigla.upper()}"

        if sh_id is not None:
            filtros.append(SistemaHidricoModel.id == sh_id)
            sh_info = await self._obter_sh_por_id(sh_id)
            if sh_info is None:
                return None
            escopo_titulo = f"SH {sh_info.nome} ({sh_info.unidade_codigo})"

        # ---------------------------------------------------------------------
        # QUERY 1: Indicadores consolidados (Volume, Imóveis, Totais, Medidas/Estimadas)
        # ---------------------------------------------------------------------
        stmt_resumo = (
            select(
                func.coalesce(func.sum(ApontamentoConsumoIrregularModel.volume_m3), 0.0).label(
                    "volume_irregular"
                ),
                func.coalesce(func.sum(ApontamentoConsumoIrregularModel.qtd_imoveis), 0.0).label(
                    "qtd_imoveis_irregulares"
                ),
                func.count(AreaConsumoIrregularModel.id).label("qtd_areas_totais"),
                func.coalesce(
                    func.sum(
                        case(
                            (ApontamentoConsumoIrregularModel.tipo_apontamento == "medido", 1),
                            else_=0,
                        )
                    ),
                    0,
                ).label("qtd_areas_medidas"),
                func.coalesce(
                    func.sum(
                        case(
                            (ApontamentoConsumoIrregularModel.tipo_apontamento == "estimado", 1),
                            else_=0,
                        )
                    ),
                    0,
                ).label("qtd_areas_estimadas"),
            )
            .select_from(ApontamentoConsumoIrregularModel)
            .join(
                AreaConsumoIrregularModel,
                AreaConsumoIrregularModel.id == ApontamentoConsumoIrregularModel.area_id,
            )
            .join(
                SetorAbastecimentoModel,
                SetorAbastecimentoModel.id == AreaConsumoIrregularModel.setor_id,
            )
            .join(
                SistemaHidricoModel,
                SistemaHidricoModel.id == SetorAbastecimentoModel.sh_id,
            )
            .join(UnidadeModel, UnidadeModel.id == SistemaHidricoModel.unidade_id)
            .where(*filtros)
        )

        resumo_row = (await self._session.execute(stmt_resumo)).one()
        if int(resumo_row.qtd_areas_totais or 0) == 0:
            return None

        # ---------------------------------------------------------------------
        # QUERY 2: Quebra de áreas por Tipo (Área de Risco, Regularizável, etc.)
        # ---------------------------------------------------------------------
        stmt_tipos = (
            select(
                TipoAreaModel.descricao.label("tipo_area"),
                func.count(AreaConsumoIrregularModel.id).label("qtd_areas"),
                func.coalesce(func.sum(ApontamentoConsumoIrregularModel.volume_m3), 0.0).label(
                    "volume_m3"
                ),
                func.coalesce(func.sum(ApontamentoConsumoIrregularModel.qtd_imoveis), 0.0).label(
                    "qtd_imoveis"
                ),
            )
            .select_from(ApontamentoConsumoIrregularModel)
            .join(
                AreaConsumoIrregularModel,
                AreaConsumoIrregularModel.id == ApontamentoConsumoIrregularModel.area_id,
            )
            .join(TipoAreaModel, TipoAreaModel.id == AreaConsumoIrregularModel.tipo_area_id)
            .join(
                SetorAbastecimentoModel,
                SetorAbastecimentoModel.id == AreaConsumoIrregularModel.setor_id,
            )
            .join(
                SistemaHidricoModel,
                SistemaHidricoModel.id == SetorAbastecimentoModel.sh_id,
            )
            .join(UnidadeModel, UnidadeModel.id == SistemaHidricoModel.unidade_id)
            .where(*filtros)
            .group_by(TipoAreaModel.descricao)
            .order_by(func.count(AreaConsumoIrregularModel.id).desc(), TipoAreaModel.descricao.asc())
        )

        tipos_rows = (await self._session.execute(stmt_tipos)).all()
        areas_por_tipo = [
            AreaPorTipo(
                tipo_area=r.tipo_area,
                quantidade_areas=int(r.qtd_areas),
                volume_m3=round(float(r.volume_m3), 2),
                quantidade_imoveis=round(float(r.qtd_imoveis), 2),
            )
            for r in tipos_rows
        ]

        return ResumoConsumoIrregular(
            escopo_titulo=escopo_titulo,
            competencia=competencia_iso,
            competencia_br=competencia_br,
            volume_irregular_m3=round(float(resumo_row.volume_irregular), 2),
            qtd_imoveis_irregulares=round(float(resumo_row.qtd_imoveis_irregulares), 2),
            qtd_areas_totais=int(resumo_row.qtd_areas_totais),
            qtd_areas_medidas=int(resumo_row.qtd_areas_medidas),
            qtd_areas_estimadas=int(resumo_row.qtd_areas_estimadas),
            areas_por_tipo=areas_por_tipo,
        )

    async def buscar_sh_por_nome(self, termo_normalizado: str) -> list[SistemaHidricoInfo]:
        """Busca SHs cujo `nome_normalizado` contenha o termo normalizado."""
        stmt = (
            select(
                SistemaHidricoModel.id,
                SistemaHidricoModel.nome,
                SistemaHidricoModel.nome_normalizado,
                UnidadeModel.sigla.label("unidade_sigla"),
                UnidadeModel.codigo.label("unidade_codigo"),
            )
            .join(UnidadeModel, UnidadeModel.id == SistemaHidricoModel.unidade_id)
            .where(SistemaHidricoModel.nome_normalizado.like(f"%{termo_normalizado}%"))
            .order_by(SistemaHidricoModel.nome.asc())
        )
        rows = (await self._session.execute(stmt)).all()
        return [
            SistemaHidricoInfo(
                id=r.id,
                nome=r.nome,
                nome_normalizado=r.nome_normalizado,
                unidade_sigla=r.unidade_sigla,
                unidade_codigo=r.unidade_codigo,
            )
            for r in rows
        ]

    async def listar_todos_sh(self) -> list[SistemaHidricoInfo]:
        """Retorna todos os SHs cadastrados ordenados por nome."""
        stmt = (
            select(
                SistemaHidricoModel.id,
                SistemaHidricoModel.nome,
                SistemaHidricoModel.nome_normalizado,
                UnidadeModel.sigla.label("unidade_sigla"),
                UnidadeModel.codigo.label("unidade_codigo"),
            )
            .join(UnidadeModel, UnidadeModel.id == SistemaHidricoModel.unidade_id)
            .order_by(SistemaHidricoModel.nome.asc())
        )
        rows = (await self._session.execute(stmt)).all()
        return [
            SistemaHidricoInfo(
                id=r.id,
                nome=r.nome,
                nome_normalizado=r.nome_normalizado,
                unidade_sigla=r.unidade_sigla,
                unidade_codigo=r.unidade_codigo,
            )
            for r in rows
        ]

    async def _obter_codigo_unidade(self, sigla: str) -> str | None:
        stmt = select(UnidadeModel.codigo).where(UnidadeModel.sigla == sigla)
        return (await self._session.execute(stmt)).scalar_one_or_none()

    async def _obter_sh_por_id(self, sh_id: int) -> SistemaHidricoInfo | None:
        stmt = (
            select(
                SistemaHidricoModel.id,
                SistemaHidricoModel.nome,
                SistemaHidricoModel.nome_normalizado,
                UnidadeModel.sigla.label("unidade_sigla"),
                UnidadeModel.codigo.label("unidade_codigo"),
            )
            .join(UnidadeModel, UnidadeModel.id == SistemaHidricoModel.unidade_id)
            .where(SistemaHidricoModel.id == sh_id)
        )
        row = (await self._session.execute(stmt)).first()
        if not row:
            return None
        return SistemaHidricoInfo(
            id=row.id,
            nome=row.nome,
            nome_normalizado=row.nome_normalizado,
            unidade_sigla=row.unidade_sigla,
            unidade_codigo=row.unidade_codigo,
        )

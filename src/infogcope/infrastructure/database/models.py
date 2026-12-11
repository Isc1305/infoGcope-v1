"""Modelos ORM SQLAlchemy 2.0 mapeados 1:1 com as tabelas reais do SQLite (infogcope.db).

Hierarquia relacional do banco atual:
unidades_administrativas -> sistemas_abastecimento -> unidades ->
sistemas_hidricos (SH) -> setores_abastecimento -> areas_consumo_irregular ->
apontamentos_consumo_irregular (+ tipos_area).
"""

from __future__ import annotations

from sqlalchemy import CheckConstraint, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base declarativa do SQLAlchemy 2.0."""


class UnidadeAdministrativaModel(Base):
    __tablename__ = "unidades_administrativas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    criado_em: Mapped[str] = mapped_column(String, nullable=False)

    sistemas_abastecimento: Mapped[list[SistemaAbastecimentoModel]] = relationship(
        back_populates="unidade_administrativa"
    )


class SistemaAbastecimentoModel(Base):
    __tablename__ = "sistemas_abastecimento"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    unidade_adm_id: Mapped[int] = mapped_column(
        ForeignKey("unidades_administrativas.id", ondelete="RESTRICT"), nullable=False
    )
    nome: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    nome_normalizado: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    criado_em: Mapped[str] = mapped_column(String, nullable=False)

    unidade_administrativa: Mapped[UnidadeAdministrativaModel] = relationship(
        back_populates="sistemas_abastecimento"
    )
    unidades: Mapped[list[UnidadeModel]] = relationship(back_populates="saa")


class UnidadeModel(Base):
    __tablename__ = "unidades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    saa_id: Mapped[int] = mapped_column(
        ForeignKey("sistemas_abastecimento.id", ondelete="RESTRICT"), nullable=False
    )
    codigo: Mapped[str] = mapped_column(String, nullable=False, unique=True)  # Ex: 'UN-MTN'
    sigla: Mapped[str] = mapped_column(String, nullable=False, unique=True)   # Ex: 'MTN'
    criado_em: Mapped[str] = mapped_column(String, nullable=False)

    saa: Mapped[SistemaAbastecimentoModel] = relationship(back_populates="unidades")
    sistemas_hidricos: Mapped[list[SistemaHidricoModel]] = relationship(
        back_populates="unidade"
    )


class SistemaHidricoModel(Base):
    __tablename__ = "sistemas_hidricos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    unidade_id: Mapped[int] = mapped_column(
        ForeignKey("unidades.id", ondelete="RESTRICT"), nullable=False
    )
    nome: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    nome_normalizado: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    criado_em: Mapped[str] = mapped_column(String, nullable=False)

    unidade: Mapped[UnidadeModel] = relationship(back_populates="sistemas_hidricos")
    setores_abastecimento: Mapped[list[SetorAbastecimentoModel]] = relationship(
        back_populates="sistema_hidrico"
    )


class SetorAbastecimentoModel(Base):
    __tablename__ = "setores_abastecimento"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sh_id: Mapped[int] = mapped_column(
        ForeignKey("sistemas_hidricos.id", ondelete="RESTRICT"), nullable=False
    )
    nome: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    nome_normalizado: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    criado_em: Mapped[str] = mapped_column(String, nullable=False)

    sistema_hidrico: Mapped[SistemaHidricoModel] = relationship(
        back_populates="setores_abastecimento"
    )
    areas: Mapped[list[AreaConsumoIrregularModel]] = relationship(back_populates="setor")


class TipoAreaModel(Base):
    __tablename__ = "tipos_area"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    descricao: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    descricao_normalizada: Mapped[str] = mapped_column(String, nullable=False, unique=True)

    areas: Mapped[list[AreaConsumoIrregularModel]] = relationship(back_populates="tipo_area")


class AreaConsumoIrregularModel(Base):
    __tablename__ = "areas_consumo_irregular"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    setor_id: Mapped[int] = mapped_column(
        ForeignKey("setores_abastecimento.id", ondelete="RESTRICT"), nullable=False
    )
    tipo_area_id: Mapped[int] = mapped_column(
        ForeignKey("tipos_area.id", ondelete="RESTRICT"), nullable=False
    )
    nome: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    nome_normalizado: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    ativa: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    criado_em: Mapped[str] = mapped_column(String, nullable=False)

    setor: Mapped[SetorAbastecimentoModel] = relationship(back_populates="areas")
    tipo_area: Mapped[TipoAreaModel] = relationship(back_populates="areas")
    apontamentos: Mapped[list[ApontamentoConsumoIrregularModel]] = relationship(
        back_populates="area"
    )


class ApontamentoConsumoIrregularModel(Base):
    __tablename__ = "apontamentos_consumo_irregular"
    __table_args__ = (
        UniqueConstraint("area_id", "competencia", name="uq_area_competencia"),
        CheckConstraint("tipo_apontamento IN ('medido', 'estimado')", name="ck_tipo_apontamento"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    area_id: Mapped[int] = mapped_column(
        ForeignKey("areas_consumo_irregular.id", ondelete="RESTRICT"), nullable=False
    )
    competencia: Mapped[str] = mapped_column(String, nullable=False)      # ISO 'YYYY-MM'
    competencia_br: Mapped[str] = mapped_column(String, nullable=False)   # Exibição 'MM/YYYY'
    tipo_apontamento: Mapped[str] = mapped_column(String, nullable=False) # 'medido' | 'estimado'
    volume_m3: Mapped[float] = mapped_column(Float, nullable=False)
    qtd_imoveis: Mapped[float] = mapped_column(Float, nullable=False)
    criado_em: Mapped[str] = mapped_column(String, nullable=False)

    area: Mapped[AreaConsumoIrregularModel] = relationship(back_populates="apontamentos")


# =============================================================================
# [PLUGAR NOVOS MODELOS ORM AQUI]
# Exemplos de futuras expansões:
# - class IndicadorPerdasModel(Base): ...       (Coordenação de Perdas -> Indicadores)
# - class ObraContratoModel(Base): ...          (Coordenação de Obras)
# - class MetaPlanejamentoModel(Base): ...      (Coordenação de Planejamento)
# =============================================================================

"""Testes de integração do repositório SQLAlchemy contra o banco SQLite real."""

from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from infogcope.application.perdas.consultar_consumo_irregular import (
    ConsultarConsumoIrregularUseCase,
)
from infogcope.infrastructure.database.repositories.sqlalchemy_perdas_repo import (
    SQLAlchemyConsumoIrregularRepository,
)

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "infogcope.db"


@pytest.fixture
async def use_case():
    engine = create_async_engine(f"sqlite+aiosqlite:///{DB_PATH.as_posix()}")
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        repo = SQLAlchemyConsumoIrregularRepository(session)
        yield ConsultarConsumoIrregularUseCase(repo)
    await engine.dispose()


@pytest.mark.asyncio
async def test_consulta_global_cagece(use_case: ConsultarConsumoIrregularUseCase) -> None:
    resumo = await use_case.executar_global()
    assert resumo is not None
    assert resumo.competencia == "2026-10"
    assert resumo.qtd_areas_totais == 249
    assert resumo.qtd_areas_medidas + resumo.qtd_areas_estimadas == resumo.qtd_areas_totais
    assert sum(t.quantidade_areas for t in resumo.areas_por_tipo) == resumo.qtd_areas_totais


@pytest.mark.asyncio
async def test_consulta_por_unidade_mtn(use_case: ConsultarConsumoIrregularUseCase) -> None:
    resumo = await use_case.executar_por_unidade("MTN")
    assert resumo is not None
    assert resumo.qtd_areas_totais == 26
    assert resumo.qtd_areas_medidas == 12
    assert resumo.qtd_areas_estimadas == 14


@pytest.mark.asyncio
async def test_consulta_por_nome_sh_sem_acento(use_case: ConsultarConsumoIrregularUseCase) -> None:
    resultado = await use_case.executar_por_nome_sh("agua fria")
    assert resultado.encontrado_unico is not None
    assert "ÁGUA FRIA" in resultado.encontrado_unico.escopo_titulo
    assert resultado.encontrado_unico.qtd_areas_totais == 20


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("criterio", "extrator"),
    [
        ("volume", lambda i: i.volume_irregular_m3),
        ("imoveis", lambda i: i.qtd_imoveis_irregulares),
        ("areas", lambda i: i.qtd_areas),
    ],
)
async def test_ranking_unidades_ordenacao_decrescente(
    use_case: ConsultarConsumoIrregularUseCase,
    criterio: str,
    extrator,
) -> None:
    ranking = await use_case.executar_ranking_unidades(criterio)
    assert ranking is not None
    assert ranking.competencia == "2026-10"
    assert len(ranking.itens) == 6
    assert [item.posicao for item in ranking.itens] == [1, 2, 3, 4, 5, 6]
    valores = [extrator(item) for item in ranking.itens]
    assert valores == sorted(valores, reverse=True)
    assert ranking.itens[0].unidade_sigla == "MTS"
    assert sum(item.qtd_areas for item in ranking.itens) == 249

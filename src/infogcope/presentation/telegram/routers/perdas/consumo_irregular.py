"""Fluxo completo de 'Área de Consumo Irregular' (CAGECE, UNIDADES e SETOR HIDRÁULICO SH)."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from infogcope.application.perdas.consultar_consumo_irregular import (
    ConsultarConsumoIrregularUseCase,
)
from infogcope.infrastructure.database.repositories.sqlalchemy_perdas_repo import (
    SQLAlchemyConsumoIrregularRepository,
)
from infogcope.presentation.telegram.callbacks import (
    ConsumoIrregularCageceCB,
    ConsumoIrregularRankingCB,
    ConsumoIrregularScopeCB,
    ConsumoIrregularSHCB,
    ConsumoIrregularUnidadeCB,
    PerdasMenuCB,
)
from infogcope.presentation.telegram.keyboards.perdas_kb import (
    build_cagece_rankings_kb,
    build_cagece_submenu_kb,
    build_consumo_irregular_result_kb,
    build_consumo_irregular_scope_kb,
    build_sh_candidates_kb,
    build_unidades_kb,
)
from infogcope.presentation.telegram.presenters import (
    renderizar_ranking_unidades,
    renderizar_resumo_consumo_irregular,
)
from infogcope.presentation.telegram.states.perdas_states import ConsumoIrregularStates

router = Router(name="perdas_consumo_irregular_router")


def _build_use_case(session: AsyncSession) -> ConsultarConsumoIrregularUseCase:
    """Instancia o caso de uso injetando a implementação SQLAlchemy do repositório."""
    repo = SQLAlchemyConsumoIrregularRepository(session)
    return ConsultarConsumoIrregularUseCase(repo)


async def _editar_seguro(callback: CallbackQuery, texto: str, reply_markup) -> None:
    """Edita a mensagem atual com proteção contra erro de conteúdo idêntico."""
    if isinstance(callback.message, Message):
        try:
            await callback.message.edit_text(text=texto, reply_markup=reply_markup)
        except TelegramBadRequest:
            pass


# -----------------------------------------------------------------------------
# PASSO 1: Escolha de Abrangência (CAGECE | UNIDADES | SETOR HIDRÁULICO SH)
# -----------------------------------------------------------------------------
@router.callback_query(PerdasMenuCB.filter(F.topic == "consumo_irregular"))
async def escolher_abrangencia_ci(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await _editar_seguro(
        callback,
        texto=(
            "🏘️ <b>Área de Consumo Irregular</b>\n\n"
            "Selecione a abrangência da consulta:"
        ),
        reply_markup=build_consumo_irregular_scope_kb(),
    )
    await callback.answer()


# -----------------------------------------------------------------------------
# PASSO 2A: Abrangência CAGECE -> Submenu (Resumo da Companhia | Rankings)
# -----------------------------------------------------------------------------
@router.callback_query(ConsumoIrregularScopeCB.filter(F.scope == "cagece"))
async def abrir_submenu_cagece_ci(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    """Exibe o submenu de CAGECE (Global): Resumo da Companhia ou Rankings."""
    await state.clear()
    await _editar_seguro(
        callback,
        texto=(
            "🌐 <b>Área de Consumo Irregular — CAGECE (Global)</b>\n\n"
            "Escolha o tipo de visualização:"
        ),
        reply_markup=build_cagece_submenu_kb(),
    )
    await callback.answer()


@router.callback_query(ConsumoIrregularCageceCB.filter(F.action == "resumo"))
async def consultar_ci_cagece_resumo(
    callback: CallbackQuery,
    session: AsyncSession,
    state: FSMContext,
) -> None:
    """Exibe o resumo consolidado da companhia (visão global)."""
    await state.clear()
    use_case = _build_use_case(session)
    resumo = await use_case.executar_global()

    if resumo is None:
        texto = "⚠️ Nenhum apontamento de consumo irregular encontrado na base."
    else:
        texto = renderizar_resumo_consumo_irregular(resumo)

    await _editar_seguro(
        callback,
        texto=texto,
        reply_markup=build_consumo_irregular_result_kb(origem="cagece"),
    )
    await callback.answer()


@router.callback_query(ConsumoIrregularCageceCB.filter(F.action == "rankings"))
async def abrir_rankings_cagece_ci(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    """Exibe os tipos de rankings disponíveis na visão CAGECE (Global)."""
    await state.clear()
    await _editar_seguro(
        callback,
        texto=(
            "🏆 <b>Rankings — CAGECE (Global)</b>\n\n"
            "Selecione o indicador para visualizar o ranking:"
        ),
        reply_markup=build_cagece_rankings_kb(),
    )
    await callback.answer()


@router.callback_query(ConsumoIrregularRankingCB.filter())
async def consultar_ci_ranking(
    callback: CallbackQuery,
    callback_data: ConsumoIrregularRankingCB,
    session: AsyncSession,
    state: FSMContext,
) -> None:
    """Exibe o ranking de Unidades ordenado do maior para o menor pelo indicador."""
    await state.clear()
    use_case = _build_use_case(session)
    ranking = await use_case.executar_ranking_unidades(callback_data.tipo)

    if ranking is None:
        texto = "⚠️ Nenhum apontamento de consumo irregular encontrado para gerar o ranking."
    else:
        texto = renderizar_ranking_unidades(ranking)

    await _editar_seguro(
        callback,
        texto=texto,
        reply_markup=build_consumo_irregular_result_kb(origem="cagece_rankings"),
    )
    await callback.answer()


# -----------------------------------------------------------------------------
# PASSO 2B: Abrangência UNIDADES -> Exibe botões UNMTS, UNMTN, UNMTO, UNMTL, BMO, BML
# -----------------------------------------------------------------------------
@router.callback_query(ConsumoIrregularScopeCB.filter(F.scope == "unidades"))
async def exibir_unidades_ci(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await _editar_seguro(
        callback,
        texto=(
            "🏢 <b>Área de Consumo Irregular — Unidades</b>\n\n"
            "Selecione a Unidade para consulta filtrada:"
        ),
        reply_markup=build_unidades_kb(),
    )
    await callback.answer()


@router.callback_query(ConsumoIrregularUnidadeCB.filter())
async def consultar_ci_por_unidade(
    callback: CallbackQuery,
    callback_data: ConsumoIrregularUnidadeCB,
    session: AsyncSession,
) -> None:
    """Executa o mesmo formato de consulta global, porém filtrado pela sigla da Unidade."""
    use_case = _build_use_case(session)
    resumo = await use_case.executar_por_unidade(callback_data.sigla)

    if resumo is None:
        texto = f"⚠️ Não foram encontrados dados para a unidade <b>{callback_data.sigla}</b>."
    else:
        texto = renderizar_resumo_consumo_irregular(resumo)

    await _editar_seguro(
        callback,
        texto=texto,
        reply_markup=build_consumo_irregular_result_kb(origem="unidades"),
    )
    await callback.answer()


# -----------------------------------------------------------------------------
# PASSO 2C: Abrangência SETOR HIDRÁULICO (SH) -> Ativa FSM para digitação do nome
# -----------------------------------------------------------------------------
@router.callback_query(ConsumoIrregularScopeCB.filter(F.scope == "sh"))
async def solicitar_nome_sh(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(ConsumoIrregularStates.aguardando_nome_sh)
    await _editar_seguro(
        callback,
        texto=(
            "🗺️ <b>Consulta por Setor Hidráulico (SH)</b>\n\n"
            "Digite o nome do Setor Hidráulico desejado (ex: <code>Messejana</code>, "
            "<code>Água Fria</code>, <code>Conjunto Ceará</code>).\n\n"
            "<i>Dica: você também pode usar o atalho</i> <code>/sh Messejana</code> "
            "<i>a qualquer momento, ou</i> <code>/cancelar</code> <i>para sair.</i>"
        ),
        reply_markup=build_consumo_irregular_result_kb(origem="scope"),
    )
    await callback.answer()


@router.message(StateFilter(ConsumoIrregularStates.aguardando_nome_sh), F.text)
async def receber_nome_sh_digitado(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    """Processa o nome do SH digitado pelo usuário durante o estado FSM."""
    termo = (message.text or "").strip()
    await _responder_busca_sh(message=message, termo=termo, session=session, state=state)


@router.message(Command("sh"))
async def cmd_buscar_sh_direto(
    message: Message,
    command: CommandObject,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    """Atalho direto via comando: `/sh <nome_do_setor>`."""
    if not command.args:
        await state.set_state(ConsumoIrregularStates.aguardando_nome_sh)
        await message.answer(
            "🗺️ Informe o nome do Setor Hidráulico após o comando (ex: <code>/sh Água Fria</code>) "
            "ou digite o nome agora:"
        )
        return
    await _responder_busca_sh(message=message, termo=command.args, session=session, state=state)


@router.callback_query(ConsumoIrregularSHCB.filter())
async def consultar_ci_sh_selecionado(
    callback: CallbackQuery,
    callback_data: ConsumoIrregularSHCB,
    session: AsyncSession,
    state: FSMContext,
) -> None:
    """Executa a consulta quando o usuário escolhe um SH na lista de desambiguação."""
    await state.clear()
    use_case = _build_use_case(session)
    resumo = await use_case.executar_por_sh_id(callback_data.sh_id)

    if resumo is None:
        texto = "⚠️ Não foram encontrados apontamentos para o Setor Hidráulico selecionado."
    else:
        texto = renderizar_resumo_consumo_irregular(resumo)

    await _editar_seguro(
        callback,
        texto=texto,
        reply_markup=build_consumo_irregular_result_kb(origem="sh"),
    )
    await callback.answer()


async def _responder_busca_sh(
    *,
    message: Message,
    termo: str,
    session: AsyncSession,
    state: FSMContext,
) -> None:
    """Helper compartilhado entre a digitação FSM e o comando `/sh <nome>`."""
    use_case = _build_use_case(session)
    resultado = await use_case.executar_por_nome_sh(termo)

    if resultado.encontrado_unico is not None:
        await state.clear()
        await message.answer(
            text=renderizar_resumo_consumo_irregular(resultado.encontrado_unico),
            reply_markup=build_consumo_irregular_result_kb(origem="sh"),
        )
        return

    if resultado.candidatos:
        await state.clear()
        await message.answer(
            text=f"🔎 Encontrei <b>{len(resultado.candidatos)}</b> setores para <code>{termo}</code>. Selecione o desejado:",
            reply_markup=build_sh_candidates_kb(resultado.candidatos),
        )
        return

    # Nenhum SH encontrado: mantém o estado ativo para o usuário tentar novamente
    sugestoes = ", ".join(sh.nome for sh in (resultado.sugestoes_disponiveis or [])[:8])
    await message.answer(
        text=(
            f"❌ Nenhum Setor Hidráulico encontrado para <code>{termo}</code>.\n\n"
            f"📌 <b>Exemplos válidos:</b> {sugestoes}...\n\n"
            "Digite novamente ou envie <code>/cancelar</code> para voltar ao menu."
        )
    )

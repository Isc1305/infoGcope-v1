"""Estados FSM utilizados nos fluxos conversacionais da Coordenação de Perdas."""

from __future__ import annotations

from aiogram.fsm.state import State, StatesGroup


class ConsumoIrregularStates(StatesGroup):
    """Estados para captura de entrada textual no módulo de Consumo Irregular."""

    aguardando_nome_sh = State()

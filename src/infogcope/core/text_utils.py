"""Funções utilitárias de normalização textual para buscas acento-insensíveis."""

from __future__ import annotations

import re
import unicodedata


def normalizar_texto(texto: str) -> str:
    """Remove acentos, espaços duplicados e converte para MAIÚSCULAS.

    Espelha exatamente a coluna `nome_normalizado` do banco SQLite.
    Exemplo: '  Água   Fria ' -> 'AGUA FRIA'
    """
    texto_limpo = re.sub(r"\s+", " ", texto.strip())
    decomposicao = unicodedata.normalize("NFKD", texto_limpo)
    sem_acento = "".join(c for c in decomposicao if not unicodedata.combining(c))
    return sem_acento.upper()

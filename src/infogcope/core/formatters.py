"""Formatadores numéricos no padrão brasileiro (pt-BR) para mensagens gerenciais."""

from __future__ import annotations


def formatar_decimal_br(valor: float, casas: int = 2) -> str:
    """Formata float para padrão pt-BR (ex: 1696661.63 -> '1.696.661,63')."""
    formatado = f"{valor:,.{casas}f}"
    return formatado.replace(",", "_").replace(".", ",").replace("_", ".")


def formatar_inteiro_br(valor: int) -> str:
    """Formata inteiro com separador de milhar pt-BR (ex: 80791 -> '80.791')."""
    return f"{valor:,}".replace(",", ".")


def formatar_percentual_br(parte: int | float, total: int | float) -> str:
    """Calcula e formata percentual seguro contra divisão por zero."""
    if not total:
        return "0,0%"
    pct = (parte / total) * 100
    return f"{formatar_decimal_br(pct, casas=1)}%"

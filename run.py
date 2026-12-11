"""Ponto de entrada conveniente para executar o bot diretamente (python run.py)."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Garante que a pasta src/ esteja no sys.path mesmo sem instalação editável
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from infogcope.main import run_bot  # noqa: E402

if __name__ == "__main__":
    try:
        asyncio.run(run_bot())
    except (KeyboardInterrupt, SystemExit):
        print("InfoGcope encerrado com segurança.")

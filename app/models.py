# -*- coding: utf-8 -*-

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

Registro = Mapping[str, Any]
ValorTexto = str | Callable[[Registro], str]
PosicionTexto = (
    tuple[float, float] | Callable[[Registro, str], tuple[float, float]]
)
PatronSalida = str | Callable[[Registro], str | Path]


@dataclass(frozen=True)
class CampoTexto:
    """Define un texto y su estilo para estampar en una plantilla PDF."""

    valor: ValorTexto
    posicion: PosicionTexto
    tamano_fuente: float = 12
    fuente: str | None = None
    color: tuple[float, float, float] = (0, 0, 0)
    pagina: int | None = None

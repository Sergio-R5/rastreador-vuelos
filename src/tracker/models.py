"""Modelo de datos del rastreador (issue #4).

Todas las clases son inmutables (frozen) y validan sus datos al crearse,
para que un valor inválido falle temprano y con un mensaje claro.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum

_IATA = re.compile(r"^[A-Z]{3}$")


class TipoViaje(StrEnum):
    IDA_VUELTA = "ida_vuelta"
    SOLO_IDA = "solo_ida"


def _validar_aeropuertos(valor: str, campo: str) -> None:
    """Acepta un código IATA ('SCL') o varios separados por coma ('GIG,SDU')."""
    codigos = valor.split(",")
    if not all(_IATA.match(c) for c in codigos):
        raise ValueError(f"{campo} debe ser un código IATA de 3 letras mayúsculas: {valor!r}")


@dataclass(frozen=True)
class Ruta:
    id: str
    origen: str
    destino: str
    tipo_viaje: TipoViaje
    precio_maximo_tramo_clp: int
    bajo_rango_tipico_pct: float = 0.0  # 0 desactiva la alerta por rango típico

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("id no puede estar vacío")
        _validar_aeropuertos(self.origen, "origen")
        _validar_aeropuertos(self.destino, "destino")
        if self.origen == self.destino:
            raise ValueError("origen y destino no pueden ser iguales")
        # Acepta el texto del YAML y lo convierte al enum.
        object.__setattr__(self, "tipo_viaje", TipoViaje(self.tipo_viaje))
        if isinstance(self.precio_maximo_tramo_clp, bool) or self.precio_maximo_tramo_clp <= 0:
            raise ValueError("precio_maximo_tramo_clp debe ser un entero positivo")
        if not 0 <= self.bajo_rango_tipico_pct < 100:
            raise ValueError("bajo_rango_tipico_pct debe estar entre 0 y 100")


@dataclass(frozen=True)
class ParFechas:
    ida: date
    vuelta: date | None = None  # None = solo ida

    def __post_init__(self) -> None:
        if self.vuelta is not None and self.vuelta < self.ida:
            raise ValueError(f"la vuelta ({self.vuelta}) no puede ser antes de la ida ({self.ida})")

    @property
    def es_ida_vuelta(self) -> bool:
        return self.vuelta is not None


@dataclass(frozen=True)
class RangoTipico:
    minimo: int
    maximo: int

    def __post_init__(self) -> None:
        if self.minimo <= 0 or self.maximo < self.minimo:
            raise ValueError(f"rango típico inválido: {self.minimo}-{self.maximo}")


@dataclass(frozen=True)
class PrecioEncontrado:
    ruta_id: str
    fechas: ParFechas
    precio_clp: int
    aerolinea: str
    consultado_en: datetime
    rango_tipico: RangoTipico | None = None

    def __post_init__(self) -> None:
        if self.precio_clp <= 0:
            raise ValueError("precio_clp debe ser positivo")

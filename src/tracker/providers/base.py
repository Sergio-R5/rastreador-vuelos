"""Interfaz común de los proveedores de precios (issue #5).

El resto del tracker solo conoce `PriceProvider`. Cambiar de SerpApi a otra
fuente significa escribir otra clase con el mismo método `buscar`.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from tracker.models import ParFechas, PrecioEncontrado, Ruta


@runtime_checkable
class PriceProvider(Protocol):
    def buscar(self, ruta: Ruta, fechas: ParFechas) -> PrecioEncontrado | None:
        """Devuelve el precio más barato para esa ruta y fechas, o None si no hay vuelos.

        Errores de red o de autenticación deben lanzar excepción; "no hay vuelos"
        no es un error.
        """
        ...

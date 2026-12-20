"""Proveedor falso para desarrollo y tests (issue #5): no usa red ni gasta búsquedas.

Es determinista: la misma semilla, ruta y fechas dan siempre el mismo precio,
sin importar el orden de las llamadas.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from datetime import datetime

from tracker.models import ParFechas, PrecioEncontrado, RangoTipico, Ruta

AEROLINEAS = ("LATAM", "Sky Airline", "JetSMART")


class FakeProvider:
    def __init__(
        self,
        semilla: int = 0,
        precio_base_tramo: dict[str, int] | None = None,
        prob_sin_vuelos: float = 0.0,
        variacion: tuple[float, float] = (0.75, 1.35),
        ahora: Callable[[], datetime] = datetime.now,
    ) -> None:
        """
        semilla: cambia la secuencia de precios generada.
        precio_base_tramo: precio "normal" por tramo para cada ruta_id. Si una ruta no
            aparece, se usa su umbral por tramo, así ~la mitad de las veces queda bajo él.
        prob_sin_vuelos: probabilidad (0 a 1) de responder "no hay vuelos".
        variacion: multiplicadores mínimo y máximo aplicados al precio base.
        ahora: reloj inyectable para fijar `consultado_en` en los tests.
        """
        if not 0 <= prob_sin_vuelos <= 1:
            raise ValueError("prob_sin_vuelos debe estar entre 0 y 1")
        if not 0 < variacion[0] <= variacion[1]:
            raise ValueError("variacion debe ser (minimo, maximo) con 0 < minimo <= maximo")
        self.semilla = semilla
        self.precio_base_tramo = precio_base_tramo or {}
        self.prob_sin_vuelos = prob_sin_vuelos
        self.variacion = variacion
        self.ahora = ahora
        self.llamadas = 0

    def buscar(self, ruta: Ruta, fechas: ParFechas) -> PrecioEncontrado | None:
        self.llamadas += 1
        rng = random.Random(f"{self.semilla}|{ruta.id}|{fechas.ida}|{fechas.vuelta}")
        if rng.random() < self.prob_sin_vuelos:
            return None

        tramos = 2 if fechas.es_ida_vuelta else 1
        base = self.precio_base_tramo.get(ruta.id, ruta.precio_maximo_tramo_clp) * tramos
        precio = round(base * rng.uniform(*self.variacion), -2)  # redondeo a centenas
        return PrecioEncontrado(
            ruta_id=ruta.id,
            fechas=fechas,
            precio_clp=int(precio),
            aerolinea=rng.choice(AEROLINEAS),
            consultado_en=self.ahora(),
            rango_tipico=RangoTipico(int(base * 0.9), int(base * 1.2)),
        )

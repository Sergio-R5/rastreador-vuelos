"""Carga y validación de rutas.yaml (issue #6).

Convierte el YAML en objetos tipados y, si algo está mal, lanza ErrorConfig con
un mensaje que dice exactamente qué campo revisar.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import yaml

from tracker.models import ParFechas, Ruta


class ErrorConfig(ValueError):
    """rutas.yaml tiene un problema."""


@dataclass(frozen=True)
class ConfigBusqueda:
    currency: str = "CLP"
    gl: str = "cl"
    hl: str = "es"


@dataclass(frozen=True)
class ConfigFechas:
    modo: str  # "movil" o "fijo"
    dias_adelante: tuple[int, ...] = ()
    duracion_dias: int = 9
    pares: tuple[ParFechas, ...] = ()


@dataclass(frozen=True)
class Config:
    presupuesto_mensual: int
    reserva_pruebas: int
    busqueda: ConfigBusqueda
    rutas: tuple[Ruta, ...]
    fechas: ConfigFechas

    @property
    def busquedas_disponibles(self) -> int:
        return self.presupuesto_mensual - self.reserva_pruebas


def proximo_viernes(desde: date) -> date:
    """Devuelve el primer viernes en o después de `desde`."""
    return desde + timedelta(days=(4 - desde.weekday()) % 7)


def calcular_pares(config: Config, hoy: date) -> list[ParFechas]:
    """Calcula los pares de fechas configurados, descartando las idas ya pasadas."""
    fechas = config.fechas
    if fechas.modo == "fijo":
        return [par for par in fechas.pares if par.ida >= hoy]
    if fechas.modo != "movil":
        raise ValueError(f"modo de fechas no soportado: {fechas.modo!r}")

    pares = []
    for dias in fechas.dias_adelante:
        ida = proximo_viernes(hoy + timedelta(days=dias))
        vuelta = ida + timedelta(days=fechas.duracion_dias)
        pares.append(ParFechas(ida, vuelta))
    return pares


_FALTA = object()


def _campo(datos: dict[str, Any], ruta: str, contexto: str) -> Any:
    """Lee 'a.b.c' de un dict anidado; si falta, error con el contexto."""
    actual: Any = datos
    for parte in ruta.split("."):
        actual = actual.get(parte, _FALTA) if isinstance(actual, dict) else _FALTA
        if actual is _FALTA:
            raise ErrorConfig(f"{contexto}: falta '{ruta}'")
    return actual


def _entero_positivo(valor: Any, nombre: str, contexto: str, permitir_cero: bool = False) -> int:
    minimo = 0 if permitir_cero else 1
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < minimo:
        tipo = "entero >= 0" if permitir_cero else "entero positivo"
        raise ErrorConfig(f"{contexto}: '{nombre}' debe ser un {tipo} (es {valor!r})")
    return valor


def _cargar_ruta(datos: Any, indice: int) -> Ruta:
    if not isinstance(datos, dict):
        raise ErrorConfig(f"rutas[{indice}]: debe ser un objeto con id, origen, destino...")
    contexto = f"Ruta '{datos.get('id', f'#{indice + 1}')}'"
    umbral = _entero_positivo(
        _campo(datos, "alerta.precio_maximo_tramo_clp", contexto),
        "alerta.precio_maximo_tramo_clp",
        contexto,
    )
    pct = datos.get("alerta", {}).get("bajo_rango_tipico_pct", 0)
    try:
        return Ruta(
            id=str(_campo(datos, "id", contexto)),
            origen=str(_campo(datos, "origen", contexto)),
            destino=str(_campo(datos, "destino", contexto)),
            tipo_viaje=_campo(datos, "tipo_viaje", contexto),
            precio_maximo_tramo_clp=umbral,
            bajo_rango_tipico_pct=pct,
        )
    except (ValueError, TypeError) as error:
        if isinstance(error, ErrorConfig):
            raise
        if "TipoViaje" in str(error):
            error = ValueError(
                f"tipo_viaje debe ser 'ida_vuelta' o 'solo_ida' (es {datos['tipo_viaje']!r})"
            )
        raise ErrorConfig(f"{contexto}: {error}") from None


def _cargar_fechas(datos: Any) -> ConfigFechas:
    contexto = "fechas"
    if not isinstance(datos, dict):
        raise ErrorConfig("falta la sección 'fechas'")
    modo = _campo(datos, "modo", contexto)
    if modo == "movil":
        dias = _campo(datos, "dias_adelante", contexto)
        if not isinstance(dias, list) or not dias:
            raise ErrorConfig("fechas: 'dias_adelante' debe ser una lista no vacía, ej. [45, 90]")
        dias = tuple(_entero_positivo(d, "dias_adelante", contexto) for d in dias)
        duracion = _entero_positivo(datos.get("duracion_dias", 9), "duracion_dias", contexto)
        return ConfigFechas(modo="movil", dias_adelante=dias, duracion_dias=duracion)
    if modo == "fijo":
        pares = _campo(datos, "pares", contexto)
        if not isinstance(pares, list) or not pares:
            raise ErrorConfig("fechas: en modo 'fijo', 'pares' debe ser una lista no vacía")
        resultado = []
        for i, par in enumerate(pares, start=1):
            ida = par.get("ida") if isinstance(par, dict) else None
            vuelta = par.get("vuelta") if isinstance(par, dict) else None
            if not isinstance(ida, date) or (vuelta is not None and not isinstance(vuelta, date)):
                raise ErrorConfig(f"fechas.pares[{i}]: usa fechas YYYY-MM-DD en 'ida' y 'vuelta'")
            try:
                resultado.append(ParFechas(ida, vuelta))
            except ValueError as error:
                raise ErrorConfig(f"fechas.pares[{i}]: {error}") from None
        return ConfigFechas(modo="fijo", pares=tuple(resultado))
    raise ErrorConfig(f"fechas: 'modo' debe ser 'movil' o 'fijo' (es {modo!r})")


def cargar_config(path: str | Path = "rutas.yaml") -> Config:
    path = Path(path)
    try:
        datos = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErrorConfig(f"no existe el archivo {path}") from None
    except yaml.YAMLError as error:
        raise ErrorConfig(f"{path} no es YAML válido: {error}") from None
    if not isinstance(datos, dict):
        raise ErrorConfig(f"{path} está vacío o no tiene el formato esperado")

    presupuesto = _entero_positivo(
        _campo(datos, "presupuesto_mensual", "config"), "presupuesto_mensual", "config"
    )
    reserva = _entero_positivo(
        datos.get("reserva_pruebas", 0), "reserva_pruebas", "config", permitir_cero=True
    )
    if reserva >= presupuesto:
        raise ErrorConfig("config: 'reserva_pruebas' debe ser menor que 'presupuesto_mensual'")

    rutas_yaml = _campo(datos, "rutas", "config")
    if not isinstance(rutas_yaml, list) or not rutas_yaml:
        raise ErrorConfig("config: 'rutas' debe ser una lista con al menos una ruta")
    rutas = tuple(_cargar_ruta(r, i) for i, r in enumerate(rutas_yaml))
    ids = [r.id for r in rutas]
    repetidos = sorted({i for i in ids if ids.count(i) > 1})
    if repetidos:
        raise ErrorConfig(f"config: ids de ruta repetidos: {', '.join(repetidos)}")

    busqueda = datos.get("busqueda") or {}
    return Config(
        presupuesto_mensual=presupuesto,
        reserva_pruebas=reserva,
        busqueda=ConfigBusqueda(**{k: str(v) for k, v in busqueda.items()}),
        rutas=rutas,
        fechas=_cargar_fechas(datos.get("fechas")),
    )

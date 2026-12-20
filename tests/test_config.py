from datetime import date, timedelta
from pathlib import Path

import pytest

from tracker.config import (
    Config,
    ConfigBusqueda,
    ConfigFechas,
    ErrorConfig,
    calcular_pares,
    cargar_config,
)
from tracker.models import ParFechas, TipoViaje

RAIZ = Path(__file__).resolve().parent.parent

VALIDO = """
presupuesto_mensual: 250
reserva_pruebas: 70
busqueda: {currency: CLP, gl: cl, hl: es}
rutas:
  - id: scl-ari
    origen: SCL
    destino: ARI
    tipo_viaje: ida_vuelta
    alerta: {precio_maximo_tramo_clp: 65000, bajo_rango_tipico_pct: 15}
fechas:
  modo: movil
  dias_adelante: [45, 90]
  duracion_dias: 9
"""


def escribir(tmp_path, texto):
    archivo = tmp_path / "rutas.yaml"
    archivo.write_text(texto, encoding="utf-8")
    return archivo


def config_fechas(modo, dias_adelante=(), duracion_dias=9, pares=()):
    return Config(
        presupuesto_mensual=250,
        reserva_pruebas=70,
        busqueda=ConfigBusqueda(),
        rutas=(),
        fechas=ConfigFechas(
            modo=modo,
            dias_adelante=dias_adelante,
            duracion_dias=duracion_dias,
            pares=pares,
        ),
    )


def test_el_rutas_yaml_del_repo_es_valido():
    config = cargar_config(RAIZ / "rutas.yaml")
    assert [r.id for r in config.rutas] == ["scl-ari", "scl-rio"]
    assert config.rutas[0].precio_maximo_tramo_clp == 65000
    assert config.rutas[1].precio_maximo_tramo_clp == 130000
    assert config.rutas[1].destino == "GIG,SDU"
    assert config.fechas.dias_adelante == (45, 90)


def test_valido(tmp_path):
    config = cargar_config(escribir(tmp_path, VALIDO))
    ruta = config.rutas[0]
    assert ruta.tipo_viaje is TipoViaje.IDA_VUELTA
    assert ruta.bajo_rango_tipico_pct == 15
    assert config.busqueda.currency == "CLP"
    assert config.busquedas_disponibles == 180


def test_modo_fijo(tmp_path):
    texto = VALIDO.replace(
        "  modo: movil\n  dias_adelante: [45, 90]\n  duracion_dias: 9",
        "  modo: fijo\n  pares:\n    - {ida: 2027-07-09, vuelta: 2027-07-18}\n"
        "    - {ida: 2027-08-01}",
    )
    config = cargar_config(escribir(tmp_path, texto))
    assert config.fechas.pares == (
        ParFechas(date(2027, 7, 9), date(2027, 7, 18)),
        ParFechas(date(2027, 8, 1)),
    )


@pytest.mark.parametrize(
    ("hoy", "ida_esperada"),
    [
        (date(2027, 2, 1), date(2027, 2, 5)),  # lunes
        (date(2027, 2, 5), date(2027, 2, 12)),  # viernes + 1 día
        (date(2027, 2, 7), date(2027, 2, 12)),  # domingo
    ],
)
def test_calcular_pares_movil_usa_el_primer_viernes(hoy, ida_esperada):
    config = config_fechas("movil", dias_adelante=(1,), duracion_dias=9)

    pares = calcular_pares(config, hoy)

    assert pares == [ParFechas(ida_esperada, ida_esperada + timedelta(days=9))]


def test_calcular_pares_movil_cruza_mes_y_ano():
    config = config_fechas("movil", dias_adelante=(45,), duracion_dias=9)

    pares = calcular_pares(config, date(2026, 12, 20))

    assert pares == [ParFechas(date(2027, 2, 5), date(2027, 2, 14))]


def test_calcular_pares_fijos_devuelve_los_pares_configurados():
    configurados = (
        ParFechas(date(2027, 7, 9), date(2027, 7, 18)),
        ParFechas(date(2027, 8, 1)),
    )
    config = config_fechas("fijo", pares=configurados)

    assert calcular_pares(config, date(2027, 6, 1)) == list(configurados)


def test_calcular_pares_fijos_omite_idas_anteriores_a_hoy():
    hoy = date(2027, 7, 9)
    hoy_y_futuro = (
        ParFechas(hoy - timedelta(days=1), hoy + timedelta(days=8)),
        ParFechas(hoy, hoy + timedelta(days=9)),
        ParFechas(hoy + timedelta(days=1), hoy + timedelta(days=10)),
    )
    config = config_fechas("fijo", pares=hoy_y_futuro)

    assert calcular_pares(config, hoy) == list(hoy_y_futuro[1:])


@pytest.mark.parametrize(
    ("buscar", "reemplazo", "mensaje"),
    [
        (
            "    alerta: {precio_maximo_tramo_clp: 65000, bajo_rango_tipico_pct: 15}\n",
            "    alerta: {bajo_rango_tipico_pct: 15}\n",
            "Ruta 'scl-ari': falta 'alerta.precio_maximo_tramo_clp'",
        ),
        ("tipo_viaje: ida_vuelta", "tipo_viaje: redondo", "tipo_viaje debe ser"),
        ("precio_maximo_tramo_clp: 65000", "precio_maximo_tramo_clp: -5", "entero positivo"),
        ("precio_maximo_tramo_clp: 65000", "precio_maximo_tramo_clp: '65000'", "entero positivo"),
        ("destino: ARI", "destino: arica", "código IATA"),
        ("    origen: SCL\n", "", "falta 'origen'"),
        ("reserva_pruebas: 70", "reserva_pruebas: 300", "reserva_pruebas"),
        ("modo: movil", "modo: aleatorio", "'modo' debe ser"),
        ("dias_adelante: [45, 90]", "dias_adelante: []", "lista no vacía"),
        ("dias_adelante: [45, 90]", "dias_adelante: [45, -1]", "entero positivo"),
    ],
)
def test_invalidos(tmp_path, buscar, reemplazo, mensaje):
    assert buscar in VALIDO
    with pytest.raises(ErrorConfig, match=mensaje.replace("(", r"\(").replace(")", r"\)")):
        cargar_config(escribir(tmp_path, VALIDO.replace(buscar, reemplazo)))


def test_ids_repetidos(tmp_path):
    ruta = VALIDO.split("rutas:\n")[1].split("fechas:")[0]
    texto = VALIDO.replace(ruta, ruta + ruta)
    with pytest.raises(ErrorConfig, match="repetidos: scl-ari"):
        cargar_config(escribir(tmp_path, texto))


def test_fijo_con_vuelta_antes_de_ida(tmp_path):
    texto = VALIDO.replace(
        "  modo: movil\n  dias_adelante: [45, 90]\n  duracion_dias: 9",
        "  modo: fijo\n  pares:\n    - {ida: 2027-07-18, vuelta: 2027-07-09}",
    )
    with pytest.raises(ErrorConfig, match=r"pares\[1\]"):
        cargar_config(escribir(tmp_path, texto))


def test_archivo_inexistente(tmp_path):
    with pytest.raises(ErrorConfig, match="no existe"):
        cargar_config(tmp_path / "nada.yaml")


def test_yaml_roto(tmp_path):
    with pytest.raises(ErrorConfig, match="no es YAML válido"):
        cargar_config(escribir(tmp_path, "rutas: [\n"))


def test_archivo_vacio(tmp_path):
    with pytest.raises(ErrorConfig, match="vacío"):
        cargar_config(escribir(tmp_path, ""))

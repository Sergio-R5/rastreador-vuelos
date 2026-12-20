from datetime import date, datetime

import pytest

from tracker.models import ParFechas, Ruta
from tracker.providers.base import PriceProvider
from tracker.providers.fake import FakeProvider

ARICA = Ruta("scl-ari", "SCL", "ARI", "ida_vuelta", 65000, 15)
RIO = Ruta("scl-rio", "SCL", "GIG", "ida_vuelta", 130000, 15)
IDA_VUELTA = ParFechas(date(2027, 2, 5), date(2027, 2, 14))
SOLO_IDA = ParFechas(date(2027, 2, 5))
RELOJ = datetime(2026, 12, 20, 9, 0)


def fake(**kwargs):
    return FakeProvider(ahora=lambda: RELOJ, **kwargs)


def test_cumple_la_interfaz():
    assert isinstance(fake(), PriceProvider)


def test_es_determinista_sin_importar_el_orden():
    a, b = fake(semilla=1), fake(semilla=1)
    primero = a.buscar(ARICA, IDA_VUELTA)
    b.buscar(RIO, IDA_VUELTA)  # otra llamada antes no debe cambiar el resultado
    assert b.buscar(ARICA, IDA_VUELTA) == primero


def test_semillas_distintas_dan_precios_distintos():
    precios = {fake(semilla=s).buscar(ARICA, IDA_VUELTA).precio_clp for s in range(10)}
    assert len(precios) > 1


def test_precio_en_rango_realista():
    for s in range(50):
        p = fake(semilla=s).buscar(ARICA, IDA_VUELTA)
        assert 65000 * 2 * 0.75 - 100 <= p.precio_clp <= 65000 * 2 * 1.35 + 100
        assert p.precio_clp % 100 == 0


def test_ida_vuelta_cuesta_aprox_el_doble_que_solo_ida():
    p = fake(variacion=(1, 1))
    assert p.buscar(RIO, IDA_VUELTA).precio_clp == 2 * p.buscar(RIO, SOLO_IDA).precio_clp


def test_precio_base_configurable():
    p = fake(precio_base_tramo={"scl-ari": 50000}, variacion=(1, 1))
    assert p.buscar(ARICA, IDA_VUELTA).precio_clp == 100000


def test_devuelve_datos_completos():
    p = fake().buscar(RIO, IDA_VUELTA)
    assert p.ruta_id == "scl-rio"
    assert p.fechas == IDA_VUELTA
    assert p.consultado_en == RELOJ
    assert p.aerolinea in {"LATAM", "Sky Airline", "JetSMART"}
    assert p.rango_tipico.minimo < p.rango_tipico.maximo


def test_sin_vuelos():
    assert fake(prob_sin_vuelos=1).buscar(ARICA, IDA_VUELTA) is None


def test_cuenta_llamadas():
    p = fake()
    p.buscar(ARICA, IDA_VUELTA)
    p.buscar(RIO, IDA_VUELTA)
    assert p.llamadas == 2


@pytest.mark.parametrize(
    "kwargs", [{"prob_sin_vuelos": 1.5}, {"variacion": (0, 1)}, {"variacion": (2, 1)}]
)
def test_parametros_invalidos(kwargs):
    with pytest.raises(ValueError):
        FakeProvider(**kwargs)

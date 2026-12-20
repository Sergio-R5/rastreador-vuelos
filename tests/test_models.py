from datetime import date, datetime

import pytest

from tracker.models import ParFechas, PrecioEncontrado, RangoTipico, Ruta, TipoViaje


def ruta(**cambios):
    datos = {
        "id": "scl-ari",
        "origen": "SCL",
        "destino": "ARI",
        "tipo_viaje": "ida_vuelta",
        "precio_maximo_tramo_clp": 65000,
        "bajo_rango_tipico_pct": 15,
    }
    return Ruta(**(datos | cambios))


class TestRuta:
    def test_valida(self):
        r = ruta()
        assert r.tipo_viaje is TipoViaje.IDA_VUELTA

    def test_acepta_varios_aeropuertos(self):
        assert ruta(destino="GIG,SDU").destino == "GIG,SDU"

    @pytest.mark.parametrize(
        "cambio",
        [
            {"origen": "scl"},
            {"destino": "ARIC"},
            {"destino": "GIG,"},
            {"destino": "SCL"},
            {"id": "  "},
            {"precio_maximo_tramo_clp": 0},
            {"precio_maximo_tramo_clp": True},
            {"bajo_rango_tipico_pct": 100},
            {"bajo_rango_tipico_pct": -1},
        ],
    )
    def test_invalida(self, cambio):
        with pytest.raises(ValueError):
            ruta(**cambio)

    def test_tipo_viaje_desconocido(self):
        with pytest.raises(ValueError):
            ruta(tipo_viaje="redondo")

    def test_es_inmutable(self):
        with pytest.raises(AttributeError):
            ruta().destino = "GIG"


class TestParFechas:
    def test_ida_vuelta(self):
        par = ParFechas(date(2027, 2, 5), date(2027, 2, 14))
        assert par.es_ida_vuelta

    def test_solo_ida(self):
        assert not ParFechas(date(2027, 2, 5)).es_ida_vuelta

    def test_mismo_dia_es_valido(self):
        ParFechas(date(2027, 2, 5), date(2027, 2, 5))

    def test_vuelta_antes_de_ida(self):
        with pytest.raises(ValueError, match="no puede ser antes"):
            ParFechas(date(2027, 2, 14), date(2027, 2, 5))


class TestRangoYPrecio:
    def test_rango_invalido(self):
        with pytest.raises(ValueError):
            RangoTipico(140000, 100000)

    def test_precio(self):
        p = PrecioEncontrado(
            ruta_id="scl-ari",
            fechas=ParFechas(date(2027, 2, 5), date(2027, 2, 14)),
            precio_clp=118000,
            aerolinea="Sky Airline",
            consultado_en=datetime(2026, 12, 20, 9, 0),
            rango_tipico=RangoTipico(100000, 140000),
        )
        assert p.rango_tipico.minimo == 100000

    def test_precio_no_positivo(self):
        with pytest.raises(ValueError):
            PrecioEncontrado("x", ParFechas(date(2027, 1, 1)), 0, "LATAM", datetime(2026, 1, 1))

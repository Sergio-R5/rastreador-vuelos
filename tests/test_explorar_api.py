"""Tests de las funciones puras de scripts/explorar_api.py (sin red)."""

import importlib.util
from datetime import date
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "scripts" / "explorar_api.py"
spec = importlib.util.spec_from_file_location("explorar_api", RUTA)
explorar_api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(explorar_api)


def test_proximo_viernes():
    assert explorar_api.proximo_viernes(date(2027, 2, 1)) == date(2027, 2, 5)  # lunes
    assert explorar_api.proximo_viernes(date(2027, 2, 5)) == date(2027, 2, 5)  # viernes
    assert explorar_api.proximo_viernes(date(2027, 2, 7)) == date(2027, 2, 12)  # domingo


def test_limpiar_quita_la_key_en_cualquier_nivel():
    datos = {"a": "url?api_key=SECRETA", "b": [{"c": "SECRETA"}], "d": 5}
    limpio = explorar_api.limpiar(datos, "SECRETA")
    assert "SECRETA" not in str(limpio)
    assert limpio["d"] == 5


def test_resumir_respuesta_sintetica():
    # Estructura mínima según la documentación de SerpApi (no es una respuesta real).
    datos = {
        "search_parameters": {"currency": "CLP"},
        "best_flights": [
            {"price": 120000, "flights": [{"airline": "Sky Airline"}]},
        ],
        "other_flights": [
            {"price": 98000, "flights": [{"airline": "JetSMART"}, {"airline": "JetSMART"}]},
        ],
        "price_insights": {
            "lowest_price": 98000,
            "price_level": "low",
            "typical_price_range": [100000, 140000],
            "price_history": [[1, 110000], [2, 105000]],
        },
    }
    r = explorar_api.resumir(datos)
    assert r["moneda"] == "CLP"
    assert r["precio_mas_barato"] == 98000
    assert r["escalas_mas_barata"] == 1
    assert r["aerolineas"] == ["JetSMART", "Sky Airline"]
    assert r["typical_price_range"] == [100000, 140000]
    assert r["puntos_price_history"] == 2


def test_resumir_sin_vuelos():
    r = explorar_api.resumir({"error": "Google Flights hasn't returned any results"})
    assert r["precio_mas_barato"] is None
    assert r["hay_price_insights"] is False
    assert r["error"]

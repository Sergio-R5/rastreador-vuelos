"""Exploración de la API de SerpApi para la issue #3.

Hace UNA búsqueda real por ruta de rutas.yaml (opcionalmente una más para probar
varios aeropuertos), guarda las respuestas en tests/fixtures/ sin la API key y
muestra un resumen listo para pegar como comentario en la issue.

Uso:
    export SERPAPI_KEY=tu_key            # Windows PowerShell: $env:SERPAPI_KEY="tu_key"
    python scripts/explorar_api.py                   # 2 búsquedas (Arica y Rio)
    python scripts/explorar_api.py --multiaeropuerto # +1 búsqueda con GIG,SDU
    python scripts/explorar_api.py --dias 60         # fechas a ~60 días
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import requests
import yaml

URL = "https://serpapi.com/search.json"
RAIZ = Path(__file__).resolve().parent.parent
FIXTURES = RAIZ / "tests" / "fixtures"
REDACTADO = "<REDACTADO>"


def proximo_viernes(desde: date) -> date:
    """Primer viernes en o después de `desde`."""
    return desde + timedelta(days=(4 - desde.weekday()) % 7)


def limpiar(obj: Any, secreto: str) -> Any:
    """Copia de `obj` donde cualquier texto que contenga `secreto` queda redactado."""
    if isinstance(obj, dict):
        return {k: limpiar(v, secreto) for k, v in obj.items()}
    if isinstance(obj, list):
        return [limpiar(v, secreto) for v in obj]
    if isinstance(obj, str) and secreto and secreto in obj:
        return obj.replace(secreto, REDACTADO)
    return obj


def resumir(datos: dict[str, Any]) -> dict[str, Any]:
    """Extrae lo que la issue #3 necesita saber de una respuesta de google_flights."""
    opciones = datos.get("best_flights", []) + datos.get("other_flights", [])
    con_precio = [o for o in opciones if isinstance(o.get("price"), int | float)]
    mas_barata = min(con_precio, key=lambda o: o["price"], default=None)
    insights = datos.get("price_insights") or {}
    aerolineas = sorted(
        {tramo.get("airline", "?") for o in opciones for tramo in o.get("flights", [])}
    )
    return {
        "error": datos.get("error"),
        "moneda": (datos.get("search_parameters") or {}).get("currency"),
        "opciones": len(opciones),
        "precio_mas_barato": mas_barata["price"] if mas_barata else None,
        "escalas_mas_barata": len(mas_barata.get("flights", [])) - 1 if mas_barata else None,
        "aerolineas": aerolineas,
        "hay_price_insights": bool(insights),
        "lowest_price": insights.get("lowest_price"),
        "price_level": insights.get("price_level"),
        "typical_price_range": insights.get("typical_price_range"),
        "puntos_price_history": len(insights.get("price_history") or []),
        "requiere_departure_token": bool(mas_barata and mas_barata.get("departure_token")),
    }


def buscar(params: dict[str, str], key: str) -> dict[str, Any]:
    try:
        respuesta = requests.get(URL, params={**params, "api_key": key}, timeout=90)
    except requests.RequestException as error:
        raise SystemExit(f"Error de red: {str(error).replace(key, REDACTADO)}") from None
    if respuesta.status_code in (401, 403):
        raise SystemExit("SerpApi rechazó la key (401/403). Revisa SERPAPI_KEY.")
    if respuesta.status_code == 429:
        raise SystemExit("SerpApi: límite de búsquedas alcanzado (429).")
    respuesta.raise_for_status()
    return respuesta.json()


def guardar(nombre: str, datos: dict[str, Any], key: str) -> Path:
    FIXTURES.mkdir(parents=True, exist_ok=True)
    texto = json.dumps(limpiar(datos, key), ensure_ascii=False, indent=2)
    if key in texto:  # defensa extra: nunca escribir la key a disco
        raise SystemExit("La API key seguía en la respuesta; no se guardó nada.")
    destino = FIXTURES / f"serpapi_{nombre}.json"
    destino.write_text(texto + "\n", encoding="utf-8")
    return destino


def main() -> int:
    parser = argparse.ArgumentParser(description="Exploración de SerpApi (issue #3)")
    parser.add_argument("--dias", type=int, default=45, help="días hacia adelante (def. 45)")
    parser.add_argument("--multiaeropuerto", action="store_true", help="probar GIG,SDU (+1)")
    parser.add_argument("--si", action="store_true", help="no pedir confirmación")
    args = parser.parse_args()

    key = os.environ.get("SERPAPI_KEY", "").strip()
    if not key:
        print("Falta la variable de entorno SERPAPI_KEY.")
        return 1

    config = yaml.safe_load((RAIZ / "rutas.yaml").read_text(encoding="utf-8"))
    busqueda = config.get("busqueda", {})
    duracion = int(config.get("fechas", {}).get("duracion_dias", 9))
    ida = proximo_viernes(date.today() + timedelta(days=args.dias))
    vuelta = ida + timedelta(days=duracion)

    consultas: list[tuple[str, dict[str, str]]] = []
    for ruta in config["rutas"]:
        params = {
            "engine": "google_flights",
            "departure_id": ruta["origen"],
            "arrival_id": ruta["destino"],
            "outbound_date": ida.isoformat(),
            "currency": busqueda.get("currency", "CLP"),
            "gl": busqueda.get("gl", "cl"),
            "hl": busqueda.get("hl", "es"),
        }
        if ruta.get("tipo_viaje", "ida_vuelta") == "ida_vuelta":
            params |= {"type": "1", "return_date": vuelta.isoformat()}
        else:
            params["type"] = "2"
        consultas.append((ruta["id"], params))
    if args.multiaeropuerto:
        rio = next((p for n, p in consultas if n == "scl-rio"), None)
        if rio:
            consultas.append(("scl-rio-multi", {**rio, "arrival_id": "GIG,SDU"}))

    print(f"Fechas: ida {ida} (viernes) / vuelta {vuelta}")
    print(f"Se harán {len(consultas)} búsquedas reales en SerpApi.")
    if not args.si and input("¿Continuar? [s/N] ").strip().lower() != "s":
        print("Cancelado.")
        return 0

    filas = []
    for nombre, params in consultas:
        print(f"→ {nombre}: {params['departure_id']} → {params['arrival_id']}")
        datos = buscar(params, key)
        ruta_fixture = guardar(nombre, datos, key)
        filas.append((nombre, params["arrival_id"], resumir(datos), ruta_fixture))

    print("\n--- Pega esto como comentario en la issue #3 ---\n")
    print(f"Exploración con fechas {ida} → {vuelta}. Búsquedas usadas: {len(consultas)}.\n")
    print("| Consulta | Destino | Moneda | Más barato | Escalas | Aerolíneas | Rango típico |")
    print("|---|---|---|---|---|---|---|")
    for nombre, destino, r, _ in filas:
        precio = f"${r['precio_mas_barato']:,}".replace(",", ".") if r["precio_mas_barato"] else "—"
        print(
            f"| {nombre} | {destino} | {r['moneda']} | {precio} | {r['escalas_mas_barata']} "
            f"| {', '.join(r['aerolineas']) or '—'} | {r['typical_price_range'] or '—'} |"
        )
    print("\nDetalle por consulta:")
    for nombre, _, r, ruta_fixture in filas:
        print(f"- **{nombre}** (`{ruta_fixture.relative_to(RAIZ)}`): {json.dumps(r)}")
    print(
        "\nPendiente revisar a mano: ¿la tarifa más barata incluye maleta? "
        "(mirar `extensions` de los tramos en el fixture)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

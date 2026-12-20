"""Punto de entrada: `python -m tracker`.

Flujo esperado cuando el backlog esté completo:
  1. Cargar rutas.yaml                    (issue: Cargar y validar rutas.yaml)
  2. Calcular pares de fechas             (issue: Cálculo de fechas móviles)
  3. Revisar presupuesto de búsquedas     (issue: Control de presupuesto mensual)
  4. Consultar precios con un provider    (issues: PriceProvider / SerpApiProvider)
  5. Guardar resultados                   (issue: Guardar resultados en CSV)
  6. Evaluar y enviar alertas             (issues: Lógica de alertas / Telegram)
"""


def main() -> int:
    print("Rastreador de vuelos: estructura lista, lógica pendiente. Revisa las issues.")
    return 0

---
title: Implementar SerpApiProvider
labels: feature, hazlo-tu
milestone: M2 - Datos reales
---
### Criterios de aceptación
- [ ] `providers/serpapi.py` implementa `PriceProvider`
- [ ] Lee la key desde la variable de entorno `SERPAPI_KEY`; si falta, error claro al iniciar
- [ ] Usa `currency`, `gl` y `hl` de `rutas.yaml`
- [ ] Extrae el precio más barato y `typical_price_range` si viene
- [ ] Devuelve `None` (no excepción) si no hay vuelos para esas fechas
- [ ] Tests **sin red**: mockear `requests` y usar los JSON de `tests/fixtures/`
- [ ] Un test que verifique que la API key nunca aparece en logs ni excepciones

---
title: Exploración: validar la API de SerpApi con rutas reales
labels: exploracion, hazlo-tu
milestone: M1 - Base local
---
**Objetivo:** confirmar que SerpApi (engine `google_flights`) entrega datos útiles para nuestras rutas **antes** de escribir código del tracker.

### Rutas a probar
- SCL → ARI (nacional)
- SCL → GIG (Rio de Janeiro)

### Parámetros
- `engine=google_flights`
- `departure_id=SCL`, `arrival_id=<ARI|GIG>`
- `type=1` (ida y vuelta), `outbound_date`, `return_date` (YYYY-MM-DD)
- `currency=CLP`, `gl=cl`, `hl=es`

Ejemplo con curl (la key va en variable de entorno, nunca en el comando guardado):
```bash
curl -s "https://serpapi.com/search.json?engine=google_flights&departure_id=SCL&arrival_id=ARI&outbound_date=2027-03-05&return_date=2027-03-14&currency=CLP&gl=cl&hl=es&api_key=$SERPAPI_KEY" > scl-ari.json
```

### Preguntas a responder (en un comentario de esta issue)
- [ ] ¿Devuelve precios en CLP correctamente?
- [ ] ¿Viene `price_insights` (`lowest_price`, `typical_price_range`, `price_history`) para ambas rutas, incluida la nacional?
- [ ] ¿El precio de ida y vuelta viene completo en la primera respuesta, o hace falta el `departure_token`?
- [ ] ¿Acepta `arrival_id=GIG,SDU`? ¿Cuenta como 1 búsqueda?
- [ ] ¿Qué aerolíneas aparecen? ¿La tarifa más barata incluye maleta?
- [ ] Precio típico observado en cada ruta: ¿los umbrales de `rutas.yaml` (130.000 Arica / 260.000 Rio, ida y vuelta) son razonables?
- [ ] ¿Cuántas búsquedas gasté?

### Criterios de aceptación
- [ ] 1 respuesta JSON real por ruta en `tests/fixtures/` (revisar que **no** contenga la API key)
- [ ] Comentario con las respuestas a las preguntas
- [ ] Umbrales de `rutas.yaml` ajustados si los datos lo indican

**Límite:** máximo 8 búsquedas.

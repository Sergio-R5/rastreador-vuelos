---
title: Lógica de alertas: umbral fijo y rango típico
labels: feature, hazlo-tu
milestone: M3 - Automatización
---
Una alerta salta si se cumple **cualquiera** de estas condiciones:
1. `precio_clp < umbral_efectivo(ruta)`
2. `precio_clp` está `bajo_rango_tipico_pct`% bajo el mínimo de `typical_price_range` (si viene)

### Criterios de aceptación
- [ ] Función pura `evaluar(precio, ruta) -> Alerta | None` (sin red, sin archivos)
- [ ] `Alerta` incluye el motivo ("bajo tu umbral" o "15% bajo lo típico")
- [ ] Tests con tablas de casos (`pytest.mark.parametrize`)

**Ojo:** el umbral de Arica (130.000) está cerca del techo de su rango normal, así que va a saltar seguido. Por eso existe la issue "Evitar alertas repetidas".

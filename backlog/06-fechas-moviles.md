---
title: Cálculo de fechas móviles
labels: feature, hazlo-tu
milestone: M1 - Base local
---
**Regla:** para cada N en `fechas.dias_adelante`, la ida es el **primer viernes** en o después de `hoy + N días`, y la vuelta es `ida + duracion_dias`.

También soportar `modo: fijo` con la lista `pares`.

### Criterios de aceptación
- [ ] Función `calcular_pares(config, hoy: date) -> list[ParFechas]`
- [ ] `hoy` se recibe como parámetro (no usar `date.today()` dentro) para poder testear
- [ ] Tests:
  - hoy es lunes, hoy es viernes, hoy es domingo
  - cambio de mes y de año (ej. hoy = 2026-12-20, N = 45)
  - modo fijo devuelve exactamente los pares configurados
  - modo fijo ignora pares cuya ida ya pasó

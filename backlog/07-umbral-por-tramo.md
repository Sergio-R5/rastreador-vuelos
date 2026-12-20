---
title: Umbral por tramo con duplicación automática para ida y vuelta
labels: feature, copilot
milestone: M1 - Base local
---
**Contexto:** los umbrales se definen por tramo en `rutas.yaml` (`precio_maximo_tramo_clp`). En búsquedas ida y vuelta, el umbral efectivo es el doble.

Configuración actual:
- Arica: 65.000 por tramo → avisa bajo **130.000** ida y vuelta
- Rio: 130.000 por tramo → avisa bajo **260.000** ida y vuelta

### Criterios de aceptación
- [ ] Función `umbral_efectivo(ruta) -> int`
- [ ] `ida_vuelta` duplica, `solo_ida` no
- [ ] Tests para ambos casos y para un `tipo_viaje` inválido
- [ ] El texto de alerta puede usar el umbral ("bajo $260.000 ida y vuelta")

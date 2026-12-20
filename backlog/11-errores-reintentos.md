---
title: Manejo de errores y reintentos en llamadas a la API
labels: feature, copilot
milestone: M2 - Datos reales
---
### Criterios de aceptación
- [ ] Timeout explícito en cada request (ej. 30 s)
- [ ] Reintentar hasta 2 veces con espera creciente ante errores de red o HTTP 5xx
- [ ] No reintentar ante 401/403 (key inválida) ni 429 (límite alcanzado): fallar con mensaje claro
- [ ] Si una ruta falla, las demás siguen corriendo
- [ ] Tests con respuestas simuladas para cada caso

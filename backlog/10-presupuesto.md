---
title: Control de presupuesto mensual de búsquedas
labels: feature, hazlo-tu
milestone: M2 - Datos reales
---
**Contexto:** el plan gratis de SerpApi tiene 250 búsquedas al mes. Si el cron las agota, no quedan para probar.

### Criterios de aceptación
- [ ] Contador de búsquedas del mes actual (persistido en `data/`, se reinicia cada mes)
- [ ] Antes de buscar: si `usadas + necesarias > presupuesto_mensual - reserva_pruebas`, no buscar y registrar un aviso
- [ ] Solo cuentan las búsquedas que SerpApi cobra (las fallidas no)
- [ ] Tests: mes nuevo reinicia, límite alcanzado bloquea, justo en el límite

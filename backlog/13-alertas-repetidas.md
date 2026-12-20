---
title: Evitar alertas repetidas
labels: feature, hazlo-tu
milestone: M3 - Automatización
---
**Problema:** si el precio se mantiene bajo el umbral varios días, llegaría la misma alerta cada día.

### Criterios de aceptación
- [ ] Guardar la última alerta enviada por `ruta_id + ida + vuelta`
- [ ] Solo alertar si el precio es **menor** que el último alertado, o si pasaron 7 días desde la última alerta
- [ ] Test con la secuencia 120k → 118k → 125k → 110k: alerta en 120k, 118k y 110k; **no** en 125k

---
title: Guardar resultados en CSV sin duplicados
labels: feature, hazlo-tu
milestone: M1 - Base local
---
### Criterios de aceptación
- [ ] `storage.py` que agrega filas a `data/precios.csv`
- [ ] Columnas: `consultado_en, ruta_id, ida, vuelta, precio_clp, aerolinea, tipico_min, tipico_max`
- [ ] Crea el archivo con encabezado si no existe
- [ ] No agrega una fila si ya existe la misma `ruta_id + ida + vuelta` para el mismo día
- [ ] Función para leer el historial de una ruta (la van a usar las alertas y el gráfico)
- [ ] Tests con `tmp_path`

**Decisión a documentar en el PR:** ¿CSV o SQLite? CSV se ve bien en los diffs de GitHub; SQLite es más cómodo para consultar.

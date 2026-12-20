---
title: Modelo de datos: Ruta, ParFechas y PrecioEncontrado
labels: feature, hazlo-tu
milestone: M1 - Base local
---
**Contexto:** todo el resto del código depende de estas estructuras. Definirlas primero evita pasar diccionarios sueltos por todos lados.

### Criterios de aceptación
- [ ] `src/tracker/models.py` con dataclasses (o pydantic, a elección) para:
  - `Ruta`: id, origen, destino, tipo_viaje, umbral por tramo, porcentaje bajo rango típico
  - `ParFechas`: ida, vuelta (`datetime.date`; vuelta opcional para solo ida)
  - `PrecioEncontrado`: ruta_id, fechas, precio_clp, aerolínea, consultado_en, rango_tipico (opcional)
- [ ] Usar el JSON de `tests/fixtures/` (issue de exploración) para decidir qué campos guardar
- [ ] Tests básicos de construcción

**Depende de:** Exploración de la API.

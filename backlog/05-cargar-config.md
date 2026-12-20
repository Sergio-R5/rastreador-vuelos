---
title: Cargar y validar rutas.yaml
labels: feature, hazlo-tu
milestone: M1 - Base local
---
### Criterios de aceptación
- [ ] `config.py` con una función `cargar_config(path) -> Config`
- [ ] Convierte cada ruta en el modelo `Ruta`
- [ ] Errores claros si falta un campo, si `tipo_viaje` no es `ida_vuelta`/`solo_ida`, o si un umbral no es número positivo
  - Ejemplo: `Ruta 'scl-ari': falta 'alerta.precio_maximo_tramo_clp'`
- [ ] Tests con YAML válido y al menos 3 casos inválidos (usar `tmp_path` de pytest)

---
title: Interfaz PriceProvider + FakeProvider
labels: feature, hazlo-tu
milestone: M1 - Base local
---
**Contexto:** el tracker no debe saber de dónde vienen los precios. Si SerpApi cambia o se cae, se cambia el provider y nada más.

### Criterios de aceptación
- [ ] `providers/base.py`: clase abstracta o `Protocol` `PriceProvider` con un método tipo `buscar(ruta, fechas) -> PrecioEncontrado | None`
- [ ] `providers/fake.py`: `FakeProvider` que devuelve precios realistas sin red
  - Acepta una semilla para que los tests sean deterministas
  - Puede leer los JSON de `tests/fixtures/` para imitar respuestas reales
- [ ] Tests que usen solo `FakeProvider`

**Por qué importa:** con esto todo el desarrollo y el CI funcionan sin gastar búsquedas reales.

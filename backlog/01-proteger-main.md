---
title: Proteger la rama main y exigir PR con CI verde
labels: infra, hazlo-tu
milestone: M1 - Base local
---
**Hacer esto primero**, antes de empezar a programar.

### Criterios de aceptación
- [ ] `Settings > Branches` (o `Rules > Rulesets`): regla para `main`
  - Exigir pull request antes de hacer merge
  - Exigir que el check `CI / test` pase
  - Bloquear force push
- [ ] Probar: un `git push` directo a `main` debe ser rechazado
- [ ] Activar Copilot code review en los PRs si tu plan lo incluye

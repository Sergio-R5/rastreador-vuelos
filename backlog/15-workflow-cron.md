---
title: Workflow programado que ejecuta el tracker y guarda los datos
labels: infra, hazlo-tu
milestone: M3 - Automatización
---
### Criterios de aceptación
- [ ] `.github/workflows/revisar-precios.yml` con:
  - `schedule` una vez al día (cron en UTC: para ~9:00 en Chile usar `0 12 * * *`)
  - `workflow_dispatch` para correrlo a mano
- [ ] Usa los secrets `SERPAPI_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
- [ ] Si hay cambios en `data/`, hace commit y push (`permissions: contents: write`)
- [ ] No hace commit si no hubo cambios
- [ ] Probar primero solo con `workflow_dispatch` y `FakeProvider`

**A tener en cuenta:** los cron de Actions pueden atrasarse en horas de carga, y GitHub desactiva los workflows programados en repos públicos después de ~60 días sin actividad (avisa por correo antes).

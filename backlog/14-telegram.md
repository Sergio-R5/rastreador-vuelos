---
title: Notificaciones por Telegram
labels: feature, copilot
milestone: M3 - Automatización
---
### Pasos previos (manuales)
1. Crear un bot con @BotFather y guardar el token
2. Escribirle al bot y obtener tu `chat_id`
3. Guardar ambos en `.env` (local) y en GitHub Secrets (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`)

### Criterios de aceptación
- [ ] `alerts.py` con `enviar_telegram(alerta)` usando la API HTTP de Telegram
- [ ] Mensaje legible, ejemplo:
  ```
  ✈️ SCL → ARI  $118.000 ida y vuelta
  Vie 5 feb → Dom 14 feb · Sky
  Motivo: bajo tu umbral de $130.000
  ```
- [ ] Modo `--dry-run` que imprime el mensaje en vez de enviarlo
- [ ] Tests mockeando la llamada HTTP

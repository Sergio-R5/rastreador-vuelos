# ✈️ Rastreador de vuelos

Vigila a diario el precio de vuelos desde Santiago y avisa por Telegram cuando bajan de un umbral o de su rango típico.

| Ruta | Tipo | Avisa bajo |
|---|---|---|
| SCL → ARI (Arica) | ida y vuelta | $130.000 |
| SCL → GIG (Rio de Janeiro) | ida y vuelta | $260.000 |

Los precios vienen de Google Flights a través de [SerpApi](https://serpapi.com) (plan gratis: 250 búsquedas/mes). El tracker usa ~120 al mes.

> **Estado:** estructura inicial. La lógica se construye issue por issue: revisa la pestaña *Issues* y los *Milestones*.

## Cómo está organizado

```
.github/
  workflows/ci.yml        # lint + tests en cada PR
  dependabot.yml          # actualiza dependencias cada semana
  ISSUE_TEMPLATE/         # plantillas de issue
  pull_request_template.md
backlog/                  # las issues en markdown (fuente para crearlas en GitHub)
scripts/crear_issues.py   # crea labels, milestones e issues con gh
src/tracker/              # el código
tests/                    # tests y fixtures (JSON reales de la API)
data/                     # precios guardados por el workflow diario
rutas.yaml                # qué rutas vigilar y con qué umbrales
```

## Primeros pasos

Requisitos: Python 3.11+, Git y [GitHub CLI](https://cli.github.com).

```bash
# 1. Entrar a la carpeta e inicializar git
cd rastreador-vuelos
git init -b main
git add .
git commit -m "Estructura inicial del proyecto"

# 2. Conectar gh con tu cuenta (una sola vez)
gh auth login

# 3. Crear el repo en GitHub y subir el código
gh repo create rastreador-vuelos --public --source=. --push

# 4. Crear labels, milestones y las 17 issues
python scripts/crear_issues.py --dry-run   # primero ver qué va a hacer
python scripts/crear_issues.py
```

Para trabajar en local:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
ruff check .
python -m tracker
```

## Flujo de trabajo

1. Toma una issue del milestone actual (empieza por la **#1: proteger main**).
2. Crea una rama: `git switch -c 5-cargar-config`
3. Programa, con tests.
4. Abre un PR con `Closes #5` en la descripción.
5. Espera el CI en verde, revisa y haz merge.

Labels clave:
- `hazlo-tu`: lógica central, escríbela tú para aprender.
- `copilot`: buenas para asignarle la issue a Copilot y revisar su PR con criterio.

## Secretos

Copia `.env.example` como `.env` para trabajar en local. En GitHub van en *Settings → Secrets and variables → Actions*:
`SERPAPI_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`. Nunca los subas al repo.

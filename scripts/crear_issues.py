"""Crea labels, milestones e issues en GitHub a partir de la carpeta backlog/.

Requisitos: GitHub CLI (`gh`) instalado y autenticado (`gh auth login`).

Uso:
    python scripts/crear_issues.py                 # usa el repo de la carpeta actual
    python scripts/crear_issues.py --repo usuario/rastreador-vuelos
    python scripts/crear_issues.py --dry-run       # muestra qué haría, sin tocar GitHub

Es idempotente: si una issue con el mismo título ya existe, la salta.
Los números en GitHub pueden no coincidir con los archivos si Dependabot ya abrió PRs.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BACKLOG = RAIZ / "backlog"

LABELS = {
    "feature": ("1D76DB", "Funcionalidad nueva"),
    "bug": ("D73A4A", "Algo no funciona"),
    "docs": ("0075CA", "Documentación"),
    "infra": ("5319E7", "CI, workflows, configuración de GitHub"),
    "exploracion": ("FBCA04", "Investigar antes de programar"),
    "dependencias": ("0366D6", "Actualizaciones de Dependabot"),
    "hazlo-tu": ("0E8A16", "Lógica central: hazla tú para aprender"),
    "copilot": ("8250DF", "Buena candidata para asignar a Copilot"),
}

MILESTONES = {
    "M1 - Base local": "Todo funciona en local con FakeProvider y CI verde",
    "M2 - Datos reales": "Precios reales desde SerpApi sin pasarse del presupuesto",
    "M3 - Automatización": "Corre solo cada día y avisa por Telegram",
    "M4 - Visible": "Gráfico público y README presentable",
}


@dataclass
class Issue:
    archivo: str
    titulo: str
    labels: list[str]
    milestone: str
    cuerpo: str


def parsear(path: Path) -> Issue:
    texto = path.read_text(encoding="utf-8")
    if not texto.startswith("---"):
        raise ValueError(f"{path.name}: falta el encabezado '---'")
    _, cabecera, cuerpo = texto.split("---", 2)
    datos: dict[str, str] = {}
    for linea in cabecera.strip().splitlines():
        clave, _, valor = linea.partition(":")
        datos[clave.strip()] = valor.strip()
    for campo in ("title", "labels", "milestone"):
        if not datos.get(campo):
            raise ValueError(f"{path.name}: falta '{campo}'")
    labels = [x.strip() for x in datos["labels"].split(",") if x.strip()]
    desconocidos = [x for x in labels if x not in LABELS]
    if desconocidos:
        raise ValueError(f"{path.name}: labels desconocidos {desconocidos}")
    if datos["milestone"] not in MILESTONES:
        raise ValueError(f"{path.name}: milestone desconocido '{datos['milestone']}'")
    return Issue(path.name, datos["title"], labels, datos["milestone"], cuerpo.strip() + "\n")


def gh(*args: str, entrada: str | None = None) -> str:
    resultado = subprocess.run(
        ["gh", *args], input=entrada, capture_output=True, text=True, encoding="utf-8"
    )
    if resultado.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:3])}... falló:\n{resultado.stderr}")
    return resultado.stdout or ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", help="usuario/repo (por defecto, el de la carpeta actual)")
    parser.add_argument("--dry-run", action="store_true", help="no crea nada, solo muestra")
    args = parser.parse_args()

    issues = [parsear(p) for p in sorted(BACKLOG.glob("*.md"))]
    print(f"{len(issues)} issues encontradas en backlog/\n")

    if args.dry_run:
        for i in issues:
            print(f"[{i.archivo}] {i.titulo}")
            print(f"    labels: {', '.join(i.labels)} | milestone: {i.milestone}")
        return 0

    if not shutil.which("gh"):
        print("No encontré 'gh'. Instálalo desde https://cli.github.com y corre 'gh auth login'.")
        return 1

    repo = args.repo or json.loads(gh("api", "repos/{owner}/{repo}"))["full_name"]
    print(f"Repositorio: {repo}\n")

    print("Labels:")
    for nombre, (color, descripcion) in LABELS.items():
        gh(
            "label",
            "create",
            nombre,
            "--repo",
            repo,
            "--color",
            color,
            "--description",
            descripcion,
            "--force",
        )
        print(f"  ✓ {nombre}")

    print("\nMilestones:")
    existentes = {
        m["title"] for m in json.loads(gh("api", f"repos/{repo}/milestones?state=all&per_page=100"))
    }
    for titulo, descripcion in MILESTONES.items():
        if titulo in existentes:
            print(f"  = {titulo} (ya existía)")
            continue
        gh(
            "api",
            f"repos/{repo}/milestones",
            "-f",
            f"title={titulo}",
            "-f",
            f"description={descripcion}",
        )
        print(f"  ✓ {titulo}")

    # Se usa solo la API REST (gh api), no `gh issue`, para que funcione también
    # en entornos donde GraphQL no está disponible.
    numero_milestone = {
        m["title"]: m["number"]
        for m in json.loads(gh("api", f"repos/{repo}/milestones?state=all&per_page=100"))
    }

    print("\nIssues:")
    ya_creadas = {
        x["title"]
        for x in map(
            json.loads,
            gh(
                "api",
                "--paginate",
                f"repos/{repo}/issues?state=all&per_page=100",
                "--jq",
                ".[] | @json",
            ).splitlines(),
        )
    }
    for i in issues:
        if i.titulo in ya_creadas:
            print(f"  = {i.titulo} (ya existía)")
            continue
        datos = {
            "title": i.titulo,
            "body": i.cuerpo,
            "labels": i.labels,
            "milestone": numero_milestone[i.milestone],
        }
        creada = json.loads(
            gh(
                "api",
                f"repos/{repo}/issues",
                "--method",
                "POST",
                "--input",
                "-",
                entrada=json.dumps(datos),
            )
        )
        print(f"  ✓ #{creada['number']}  {i.titulo}")

    print(
        "\nListo. Revisa las issues en GitHub y crea un Project (tablero) "
        "si quieres verlas en columnas."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

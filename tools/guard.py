"""Un hook PreToolUse de Claude Code. El agente que programa tiene los mismos límites que el circuito que construye.

Claude Code manda la llamada en JSON por la entrada. Salir con 2 la rechaza antes de que corra, y el motivo vuelve al
modelo. Salir con 0 la deja pasar. Rechaza editar a mano
  - los datos del grupo, que salen del generador (circuito/demo.py);
  - las páginas y los hechos de docs/, que monta build.py;
  - estas reglas, este guarda y su configuración.
Es un cinturón de seguridad, no una frontera. Un script puede saltárselo. Lo que para un mal cambio es CI y la revisión.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROTEGIDOS = ("datos/grupo.json", "docs/index.html", "docs/equipo.html", "docs/programa.html", "docs/hechos.json",
              "docs/asistente.md", "CLAUDE.md", "tools/guard.py", ".claude/settings.json")
ESCRIBE = re.compile(r"(^|\s|;|&)(rm|mv|cp|tee|truncate|touch|sed\s+-i|perl\s+-pi)\b|>>?|git\s+(checkout|restore)\s+--?\s")
AVISO = "no lo cambia a mano un agente que programa (CLAUDE.md). Cambia el generador o build.py, o proponlo en el PR."


def _relativa(ruta: str) -> str:
    p = Path(ruta.replace("\\", "/"))
    try:
        return p.resolve().relative_to(RAIZ).as_posix() if p.is_absolute() else p.as_posix()
    except ValueError:
        return p.as_posix()


def _protegido(ruta: str) -> str | None:
    rel = _relativa(ruta)
    return next((x for x in PROTEGIDOS if rel == x), None)


def check(llamada: dict) -> str | None:
    """El motivo para rechazar esta llamada, o None para dejarla correr."""
    herramienta, entrada = llamada.get("tool_name", ""), llamada.get("tool_input") or {}
    if herramienta == "Bash":
        orden = entrada.get("command", "")
        if ESCRIBE.search(orden):
            tocado = next((h for h in map(_protegido, re.findall(r"[\w./~-]+", orden)) if h), None)
            if tocado:
                return f"Rechazado: {tocado} {AVISO}"
        return None
    if herramienta in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        tocado = _protegido(entrada.get("file_path") or entrada.get("notebook_path") or "")
        if tocado:
            return f"Rechazado: {tocado} {AVISO}"
    return None


def main() -> int:
    try:
        llamada = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    motivo = check(llamada)
    if motivo:
        print(motivo, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

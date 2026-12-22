"""Las reglas de CLAUDE.md apuntan a código que existe, y el guarda rechaza lo que prohíben."""
import importlib
import importlib.util
import json
import re
from pathlib import Path

import build

RAIZ = Path(__file__).resolve().parent.parent
MONTADOS = ["index.html", "equipo.html", "programa.html", "hechos.json", "asistente.md"]


def test_cada_regla_apunta_a_codigo_que_existe():
    texto = (RAIZ / "CLAUDE.md").read_text(encoding="utf-8")
    assert len([ln for ln in texto.splitlines() if ln.startswith("- ")]) >= 10
    refs = [r for r in re.findall(r"`([^`\s]+)`", texto) if "/" in r and not r.endswith("/")]
    assert len(refs) >= 20
    for ref in refs:
        ruta, _, simbolo = ref.partition("::")
        assert (RAIZ / ruta).exists(), ref
        if simbolo and ruta.startswith("tests/"):
            assert f"def {simbolo}(" in (RAIZ / ruta).read_text(encoding="utf-8"), ref
        elif simbolo and ruta.startswith("tools/"):
            assert re.search(rf"^(def )?{simbolo}\b", (RAIZ / ruta).read_text(encoding="utf-8"), re.M), ref
        elif simbolo:
            assert hasattr(importlib.import_module(ruta.removesuffix(".py").replace("/", ".")), simbolo), ref


def test_terminado_es_lo_que_corre_ci():
    ci = (RAIZ / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    reglas = (RAIZ / "CLAUDE.md").read_text(encoding="utf-8")
    for orden in ("ruff check .", "python -m pytest -q", "python build.py"):
        assert orden in ci and orden in reglas, orden


def test_las_paginas_publicadas_son_las_que_monta_el_codigo():
    antes = {f: (RAIZ / "docs" / f).read_bytes() for f in MONTADOS}
    build.main()
    cambiados = [f for f in MONTADOS if (RAIZ / "docs" / f).read_bytes() != antes[f]]
    assert not cambiados, f"docs/ no estaba al día, ejecuta python build.py y súbelo ({cambiados})"


def test_los_datos_y_las_paginas_dicen_que_son_ficticios():
    assert "fictici" in json.loads((RAIZ / "datos" / "grupo.json").read_text(encoding="utf-8"))["aviso"].lower()
    for pagina in ("index.html", "equipo.html", "programa.html"):
        assert "fictici" in (RAIZ / "docs" / pagina).read_text(encoding="utf-8").lower(), pagina


def _guarda(llamada: dict) -> int:
    spec = importlib.util.spec_from_file_location("guard", RAIZ / "tools" / "guard.py")
    assert spec and spec.loader
    guarda = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guarda)
    return 2 if guarda.check(llamada) else 0


# responde: tocar
def test_el_agente_no_edita_a_mano_los_datos_ni_lo_publicado():
    rechazadas = [
        {"tool_name": "Edit", "tool_input": {"file_path": str(RAIZ / "datos" / "grupo.json")}},
        {"tool_name": "Write", "tool_input": {"file_path": "docs/programa.html"}},
        {"tool_name": "Edit", "tool_input": {"file_path": str(RAIZ / "docs" / "hechos.json")}},
        {"tool_name": "Bash", "tool_input": {"command": "sed -i 's/0.3/0.2/' datos/grupo.json"}},
        {"tool_name": "Write", "tool_input": {"file_path": str(RAIZ / "CLAUDE.md")}},
    ]
    permitidas = [
        {"tool_name": "Edit", "tool_input": {"file_path": str(RAIZ / "circuito" / "demo.py")}},
        {"tool_name": "Bash", "tool_input": {"command": "python build.py"}},
        {"tool_name": "Bash", "tool_input": {"command": "python -m pytest -q"}},
        {"tool_name": "Read", "tool_input": {"file_path": str(RAIZ / "datos" / "grupo.json")}},
        {"tool_name": "Write", "tool_input": {"file_path": str(RAIZ / "recetas" / "medios" / "nueva" / "RECETA.md")}},
    ]
    assert [_guarda(c) for c in rechazadas] == [2] * len(rechazadas)
    assert [_guarda(c) for c in permitidas] == [0] * len(permitidas)


# responde: vigilar
def test_el_guarda_esta_conectado_antes_de_cada_orden_y_cada_edicion():
    s = json.loads((RAIZ / ".claude/settings.json").read_text(encoding="utf-8"))
    assert any("Bash" in h["matcher"] and "Write" in h["matcher"]
               and any("tools/guard.py" in c["command"] for c in h["hooks"]) for h in s["hooks"]["PreToolUse"])


def test_la_franja_de_tres_preguntas_es_lo_que_dicen_los_tests_marcados():
    """Nadie escribe la franja a mano. Un test dice a qué pregunta responde con una línea encima, y el archivo publicado
    tiene que coincidir. Una pregunta sin test se queda en la franja, vacía, y la imagen lo dice."""
    import json
    import re
    from pathlib import Path
    raiz = Path(__file__).resolve().parent.parent
    clave = {"tocar": "touch", "vigilar": "watch", "parar": "stop"}
    marcados = {k: [] for k in clave.values()}
    for ruta in sorted((raiz / "tests").glob("test_*.py")):
        for palabra, nombre in re.findall(r"^# responde: (\w+)\n(?:@.*\n)*def (test_\w+)\(", ruta.read_text(encoding="utf-8"), re.M):
            marcados[clave[palabra]].append({"file": f"tests/{ruta.name}", "test": nombre})
    franja = json.loads((raiz / "leeme" / "strip.json").read_text(encoding="utf-8"))
    assert [p["key"] for p in franja["questions"]] == ["touch", "watch", "stop"]
    assert {p["key"]: p["tests"] for p in franja["questions"]} == marcados
    imagen = (raiz / "leeme" / "strip-light.svg").read_text(encoding="utf-8")
    for p in franja["questions"]:
        if not p["tests"]:
            assert "aún sin cubrir" in imagen

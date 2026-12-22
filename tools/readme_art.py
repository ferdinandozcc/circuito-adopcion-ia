"""Draws the README's images: the scorecard, the animated flow and how to adapt it.

  python tools/readme_art.py            # rewrite leeme/*.svg
  python tools/readme_art.py --check    # exit 1 if leeme/ is out of date (CI)

Every number in an image is read here from docs/hechos.json, the facts build.py computes for the pages, so an
image can't say something the pages don't. The images come in Spanish (for README.md) and in English (en-*.svg,
for README.en.md).
Text is drawn as outlines of Schibsted Grotesk (SIL Open Font Licence, tools/fonts), in a light and a dark version.
Needs fonttools and brotli (tools/requirements-art.txt).
"""
from __future__ import annotations

import sys
from functools import lru_cache
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "leeme"
FONT = ROOT / "tools" / "fonts" / "schibsted-grotesk.woff2"
W = 960

LIGHT = {"bg": "#F3F6F5", "card": "#FFFFFF", "line": "#D6DFDC", "ink": "#142326", "muted": "#55676A", "pine": "#173F44",
         "arrow": "#2C6A6F", "tint": "#E3EFED", "mark": "#E6F36B", "on_mark": "#173F44", "chip": "#FFFFFF"}
DARK = {"bg": "#10282C", "card": "#173F44", "line": "#2F5B5F", "ink": "#F3F6F5", "muted": "#A9C4C0", "pine": "#F3F6F5",
        "arrow": "#9FC0BB", "tint": "#1D4A50", "mark": "#E6F36B", "on_mark": "#173F44", "chip": "#173F44"}


@lru_cache
def _font(weight: int):
    font = instantiateVariableFont(TTFont(FONT), {"wght": weight})
    return font, font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


def width(text: str, size: float, weight: int = 400) -> float:
    _, glyphs, cmap, upm = _font(weight)
    return sum(glyphs[cmap.get(ord(c), ".notdef")].width for c in text) * size / upm


def text(x: float, y: float, s: str, size: float, fill: str, weight: int = 400, anchor: str = "start") -> str:
    """One <path> with the outlines of s. y is the baseline."""
    _, glyphs, cmap, upm = _font(weight)
    k = size / upm
    x -= {"start": 0, "middle": width(s, size, weight) / 2, "end": width(s, size, weight)}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = glyphs[cmap.get(ord(c), ".notdef")]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def wrap(s: str, size: float, weight: int, max_width: float) -> list[str]:
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and width(trial, size, weight) > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def svg(height: int, body: list[str], title: str, c: dict) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" '
            f'aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f'<rect width="{W}" height="{height}" rx="14" fill="{c["bg"]}"/>' + "".join(body) + "</svg>\n")


def scorecard(tiles: list[tuple[str, str, str]], c: dict) -> str:
    pad, gap = 24, 16
    tw = (W - 2 * pad - gap * 3) / 4
    rows = [(big, wrap(label, 15.5, 700, tw - 36), wrap(sub, 12.5, 400, tw - 36)) for big, label, sub in tiles]
    th = 92 + 20 * max(len(la) for _, la, _ in rows) + 16.5 * max(len(su) for _, _, su in rows)
    body = []
    for i, (big, labels, subs) in enumerate(rows):
        x = pad + i * (tw + gap)
        size = next(z for z in (42, 36, 31, 27, 23) if z == 23 or width(big, z, 800) <= tw - 40)
        body += [f'<rect x="{x:.1f}" y="24" width="{tw:.1f}" height="{th:.1f}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>',
                 f'<rect x="{x + 20:.1f}" y="44" width="34" height="6" rx="3" fill="{c["mark"]}"/>',
                 text(x + 20, 98, big, size, c["pine"], 800)]
        y = 122.0
        for ln in labels:
            body.append(text(x + 20, y, ln, 15.5, c["ink"], 700))
            y += 20
        for ln in subs:
            body.append(text(x + 20, y, ln, 12.5, c["muted"], 400))
            y += 16.5
    return svg(round(th + 48), body, ". ".join(f"{a} {b}, {s}" for a, b, s in tiles) + ".", c)


def flow(label: str, boxes: list[tuple[str, str]], c: dict) -> str:
    n, pad, gap, top, bh = len(boxes), 24, 30, 66, 112
    bw = (W - 2 * pad - gap * (n - 1)) / n
    lw = width(label, 14.5, 700) + 28
    body = [f'<rect x="{pad}" y="20" width="{lw:.0f}" height="30" rx="15" fill="{c["mark"]}"/>',
            text(pad + 14, 40.5, label, 14.5, c["on_mark"], 700)]
    cycle = 1.5 * n                               # seconds for the highlight to walk the boxes and rest
    for i, (name, sub) in enumerate(boxes):
        x = pad + i * (bw + gap)
        body.append(f'<rect x="{x:.1f}" y="{top}" width="{bw:.1f}" height="{bh}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>')
        on, off = i / (n + 1), (i + 1) / (n + 1)
        times = ";".join(f"{t:.3f}" for t in (0, max(on - 0.02, 0), on, off, min(off + 0.02, 1), 1))
        values = "0;0;1;1;0;0" if i else "1;1;1;1;0;0"
        body.append(f'<rect x="{x:.1f}" y="{top}" width="{bw:.1f}" height="{bh}" rx="12" fill="none" stroke="{c["mark"]}" '
                    f'stroke-width="3" opacity="0"><animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" '
                    f'keyTimes="{times}" values="{values}"/></rect>')
        names, subs = wrap(name, 17.5, 700, bw - 22), wrap(sub, 13.5, 400, bw - 18)
        y = top + (bh - (len(names) * 21 + 4 + len(subs) * 17)) / 2 + 16
        for ln in names:
            body.append(text(x + bw / 2, y, ln, 17.5, c["ink"], 700, "middle"))
            y += 21
        y += 2
        for ln in subs:
            body.append(text(x + bw / 2, y, ln, 13.5, c["muted"], 400, "middle"))
            y += 17
        if i < n - 1:
            ax, ay = x + bw + 5, top + bh / 2
            body.append(f'<path d="M{ax:.1f} {ay}h{gap - 14}" stroke="{c["arrow"]}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
                        f'<path d="M{ax + gap - 16:.1f} {ay - 5.5}l7 5.5l-7 5.5" stroke="{c["arrow"]}" stroke-width="2.2" fill="none" '
                        f'stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(top + bh + 26, body, label + ". " + ", ".join(f"{a} ({b})" for a, b in boxes) + ".", c)


def adapt(cards: list[tuple[str, str]], c: dict) -> str:
    pad, gap = 24, 16
    tw = (W - 2 * pad - gap) / 2
    body, y0, th = [], 24, 96
    for i, (name, line) in enumerate(cards):
        x, y = pad + (i % 2) * (tw + gap), y0 + (i // 2) * (th + gap)
        body += [f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="{th}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>',
                 f'<rect x="{x:.1f}" y="{y + 20}" width="5" height="{th - 40}" rx="2.5" fill="{c["mark"]}"/>',
                 text(x + 24, y + 34, name, 17.5, c["ink"], 700)]
        ty = y + 56
        for ln in wrap(line, 13.5, 400, tw - 48):
            body.append(text(x + 24, ty, ln, 13.5, c["muted"], 400))
            ty += 17.5
    return svg(y0 + 2 * th + gap + 24, body, " ".join(f"{a}. {b}" for a, b in cards), c)


# ---------------------------------------------------------------- this repo
import json  # noqa: E402


def _es(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def facts() -> dict:
    h = json.loads((ROOT / "docs" / "hechos.json").read_text(encoding="utf-8"))
    c = h["comite"]
    return {"personas": c["personas"], "equipos": len(h["embudo"]["equipos"]), "formadas": c["pct_formadas"], "semanal": c["pct_semanal"],
            "pilotos": c["pilotos"] + c["aumento_pilotos"], "escalar": c["n_escalar"] + c["aumento_n_escalar"], "recetas": c["recetas"],
            "fuera": c["permeabilidad_pct"]}


def tiles(f: dict) -> list[tuple[str, str, str]]:
    return [(str(f["personas"]), f"personas en {f['equipos']} equipos", "un grupo de agencias ficticio"),
            (f"{_es(f['semanal'])}%", "usa la IA cada semana", f"con el {f['formadas']:.0f}% de la plantilla ya formada"),
            (str(f["pilotos"]), "pilotos, con el listón puesto antes", f"{f['escalar']} se escalan, y lo decide el código"),
            (str(f["recetas"]), "recetas publicadas", f"el {_es(f['fuera'])}% del uso viene de otro equipo")]


def tiles_en(f: dict) -> list[tuple[str, str, str]]:
    return [(str(f["personas"]), f"people in {f['equipos']} teams", "a fictional group of agencies"),
            (f"{f['semanal']}%", "use AI every week", f"with {f['formadas']:.0f}% of staff already trained"),
            (str(f["pilotos"]), "pilots, each against a bar set first", f"{f['escalar']} scale, and code makes that call"),
            (str(f["recetas"]), "recipes published", f"{f['fuera']}% of their use comes from another team")]


FLOW_LABEL = "El circuito"
FLOW = [("Un equipo descubre su caso", "elige un trabajo suyo y dice qué le ayudaría"), ("Entra como piloto", "si se busca mucho y todavía no existe"),
        ("Se mide", "con el listón puesto antes de empezar"), ("El código decide", "escalar, arreglar, parar o seguir midiendo"),
        ("Se publica la receta", "otros equipos la usan y la corrigen")]
FLOW_LABEL_EN = "The circuit"
FLOW_EN = [("A team finds its case", "it picks a job of its own and says what would help"), ("It becomes a pilot", "if many look for it and it doesn't exist yet"),
           ("It is measured", "against a bar set before it starts"), ("Code decides", "scale, fix, stop or keep measuring"),
           ("A recipe is published", "other teams use it and correct it")]
ADAPT = [("Tus equipos", "Aquí son seis equipos ficticios. Cambia el generador por tus equipos y por el trabajo que hacen de verdad."),
         ("Tu listón", "Lo fijas antes de empezar, uno para lo que automatiza y otro para lo que aumenta. No se mueve para que un piloto pase."),
         ("Tus recetas", "Cada receta tiene un equipo que la mantiene y un registro de versiones. El reconocimiento va al equipo, nunca a una persona."),
         ("Tu comité", "Una página que solo cita cifras calculadas, todas por equipo. Si cita una cifra que no está en los hechos, falla.")]
ADAPT_EN = [("Your teams", "Six fictional teams here. Swap the generator for your own teams and the work they really do."),
            ("Your bar", "Set before the start, one for what automates and one for what augments. It doesn't move to let a pilot pass."),
            ("Your recipes", "Each recipe has a team that maintains it and a version history. Credit goes to the team, never to a person."),
            ("Your committee", "One page that only quotes computed figures, all by team. A figure that isn't in the facts fails the build.")]


# Three questions, each answered by the names of tests. Nothing here is written by hand: a test says which question it
# answers with a comment on the line above it ("# responde: parar"), and this collects them. A question no test
# answers is drawn as "aún sin cubrir". It is never left out.
import json as _json  # noqa: E402
import re as _re  # noqa: E402

QUESTIONS = [("touch", "tocar", "¿Qué puede tocar?"), ("watch", "vigilar", "¿Quién lo vigila?"), ("stop", "parar", "¿Cómo se para?")]
NOT_COVERED = "aún sin cubrir"
STRIP_LABEL = "Tres preguntas, respondidas con tests"
STRIP_NOTE = "Cada línea es el nombre de un test. Lo monta tools/readme_art.py, y CI falla si deja de coincidir."
TAG = _re.compile(r"^# responde: (\w+)\n(?:@.*\n)*def (test_\w+)\(", _re.M)


def answers(tests: Path | None = None) -> dict[str, list[dict[str, str]]]:
    """question -> the tests that say they answer it, in file order."""
    tests = tests or ROOT / "tests"
    word = {w: key for key, w, _ in QUESTIONS}
    found: dict[str, list[dict[str, str]]] = {key: [] for key, _, _ in QUESTIONS}
    for path in sorted(tests.glob("test_*.py")):
        for w, name in TAG.findall(path.read_text(encoding="utf-8")):
            if w not in word:
                raise SystemExit(f"{path.name}: '{w}' is not one of the questions ({', '.join(word)})")
            found[word[w]].append({"file": f"tests/{path.name}", "test": name})
    return found


def plain_name(test: str) -> str:
    words = test.removeprefix("test_").replace("_", " ")
    return words[:1].upper() + words[1:]


def strip(found: dict[str, list[dict[str, str]]], c: dict) -> str:
    pad, gap, top = 24, 16, 66
    tw = (W - 2 * pad - gap * 2) / 3
    columns = []
    for key, _, question in QUESTIONS:
        rows, y = [], 62.0
        for item in found[key]:
            lines = wrap(plain_name(item["test"]), 12.5, 400, tw - 54)
            rows.append((y, lines, item["file"].removeprefix("tests/")))
            y += len(lines) * 15.5 + 14 + 10
        columns.append((question, rows, y))
    th = max(max(y for _, _, y in columns) + 6, 112)
    body = [f'<rect x="{pad}" y="20" width="{width(STRIP_LABEL, 14.5, 700) + 28:.0f}" height="30" rx="15" fill="{c["mark"]}"/>',
            text(pad + 14, 40.5, STRIP_LABEL, 14.5, c["on_mark"], 700)]
    for i, (question, rows, _) in enumerate(columns):
        x = pad + i * (tw + gap)
        body += [f'<rect x="{x:.1f}" y="{top}" width="{tw:.1f}" height="{th:.1f}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>',
                 text(x + 20, top + 34, question, 17.5, c["ink"], 700)]
        if not rows:
            chip = width(NOT_COVERED, 12.5, 700) + 20
            body += [f'<rect x="{x + 20:.1f}" y="{top + 52}" width="{chip:.1f}" height="24" rx="12" fill="none" '
                     f'stroke="{c["arrow"]}" stroke-width="1.4"/>', text(x + 30, top + 68.5, NOT_COVERED, 12.5, c["arrow"], 700)]
        for y, lines, file in rows:
            body.append(f'<rect x="{x + 20:.1f}" y="{top + y - 9:.1f}" width="8" height="8" rx="4" fill="{c["mark"]}" '
                        f'stroke="{c["arrow"]}" stroke-width="1"/>')
            for k, ln in enumerate(lines):
                body.append(text(x + 38, top + y + k * 15.5, ln, 12.5, c["ink"], 400))
            body.append(text(x + 38, top + y + len(lines) * 15.5 - 1, file, 10.5, c["muted"], 400))
    body.append(text(pad + 2, top + th + 24, STRIP_NOTE, 11.5, c["muted"], 400))
    words = f"{STRIP_LABEL}. " + " ".join(
        f"{question} " + ("; ".join(f"{plain_name(i['test'])} ({i['file']})" for i in found[key]) or NOT_COVERED) + "."
        for key, _, question in QUESTIONS)
    return svg(int(top + th + 42), body, words, c)


def strip_json(found: dict[str, list[dict[str, str]]]) -> str:
    """The same answers as data, for a page that lists several repos."""
    return _json.dumps({"questions": [{"key": k, "question": q, "tests": found[k]} for k, _, q in QUESTIONS]},
                       indent=2, ensure_ascii=False) + "\n"


def build() -> dict[str, str]:
    f = facts()
    files = {}
    for theme, c in (("light", LIGHT), ("dark", DARK)):
        files[f"scorecard-{theme}.svg"] = scorecard(tiles(f), c)
        files[f"flow-{theme}.svg"] = flow(FLOW_LABEL, FLOW, c)
        files[f"adapt-{theme}.svg"] = adapt(ADAPT, c)
        files[f"en-scorecard-{theme}.svg"] = scorecard(tiles_en(f), c)
        files[f"en-flow-{theme}.svg"] = flow(FLOW_LABEL_EN, FLOW_EN, c)
        files[f"en-adapt-{theme}.svg"] = adapt(ADAPT_EN, c)
    found = answers()
    for theme, c in (("light", LIGHT), ("dark", DARK)):
        files[f"strip-{theme}.svg"] = strip(found, c)
    files["strip.json"] = strip_json(found)
    return files


def alts() -> dict[str, str]:
    """The words of each image, for the alt text in README.md and README.en.md."""
    f = facts()
    out = {}
    for pre, t, label, fl, ad in (("", tiles(f), FLOW_LABEL, FLOW, ADAPT), ("en-", tiles_en(f), FLOW_LABEL_EN, FLOW_EN, ADAPT_EN)):
        out[pre + "scorecard"] = ". ".join(f"{a} {b}, {s}" for a, b, s in t) + "."
        out[pre + "flow"] = label + ". " + ", ".join(f"{a} ({b})" for a, b in fl) + "."
        out[pre + "adapt"] = " ".join(f"{a}. {b}" for a, b in ad)
    return out


def main() -> int:
    files = build()
    if "--check" in sys.argv:
        stale = [n for n, s in files.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != s]
        print(f"{OUT.relative_to(ROOT)}/ is out of date ({', '.join(stale)}): run python tools/readme_art.py" if stale
              else f"{OUT.relative_to(ROOT)}/ is up to date")
        return 1 if stale else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, s in files.items():
        (OUT / name).write_text(s, encoding="utf-8")
    print(f"wrote {len(files)} images to {OUT.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())

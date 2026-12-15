"""Monta las páginas y deja los hechos calculados junto a ellas.

  python build.py
"""
import base64
import json
from pathlib import Path

from circuito import arranque, asistente, calculo, comite, descubrir, medicion, panel, procesos

RAIZ = Path(__file__).resolve().parent


def fuente() -> str:
    """Schibsted Grotesk dentro de la página, para que se vea igual sin conexión. Licencia SIL OFL en circuito/fuentes."""
    datos = base64.b64encode((RAIZ / "circuito" / "fuentes" / "schibsted-grotesk.woff2").read_bytes()).decode()
    return ('@font-face{font-family:"Schibsted Grotesk";src:url(data:font/woff2;base64,' + datos
            + ') format("woff2");font-weight:400 900;font-style:normal;font-display:swap}\n')


def main() -> None:
    g = calculo.cargar()
    hechos = {"embudo": calculo.embudo(g), "barreras": calculo.barreras(g), "pilotos": calculo.pilotos(g),
              "pilotos_aumento": calculo.pilotos_aumento(g), "descubrir": descubrir.resultados(g), "equipos": descubrir.equipos(g),
              "demanda": descubrir.demanda(g), "biblioteca": descubrir.leer_recetas(),
              "recetas": calculo.recetas(g), "donde": calculo.donde(g), "propuestas": calculo.propuestas(g),
              "medicion": medicion.comparar(), "comite": comite.hechos(g)}
    hechos["arranque"] = arranque.todo(g)
    hechos["procesos"] = procesos.procesos(g)
    hechos["asistente"] = {"triaje": asistente.triaje(g), "circular": asistente.circular(g)}
    fallos = comite.comprobar(comite.texto_completo(hechos["comite"]), hechos["comite"])
    if fallos:
        raise SystemExit(f"La página del comité cita cifras que no están en los hechos: {', '.join(fallos)}")
    docs = RAIZ / "docs"
    docs.mkdir(exist_ok=True)
    css = fuente() + (RAIZ / "circuito" / "estilo.css").read_text(encoding="utf-8")
    js = "\n".join((RAIZ / "circuito" / f).read_text(encoding="utf-8") for f in ("guia.js", "taller.js", "asistente.js"))
    (docs / "index.html").write_text(panel.inicio(g, css), encoding="utf-8")
    for cual, (fichero, _) in panel.PAGINAS.items():
        (docs / fichero).write_text(panel.pagina(g, css, js, cual), encoding="utf-8")
    (docs / "asistente.md").write_text(asistente.instrucciones(g), encoding="utf-8")
    (docs / "hechos.json").write_text(json.dumps(hechos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("docs/ montado con sus tres páginas, las instrucciones del asistente y hechos.json. La comprobación de cifras pasa.")


if __name__ == "__main__":
    main()

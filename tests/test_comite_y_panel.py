import re
import subprocess
import sys
from pathlib import Path

from circuito import calculo, comite

RAIZ = Path(__file__).resolve().parent.parent
G = calculo.cargar()
H = comite.hechos(G)
PAGINAS = ["index.html", "equipo.html", "programa.html"]


def leer(nombre: str) -> str:
    return (RAIZ / "docs" / nombre).read_text(encoding="utf-8")
TEXTO = " ".join(t for _, t in comite.redactar(H))


# responde: vigilar
def test_la_pagina_del_comite_solo_cita_cifras_calculadas():
    assert comite.comprobar(TEXTO, H) == []


def test_los_bloques_del_comite_pasan_la_misma_comprobacion():
    assert comite.comprobar(comite.texto_completo(H), H) == []
    b = comite.bloques(H)
    assert b["devuelve"] and b["riesgos"] and b["pendientes"]
    assert comite.comprobar(b["riesgos"][0].replace("22,7%", "27,2%"), H) == ["27,2"]


def test_la_fecha_no_sirve_para_colar_una_cifra():
    assert comite.comprobar("De 2026 personas, 15 usan la IA.", H) == ["15", "2026"]


def _texto_visible(html: str) -> str:
    html = re.sub(r"<style>.*?</style>|<script>.*?</script>|<pre>.*?</pre>|<code>.*?</code>", " ", html, flags=re.S)
    return re.sub(r"<[^>]+>", " ", html)


def test_la_prosa_no_usa_rayas_ni_dos_puntos_a_mitad_de_frase():
    textos = {p: _texto_visible(leer(p)) for p in PAGINAS}
    leeme = (RAIZ / "README.md").read_text(encoding="utf-8")
    leeme = re.sub(r"```.*?```|`[^`]*`|\]\([^)]*\)", " ", leeme, flags=re.S)
    textos["README"] = leeme.split("## Summary in English")[0] + leeme.split("## Supuestos")[1]
    for ruta in sorted((RAIZ / "recetas").glob("*/*/RECETA.md")):
        textos[ruta.parent.name] = ruta.read_text(encoding="utf-8").split("---", 2)[2]
    for nombre, texto in textos.items():
        assert "—" not in texto and "–" not in texto, nombre
        assert re.findall(r"[a-záéíóúñ»]: [a-záéíóúñ¿«]", texto) == [], nombre


def test_una_cifra_inventada_se_detecta():
    assert comite.comprobar(TEXTO + " Además se ahorran 9.999 euros.", H) == ["9.999"]
    assert comite.comprobar(TEXTO.replace("45,5%", "54,5%"), H) == ["54,5"]


def test_el_panel_del_repositorio_esta_al_dia():
    montado = [*PAGINAS, "hechos.json", "asistente.md"]
    antes = {f: leer(f) for f in montado}
    subprocess.run([sys.executable, "build.py"], cwd=RAIZ, check=True, capture_output=True)
    for f in montado:
        assert leer(f) == antes[f], f


def test_el_panel_avisa_de_que_todo_es_ficticio_y_no_carga_nada_de_fuera():
    for pagina in PAGINAS:
        html = leer(pagina)
        assert "empresa ficticia" in html, pagina
        assert "<script src" not in html and "<link" not in html and "@import" not in html, pagina
    assert "<script" not in leer("index.html")   # la portada no lleva código


def test_la_guia_apunta_a_elementos_que_existen():
    from circuito import panel
    modo = {i: m for i, _, m in panel.TABS}
    for n, (tab, *_resto) in enumerate(panel.PASOS):   # la portada enseña el recorrido completo
        assert f'href="{panel.PAGINAS[modo[tab]][0]}?paso={n}#{tab}"' in leer("index.html")
    html = leer("equipo.html") + leer("programa.html")
    clases = set(" ".join(re.findall(r'class=["\']([^"\']+)["\']', html)).split())
    for tab, _, selector, res, _ in panel.PASOS:
        assert f'<section id="{tab}" class="tab" data-modo=' in html
        assert res is None or f'id="res-{res}"' in html
        for trozo in selector.replace(".eq.on", ".eq").split():
            trozo = trozo.replace(".proc.on", ".proc")
            if trozo.startswith("#"):
                assert f'id="{trozo[1:]}"' in html, selector
            elif trozo.startswith("."):
                assert set(trozo[1:].split(".")) <= clases, selector
            else:
                assert f"<{trozo}" in html, selector
    assert len(panel.PASOS) == 16 and sum(1 for p in panel.PASOS if p[4]) == 8


def test_cada_pestana_pertenece_a_una_de_las_dos_entradas():
    from circuito import panel
    for ident, _, modo in panel.TABS:
        for otro, (fichero, _) in panel.PAGINAS.items():
            assert (f'<section id="{ident}" class="tab" data-modo="{modo}">' in leer(fichero)) is (otro == modo), ident
    assert {m for _, _, m in panel.TABS} == {"equipo", "programa"}

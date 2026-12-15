import subprocess
import sys
from pathlib import Path

from circuito import calculo, comite

RAIZ = Path(__file__).resolve().parent.parent
G = calculo.cargar()
H = comite.hechos(G)
TEXTO = " ".join(t for _, t in comite.redactar(H))


def test_la_pagina_del_comite_solo_cita_cifras_calculadas():
    assert comite.comprobar(TEXTO, H) == []


def test_los_bloques_del_comite_pasan_la_misma_comprobacion():
    assert comite.comprobar(comite.texto_completo(H), H) == []
    b = comite.bloques(H)
    assert b["devuelve"] and b["riesgos"] and b["pendientes"]
    assert comite.comprobar(b["riesgos"][0].replace("22,7%", "27,2%"), H) == ["27,2"]


def test_una_cifra_inventada_se_detecta():
    assert comite.comprobar(TEXTO + " Además se ahorran 9.999 euros.", H) == ["9.999"]
    assert comite.comprobar(TEXTO.replace("45,5%", "54,5%"), H) == ["54,5"]


def test_el_panel_del_repositorio_esta_al_dia():
    antes = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    hechos = (RAIZ / "docs" / "hechos.json").read_text(encoding="utf-8")
    subprocess.run([sys.executable, "build.py"], cwd=RAIZ, check=True, capture_output=True)
    assert (RAIZ / "docs" / "index.html").read_text(encoding="utf-8") == antes
    assert (RAIZ / "docs" / "hechos.json").read_text(encoding="utf-8") == hechos


def test_el_panel_avisa_de_que_todo_es_ficticio_y_no_carga_nada_de_fuera():
    html = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    assert "empresa ficticia" in html
    assert "<script src" not in html and "<link" not in html and "@import" not in html


def test_la_guia_apunta_a_elementos_que_existen():
    from circuito import panel
    html = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    for tab, _, _, res, _ in panel.PASOS:
        assert f'<section id="{tab}" class="tab" data-modo=' in html
        assert res is None or f'id="res-{res}"' in html
    assert len(panel.PASOS) == 11 and sum(1 for p in panel.PASOS if p[4]) == 5


def test_cada_pestana_pertenece_a_una_de_las_dos_entradas():
    html = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    from circuito import panel
    for ident, _, modo in panel.TABS:
        assert f'<section id="{ident}" class="tab" data-modo="{modo}">' in html
    assert {m for _, _, m in panel.TABS} == {"equipo", "programa"}

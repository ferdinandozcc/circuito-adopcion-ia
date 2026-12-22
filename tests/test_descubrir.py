from pathlib import Path

import pytest

from circuito import calculo, descubrir

RAIZ = Path(__file__).resolve().parent.parent
G = calculo.cargar()
RECETAS = descubrir.leer_recetas()
RES = {r["id"]: r for r in descubrir.resultados(G)}


def test_cada_receta_publicada_tiene_su_carpeta_y_coincide_con_los_datos():
    carpeta = {r["id"]: r for r in RECETAS}
    for r in G["recetas"]:
        assert carpeta[r["id"]]["estado"] == "publicada"
        assert (carpeta[r["id"]]["tipo"], carpeta[r["id"]]["mantiene"], carpeta[r["id"]]["nombre"]) == (r["tipo"], r["dueno"], r["nombre"])
    assert {r["id"] for r in RECETAS if r["estado"] == "publicada"} == {r["id"] for r in G["recetas"]}


def test_cada_receta_responde_a_un_verbo_de_la_guia_y_cada_verbo_tiene_receta():
    verbos = {v["verbo"] for v in descubrir.leer_verbos()}
    usados = {v for r in RECETAS for v in r["verbos"]}
    assert usados == verbos
    for t in G["tareas"]:
        assert set(t["verbos"]) <= verbos


def test_todo_lo_que_una_receta_recibe_o_entrega_tiene_nombre_para_la_persona():
    for r in RECETAS:
        assert r["entrega"] in descubrir.COSAS
        assert all(a in descubrir.COSAS for grupo in r["recibe"] for a in grupo)
    for t in G["tareas"]:
        assert all(x in descubrir.COSAS for x in t["tiene"])


def test_una_receta_que_automatiza_prepara_lo_que_necesitan_las_que_aumentan():
    r = RES["T01-cuestiona"]
    assert [p["id"] for p in r["cadena"]] == ["R1", "R11", "R7"]
    assert [p["tipo"] for p in r["cadena"]] == ["automatiza", "aumenta", "aumenta"]
    assert r["mezcla"] and r["tipo"] == "aumenta" and r["falta"] == []
    assert r["otros_equipos"] == ["Datos y medición", "Estrategia"]


def test_en_una_cadena_cada_receta_tiene_lo_que_necesita_antes_de_empezar():
    carpeta = {r["id"]: r for r in RECETAS}
    tareas = {t["id"]: t for t in G["tareas"]}
    for r in RES.values():
        if r["falta"]:
            continue
        tiene = set(tareas[r["tarea"]]["tiene"])
        for paso in r["cadena"]:
            for grupo in carpeta[paso["id"]]["recibe"]:
                assert tiene & set(grupo), (r["id"], paso["id"], grupo)
            tiene.add(paso["entrega"])


def test_si_la_persona_ya_tiene_el_material_no_se_anade_ninguna_receta_antes():
    assert [p["id"] for p in RES["T15-cuestiona"]["cadena"]] == ["R7"]


def test_la_frase_nombra_cada_receta_de_la_cadena_y_lo_que_decide_la_persona():
    for r in RES.values():
        if r["cadena"]:
            assert all(p["llamada"] in r["frase"] for p in r["cadena"])
            assert "Lo que queda en mis manos" in r["frase"] and ":" not in r["frase"]
            assert r["frase"].startswith(r["trabajo"] + ". ") and "Tengo que" not in r["frase"]


@pytest.mark.parametrize(("ident", "paso"), [
    ("T02-prepara", "Puedes usarla hoy"), ("T01-cuestiona", "Súmate al piloto"), ("T04-comprueba", "Espera al entorno del cliente"),
    ("T12-prepara", "Se probó y se paró"), ("T10-prepara", "Proponlo como piloto"), ("T24-prepara", "Ya hay un piloto"),
    ("T27-comprueba", "Proponlo como piloto"),
])
def test_el_siguiente_paso(ident, paso):
    assert RES[ident]["paso"] == paso


def test_un_dato_que_no_puede_salir_del_cliente_para_el_caso_aunque_haya_receta():
    r = RES["T04-comprueba"]
    assert r["cadena"] and r["parado"] and r["entorno"] == "Entorno del cliente"
    for x in RES.values():
        if x["dato_txt"] == calculo.DATOS["cliente_personal"]:
            assert x["parado"]


def test_una_cadena_corre_con_el_dato_mas_delicado_que_toca():
    carpeta = {r["id"]: r for r in RECETAS}
    tareas = {t["id"]: t for t in G["tareas"]}
    orden = calculo.ORDEN_DATO.index
    for r in RES.values():
        tocados = [tareas[r["tarea"]]["dato"]] + [carpeta[p["id"]]["toca"] for p in r["cadena"]]
        assert orden(r["dato"]) == max(orden(d) for d in tocados), r["id"]
    assert RES["T28-traduce"]["dato"] == "cliente"


def test_cada_respuesta_dice_quien_responde_del_resultado():
    for r in RES.values():
        nombres = [t for t, _, _ in r["antes"]]
        assert nombres == ["El dato puede correr donde toca", "El contrato con el cliente lo permite", "Una persona responde del resultado"]
        assert r["antes"][0][1] == (not r["parado"]) and r["antes"][2][1] == bool(r["cadena"])


def test_las_recetas_nuevas_encadenan_con_las_que_ya_habia():
    assert [p["id"] for p in RES["T29-cuestiona"]["cadena"]] == ["R15", "R7"]
    assert [p["id"] for p in RES["T28-traduce"]["cadena"]] == ["R1", "R14"]
    assert [p["id"] for p in RES["T27-comprueba"]["cadena"]] == ["R13"]


def test_sin_receta_lo_que_termina_en_documento_se_automatiza_y_lo_que_termina_en_juicio_se_aumenta():
    assert RES["T10-prepara"]["sin_receta"] and RES["T10-prepara"]["tipo"] == "automatiza"
    assert RES["T08-compara"]["sin_receta"] and RES["T08-compara"]["tipo"] == "aumenta"


@pytest.mark.parametrize(("texto", "esperado"), [
    ("quiero que alguien me cuestione el reparto de presupuesto antes de enseñarlo", ("T01", "cuestiona")),
    ("necesito el acta de la reunión", ("T19", "prepara")),
    ("cómo explico este resultado de medición a quien no es técnico", ("T07", "explica")),
    ("ideas a partir del briefing", ("T11", "explora")),
])
def test_lo_que_alguien_escribe_llega_a_un_trabajo_y_un_verbo(texto, esperado):
    assert descubrir.entender(texto, G)[:2] == esperado


def test_lo_que_no_se_parece_a_nada_no_se_inventa():
    assert descubrir.entender("comprar un coche", G) is None


def test_el_piloto_que_se_ensena_es_el_de_la_receta_que_responde_al_verbo():
    assert RES["T02-prepara"]["piloto"]["id"] == "P1" and RES["T02-interpreta"]["piloto"]["id"] == "A2"
    assert RES["T13-cuestiona"]["piloto"]["id"] == "A1" and RES["T13-anticipa"]["piloto"]["id"] == "A4"
    assert RES["T01-cuestiona"]["piloto"]["id"] == "A5"   # la cadena espera a la receta que sigue en piloto, no a la última
    assert RES["T28-traduce"]["piloto"] is None           # una receta propuesta no tiene piloto que enseñar
    for r in RES.values():  # lo que aumenta nunca enseña un piloto medido en horas
        if r["tipo"] == "aumenta" and r["piloto"]:
            assert r["piloto"]["id"].startswith("A"), r["id"]


def test_el_piloto_de_cada_carpeta_coincide_con_los_datos():
    carpeta = {r["id"]: r for r in RECETAS}
    for r in G["recetas"]:
        assert carpeta[r["id"]]["piloto"] == r["piloto"]
    for p in G["pilotos_aumento"]:
        assert p["receta"] is None or carpeta[p["receta"]]["piloto"] == p["id"]
    assert {r["estado"] for r in RECETAS} == {"publicada", "en piloto", "propuesta"}
    assert all(r["piloto"] is None for r in RECETAS if r["estado"] == "propuesta")


def test_la_pagina_y_el_codigo_desempatan_igual():
    """La página recorre los trabajos en el orden en que los recibe y se queda con el primero de los empatados.
    El código hace lo mismo con los trabajos ordenados por número. Si el índice de la página va en ese orden, coinciden."""
    import json
    import re
    html = (RAIZ / "docs" / "equipo.html").read_text(encoding="utf-8")
    indice = json.loads(re.search(r"window\.DESC=(\{.*?\});</script>", html, flags=re.S).group(1))
    numeros = [int(t["id"][1:]) for t in indice["tareas"]]
    assert numeros == sorted(numeros) and len(numeros) == len(G["tareas"])
    assert [v["v"] for v in indice["verbos"]] == [v["verbo"] for v in descubrir.leer_verbos()]
    assert descubrir.entender("estudio", G)[0] == next(t["id"] for t in indice["tareas"] if "estudi" in t["r"])


def test_el_relleno_prefiere_una_receta_afin_al_trabajo():
    assert [p["id"] for p in RES["T01-cuestiona"]["cadena"]][1] == "R11"   # presupuesto, no la de propuestas de nuevo negocio
    assert [p["id"] for p in RES["T29-cuestiona"]["cadena"]][0] == "R15"


def test_la_pagina_lleva_las_mismas_raices_que_usa_el_codigo():
    html = (RAIZ / "docs" / "equipo.html").read_text(encoding="utf-8")
    for t in G["tareas"][:5]:
        for raiz in descubrir.raices(t["trabajo"]):
            assert f'"{raiz}"' in html


def test_cada_equipo_tiene_casos_de_los_dos_tipos_o_lo_dice():
    for e in descubrir.equipos(G):
        assert e["casos"] == len({r["id"] for r in e["por_ti"] + e["mejor"]})
        assert e["primero"] is None or RES[e["primero"]]["paso"] == "Puedes usarla hoy"
        assert e["se_cae_en"] in dict(calculo.ETAPAS).values()


def test_la_demanda_cuadra_con_las_busquedas():
    d = descubrir.demanda(G)
    assert d["sesiones"] == sum(s["sesiones"] for s in G["sesiones"]) == sum(f["sesiones"] for f in d["por_equipo"])
    assert d["sesiones"] == sum(n for _, n in d["salidas"])
    assert all(f["paso"] not in ("Puedes usarla hoy", "Súmate al piloto") for f in d["huecos"])
    salidas = dict(d["salidas"])
    for paso in ("Proponlo como piloto", "Espera al entorno del cliente", "Se probó y se paró"):  # las dos cajas de la pestaña cuadran
        assert sum(f["sesiones"] for f in d["huecos"] if f["paso"] == paso) == salidas.get(paso, 0), paso
    assert d["sesiones_sin_salida"] == sum(f["sesiones"] for f in d["huecos"])


# responde: tocar
def test_las_busquedas_no_guardan_a_nadie():
    assert all(set(s) == {"tarea", "verbo", "sesiones"} for s in G["sesiones"])

import json

import pytest

from circuito import arranque, calculo

G = calculo.cargar()
U = G["supuestos"]["arbol"]
SANO = {"pct_semanal": 60, "busquedas_por_persona": 1.5, "pct_listo": 70, "repite_de_semanal": 70, "pct_aportan": 15}


@pytest.mark.parametrize(("cambios", "esperado"), [
    ({}, "sostenido"),
    ({"pct_aportan": 5}, "no_devuelve"),
    ({"pct_listo": 30}, "pide_mas"),
    ({"repite_de_semanal": 40}, "no_repite"),
    ({"repite_de_semanal": 40, "pct_listo": 30}, "no_repite"),               # la primera pregunta que no pasa manda
    ({"pct_semanal": 20}, "no_entra"),
    ({"pct_semanal": 20, "pct_listo": 30}, "no_encuentra"),
    ({"pct_semanal": 20, "busquedas_por_persona": 0.3}, "no_empieza"),
    ({"pct_semanal": 20, "busquedas_por_persona": 0.3, "pct_listo": 10}, "no_empieza"),
])
def test_el_arbol_se_queda_en_la_primera_pregunta_que_no_pasa(cambios, esperado):
    assert arranque.rama({**SANO, **cambios}, U) == esperado


def test_cada_rama_tiene_lectura_accion_que_mirar_y_cuando_cambiar():
    assert all(len(v) == 5 and all(v) for v in arranque.RAMAS.values())
    for f in arranque.arbol(G)["equipos"]:
        assert f["rama"] in arranque.RAMAS and f["cambio_4_semanas"] == f["serie"][-1] - f["serie"][-5]


def test_se_empieza_con_dos_equipos_distintos_y_ninguno_esta_ya_sostenido():
    a = arranque.arbol(G)
    uno, dos = a["empezar_con"]
    ramas = {f["equipo"]: f["rama"] for f in a["equipos"]}
    assert uno != dos and ramas[uno] != "sostenido"


def test_la_formacion_no_activa_a_un_equipo():
    g = json.loads(json.dumps(G))
    g["ventanas"] = {e["nombre"]: [0, 0, 0, 0, 0, 0] for e in g["equipos"]}
    assert all(f["estado"] == "Sin activar" for f in arranque.activacion(g))


@pytest.mark.parametrize(("ventanas", "estado"), [
    ([0, 1, 2, 2, 2, 2], "Sin activar"),
    ([0, 3, 4, 5, 3, 3], "Activado y retenido"),
    ([3, 0, 0, 4, 4, 4], "Se activó y no duró"),          # un pico tras la primera sesión no es retención
    ([0, 0, 0, 0, 3, 5], "Activado, pronto para saber si dura"),
])
def test_activacion_y_retencion(ventanas, estado):
    g = {"supuestos": G["supuestos"], "ventanas": {"Equipo": ventanas}}
    assert arranque.activacion(g)[0]["estado"] == estado


def test_una_hipotesis_puede_quedar_en_duda():
    hip = arranque.hipotesis(G)
    assert len(hip) == 5 and all(h["desmiente"] and h["hoy"] for h in hip)
    assert any(not h["se_sostiene"] for h in hip) and any(h["se_sostiene"] for h in hip)


def test_a_cada_equipo_solo_se_le_cuentan_las_preguntas_de_su_camino():
    assert arranque.camino({**SANO, "repite_de_semanal": 40, "pct_listo": 30}, U) == ("no_repite", ["pct_semanal", "repite_de_semanal"])
    assert arranque.camino({**SANO, "pct_semanal": 20}, U)[1] == ["pct_semanal", "busquedas_por_persona", "pct_listo"]
    for f in arranque.arbol(G)["equipos"]:
        ultima = f["preguntas_hechas"][-1]
        if f["rama"] not in ("sostenido", "no_entra"):
            assert f[ultima] < U[ultima], f["equipo"]


def test_si_todos_los_equipos_estan_sostenidos_el_arbol_no_falla():
    g = json.loads(json.dumps(G))
    g["supuestos"]["arbol"] = {k: 0 for k in U}
    assert len(arranque.arbol(g)["empezar_con"]) == 2


@pytest.mark.parametrize(("a", "b", "esperado"), [([1, 2, 3, 4], [10, 20, 30, 40], 1.0), ([1, 2, 3, 4], [40, 30, 20, 10], -1.0),
                                                  ([1, 2, 3, 4], [5, 5, 5, 5], 0.0)])
def test_la_correlacion_de_rangos(a, b, esperado):
    assert arranque.correlacion_de_rangos(a, b) == esperado


def test_cada_hipotesis_se_comprueba_con_lo_que_dice_que_la_desmentiria():
    g = json.loads(json.dumps(G))
    for e in g["equipos"]:  # si formarse y usarla fueran de la mano, la primera hipótesis cae
        e["formadas"] = e["uso_semanal"][-1]
    assert not arranque.hipotesis(g)[0]["se_sostiene"]


def test_una_relacion_que_es_puro_ruido_no_sostiene_la_hipotesis_de_la_oferta():
    assert G["supuestos"]["correlacion_minima"] > 0
    assert not arranque.hipotesis(G)[2]["se_sostiene"]

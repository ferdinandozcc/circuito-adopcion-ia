import json

import pytest

from circuito import calculo, descubrir, procesos

G = calculo.cargar()
S = G["supuestos"]
R = procesos.procesos(G)
POR = {f["id"]: f for f in R["procesos"]}
CARPETA = {r["id"]: r for r in descubrir.leer_recetas()}
PILOTO = {"antes": [20] * 6, "despues": [12] * 6, "seguidos": True, "pares": 12, "preferidas": 9,
          "vueltas_antes": 2.0, "vueltas_despues": 1.0}


def paso(dias, tipo="trabajo", quien="A", vueltas=0.0, dias_vuelta=0.0, decide=None, viene=(), horas=1.0):
    return {"paso": "x", "quien": quien, "tipo": tipo, "horas": horas, "dias": dias, "recetas": [], "decide": decide,
            "viene_de": list(viene), "vueltas": vueltas, "dias_vuelta": dias_vuelta}


def test_el_ciclo_cuenta_los_dias_de_cada_paso_y_los_de_las_devoluciones():
    m = procesos.medir([paso(2), paso(3, "espera", "B"), paso(1, "revision", "B", vueltas=1.5, dias_vuelta=2),
                        paso(1, "decision", "A", decide="d")])
    assert m["ciclo_dias"] == 10 and m["devoluciones_dias"] == 3 and m["espera_dias"] == 6 and m["espera_pct"] == 60
    assert m["traspasos"] == 2 and m["decisiones"] == ["d"] and m["trabajo_horas"] == 4


def test_las_horas_de_cada_equipo_suman_las_del_proceso():
    for f in R["procesos"]:
        for v in f["versiones"].values():
            assert sum(v["horas_por_equipo"].values()) == pytest.approx(v["trabajo_horas"], abs=0.11)


# responde: vigilar
def test_ningun_rediseno_quita_una_decision_que_hoy_toma_una_persona():
    for f in R["procesos"]:
        hoy = set(f["versiones"]["hoy"]["decisiones"])
        assert hoy, f["id"]
        for clave in ("redisenado", "nativo"):
            if clave in f["versiones"]:
                assert f["versiones"][clave]["faltan_decisiones"] == [] and hoy <= set(f["versiones"][clave]["decisiones"])


def test_si_un_rediseno_quita_una_decision_no_se_puede():
    g = json.loads(json.dumps(G))
    for p in g["procesos"][0]["redisenado"]:
        if p["decide"] == "significado":
            p["decide"] = None
    assert procesos.procesos(g)["procesos"][0]["estado"] == "No se puede"
    assert procesos.decidir(PILOTO, ["significado"], S)[0] == "En espera"


@pytest.mark.parametrize(("cambios", "esperado"), [
    ({}, "Escalar"),
    ({"seguidos": False}, "En espera"),
    ({"despues": [12] * 5}, "Seguir midiendo"),
    ({"despues": [18] * 6}, "Parar"),                      # baja un 10% y el listón pide un 20%
    ({"vueltas_despues": 2.5}, "Arreglar"),
    ({"preferidas": 1}, "Arreglar"),                       # más rápido y peor. A ciegas se prefiere lo de antes
    ({"preferidas": 5}, "Escalar"),                        # no hace falta que sea mejor, basta con que no sea peor
])
def test_la_decision_de_un_proceso_rediseñado(cambios, esperado):
    assert procesos.decidir({**PILOTO, **cambios}, [], S)[0] == esperado


def test_acelerar_el_trabajo_sin_acortar_el_ciclo_no_es_un_rediseño_que_funcione():
    """El trabajo baja casi a la mitad y el ciclo apenas se mueve, porque la espera de quien aprueba sigue igual."""
    f = POR["PR4"]
    assert f["trabajo_menos_pct"] > 30 and f["piloto"]["reduccion_pct"] < 20
    assert "cuello de botella" in f["piloto"]["motivo"]
    lento = {**PILOTO, "despues": [19] * 6}
    assert procesos.decidir(lento, [], S, menos_trabajo=0.45)[0] == "Arreglar"
    assert procesos.decidir(lento, [], S, menos_trabajo=0.10)[0] == "Parar"


def test_del_tiempo_que_un_encargo_esta_abierto_se_trabaja_una_parte_pequeña():
    m = procesos.medir([paso(1, horas=4), paso(4, "espera", horas=0)], 8)
    assert m["flujo_pct"] == 10
    for f in R["procesos"]:
        assert 0 < f["versiones"]["hoy"]["flujo_pct"] < 50


def test_cada_paso_de_hoy_tiene_destino_y_cada_receta_existe():
    for p in G["procesos"]:
        for clave in ("redisenado", "nativo"):
            usados = {n for x in p[clave] for n in x["viene_de"]}
            assert usados <= set(range(1, len(p["hoy"]) + 1)), p["id"]
            if clave == "redisenado":
                assert usados == set(range(1, len(p["hoy"]) + 1)), p["id"]   # nada desaparece sin decir adónde va
            assert all(r in CARPETA for x in p[clave] for r in x["recetas"])
        assert all(not x["recetas"] for x in p["hoy"])
        assert all(x["tipo"] in procesos.TIPOS for clave in ("hoy", "redisenado", "nativo") for x in p[clave])


def test_la_cobertura_sale_del_estado_de_cada_receta_en_su_carpeta():
    for f in R["procesos"]:
        v = f["versiones"]["redisenado"]
        publicadas = [r for r in v["recetas"] if CARPETA[r]["estado"] == "publicada"]
        assert v["cobertura_pct"] == calculo.pct(len(publicadas), len(v["recetas"]))
        assert {x["id"] for x in v["recetas_sin_publicar"]} == set(v["recetas"]) - set(publicadas)


def test_los_tres_estados_de_la_demo_salen_de_las_reglas():
    assert POR["PR1"]["estado"] == "Listo para pilotar" and POR["PR2"]["estado"] == "Faltan recetas por medir"
    assert POR["PR3"]["estado"] == "Rediseñado y medido" and POR["PR3"]["piloto"]["decision"] == "Escalar"
    assert POR["PR4"]["estado"] == "Rediseño en piloto" and POR["PR4"]["piloto"]["decision"] == "Arreglar"
    g = json.loads(json.dumps(G))
    g["supuestos"]["proceso_cobertura"] = 0.9
    assert procesos.procesos(g)["procesos"][0]["estado"] == "Faltan recetas por medir"


def test_un_rediseño_baja_el_ciclo_y_los_traspasos_no_suben():
    for f in R["procesos"]:
        hoy, red = f["versiones"]["hoy"], f["versiones"]["redisenado"]
        assert red["ciclo_dias"] < hoy["ciclo_dias"] and red["traspasos"] <= hoy["traspasos"]
        assert f["dias_devueltos_mes"] == pytest.approx((hoy["ciclo_dias"] - red["ciclo_dias"]) * f["ciclos_mes"], abs=0.06)


def test_el_orden_para_empezar_es_por_dias_devueltos():
    dias = [POR[i]["dias_devueltos_mes"] for i in R["por_cual_empezar"]]
    assert dias == sorted(dias, reverse=True)


def test_la_escalera_reparte_todo_el_uso_y_casi_todo_es_tarea_asistida():
    total = calculo.recetas(G)["usos_mes"]
    assert sum(e["usos_mes"] for e in R["escalera"]) == total
    assert R["escalera"][0]["pct_usos"] > 90 and R["escalera"][2]["usos_mes"] == 0


def test_lo_nativo_esta_propuesto_y_no_medido():
    assert "nativo" in POR["PR1"]["versiones"] and POR["PR1"]["piloto"] is None
    assert POR["PR1"]["nativo_depende"] and POR["PR1"]["ciclos_mes_nativo"] > POR["PR1"]["ciclos_mes"]


def test_cada_equipo_de_un_proceso_sabe_que_deja_y_que_empieza():
    for f in R["procesos"]:
        assert all(x["deja"] and x["empieza"] and x["sigue"] for x in f["papeles"])
    assert {x["id"] for x in procesos.de_un_equipo(G, "Datos y medición")} == {"PR1", "PR2"}
    assert procesos.de_un_equipo(G, "Salud")[0]["id"] == "PR3"

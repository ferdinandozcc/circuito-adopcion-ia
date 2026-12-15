import pytest

from circuito import calculo

G = calculo.cargar()
S = G["supuestos"]
BUENO = {"revisor": True, "seguidas": True, "pares": 14, "preferidas": 11, "dobles": 6, "acuerdos": 5, "vueltas_antes": 2.4,
         "vueltas_despues": 1.6, "min_antes": 150, "min_despues": 165}


@pytest.mark.parametrize(("pares", "preferidas", "esperado"),
                         [(12, 10, 0.0193), (14, 11, 0.0287), (8, 6, 0.1445), (21, 11, 0.5), (10, 10, 0.001), (10, 8, 0.0547)])
def test_la_probabilidad_de_azar_es_la_cola_de_una_moneda(pares, preferidas, esperado):
    assert calculo.azar(pares, preferidas) == pytest.approx(esperado, abs=0.0005)


@pytest.mark.parametrize(("cambios", "esperado"), [
    ({}, "Escalar"),
    ({"min_despues": 60}, "Escalar"),                                # ahorrar tiempo no hace falta, pero tampoco estorba
    ({"seguidas": False, "preferidas": 14}, "En espera"),            # catorce de catorce elegidas a mano no deciden nada
    ({"revisor": False}, "En espera"),
    ({"pares": 9, "preferidas": 9}, "Seguir midiendo"),
    ({"pares": 10, "preferidas": 8}, "Seguir midiendo"),             # ocho de diez todavía puede ser azar con el umbral del 5%
    ({"dobles": 3, "acuerdos": 3}, "Seguir midiendo"),               # falta que una segunda persona repita comparaciones
    ({"dobles": 6, "acuerdos": 3}, "Arreglar"),                      # quienes comparan no coinciden. Fallan los criterios
    ({"pares": 21, "preferidas": 11}, "Parar"),
    ({"min_despues": 260}, "Arreglar"),                              # sale mejor y cuesta demasiado tiempo
    ({"vueltas_despues": 2.9}, "Arreglar"),                          # gusta a ciegas y vuelve más veces
])
def test_la_decision_de_un_piloto_de_aumento(cambios, esperado):
    assert calculo.decidir_aumento({**BUENO, **cambios}, S)[0] == esperado


def test_no_coincidir_se_mira_antes_que_la_preferencia():
    decision, motivo = calculo.decidir_aumento({**BUENO, "preferidas": 14, "acuerdos": 2}, S)
    assert decision == "Arreglar" and "criterios" in motivo


def test_un_piloto_de_aumento_puede_escalarse_aunque_tarde_mas():
    a1 = next(f for f in calculo.pilotos_aumento(G)["pilotos"] if f["id"] == "A1")
    assert a1["tiempo_pct"] > 0 and a1["decision"] == "Escalar"


def test_las_vueltas_internas_no_entran_en_el_liston():
    a1 = next(f for f in calculo.pilotos_aumento(G)["pilotos"] if f["id"] == "A1")
    assert a1["internas_despues"] > a1["internas_antes"] and a1["decision"] == "Escalar"


@pytest.mark.parametrize(("cambio", "pares", "esperado"), [(0, 12, "Aviso"), (2, 21, "Aviso"), (5, 14, "Normal"), (13, 14, "Aviso")])
def test_el_criterio_avisa_si_nunca_se_cambia_nada_o_si_se_cambia_todo(cambio, pares, esperado):
    assert calculo.criterio(cambio, pares, S)[0] == esperado


def test_el_criterio_es_un_aviso_y_no_cambia_la_decision():
    assert calculo.decidir_aumento({**BUENO}, S)[0] == "Escalar"
    assert "cambio" not in BUENO


def test_las_vueltas_evitadas_solo_cuentan_los_pilotos_que_se_escalan():
    a = calculo.pilotos_aumento(G)
    suma = sum(f["vueltas_evitadas_mes"] for f in a["pilotos"] if f["decision"] == "Escalar")
    assert a["vueltas_evitadas_mes"] == pytest.approx(suma, abs=0.05)
    assert a["preferidas_escalar"] <= a["pares_escalar"]


def test_lo_que_aumenta_no_lleva_precio_en_euros():
    for f in calculo.pilotos_aumento(G)["pilotos"]:
        assert not any("valor" in k for k in f)
        assert f["coste_por_entrega_eur"] >= f["coste_eur"]


def test_una_receta_que_aumenta_no_suma_horas():
    r = calculo.recetas(G)
    for f in r["recetas"]:
        if f["tipo"] == "aumenta":
            assert f["horas_mes"] == 0 and f["usos_mes"] > 0
    assert 0 < r["permeabilidad_pct"] < 100
    assert r["usos_fuera_mes"] == sum(a["usos_recibidos"] for a in r["aportacion"])


def test_la_cuenta_del_valor_se_puede_repetir_a_mano_con_las_cifras_que_se_ensenan():
    p = calculo.pilotos(G)
    assert p["valor_bruto_mes_escalar_eur"] == round(p["horas_mes_escalar"] * p["coste_hora_eur"])
    neto = p["valor_bruto_mes_escalar_eur"] * S["realizacion"] - p["coste_usos_mes_escalar_eur"] - p["mantenimiento_mes_eur"]
    assert p["valor_mes_escalar_eur"] == round(neto)
    assert p["valor_mes_escalar_eur"] < p["valor_bruto_mes_escalar_eur"] * S["realizacion"]


def test_el_comite_no_pone_euros_a_lo_que_aumenta():
    from circuito import comite
    punto = dict(comite.redactar(comite.hechos(G)))["Escalar, porque el trabajo sale mejor"]
    assert "euro" not in punto and "€" not in punto


def test_sin_comparaciones_el_criterio_avisa_y_no_falla():
    assert calculo.criterio(0, 0, S)[0] == "Aviso"

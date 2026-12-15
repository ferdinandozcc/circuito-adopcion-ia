import pytest

from circuito import calculo

G = calculo.cargar()
S = G["supuestos"]


@pytest.mark.parametrize(("pares", "preferidas", "esperado"),
                         [(12, 10, 0.0193), (14, 11, 0.0287), (8, 6, 0.1445), (21, 11, 0.5), (10, 10, 0.001)])
def test_la_probabilidad_de_azar_es_la_cola_de_una_moneda(pares, preferidas, esperado):
    assert calculo.azar(pares, preferidas) == pytest.approx(esperado, abs=0.0005)


@pytest.mark.parametrize(("pares", "preferidas", "v_antes", "v_despues", "m_antes", "m_despues", "revisor", "esperado"), [
    (14, 11, 2.4, 1.6, 150, 165, True, "Escalar"),
    (14, 11, 2.4, 1.6, 150, 60, True, "Escalar"),          # ahorrar tiempo no hace falta, pero tampoco estorba
    (9, 9, 2.4, 1.0, 150, 150, True, "Seguir midiendo"),   # nueve de nueve no decide nada con pocas comparaciones
    (12, 8, 2.4, 1.6, 150, 150, True, "Seguir midiendo"),  # ocho de doce todavía puede ser azar
    (21, 11, 1.4, 1.4, 180, 200, True, "Parar"),
    (16, 13, 2.1, 1.5, 40, 70, True, "Arreglar"),          # sale mejor y cuesta demasiado tiempo
    (16, 13, 2.1, 2.6, 40, 40, True, "Arreglar"),          # gusta a ciegas y vuelve más veces
    (16, 16, 2.1, 0.5, 40, 20, False, "En espera"),
])
def test_la_decision_de_un_piloto_de_aumento(pares, preferidas, v_antes, v_despues, m_antes, m_despues, revisor, esperado):
    assert calculo.decidir_aumento(pares, preferidas, v_antes, v_despues, m_antes, m_despues, revisor, S)[0] == esperado


def test_un_piloto_de_aumento_puede_escalarse_aunque_tarde_mas():
    a1 = next(f for f in calculo.pilotos_aumento(G)["pilotos"] if f["id"] == "A1")
    assert a1["tiempo_pct"] > 0 and a1["decision"] == "Escalar"


def test_las_vueltas_evitadas_solo_cuentan_los_pilotos_que_se_escalan():
    a = calculo.pilotos_aumento(G)
    suma = sum(f["vueltas_evitadas_mes"] for f in a["pilotos"] if f["decision"] == "Escalar")
    assert a["vueltas_evitadas_mes"] == pytest.approx(suma, abs=0.05)
    assert a["preferidas_escalar"] <= a["pares_escalar"]


def test_una_receta_que_aumenta_no_suma_horas():
    r = calculo.recetas(G)
    for f in r["recetas"]:
        if f["tipo"] == "aumenta":
            assert f["horas_mes"] == 0 and f["usos_mes"] > 0
    assert 0 < r["permeabilidad_pct"] < 100
    assert r["usos_fuera_mes"] == sum(a["usos_recibidos"] for a in r["aportacion"])

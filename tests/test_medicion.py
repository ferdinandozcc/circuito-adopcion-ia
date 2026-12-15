import pytest

from circuito import medicion

C = medicion.comparar()


def test_los_dos_modos_usan_las_mismas_filas_y_dan_la_misma_tabla():
    assert C["una_a_una"]["llamadas_a_fuentes"] >= 23
    tabla, _ = medicion.ejecutar(medicion.programa())
    assert tabla == C["tabla"]


def test_un_programa_necesita_menos_turnos_y_lee_menos():
    a, b = C["una_a_una"], C["un_programa"]
    assert b["turnos"] == 3 and a["turnos"] == a["llamadas_del_modelo"] + 1
    assert b["tokens_leidos"] * 50 < a["tokens_leidos"]
    assert b["herramientas_cargadas"] == 2 and a["herramientas_cargadas"] == C["herramientas_totales"]


def test_lo_que_lee_cada_turno_no_baja_en_el_modo_una_a_una():
    leido = [t["lee"] for t in C["una_a_una"]["detalle"]]
    assert leido == sorted(leido)


def test_la_correccion_de_medios_cambia_el_canal_que_sale_primero():
    primero = {v["v"]: v["primero"] for v in C["versiones"]}
    assert primero[1] == "retail" and primero[2] == "buscador" and primero[3] == "buscador"


def test_la_version_tres_deja_fuera_la_semana_abierta():
    v2 = {f["canal"]: f for f in C["versiones"][1]["tabla"]}
    v3 = {f["canal"]: f for f in C["versiones"][2]["tabla"]}
    assert all(v3[c]["gasto_eur"] < v2[c]["gasto_eur"] for c in v2)


def test_el_programa_no_puede_salir_de_las_fuentes():
    with pytest.raises(ImportError):
        medicion.ejecutar("import os\nresultado = []")
    with pytest.raises(NameError):
        medicion.ejecutar("resultado = open('/etc/passwd').read()")


def test_las_fuentes_dan_siempre_las_mismas_filas():
    a, b = medicion.Fuentes(), medicion.Fuentes()
    assert a.gasto_semanal_campana("social", "soc-03") == b.gasto_semanal_campana("social", "soc-03")
    assert a.ventas_semanales_por_canal() == b.ventas_semanales_por_canal()


def test_el_tiempo_del_programa_cuenta_cada_espera_y_un_bloque_en_paralelo_como_una():
    _, fuentes = medicion.ejecutar(medicion.programa())
    assert fuentes.esperas == 8 and len(fuentes.llamadas) == 23
    assert C["un_programa"]["esperas"] == 8 and C["una_a_una"]["esperas"] == C["una_a_una"]["llamadas_a_fuentes"]


def test_el_programa_no_pide_dos_veces_lo_mismo():
    _, fuentes = medicion.ejecutar(medicion.programa())
    assert len(fuentes.llamadas) == len(set(fuentes.llamadas))

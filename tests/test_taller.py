"""El taller funciona en el navegador, así que sus reglas están escritas dos veces. Estas pruebas ejecutan las de la página
con Node y las comparan con las de Python, caso por caso."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from circuito import calculo, descubrir, taller

RAIZ = Path(__file__).resolve().parent.parent
G = calculo.cargar()
S = G["supuestos"]
D = taller.datos(G)
RECETAS = descubrir.leer_recetas()
NODE = shutil.which("node")
NUEVOS = [
    {"nombre": "Informe mensual de inversión para dirección", "veces": 4, "minutos": 180, "termina": "documento", "dato": "cliente", "contrato": True, "dolor": "tarda"},
    {"nombre": "Recomendación de presupuesto anual", "veces": 2, "minutos": 300, "termina": "decisión", "dato": "cliente", "contrato": True, "dolor": "devuelven"},
    {"nombre": "Segmentos del CRM para una campaña", "veces": 8, "minutos": 200, "termina": "documento", "dato": "cliente_personal", "contrato": False, "dolor": "tarda"},
    {"nombre": "Cartel para la fiesta de verano", "veces": 1, "minutos": 60, "termina": "idea", "dato": "interno", "contrato": True, "dolor": "arrancar"},
    {"nombre": "Parte semanal de incidencias de facturación", "veces": 5, "minutos": 45, "termina": "documento", "dato": "interno", "contrato": True, "dolor": "fallos"},
    {"nombre": "Resultado de la medición explicado a medios", "veces": 6, "minutos": 90, "termina": "decisión", "dato": "cliente", "contrato": True, "dolor": "otro_equipo"},
]


def en_la_pagina(funcion: str, *argumentos: object) -> object:
    """Ejecuta una función de taller.js con Node y devuelve lo que responde."""
    programa = ("const T=require(process.argv[1]);const a=JSON.parse(process.argv[2]);"
                f"process.stdout.write(JSON.stringify(T.{funcion}.apply(null,a)));")
    salida = subprocess.run([NODE, "-e", programa, str(RAIZ / "circuito" / "taller.js"), json.dumps(argumentos)],
                            capture_output=True, text=True, check=True)
    return json.loads(salida.stdout)


def en_la_pagina_muchas(funcion: str, casos: list[list]) -> list:
    """Lo mismo para muchos casos de una vez, que arrancar Node por cada uno es lento."""
    programa = ("const T=require(process.argv[1]);const c=JSON.parse(process.argv[2]);"
                f"process.stdout.write(JSON.stringify(c.map(a=>T.{funcion}.apply(null,a))));")
    salida = subprocess.run([NODE, "-e", programa, str(RAIZ / "circuito" / "taller.js"), json.dumps(casos)],
                            capture_output=True, text=True, check=True)
    return json.loads(salida.stdout)


con_node = pytest.mark.skipif(NODE is None, reason="hace falta Node para ejecutar las reglas de la página")


def todos_los_trabajos() -> list[dict]:
    return [t for e in D["equipos"].values() for t in e["trabajos"]] + NUEVOS


@con_node
def test_la_pagina_y_el_codigo_miran_igual_cada_trabajo():
    for t in todos_los_trabajos():
        assert en_la_pagina("mirar", t, D) == taller.mirar(t, RECETAS, S), t["nombre"]


@con_node
def test_la_pagina_y_el_codigo_ordenan_igual_y_dan_la_misma_hoja_de_ruta():
    for equipo, e in D["equipos"].items():
        trabajos = e["trabajos"] + NUEVOS[:3]
        orden = taller.ordenar(trabajos, RECETAS, S)
        assert en_la_pagina("ordenar", trabajos, D) == orden, equipo
        assert en_la_pagina("hojaDeRuta", orden) == taller.hoja_de_ruta(orden), equipo


@con_node
@pytest.mark.parametrize(("antes", "despues", "corregidas", "revisor"), [
    ([60] * 12, [30] * 12, 1, True), ([60] * 12, [30] * 12, 5, True), ([60] * 12, [55] * 12, 0, True), ([60] * 5, [20] * 5, 0, True),
    ([60] * 12, [30] * 12, 0, False), ([], [], 0, True), ([62, 58, 65, 60, 55, 63, 61, 59, 64, 57], [31, 28, 35, 27, 30, 33, 29, 26, 34, 30], 1, True),
])
def test_la_pagina_y_el_codigo_deciden_igual_lo_que_automatiza(antes, despues, corregidas, revisor):
    assert en_la_pagina("decidirAutomatiza", antes, despues, corregidas, revisor, D["s"]) == taller.decidir_automatiza(antes, despues, corregidas, revisor, S)


@con_node
@pytest.mark.parametrize("cambios", [
    {}, {"seguidas": False}, {"revisor": False}, {"pares": 8, "preferidas": 8}, {"pares": 10, "preferidas": 8}, {"dobles": 3, "acuerdos": 3},
    {"dobles": 6, "acuerdos": 3}, {"pares": 21, "preferidas": 11}, {"vueltas_despues": 2.9}, {"min_despues": 260}, {"pares": 0, "preferidas": 0, "cambio": 0},
])
def test_la_pagina_y_el_codigo_deciden_igual_lo_que_aumenta(cambios):
    p = {"revisor": True, "seguidas": True, "pares": 14, "preferidas": 11, "dobles": 6, "acuerdos": 5, "vueltas_antes": 2.4, "vueltas_despues": 1.6,
         "min_antes": 150, "min_despues": 165, "cambio": 5, **cambios}
    assert en_la_pagina("decidirAumenta", p, D["s"]) == taller.decidir_aumenta(p, S)


@con_node
@pytest.mark.parametrize(("pares", "preferidas"), [(12, 10), (14, 11), (8, 6), (21, 11), (10, 10), (10, 8), (30, 22)])
def test_la_probabilidad_de_azar_es_la_misma_en_la_pagina(pares, preferidas):
    assert en_la_pagina("azar", pares, preferidas) == pytest.approx(calculo.azar(pares, preferidas), abs=1e-12)


@con_node
@pytest.mark.parametrize(("usos", "antes", "despues", "coste"), [(36, 95, 31, 0.42), (70, 35, 14, 0.08), (5, 60, 50, 1.0), (60, 45, 19, 0.21)])
def test_la_cuenta_del_valor_es_la_misma_en_la_pagina(usos, antes, despues, coste):
    assert en_la_pagina("cuenta", usos, antes, despues, coste, D["s"]) == taller.cuenta(usos, antes, despues, coste, S)


def test_el_taller_usa_las_mismas_reglas_que_el_programa():
    """Lo que decide el taller para un piloto real coincide con lo que decide el programa para ese mismo piloto."""
    for p in G["pilotos"]:
        if p["revisor"] and p["dato_permitido"]:
            mio = taller.decidir_automatiza(p["antes"][:len(p["despues"])] or p["antes"], p["despues"], p["corregidas"], True, S)
            suyo = next(f for f in calculo.pilotos(G)["pilotos"] if f["id"] == p["id"])
            if len(p["antes"]) >= len(p["despues"]):
                assert mio["correcciones_pct"] == suyo["correcciones_pct"]
    for p in G["pilotos_aumento"]:
        assert taller.decidir_aumenta(p, S)["decision"] == next(f for f in calculo.pilotos_aumento(G)["pilotos"] if f["id"] == p["id"])["decision"]


def test_cada_dolor_lleva_a_un_verbo_de_la_guia_y_cada_verbo_tiene_su_dolor():
    verbos = [v["verbo"] for v in descubrir.leer_verbos()]
    assert sorted(v for _, _, v in taller.DOLORES) == sorted(verbos)


def test_un_trabajo_sin_receta_se_clasifica_por_en_que_termina():
    documento = taller.mirar(NUEVOS[4], RECETAS, S)
    idea = taller.mirar(NUEVOS[3], RECETAS, S)
    assert documento["receta"] is None and documento["tipo"] == "automatiza" and documento["paso"] == "Proponlo como piloto"
    assert idea["receta"] is None and idea["tipo"] == "aumenta" and idea["paso"] == "No ahora"


# responde: parar
def test_un_dato_personal_de_cliente_deja_el_trabajo_en_espera_aunque_haya_receta():
    x = taller.mirar(NUEVOS[2], RECETAS, S)
    assert x["paso"] == "Espera al entorno del cliente" and x["donde"] == "Entorno del cliente"


def test_la_hoja_de_ruta_no_carga_mas_de_dos_casos_en_los_dos_primeros_tramos():
    for e in D["equipos"].values():
        ruta = taller.hoja_de_ruta(taller.ordenar(e["trabajos"] + NUEVOS, RECETAS, S))
        assert len(ruta) == 3 and len(ruta[0]) <= 2 and len(ruta[1]) <= 2 and len(ruta[2]) <= 3
        todos = [n for tramo in ruta for n in tramo]
        assert len(todos) == len(set(todos))


def test_la_pagina_lleva_los_datos_del_taller_y_no_llama_a_nadie():
    html = (RAIZ / "docs" / "equipo.html").read_text(encoding="utf-8")
    js = (RAIZ / "circuito" / "taller.js").read_text(encoding="utf-8")
    assert "window.TALLER=" in html and 'id="t-ruta"' in html
    for prohibido in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket"):
        assert prohibido not in js


@con_node
@pytest.mark.parametrize("fichero", ["taller.js", "guia.js", "asistente.js"])
def test_el_codigo_de_la_pagina_no_tiene_errores_de_sintaxis(fichero):
    salida = subprocess.run([NODE, "--check", str(RAIZ / "circuito" / fichero)], capture_output=True, text=True)
    assert salida.returncode == 0, salida.stderr


@con_node
def test_un_caso_que_pasa_el_liston_puede_no_compensar_todavia():
    """Cuatro usos al mes no pagan el mantenimiento de una receta. El taller lo dice en vez de esconderlo."""
    c = en_la_pagina("cuenta", 4, 60, 30, 0.3, D["s"])
    assert c == taller.cuenta(4, 60, 30, 0.3, S) and c["neto_eur"] < 0


@con_node
def test_la_pagina_redondea_como_python_tambien_en_los_empates():
    """3 veces 65 minutos son 3,25 horas. Python lo deja en 3,2 y un redondeo ingenuo en la página daría 3,3."""
    casos = [(3.25, 1), (0.125, 2), (2.5, 0), (3.5, 0), (-1.5, 0), (-2.5, 0), (1.005, 2), (2.675, 2), (0.35, 1), (32.45, 1), (0.05, 1),
             (62.5, 0), (6.25, 1), (1234.5, 0), (0.0, 1), (17.449999, 1), (99.95, 1), (1e-9, 3)]
    casos += [(veces * minutos / 60, 1) for veces in range(1, 60) for minutos in (5, 15, 25, 35, 45, 65, 95, 125)]
    assert en_la_pagina_muchas("redondea", [list(c) for c in casos]) == [round(x, d) for x, d in casos]


@con_node
@pytest.mark.parametrize(("parte", "total"), [(1, 16), (1, 8), (3, 8), (5, 14), (7, 16), (0, 5), (5, 0), (11, 21), (1, 3)])
def test_los_porcentajes_son_los_mismos_en_la_pagina(parte, total):
    assert en_la_pagina("pct", parte, total) == calculo.pct(parte, total)


@con_node
def test_la_pagina_ordena_los_nombres_como_python():
    nombres = ["Zeta", "alfa", "Ámbar", "😀 informe", " raro", "Informe", "informe", "Ñu", "1 plan", " plan"]
    trabajos = [{**NUEVOS[4], "nombre": n} for n in nombres]
    assert [x["nombre"] for x in en_la_pagina("ordenar", trabajos, D)] == [x["nombre"] for x in taller.ordenar(trabajos, RECETAS, S)]


@con_node
@pytest.mark.parametrize(("valor", "minimo", "defecto", "esperado"), [
    ("1,5", 1, 1, 1.5), ("1e309", 0, 0, 0), ("", 1, 7, 7), ("abc", 0, 3, 3), ("-4", 1, 1, 1), ("999999999", 0, 0, 100000), (None, 0, 2, 2), ("0", 0, 5, 0),
])
def test_un_numero_escrito_a_mano_nunca_rompe_la_cuenta(valor, minimo, defecto, esperado):
    assert en_la_pagina("numero", valor, minimo, defecto) == esperado


@con_node
def test_lo_guardado_en_el_navegador_se_limpia_antes_de_usarlo():
    bueno = {"nombre": "Informe", "veces": 4, "minutos": 60, "termina": "documento", "dato": "interno", "contrato": True, "dolor": "tarda"}
    sucio = {"v": 2, "actual": "Medios", "equipos": {
        "Medios": {"trabajos": [None, 7, {"nombre": 3}, bueno, dict(bueno), {**bueno, "nombre": "__proto__", "veces": "x", "termina": "<b>", "dato": "nada", "dolor": "?"}],
                   "barrera": "<img src=x onerror=alert(1)>", "caso": "no existe",
                   "medidas": {"Informe": {"filas": [None, {"antes": "60", "despues": "1e400", "corregido": 1}, {"preferida": 1, "doble": "quizá"}],
                                           "coste": "\"><img src=x onerror=alert(1)>", "usos": 0, "va": -3},
                               "__proto__": {"filas": []}, "Fantasma": {"filas": []}, "constructor": 5}},
        "__proto__": {"trabajos": []}, "Equipo inventado": {"trabajos": [bueno]}}}
    limpio = en_la_pagina("limpiar", sucio, D)
    medios = limpio["equipos"]["Medios"]
    assert list(limpio["equipos"]) == ["Medios"] and limpio["actual"] == "Medios"
    assert [t["nombre"] for t in medios["trabajos"]] == ["Informe", "__proto__"]          # sin nulos, sin repetidos
    raro = medios["trabajos"][1]
    assert (raro["veces"], raro["termina"], raro["dato"], raro["dolor"]) == (1, "documento", "interno", "tarda")
    assert medios["barrera"] == D["equipos"]["Medios"]["barrera"] and medios["caso"] is None
    m = medios["medidas"]["Informe"]
    assert "Fantasma" not in medios["medidas"] and "constructor" not in medios["medidas"]
    assert m["coste"] == 0.3 and m["usos"] == 0 and m["va"] == 0 and len(m["filas"]) == 2
    assert m["filas"][0] == {"antes": 60, "despues": 1, "corregido": True} and m["filas"][1]["doble"] == ""
    assert "<" not in json.dumps(limpio)
    for roto in (None, 5, "x", [], {}, {"equipos": None}, {"equipos": {"Medios": None}}, {"actual": "Medios", "equipos": {"__proto__": {}}}):
        assert en_la_pagina("limpiar", roto, D) is None


@con_node
def test_cero_usos_al_mes_es_cero_y_no_un_dato_que_falta():
    assert en_la_pagina("cuenta", 0, 60, 30, 0.3, D["s"]) == taller.cuenta(0, 60, 30, 0.3, S)
    assert en_la_pagina("medidaNueva")["usos"] is None


@con_node
def test_la_probabilidad_de_azar_sigue_siendo_exacta_con_muchas_comparaciones():
    for pares, preferidas in [(60, 30), (200, 120), (500, 260), (1000, 500)]:
        assert en_la_pagina("azar", pares, preferidas) == pytest.approx(calculo.azar(pares, preferidas), rel=1e-12)

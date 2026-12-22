"""El asistente es un guion con reglas que corre en el navegador. Estas pruebas ejecutan conversaciones enteras con Node y comprueban
que la respuesta final es la misma que calcula Python, que no se inventa nada y que la ficha no lleva a ninguna persona."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from circuito import asistente, calculo, descubrir, taller

RAIZ = Path(__file__).resolve().parent.parent
G = calculo.cargar()
S = G["supuestos"]
D = asistente.datos(G)
TD = taller.datos(G)
RES = {r["id"]: r for r in descubrir.resultados(G)}
RECETAS = descubrir.leer_recetas()
NODE = shutil.which("node")
con_node = pytest.mark.skipif(NODE is None, reason="hace falta Node para ejecutar el código de la página")
JS = (RAIZ / "circuito" / "asistente.js").read_text(encoding="utf-8")


def en_la_pagina(funcion: str, *argumentos: object) -> object:
    programa = ("const A=require(process.argv[1]);const [f,a,D,TD]=JSON.parse(require('fs').readFileSync(0,'utf8'));"
                "const r=f==='conversar'?A.conversar(a[0],D,TD):A[f].apply(null,a);console.log(JSON.stringify(r===undefined?null:r));")
    salida = subprocess.run([NODE, "-e", programa, str(RAIZ / "circuito" / "asistente.js")], input=json.dumps([funcion, argumentos, D, TD]),
                            capture_output=True, text=True, check=True)
    return json.loads(salida.stdout)


def conversar(*mensajes: dict) -> tuple[list[dict], dict]:
    """Devuelve lo que contesta el asistente en el último turno y el estado en que queda."""
    r = en_la_pagina("conversar", list(mensajes))
    return r["turnos"][-1], r["estado"]


def final(*mensajes: dict) -> dict:
    ultimo, _ = conversar(*mensajes)
    hechas = [x for x in ultimo if x["tipo"] == "final"]
    assert hechas, [x["texto"] for x in ultimo]
    return hechas[0]["datos"]


def test_cada_trabajo_conocido_lleva_su_respuesta_calculada():
    for t in D["tareas"]:
        for v in t["verbos"]:
            assert D["resultados"][f"{t['id']}-{v}"]["cadena"] == RES[f"{t['id']}-{v}"]["cadena"]
    assert len(D["resultados"]) == len(RES)


def test_cada_queja_lleva_a_un_dolor_del_taller_y_a_un_verbo_de_la_guia():
    verbos = {v["verbo"] for v in descubrir.leer_verbos()}
    assert [d["id"] for d in D["dolores"]] == [x["id"] for x in TD["dolores"]]
    assert {d["verbo"] for d in D["dolores"]} <= verbos
    assert all(d["r"] for d in D["dolores"])


def test_las_cifras_del_triaje_salen_de_los_supuestos():
    t, s = asistente.triaje(G), S["triaje"]
    assert t["sesiones_mes"] == s["personas_expertas"] * s["sesiones_mes_por_persona"]
    assert t["primer_contacto_mes"] + t["sesiones_que_quedan"] == t["sesiones_mes"]
    assert t["horas_que_cambian_de_uso_mes"] == round(t["primer_contacto_mes"] * s["minutos_sesion"] / 60, 1)
    assert t["prudente"]["primer_contacto_mes"] == round(t["primer_contacto_mes"] * s["absorcion_prudente"]) < t["primer_contacto_mes"]
    assert "euros" not in json.dumps(t)


def test_lo_que_vuelve_de_los_equipos_se_cuenta_sobre_los_pilotos_y_las_busquedas():
    c = asistente.circular(G)
    assert c["pilotos"] == len(G["origen_pilotos"]) == len(G["pilotos"]) + len(G["pilotos_aumento"])
    assert c["pilotos_de_busqueda"] == sum(1 for o in G["origen_pilotos"].values() if o == "busqueda")
    assert 0 < c["busquedas_con_receta_de_otro_equipo"] <= c["busquedas_con_receta"]
    assert c["correcciones_de_otro_equipo"] <= c["correcciones"]


def test_las_instrucciones_nombran_cada_receta_y_cada_regla():
    texto = asistente.instrucciones(G)
    for r in RECETAS:
        assert r["nombre"] in texto, r["id"]
    for regla in asistente.REGLAS:
        assert regla in texto
    for v in descubrir.leer_verbos():
        assert v["verbo"] in texto
    assert asistente.RITMO in texto and "### Un ejemplo" in texto and "recetas          " in texto
    cadena = RES["T01-cuestiona"]["cadena"]   # el ejemplo de las instrucciones es un caso de verdad del catálogo
    assert ", ".join(p["llamada"] for p in cadena) in texto and RES["T01-cuestiona"]["paso"] == "Súmate al piloto"


@con_node
def test_cada_trabajo_conocido_acaba_en_la_misma_cadena_que_calcula_python():
    for t in D["tareas"]:
        for v in t["verbos"]:
            f = final({"slot": "tarea", "valor": t["id"]}, {"slot": "verbo", "valor": v}) if len(t["verbos"]) > 1 else final({"slot": "tarea", "valor": t["id"]})
            r = RES[f"{t['id']}-{v}"]
            assert [p["id"] for p in f["res"]["cadena"]] == [p["id"] for p in r["cadena"]]
            assert (f["res"]["paso"], f["res"]["tipo"], f["res"]["frase"]) == (r["paso"], r["tipo"], r["frase"])
            assert f["ficha"]["salida"] == asistente.salida_de(r["paso"]) and f["ficha"]["equipo"] == t["eq"]


@con_node
def test_un_trabajo_nuevo_se_mira_con_las_reglas_del_taller():
    for nombre, dolor, termina, dato, veces in [("Parte de incidencias de facturación", "fallos", "documento", "interno", 4),
                                                 ("Recomendación de inversión anual", "devuelven", "decisión", "cliente", 2),
                                                 ("Cartel de la fiesta", "arrancar", "idea", "interno", 1)]:
        f = final({"slot": "otro", "valor": 1}, {"texto": nombre}, {"slot": "equipo", "valor": "Cuentas"}, {"slot": "dolor", "valor": dolor},
                  {"slot": "termina", "valor": termina}, {"slot": "dato", "valor": dato}, {"slot": "veces", "valor": veces})
        m = taller.mirar({"nombre": nombre, "veces": veces, "minutos": 60, "termina": termina, "dato": dato, "contrato": True, "dolor": dolor}, RECETAS, S)
        assert (f["res"]["paso"], f["res"]["tipo"], [p["id"] for p in f["res"]["cadena"]]) == (m["paso"], m["tipo"], [m["receta"]] if m["receta"] else []), nombre
        assert f["ficha"]["entrada"] == "libre" and f["ficha"]["trabajo"] == nombre
        r = next((x for x in RECETAS if x["id"] == m["receta"]), None)
        dato_final = max([dato] + ([r["toca"]] if r else []), key=calculo.ORDEN_DATO.index)
        assert (f["res"]["entorno"], f["res"]["dato"], f["res"]["medida"]) == (m["donde"], dato_final, D["medida"][m["tipo"]]), nombre
        assert [a[1] for a in f["res"]["antes"]] == [True, True, bool(r)], nombre


@con_node
def test_de_una_frase_saca_el_trabajo_sin_preguntar_de_mas():
    f = final({"texto": "quiero que me cuestionen el reparto de presupuesto del trimestre antes de enseñarlo"})
    assert [p["id"] for p in f["res"]["cadena"]] == [p["id"] for p in RES["T01-cuestiona"]["cadena"]]
    ultimo, estado = conversar({"texto": "soy de cuentas y me paso el lunes montando el parte de incidencias de facturación, un informe interno, cada semana"})
    assert estado["slots"]["equipo"] == "Cuentas" and estado["slots"]["dato"] == "interno" and estado["slots"]["veces"] == 4.3
    assert ultimo[0]["slot"] == "trabajo" and ultimo[0]["opciones"][-1]["slot"] == "otro"   # lo único que le falta es qué trabajo es


@con_node
def test_cuando_un_trabajo_tiene_dos_caminos_lo_pregunta():
    ultimo, _ = conversar({"texto": "el informe semanal de resultados de campaña"})
    assert ultimo[0]["tipo"] == "pregunta" and ultimo[0]["slot"] == "verbo" and "dos caminos" in ultimo[0]["texto"]
    tipos = {final({"texto": "el informe semanal de resultados de campaña"}, {"slot": "verbo", "valor": o["valor"]})["res"]["tipo"] for o in ultimo[0]["opciones"]}
    assert tipos == {"automatiza", "aumenta"}


@con_node
def test_si_no_entiende_lo_dice_y_no_se_inventa_una_receta():
    primero, _ = conversar({"texto": "asdf qwer"})
    segundo, _ = conversar({"texto": "asdf qwer"}, {"texto": "zx"})
    assert primero[0]["tipo"] == segundo[0]["tipo"] == "no_entiendo"
    assert [o["slot"] for o in segundo[0]["opciones"]] == ["nombre", "humano"]
    tercero, estado = conversar({"texto": "asdf qwer"}, {"texto": "zx"}, {"slot": "humano", "valor": 1})
    assert tercero[0]["slot"] == "equipo" and not estado["listo"]   # antes de dejar constancia pregunta de qué equipo es
    cuarto, estado = conversar({"texto": "asdf qwer"}, {"texto": "zx"}, {"slot": "humano", "valor": 1}, {"slot": "equipo", "valor": "Cuentas"})
    ficha = cuarto[0]["datos"]["ficha"]
    assert cuarto[0]["tipo"] == "humano" and estado["listo"]
    assert (ficha["salida"], ficha["recetas"], ficha["equipo"], ficha["trabajo"]) == ("no_entendido", [], "Cuentas", "asdf qwer")   # lo primero que escribió, no lo último


# responde: parar
@con_node
def test_con_datos_personales_para_en_ese_momento():
    aviso, estado = conversar({"slot": "otro", "valor": 1}, {"texto": "ordenar las fichas de pacientes"})
    assert aviso[0]["tipo"] == "humano" and aviso[0]["slot"] == "equipo" and "datos personales" in aviso[0]["texto"] and not estado["listo"]
    ultimo, estado = conversar({"slot": "otro", "valor": 1}, {"texto": "ordenar las fichas de pacientes"}, {"slot": "equipo", "valor": "Salud"})
    assert [x["tipo"] for x in ultimo] == ["humano"] and estado["listo"]   # ni una pregunta más y ninguna receta
    assert ultimo[0]["datos"]["ficha"] == {"equipo": "Salud", "entrada": "libre", "trabajo": "ordenar las fichas de pacientes", "tipo": None,
                                           "dato": "cliente_personal", "salida": "parado_por_dato", "recetas": [], "utilidad": None}
    pulsado, _ = conversar({"slot": "otro", "valor": 1}, {"texto": "cuadro de mando de socios"}, {"slot": "equipo", "valor": "Cuentas"}, {"slot": "dolor", "valor": "tarda"},
                           {"slot": "termina", "valor": "documento"}, {"slot": "dato", "valor": "cliente_personal"})
    assert [x["tipo"] for x in pulsado] == ["humano"] and pulsado[0]["datos"]["ficha"]["salida"] == "parado_por_dato"
    conocido, _ = conversar({"slot": "tarea", "valor": "T09"})   # un trabajo apuntado que toca datos personales enseña su tarjeta y el aviso
    assert [x["tipo"] for x in conocido] == ["final", "humano"] and conocido[0]["datos"]["ficha"]["salida"] == "parado_por_dato"


@con_node
def test_la_palabra_cliente_no_es_un_dato_personal():
    for texto in ("soy de cuentas y tengo que hacer un seguimiento de facturas del cliente", "estoy limpiando una encuesta de satisfacción de clientes",
                  "no lleva datos personales del cliente", "tengo que revisar el plan de medios de Telefónica"):
        assert conversar({"texto": texto})[1]["slots"]["dato"] != "cliente_personal", texto
    assert conversar({"texto": "tengo que cruzar el CRM con correos"})[1]["slots"]["dato"] == "cliente_personal"


@con_node
def test_una_correccion_deshace_lo_ultimo():
    ultimo, estado = conversar({"slot": "dolor", "valor": "tarda"}, {"slot": "equipo", "valor": "Medios"}, {"texto": "no, perdón"})
    assert estado["slots"]["equipo"] is None and estado["slots"]["dolor"] == "tarda"
    assert ultimo[-1]["slot"] == "equipo"
    ultimo, estado = conversar({"texto": "resumen de competencia"}, {"texto": "no, es otro"})
    assert not estado["listo"] and ultimo[0]["slot"] == "trabajo"
    ultimo, estado = conversar({"texto": "el acta de la reunión"}, {"texto": "no, es otro"})   # ante una lista de trabajos, es como pulsar que es otro
    assert ultimo[0]["slot"] == "nombre" and estado["literal"]


@con_node
def test_empezar_por_no_no_es_corregir():
    _, estado = conversar({"slot": "equipo", "valor": "Cuentas"}, {"texto": "no tengo tiempo para nada"})
    assert estado["slots"]["equipo"] == "Cuentas" and estado["slots"]["dolor"] == "tarda"
    ultimo, estado = conversar({"slot": "dolor", "valor": "tarda"}, {"slot": "equipo", "valor": "Cuentas"}, {"slot": "otro", "valor": 1}, {"texto": "no"})
    assert estado["slots"]["equipo"] == "Cuentas" and not estado["literal"] and ultimo[-1]["slot"] == "trabajo"


@con_node
@pytest.mark.parametrize("texto", ["resumen de marca", "informe de marca", "informe de datos", "informe de ventas", "analizar una encuesta", "revisar material",
                                   "adaptar formatos", "informe de campaña", "el acta de la reunión", "tengo que redactar un folleto para médicos a partir de referencias"])
def test_dos_palabras_corrientes_no_bastan_para_dar_un_trabajo_por_bueno(texto):
    ultimo, estado = conversar({"texto": texto})
    assert not estado["listo"] and ultimo[0]["slot"] == "trabajo" and ultimo[0]["opciones"][-1]["slot"] == "otro", texto
    assert "«" not in ultimo[0]["texto"]   # no enseña las raíces que ha reconocido


@con_node
def test_lo_que_pide_la_persona_elige_entre_trabajos_parecidos():
    ultimo, _ = conversar({"texto": "me atasco con la hoja en blanco cuando llega un briefing"})
    assert [o["valor"] for o in ultimo[0]["opciones"][:-1]] == ["T11"]
    ultimo, estado = conversar({"texto": "saco el retorno por canal y luego Medios no cambia nada"})
    assert "T28" in [o["valor"] for o in ultimo[0]["opciones"]] and estado["slots"]["dolor"] == "otro_equipo" and estado["slots"]["equipo"] is None
    _, estado = conversar({"texto": "siempre me lo devuelven y no tengo tiempo"})
    assert estado["slots"]["dolor"] is None   # dos quejas empatadas no se resuelven a ciegas


@con_node
def test_una_queja_sin_trabajo_no_se_toma_por_el_nombre_de_un_trabajo():
    ultimo, estado = conversar({"texto": "no tengo tiempo para nada"})
    assert ultimo[0]["slot"] == "equipo" and not estado["literal"] and estado["slots"]["nombre"] is None


@con_node
@pytest.mark.parametrize("texto,dice", [("¿puedo meter aquí los datos de mi cliente?", "No pegues aquí datos"),
                                        ("¿esto va a escribir los copys por mí o me va a quitar el trabajo?", "Eso no lo decide un asistente"),
                                        ("I need help with the client briefing", "solo reconozco español")])
def test_las_preguntas_sobre_el_asistente_se_contestan_antes_de_buscar_un_trabajo(texto, dice):
    ultimo, estado = conversar({"texto": texto})
    assert dice in ultimo[0]["texto"] and estado["slots"]["tarea"] is None and not estado["listo"]


@con_node
def test_el_equipo_se_reconoce_por_cualquiera_de_sus_palabras_y_solo_donde_toca():
    _, estado = conversar({"slot": "otro", "valor": 1}, {"texto": "parte de incidencias"}, {"texto": "datos"})
    assert estado["slots"]["equipo"] == "Datos y medición"
    _, estado = conversar({"texto": "soy de cuentas y cruzo datos de medios cada semana"})
    assert estado["slots"]["equipo"] == "Cuentas"
    _, estado = conversar({"texto": "tengo que revisar el plan de medios antes de mandarlo"})
    assert estado["slots"]["tarea"] == "T03"   # lo encuentra por el trabajo, no porque diga medios


@con_node
def test_un_nombre_propio_no_llega_a_la_ficha():
    _, estado = conversar({"slot": "otro", "valor": 1}, {"texto": "preparar la propuesta para Banco Santander"})
    assert estado["slots"]["nombre"] == "preparar la propuesta para [nombre]" and estado["quitado"]
    f = final({"texto": "tengo que revisar el plan de medios de Telefónica antes de mandarlo"})
    assert "Telef" not in json.dumps(f["ficha"], ensure_ascii=False)
    _, estado = conversar({"slot": "otro", "valor": 1}, {"texto": "montar el Excel de Medios"})
    assert estado["slots"]["nombre"] == "montar el Excel de Medios"
    _, estado = conversar({"slot": "otro", "valor": 1}, {"texto": "facturación"})
    assert estado["slots"]["nombre"] == "facturación"   # un nombre de una sola palabra vale cuando se ha pedido el nombre


@con_node
def test_en_salud_recuerda_la_revision_medico_legal():
    ultimo, _ = conversar({"texto": "me lo devuelven de médico-legal"})
    assert ultimo[0]["tipo"] == "final" and "sigue siendo obligatoria" in ultimo[0]["texto"]


@con_node
def test_la_ficha_no_lleva_a_ninguna_persona():
    f = final({"slot": "dolor", "valor": "no_se_usa"}, {"slot": "equipo", "valor": "Datos y medición"}, {"slot": "tarea", "valor": "T07"})["ficha"]
    assert set(f) == {"equipo", "entrada", "trabajo", "tipo", "dato", "salida", "recetas", "utilidad"}
    sucia = {"v": 1, "fichas": [dict(f, nombre="Ana", cliente="Banco", cuando=5), {"salida": "otra"}, None, dict(f, equipo="__proto__", recetas=["R1", "<b>", 3])]}
    limpia = en_la_pagina("limpiaCola", sucia, D["equipos"])
    assert len(limpia) == 2 and all(set(x) == set(f) | {"cuando"} for x in limpia)
    assert limpia[1]["equipo"] is None and limpia[1]["recetas"] == ["R1"]
    for rota in (None, [], {"v": 2, "fichas": [f]}, {"v": 1, "fichas": "x"}):
        assert en_la_pagina("limpiaCola", rota, D["equipos"]) == []
    assert len(en_la_pagina("limpiaCola", {"v": 1, "fichas": [f] * 200}, D["equipos"])) == 60
    assert en_la_pagina("limpiaCola", {"v": 1, "fichas": [None] * 60 + [f]}, D["equipos"]) == []   # corta antes de limpiar, para no recorrer una lista enorme


@con_node
@pytest.mark.parametrize("texto,veces,minutos", [("dos veces por semana", 8.6, None), ("cada lunes, media hora", 4.3, 30), ("una vez al mes", 1, None),
                                                 ("cada dos semanas un par de horas", 2.1, 120), ("a diario 45 minutos", 20, 45), ("1,5 horas", None, 90), ("cada trimestre", 0.3, None), ("una hora y media", None, 90),
                                                 ("dos horas y media", None, 150), ("cada quincena", 2, None), ("el reparto del trimestre", None, None),
                                                 ("cuando toca", None, None)])
def test_entiende_cada_cuanto_y_cuanto_dura(texto, veces, minutos):
    assert en_la_pagina("frecuencia", texto) == veces
    assert en_la_pagina("duracion", texto) == minutos


@con_node
def test_un_paso_no_cambia_el_estado_que_recibe():
    estado = en_la_pagina("nuevo")
    r = en_la_pagina("paso", estado, {"slot": "dolor", "valor": "tarda"}, D, TD)
    assert r["estado"]["slots"]["dolor"] == "tarda" and estado["slots"]["dolor"] is None


def test_la_portada_lleva_al_asistente_con_la_frase_ya_escrita():
    portada = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    assert portada.index('class="entrada"') < portada.index("Dos entradas")   # es lo primero que se ve
    assert '<form class="libre" action="equipo.html#asistente" method="get">' in portada and 'name="di"' in portada
    assert portada.count('href="equipo.html?di=') == len(asistente.EJEMPLOS) and "location.search" in JS


@con_node
def test_los_ejemplos_de_la_pagina_no_acaban_en_un_no_te_entiendo():
    for frase in asistente.EJEMPLOS:
        assert conversar({"texto": frase})[0][0]["tipo"] in ("final", "pregunta"), frase


# responde: tocar
def test_la_pagina_no_llama_a_nadie_y_dice_que_no_hay_modelo():
    for prohibido in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "innerHTML=r.texto", "eval("):
        assert prohibido not in JS
    equipo, programa = ((RAIZ / "docs" / f).read_text(encoding="utf-8") for f in ("equipo.html", "programa.html"))
    assert "window.ASISTENTE=" in equipo and 'id="charla"' in equipo and "Aquí no hay ningún modelo" in equipo
    assert 'id="cola-viva"' in programa and 'id="kit"' in programa and "window.EQUIPOS=" in programa
    for texto in (equipo, programa, (RAIZ / "README.md").read_text(encoding="utf-8"), (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")):
        assert not re.search(r"sustituye (a )?las sesiones", texto)


@con_node
def test_las_palabras_de_relleno_no_se_confunden_con_un_trabajo():
    ultimo, estado = conversar({"texto": "no tengo tiempo para nada"})
    assert estado["slots"]["tarea"] is None and "He reconocido" not in ultimo[0]["texto"]


@con_node
@pytest.mark.parametrize("texto,dice", [("¿qué puedes hacer?", "No escribo el trabajo por ti"), ("hola", "No escribo el trabajo por ti"),
                                        ("I need help with the weekly report", "solo reconozco español")])
def test_si_preguntan_que_es_o_escriben_en_otro_idioma_lo_explica(texto, dice):
    ultimo, estado = conversar({"texto": texto})
    assert dice in ultimo[0]["texto"] and ultimo[1]["tipo"] == "pregunta" and ultimo[1]["opciones"]
    assert estado["fallos"] == 0 and not estado["listo"]

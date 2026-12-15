"""Descubrir el caso de cada equipo. Lee la carpeta de recetas y la guía de verbos, y combina recetas por lo que
cada una recibe y entrega. Aquí no hay ningún modelo. Las reglas son fijas y están a la vista.
"""
import json
import re
import unicodedata
from pathlib import Path

from circuito import calculo

RAIZ = Path(__file__).resolve().parent.parent
COSAS = {
    "datos_de_campaña": "los datos de la campaña", "resultado": "un resultado ya calculado", "propuesta": "una propuesta escrita",
    "notas_de_reunion": "las notas de la reunión", "acta": "el acta", "plan": "el plan", "lista_de_fallos": "la lista de fallos",
    "fuentes_publicas": "las fuentes públicas", "resumen_de_competencia": "el resumen de competencia", "estudios": "los estudios",
    "resumen_de_investigacion": "el resumen de la investigación", "briefing": "el briefing", "territorios": "cinco territorios",
    "borrador": "el borrador", "referencias_aprobadas": "las referencias aprobadas", "afirmaciones_marcadas": "las afirmaciones marcadas",
    "material_de_la_reunion": "el material de la reunión", "preguntas": "las preguntas del cliente", "objeciones": "las objeciones",
    "lectura": "la lectura del resultado", "documentos_del_cliente": "los documentos del cliente", "glosario": "el glosario",
    "datos_del_crm": "los datos del CRM", "respuestas_de_encuesta": "las respuestas de la encuesta", "pieza": "la pieza",
    "menciones": "las menciones", "lectura_de_datos": "lo que los datos pueden contestar", "ajustes_para_medios": "los cambios para el plan",
    "briefing_del_concurso": "el briefing del concurso",
}
TIPOS = {"automatiza": "Lo hace por ti", "aumenta": "Lo haces mejor"}
MEDIDA = {"automatiza": "Por el tiempo que ahorra y por las veces que hay que corregir el resultado.",
          "aumenta": "Por una comparación a ciegas del trabajo hecho con y sin la receta, y por las vueltas de revisión que evita. Nunca por horas."}


def raices(texto: str) -> set[str]:
    """Las palabras de un texto reducidas a su raíz. Sin acentos, sin palabras cortas y con seis letras como mucho."""
    plano = "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")
    return {p[:6] for p in re.split(r"[^a-zñ]+", plano) if len(p) >= 4}


def _lista(valor: str) -> list[str]:
    return [x.strip() for x in valor.split(",") if x.strip()]


def leer_recetas(carpeta: Path | None = None) -> list[dict]:
    """Una receta es una carpeta con un RECETA.md. La cabecera dice qué recibe, qué entrega y a qué verbos responde."""
    salida = []
    for ruta in sorted((carpeta or RAIZ / "recetas").glob("*/*/RECETA.md")):
        _, cabecera, cuerpo = ruta.read_text(encoding="utf-8").split("---", 2)
        c = dict(linea.split(": ", 1) for linea in cabecera.strip().splitlines())
        secciones = {t.strip(): x.strip() for t, x in re.findall(r"^## (.+)\n((?:(?!^## ).*\n?)*)", cuerpo, flags=re.M)}
        salida.append({"id": c["id"], "nombre": c["nombre"], "tipo": c["tipo"], "estado": c["estado"], "mantiene": c["mantiene"],
                       "verbos": _lista(c["verbos"]), "palabras": _lista(c["palabras"]),
                       "recibe": [[a.strip() for a in grupo.split("|")] for grupo in _lista(c["recibe"])],
                       "entrega": c["entrega"], "paso": c["paso"], "piloto": None if c["piloto"] == "ninguno" else c["piloto"], "toca": c["toca"], "firma": c["firma"], "ruta": str(ruta.parent.relative_to(RAIZ)),
                       "llamada": "/" + ruta.parent.name, "cuando": secciones["Cuándo usarla"], "hace": secciones["Qué hace"],
                       "tuyo": secciones["Lo que sigue siendo tuyo"]})
    return sorted(salida, key=lambda r: int(r["id"][1:]))


def leer_verbos() -> list[dict]:
    return json.loads((RAIZ / "guia" / "verbos.json").read_text(encoding="utf-8"))


def _afin(tarea: dict, receta: dict) -> int:
    return len(raices(tarea["trabajo"] + " " + tarea["palabras"]) & raices(" ".join(receta["palabras"])))


def componer(tarea: dict, verbo: str, recetas: list[dict]) -> dict:
    """La cadena de recetas para un trabajo y un verbo. La última es la que responde al verbo. Las anteriores
    preparan lo que esa necesita y la persona no tiene."""
    candidatas = [(_afin(tarea, r), -int(r["id"][1:]), r) for r in recetas if verbo in r["verbos"] and _afin(tarea, r) > 0]
    if not candidatas:
        return {"meta": None, "cadena": [], "falta": []}
    meta = max(candidatas, key=lambda x: x[:2])[2]
    cadena, falta, tiene = [meta], [], set(tarea["tiene"])

    def preparar(receta: dict, fondo: int) -> None:
        for grupo in receta["recibe"]:
            if tiene & set(grupo):
                continue
            previas = [r for r in recetas if r["entrega"] in grupo and r not in cadena]
            if not previas or fondo == 0:
                falta.append(grupo[0])
                continue
            # Antes una receta afín al trabajo y que se pueda alimentar con lo que ya hay. El número de receta solo desempata.
            previa = max(previas, key=lambda r: (_afin(tarea, r) > 0, all(tiene & set(gr) for gr in r["recibe"]),
                                                 _afin(tarea, r), -int(r["id"][1:])))
            cadena.insert(cadena.index(receta), previa)
            tiene.add(previa["entrega"])
            preparar(previa, fondo - 1)

    preparar(meta, 2)
    return {"meta": meta, "cadena": cadena, "falta": falta}


def frase(tarea: dict, cadena: list[dict]) -> str:
    """La frase para pegar en el portal. Las palabras clave son los verbos y el nombre de cada receta."""
    orden = ["Primero", "Después", "Por último"]
    if len(cadena) == 1:
        pasos = f"Con {cadena[0]['llamada']}, {cadena[0]['paso']}."
    else:
        marcas = [orden[0]] + [orden[1]] * (len(cadena) - 2) + [orden[2]]
        pasos = " ".join(f"{m}, con {r['llamada']}, {r['paso']}." for m, r in zip(marcas, cadena, strict=True))
    # El trabajo va tal cual, como primera frase. Unos se llaman con un verbo y otros con un nombre, y así valen los dos.
    return (f"{tarea['trabajo']}. {pasos} Es para {tarea['sirve_para']}. "
            f"Lo que queda en mis manos es {cadena[-1]['tuyo'][0].lower()}{cadena[-1]['tuyo'][1:]}")


def _piloto(g: dict, ident: str | None) -> dict | None:
    if not ident:
        return None
    todos = calculo.pilotos(g)["pilotos"] + calculo.pilotos_aumento(g)["pilotos"]
    return next((p for p in todos if p["id"] == ident), None)


def resultado(g: dict, tarea: dict, verbo: str, recetas: list[dict]) -> dict:
    """Todo lo que la persona ve al terminar. Qué recetas, en qué orden, con qué frase, dónde corre y qué paso sigue."""
    c = componer(tarea, verbo, recetas)
    # Una cadena corre con el dato más delicado que toque, sea el del trabajo o el de cualquiera de sus recetas.
    dato = max([tarea["dato"]] + [r["toca"] for r in c["cadena"]], key=calculo.ORDEN_DATO.index)
    donde, parado = calculo.entorno(dato, tarea["contrato_permite_portal"], g["supuestos"]["entorno_cliente_disponible"])
    # El piloto que se enseña es el de la primera receta de la cadena que aún no está publicada, que es la que decide si se
    # puede usar. Si todas lo están, el de la receta que responde al verbo. El del trabajo solo vale cuando no hay receta.
    sin_publicar = [r for r in c["cadena"] if r["estado"] != "publicada"]
    piloto = _piloto(g, (sin_publicar[0] if sin_publicar else c["meta"])["piloto"] if c["meta"] else tarea["piloto"])
    horas = round(tarea["veces_mes"] * tarea["minutos"] / 60, 1)
    # Sin receta, lo que termina en un documento que se repite se automatiza y lo que termina en un juicio se aumenta.
    sin_receta = "automatiza" if tarea["termina"] == "documento" else "aumenta"
    tipo = c["meta"]["tipo"] if c["meta"] else sin_receta
    if parado:
        paso, motivo = "Espera al entorno del cliente", "El dato no puede salir del entorno del cliente y hoy no hay dónde correr allí."
    elif c["meta"] is None and piloto and piloto["decision"] == "Parar":
        paso, motivo = "Se probó y se paró", f"El piloto no llegó al listón. {piloto['motivo']}"
    elif c["meta"] is None and piloto:
        paso, motivo = "Ya hay un piloto", f"Está en «{piloto['decision'].lower()}». {piloto['motivo']}"
    elif c["meta"] is None and tarea["veces_mes"] > 3:
        paso, motivo = "Proponlo como piloto", "No hay receta y se hace más de tres veces al mes."
    elif c["meta"] is None:
        paso, motivo = "No ahora", "No hay receta y se hace tres veces al mes o menos."
    elif c["falta"]:
        paso, motivo = "Trae lo que falta", "Hay receta, pero necesita algo que no tienes a mano."
    elif all(r["estado"] == "publicada" for r in c["cadena"]):
        paso, motivo = "Puedes usarla hoy", "Todas las recetas de la cadena están publicadas."
    elif any(r["estado"] == "propuesta" for r in c["cadena"]):
        paso, motivo = "Proponlo como piloto", "La receta está escrita y todavía no se ha medido con ningún equipo."
    else:
        paso, motivo = "Súmate al piloto", "Alguna receta de la cadena está todavía en piloto."
    return {"id": f"{tarea['id']}-{verbo}", "tarea": tarea["id"], "equipo": tarea["equipo"], "trabajo": tarea["trabajo"], "verbo": verbo,
            "tipo": tipo, "tipo_txt": TIPOS[tipo], "termina": tarea["termina"], "sirve_para": tarea["sirve_para"],
            "cadena": [{k: r[k] for k in ("id", "nombre", "tipo", "estado", "mantiene", "llamada", "paso", "hace", "entrega", "ruta", "toca", "firma")}
                       for r in c["cadena"]],
            "mezcla": len({r["tipo"] for r in c["cadena"]}) > 1, "otros_equipos": sorted({r["mantiene"] for r in c["cadena"]} - {tarea["equipo"]}),
            "falta": [COSAS[x] for x in c["falta"]], "frase": frase(tarea, c["cadena"]) if c["meta"] else None,
            "tuyo": c["meta"]["tuyo"] if c["meta"] else None, "medida": MEDIDA[tipo],
            "piloto": {k: piloto[k] for k in ("id", "decision", "motivo")} if piloto else None,
            "dato": dato, "dato_txt": calculo.DATOS[dato], "entorno": donde,
            "antes": [("El dato puede correr donde toca", not parado, f"{calculo.DATOS[dato]}. {donde}."),
                      ("El contrato con el cliente lo permite", dato in ("publico", "interno") or tarea["contrato_permite_portal"],
                       "No usa datos del cliente." if dato in ("publico", "interno") else
                       ("El contrato permite el portal del grupo." if tarea["contrato_permite_portal"] else "El contrato no permite sacar el dato.")),
                      ("Una persona responde del resultado", bool(c["meta"]), c["meta"]["firma"] + "." if c["meta"] else "Sin receta no hay quien firme.")], "parado": parado, "paso": paso, "motivo": motivo,
            "sin_receta": c["meta"] is None, "veces_mes": tarea["veces_mes"], "horas_mes": horas}


def resultados(g: dict) -> list[dict]:
    recetas = leer_recetas()
    return [resultado(g, t, v, recetas) for t in g["tareas"] for v in t["verbos"]]


def entender(texto: str, g: dict) -> tuple[str, str, list[str]] | None:
    """Lo que alguien escribe con sus palabras, llevado a un trabajo y un verbo. Devuelve también las raíces que casaron.
    Es coincidencia de palabras. No entiende nada, y por eso se enseña lo que ha entendido antes de contestar."""
    dichas = raices(texto)
    verbo = max(leer_verbos(), key=lambda v: len(dichas & raices(" ".join(v["palabras"]))))
    verbo = verbo["verbo"] if dichas & raices(" ".join(verbo["palabras"])) else None
    tareas = sorted(g["tareas"], key=lambda t: int(t["id"][1:]))  # busca en todos los equipos, igual que la página

    def casan(t: dict) -> set[str]:
        return dichas & raices(t["trabajo"] + " " + t["palabras"])

    con_verbo = [t for t in tareas if verbo in t["verbos"] and casan(t)]
    elegibles = con_verbo or [t for t in tareas if casan(t)]
    if not elegibles:
        return None
    tarea = max(elegibles, key=lambda t: (len(casan(t)), -int(t["id"][1:])))
    return tarea["id"], (verbo if verbo in tarea["verbos"] else tarea["verbos"][0]), sorted(casan(tarea))


def equipos(g: dict) -> list[dict]:
    """Cada equipo visto como cliente del programa. Quién es, dónde está en su recorrido, qué le frena y por dónde empezar."""
    embudo = {f["equipo"]: f for f in calculo.embudo(g)["equipos"]}
    barrera = {f["equipo"]: f for f in calculo.barreras(g)["equipos"]}
    usos = {a["equipo"]: a for a in calculo.recetas(g)["aportacion"]}
    todos = resultados(g)
    salida = []
    for e in g["equipos"]:
        n = e["nombre"]
        suyos = [r for r in todos if r["equipo"] == n]
        listos = [r for r in suyos if r["paso"] == "Puedes usarla hoy"]
        por_ti = sorted((r for r in suyos if r["tipo"] == "automatiza"), key=lambda r: -r["horas_mes"])
        mejor = sorted((r for r in suyos if r["tipo"] == "aumenta"), key=lambda r: -r["veces_mes"])
        primero = max(listos, key=lambda r: (r["tipo"] == "aumenta", r["veces_mes"])) if listos else None
        salida.append({"equipo": n, **g["personas"][n], "personas": e["personas"], "pct": embudo[n]["pct"],
                       "se_cae_en": embudo[n]["mayor_caida"], "puntos_caida": embudo[n]["puntos_caida"],
                       "barrera": barrera[n]["principal"], "accion": barrera[n]["accion"],
                       "por_ti": por_ti, "mejor": mejor, "listos": len(listos), "casos": len(suyos),
                       "primero": primero["id"] if primero else None, "usos_mes": usos[n]["usos"], "pct_aumenta": usos[n]["pct_aumenta"],
                       "usos_recibidos": usos[n]["usos_recibidos"]})
    return salida


def demanda(g: dict) -> dict:
    """Lo que los equipos buscan cuando descubren su caso. Lo que se pide y no tiene receta es la cola del programa."""
    por_id = {r["id"]: r for r in resultados(g)}
    filas = [{**por_id[f"{s['tarea']}-{s['verbo']}"], "sesiones": s["sesiones"]} for s in g["sesiones"]]
    total = sum(f["sesiones"] for f in filas)
    aumenta = sum(f["sesiones"] for f in filas if f["tipo"] == "aumenta")
    por_equipo = []
    for e in g["equipos"]:
        suyas = [f for f in filas if f["equipo"] == e["nombre"]]
        n = sum(f["sesiones"] for f in suyas)
        top = max(suyas, key=lambda f: f["sesiones"])
        por_equipo.append({"equipo": e["nombre"], "sesiones": n, "por_persona": round(n / e["personas"], 2),
                           "pct_aumenta": calculo.pct(sum(f["sesiones"] for f in suyas if f["tipo"] == "aumenta"), n),
                           "pct_listo": calculo.pct(sum(f["sesiones"] for f in suyas if f["paso"] == "Puedes usarla hoy"), n),
                           "mas_pedido": top["trabajo"], "mas_pedido_tipo": top["tipo"]})
    # Lo que todavía no se puede usar. Sin receta, parado por el dato, o con una receta escrita que nadie ha medido.
    huecos = sorted((f for f in filas if f["sin_receta"] or f["parado"] or f["paso"] == "Proponlo como piloto"), key=lambda f: -f["sesiones"])
    salidas: dict[str, int] = {}
    for f in filas:
        salidas[f["paso"]] = salidas.get(f["paso"], 0) + f["sesiones"]
    return {"sesiones": total, "semanas": g["semanas"], "pct_aumenta": calculo.pct(aumenta, total), "por_equipo": por_equipo,
            "huecos": [{k: f[k] for k in ("trabajo", "equipo", "verbo", "tipo", "sesiones", "paso", "motivo", "horas_mes")} for f in huecos],
            "sesiones_sin_salida": sum(f["sesiones"] for f in huecos), "pct_sin_salida": calculo.pct(sum(f["sesiones"] for f in huecos), total),
            "salidas": sorted(salidas.items(), key=lambda x: -x[1])}

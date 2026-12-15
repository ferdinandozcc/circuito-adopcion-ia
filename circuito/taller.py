"""El taller del equipo. Es la parte de la página que funciona de verdad con lo que escribe quien la abre. Un equipo apunta
su trabajo y lo que le duele de él, y sale con un orden para empezar, una hoja de ruta de 90 días y una forma de medir.

Las reglas están escritas dos veces, aquí y en `taller.js`, porque la página no tiene servidor. Una prueba ejecuta las dos
con los mismos casos y falla si dan respuestas distintas.
"""
from statistics import mean

from circuito import calculo, descubrir

# Lo que le duele a alguien de un trabajo, y el verbo de la guía que le corresponde.
DOLORES = [
    ("tarda", "Me lleva demasiado tiempo", "prepara"),
    ("fallos", "Se me escapan fallos", "comprueba"),
    ("devuelven", "Me lo devuelven o me lo discuten", "cuestiona"),
    ("opciones", "Elijo sin comparar opciones", "compara"),
    ("arrancar", "Me cuesta arrancar", "explora"),
    ("preguntas", "Me hacen preguntas que no esperaba", "anticipa"),
    ("no_se_usa", "Lo entrego y no se usa para decidir", "interpreta"),
    ("otro_equipo", "El otro equipo no puede usar lo que le paso", "traduce"),
    ("no_se_entiende", "No consigo que se entienda", "explica"),
]
VERBO_DE = {d: v for d, _, v in DOLORES}
ESFUERZO = {"Puedes usarla hoy": 1, "Súmate al piloto": 2, "Proponlo como piloto": 3, "Espera al entorno del cliente": 4, "No ahora": 5}
TRAMOS = [("Semanas 1 y 2", "Usar lo que ya existe"), ("Semanas 3 a 6", "Medir un piloto"), ("Semanas 7 a 12", "Ampliar y devolver")]


def casar(trabajo: dict, recetas: list[dict]) -> dict | None:
    """La receta que responde a lo que duele de un trabajo. La que comparte más palabras con él, entre las que tienen ese verbo."""
    verbo = VERBO_DE[trabajo["dolor"]]
    dichas = descubrir.raices(trabajo["nombre"])
    mejor, puntos = None, 0
    for r in recetas:
        n = len(dichas & descubrir.raices(" ".join(r["palabras"])))
        if verbo in r["verbos"] and n > puntos:
            mejor, puntos = r, n
    return mejor


def mirar(trabajo: dict, recetas: list[dict], s: dict) -> dict:
    """Todo lo que el taller dice de un trabajo. Qué tipo de ayuda es, con qué receta, dónde puede correr y qué paso sigue."""
    receta = casar(trabajo, recetas)
    tipo = receta["tipo"] if receta else ("automatiza" if trabajo["termina"] == "documento" else "aumenta")
    dato = max([trabajo["dato"]] + ([receta["toca"]] if receta else []), key=calculo.ORDEN_DATO.index)
    donde, parado = calculo.entorno(dato, trabajo["contrato"], s["entorno_cliente_disponible"])
    if parado:
        paso = "Espera al entorno del cliente"
    elif receta and receta["estado"] == "publicada":
        paso = "Puedes usarla hoy"
    elif receta and receta["estado"] == "en piloto":
        paso = "Súmate al piloto"
    elif trabajo["veces"] > 3:
        paso = "Proponlo como piloto"
    else:
        paso = "No ahora"
    horas = round(trabajo["veces"] * trabajo["minutos"] / 60, 1)
    return {"nombre": trabajo["nombre"], "verbo": VERBO_DE[trabajo["dolor"]], "tipo": tipo, "receta": receta["id"] if receta else None,
            "donde": donde, "paso": paso, "esfuerzo": ESFUERZO[paso], "horas_mes": horas, "veces": trabajo["veces"]}


def ordenar(trabajos: list[dict], recetas: list[dict], s: dict) -> list[dict]:
    """Primero lo que cuesta menos empezar. Dentro de eso, lo que más horas ocupa al mes."""
    vistos = [mirar(t, recetas, s) for t in trabajos]
    return sorted(vistos, key=lambda x: (x["esfuerzo"], -x["horas_mes"], x["nombre"]))


def hoja_de_ruta(ordenados: list[dict]) -> list[list[str]]:
    """Noventa días en tres tramos y dos casos como mucho en cada uno. Un equipo no puede cambiarlo todo a la vez."""
    hoy = [x["nombre"] for x in ordenados if x["paso"] == "Puedes usarla hoy"]
    piloto = [x["nombre"] for x in ordenados if x["paso"] in ("Súmate al piloto", "Proponlo como piloto")]
    return [hoy[:2], piloto[:2], hoy[2:4] + piloto[2:3]]


def decidir_automatiza(antes: list[float], despues: list[float], corregidas: int, revisor: bool, s: dict) -> dict:
    """La decisión de un caso que automatiza, con las medidas que apunta el equipo. La misma regla que usa el programa."""
    if not antes or not despues:
        return {"decision": "Seguir midiendo", "motivo": f"Hay 0 mediciones y hacen falta {s['minimo_mediciones']}.", "reduccion_pct": 0.0,
                "correcciones_pct": 0.0, "n": 0}
    n = len(despues)
    reduccion = 1 - mean(despues) / mean(antes)
    decision, motivo = calculo.decidir(reduccion, corregidas / n, n, revisor, True, s)
    return {"decision": decision, "motivo": motivo, "reduccion_pct": round(100 * reduccion, 1), "correcciones_pct": round(100 * corregidas / n, 1), "n": n}


def decidir_aumenta(p: dict, s: dict) -> dict:
    decision, motivo = calculo.decidir_aumento(p, s)
    return {"decision": decision, "motivo": motivo, "preferida_pct": calculo.pct(p["preferidas"], p["pares"]),
            "azar_pct": round(100 * calculo.azar(p["pares"], p["preferidas"]), 1) if p["pares"] else 100.0,
            "cambio_pct": calculo.pct(p["cambio"], p["pares"])}


def cuenta(usos_mes: float, antes: float, despues: float, coste_uso: float, s: dict) -> dict:
    """Lo que vale al mes un caso que automatiza. La mitad de las horas, menos lo que cuesta usarlo y mantenerlo."""
    horas = round(usos_mes * (antes - despues) / 60, 1)
    bruto = round(horas * s["coste_hora_eur"])
    mantenimiento = round(s["mantenimiento_horas_mes"] * s["coste_hora_eur"])
    return {"horas_mes": horas, "bruto_eur": bruto, "mantenimiento_eur": mantenimiento,
            "neto_eur": round(bruto * s["realizacion"] - usos_mes * coste_uso - mantenimiento)}


def datos(g: dict) -> dict:
    """Lo que la página necesita para que el taller funcione sin servidor."""
    recetas = descubrir.leer_recetas()
    barrera = {f["equipo"]: f for f in calculo.barreras(g)["equipos"]}
    dolor_de = {v: d for d, _, v in DOLORES}
    equipos = {}
    for e in g["equipos"]:
        suyos = [t for t in g["tareas"] if t["equipo"] == e["nombre"]]
        equipos[e["nombre"]] = {
            "barrera": barrera[e["nombre"]]["principal"],
            "trabajos": [{"nombre": t["trabajo"], "veces": t["veces_mes"], "minutos": t["minutos"], "termina": t["termina"], "dato": t["dato"],
                          "contrato": t["contrato_permite_portal"], "dolor": dolor_de[t["verbos"][0]]} for t in suyos]}
    claves = ("coste_hora_eur", "liston_reduccion", "liston_correcciones", "minimo_mediciones", "entorno_cliente_disponible",
              "aumento_minimo_pares", "aumento_azar_maximo", "aumento_tope_pares", "aumento_tiempo_maximo", "aumento_minimo_dobles",
              "aumento_acuerdo_minimo", "criterio_bajo", "criterio_alto", "realizacion", "mantenimiento_horas_mes")
    return {"recetas": [{"id": r["id"], "nombre": r["nombre"], "tipo": r["tipo"], "estado": r["estado"], "verbos": r["verbos"],
                         "toca": r["toca"], "mantiene": r["mantiene"], "llamada": r["llamada"], "tuyo": r["tuyo"],
                         "raices": sorted(descubrir.raices(" ".join(r["palabras"])))} for r in recetas],
            "dolores": [{"id": d, "texto": t, "verbo": v} for d, t, v in DOLORES], "equipos": equipos,
            "barreras": g["barreras"], "acciones": calculo.ACCIONES, "datos": calculo.DATOS, "orden_dato": calculo.ORDEN_DATO,
            "esfuerzo": ESFUERZO, "tramos": [{"cuando": a, "que": b} for a, b in TRAMOS], "s": {k: g["supuestos"][k] for k in claves}}

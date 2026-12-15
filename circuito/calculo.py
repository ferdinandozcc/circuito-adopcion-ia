"""Todo número del panel sale de aquí. Ninguno se escribe a mano."""
import json
from math import comb
from pathlib import Path
from statistics import mean

RAIZ = Path(__file__).resolve().parent.parent
ETAPAS = [("acceso", "Con acceso"), ("formadas", "Formadas"), ("semanal", "Uso semanal"),
          ("repiten", "Uso repetido"), ("aportan", "Aportan")]
ACCIONES = {
    "No sé en qué tarea me sirve": "Una hora con dos tareas del propio equipo y una receta ya publicada.",
    "No me fío del resultado": "Enseñar el registro de revisión de una receta y cuántas veces se corrigió.",
    "No tengo tiempo para probar": "Piloto de dos semanas dentro de una tarea que ya hacen, sin trabajo añadido.",
    "No sé si puedo usar datos de cliente": "Ficha de qué dato puede ir a qué entorno, con un caso que corre donde está el dato.",
    "Mi responsable no lo pide": "El responsable elige una tarea del equipo y presenta el resultado en el comité.",
    "Ya tengo mi forma de hacerlo": "Comparar su forma con la receta en la misma tarea, con la medida delante.",
}
ORDEN_DATO = ["publico", "interno", "cliente", "cliente_personal"]
DATOS = {"publico": "Público", "interno": "Interno", "cliente": "De cliente", "cliente_personal": "De cliente, con datos personales"}


def cargar(ruta: Path | None = None) -> dict:
    return json.loads((ruta or RAIZ / "datos" / "grupo.json").read_text(encoding="utf-8"))


def es(x: float, decimales: int | None = None) -> str:
    """Un número escrito a la española. 4713 es 4.713 y 45.5 es 45,5."""
    if decimales is None:
        decimales = 0 if float(x).is_integer() else (1 if round(x, 1) == x else 2 if round(x, 2) == x else 4)
    texto = f"{x:,.{decimales}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def fecha_larga(iso: str) -> str:
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    anio, mes, dia = (int(x) for x in iso.split("-"))
    return f"{dia} de {meses[mes - 1]} de {anio}"


def pct(parte: float, total: float) -> float:
    return round(100 * parte / total, 1) if total else 0.0


def embudo(g: dict) -> dict:
    """Embudo por equipo, nunca por persona. La caída mayor entre dos etapas dice dónde actuar."""
    filas = []
    for e in g["equipos"]:
        n = {"acceso": e["acceso"], "formadas": e["formadas"], "semanal": e["uso_semanal"][-1],
             "repiten": e["repiten"], "aportan": e["aportan"]}
        p = {k: pct(v, e["personas"]) for k, v in n.items()}
        claves = [k for k, _ in ETAPAS]
        caidas = [(round(p[a] - p[b], 1), b) for a, b in zip(claves, claves[1:], strict=False)]
        caida, donde = max(caidas)
        filas.append({"equipo": e["nombre"], "personas": e["personas"], "n": n, "pct": p, "serie": e["uso_semanal"],
                      "mayor_caida": dict(ETAPAS)[donde], "puntos_caida": caida,
                      "responsables": e["responsables"], "responsables_activos": e["responsables_activos"],
                      "pct_responsables": pct(e["responsables_activos"], e["responsables"])})
    personas = sum(f["personas"] for f in filas)
    total = {k: sum(f["n"][k] for f in filas) for k, _ in ETAPAS}
    return {"equipos": filas, "personas": personas, "total": total,
            "pct_total": {k: pct(v, personas) for k, v in total.items()},
            "semanas": g["semanas"], "serie_total": [sum(f["serie"][i] for f in filas) for i in range(g["semanas"])]}


def barreras(g: dict) -> dict:
    """La barrera más citada de cada equipo y la acción que le corresponde. La regla es fija."""
    nombres = g["barreras"]
    equipos = []
    for equipo, cuentas in g["encuesta"].items():
        total = sum(cuentas)
        orden = sorted(zip(cuentas, nombres, strict=True), reverse=True)
        equipos.append({"equipo": equipo, "respuestas": total,
                        "barreras": [{"barrera": b, "n": c, "pct": pct(c, total)} for c, b in orden],
                        "principal": orden[0][1], "accion": ACCIONES[orden[0][1]]})
    suma = [sum(g["encuesta"][e][i] for e in g["encuesta"]) for i in range(len(nombres))]
    todo = sum(suma)
    grupo = sorted(({"barrera": b, "n": c, "pct": pct(c, todo)} for b, c in zip(nombres, suma, strict=True)),
                   key=lambda x: -x["n"])
    return {"equipos": equipos, "grupo": grupo, "respuestas": todo}


def decidir(reduccion: float, correcciones: float, n: int, revisor: bool, dato: bool, s: dict) -> tuple[str, str]:
    """La decisión de un piloto. El listón se fija antes de empezar y aquí solo se aplica."""
    if not (revisor and dato):
        return "En espera", "Falta un control. No se decide hasta que esté."
    if n < s["minimo_mediciones"]:
        return "Seguir midiendo", f"Hay {n} mediciones y hacen falta {s['minimo_mediciones']}."
    rapido = reduccion >= s["liston_reduccion"]
    limpio = correcciones <= s["liston_correcciones"]
    if rapido and limpio:
        return "Escalar", "Pasa el listón de tiempo y el de calidad."
    if rapido:
        return "Arreglar", "Ahorra tiempo, pero se corrige demasiado. No se escala así."
    return "Parar", "No llega al listón de tiempo acordado."


def pilotos(g: dict) -> dict:
    s = g["supuestos"]
    filas = []
    for p in g["pilotos"]:
        antes, despues = mean(p["antes"]), mean(p["despues"])
        n = len(p["despues"])
        reduccion = 1 - despues / antes
        correcciones = p["corregidas"] / n
        decision, motivo = decidir(reduccion, correcciones, n, p["revisor"], p["dato_permitido"], s)
        horas = p["usos_mes"] * (antes - despues) / 60
        coste = p["usos_mes"] * p["coste_eur"]
        filas.append({"id": p["id"], "equipo": p["equipo"], "tarea": p["tarea"], "antes_min": round(antes, 1),
                      "despues_min": round(despues, 1), "n": n, "reduccion_pct": round(100 * reduccion, 1),
                      "correcciones_pct": round(100 * correcciones, 1), "corregidas": p["corregidas"],
                      "decision": decision, "motivo": motivo, "usos_mes": p["usos_mes"],
                      "horas_mes": round(horas, 1), "coste_mes_eur": round(coste, 2),
                      # el valor sale de las horas ya redondeadas, para que la cuenta que se enseña se pueda repetir a mano
                      "valor_bruto_mes_eur": round(round(horas, 1) * s["coste_hora_eur"]),
                      "valor_mes_eur": round(round(horas, 1) * s["coste_hora_eur"] * s["realizacion"] - coste),
                      "coste_por_hora_ahorrada_eur": round(coste / horas, 2) if horas > 0 else None,
                      "revisor": p["revisor"], "dato_permitido": p["dato_permitido"]})
    cuenta: dict[str, int] = {}
    for f in filas:
        cuenta[f["decision"]] = cuenta.get(f["decision"], 0) + 1
    escalar = [f for f in filas if f["decision"] == "Escalar"]
    horas = round(sum(f["horas_mes"] for f in escalar), 1)
    usos = round(sum(f["coste_mes_eur"] for f in escalar), 2)
    mantenimiento = round(len(escalar) * s["mantenimiento_horas_mes"] * s["coste_hora_eur"])
    bruto = round(horas * s["coste_hora_eur"])
    return {"pilotos": filas, "cuenta": cuenta, "liston_reduccion_pct": round(100 * s["liston_reduccion"]),
            "liston_correcciones_pct": round(100 * s["liston_correcciones"]), "minimo": s["minimo_mediciones"],
            "coste_hora_eur": s["coste_hora_eur"], "horas_mes_escalar": horas, "realizacion_pct": round(100 * s["realizacion"]),
            "mantenimiento_horas_mes": s["mantenimiento_horas_mes"], "valor_bruto_mes_escalar_eur": bruto,
            "coste_usos_mes_escalar_eur": usos, "mantenimiento_mes_eur": mantenimiento,
            "valor_mes_escalar_eur": round(bruto * s["realizacion"] - usos - mantenimiento)}


def azar(pares: int, preferidas: int) -> float:
    """Probabilidad de ver al menos tantas preferencias si quien compara eligiera a cara o cruz."""
    return sum(comb(pares, k) for k in range(preferidas, pares + 1)) / 2 ** pares


def decidir_aumento(p: dict, s: dict) -> tuple[str, str]:
    """La decisión de un piloto de aumento. No mira horas ahorradas. Mira si el trabajo sale mejor, y antes de eso
    mira si la comparación es de fiar."""
    if not p["revisor"]:
        return "En espera", "Falta quien compare a ciegas. No se decide hasta que esté."
    if not p["seguidas"]:
        return "En espera", "Los trabajos comparados se eligieron a mano. Hay que comparar entregas seguidas."
    if p["pares"] < s["aumento_minimo_pares"]:
        return "Seguir midiendo", f"Hay {p['pares']} comparaciones y hacen falta {s['aumento_minimo_pares']}."
    if p["dobles"] < s["aumento_minimo_dobles"]:
        return "Seguir midiendo", f"Una segunda persona tiene que repetir al menos {s['aumento_minimo_dobles']} comparaciones."
    if p["acuerdos"] / p["dobles"] < s["aumento_acuerdo_minimo"]:
        return "Arreglar", "Quienes comparan no coinciden entre sí. Hay que arreglar los criterios antes que la receta."
    if azar(p["pares"], p["preferidas"]) > s["aumento_azar_maximo"]:
        if p["pares"] < s["aumento_tope_pares"]:
            return "Seguir midiendo", "La preferencia todavía puede ser azar."
        return "Parar", f"Tras {p['pares']} comparaciones no se distingue del trabajo hecho sin ella."
    if p["vueltas_despues"] > p["vueltas_antes"]:
        return "Arreglar", "Se prefiere a ciegas, pero vuelve más veces de fuera."
    if p["min_despues"] > p["min_antes"] * (1 + s["aumento_tiempo_maximo"]):
        return "Arreglar", "El trabajo sale mejor, pero cuesta demasiado tiempo más."
    return "Escalar", "Se prefiere a ciegas, no vuelve más veces de fuera y no cuesta mucho más tiempo."


def criterio(cambio: int, pares: int, s: dict) -> tuple[str, str]:
    """Cuántas veces la persona cambió su trabajo después de usar la receta. No es un listón, es un aviso."""
    if not pares:
        return "Aviso", "Todavía no hay comparaciones."
    parte = cambio / pares
    if parte < s["criterio_bajo"]:
        return "Aviso", "Casi nunca cambia nada. O no aporta, o se acepta sin mirar."
    if parte > s["criterio_alto"]:
        return "Aviso", "Casi siempre se cambia todo. Puede estar sustituyendo el criterio en vez de ayudarlo."
    return "Normal", "La persona cambia su trabajo unas veces y otras no."


def pilotos_aumento(g: dict) -> dict:
    s = g["supuestos"]
    filas = []
    for p in g["pilotos_aumento"]:
        decision, motivo = decidir_aumento(p, s)
        aviso, lectura = criterio(p["cambio"], p["pares"], s)
        extra = max(0, p["min_despues"] - p["min_antes"]) / 60 * s["coste_hora_eur"]
        filas.append({**p, "preferida_pct": pct(p["preferidas"], p["pares"]), "azar_pct": round(100 * azar(p["pares"], p["preferidas"]), 1),
                      "acuerdo_pct": pct(p["acuerdos"], p["dobles"]), "tiempo_pct": round(100 * (p["min_despues"] / p["min_antes"] - 1), 1),
                      "vueltas_evitadas_mes": round(p["usos_mes"] * (p["vueltas_antes"] - p["vueltas_despues"]), 1),
                      "cambio_pct": pct(p["cambio"], p["pares"]), "criterio": aviso, "criterio_txt": lectura,
                      "coste_por_entrega_eur": round(p["coste_eur"] + extra, 2), "decision": decision, "motivo": motivo})
    cuenta: dict[str, int] = {}
    for f in filas:
        cuenta[f["decision"]] = cuenta.get(f["decision"], 0) + 1
    escalar = [f for f in filas if f["decision"] == "Escalar"]
    return {"pilotos": filas, "cuenta": cuenta, "minimo_pares": s["aumento_minimo_pares"], "azar_maximo_pct": round(100 * s["aumento_azar_maximo"]),
            "tiempo_maximo_pct": round(100 * s["aumento_tiempo_maximo"]), "tope_pares": s["aumento_tope_pares"],
            "minimo_dobles": s["aumento_minimo_dobles"], "acuerdo_minimo_pct": round(100 * s["aumento_acuerdo_minimo"]),
            "pares_escalar": sum(f["pares"] for f in escalar), "preferidas_escalar": sum(f["preferidas"] for f in escalar),
            "vueltas_evitadas_mes": round(sum(f["vueltas_evitadas_mes"] for f in escalar), 1),
            "cambio_escalar": sum(f["cambio"] for f in escalar), "cambio_escalar_pct": pct(sum(f["cambio"] for f in escalar), sum(f["pares"] for f in escalar)),
            "avisos_criterio": sum(1 for f in filas if f["criterio"] == "Aviso")}


def entorno(dato: str, contrato_permite_portal: bool, disponible: bool) -> tuple[str, bool]:
    """Dónde tiene que correr un trabajo según su dato, y si hoy está parado por eso."""
    necesita_cliente = dato == "cliente_personal" or (dato == "cliente" and not contrato_permite_portal)
    return ("Entorno del cliente" if necesita_cliente else "Portal del grupo"), (necesita_cliente and not disponible)


def recetas(g: dict) -> dict:
    """Biblioteca de recetas. Quién la mantiene, quién la reutiliza y qué aporta cada equipo."""
    por_piloto = {p["id"]: p for p in pilotos(g)["pilotos"]}
    filas = []
    aporta = {e["nombre"]: {"recetas": 0, "correcciones": 0, "horas_recibidas": 0.0, "usos_recibidos": 0, "usos": 0, "usos_aumenta": 0}
              for e in g["equipos"]}
    for r in g["recetas"]:
        p = por_piloto.get(r["piloto"])
        if r["tipo"] == "aumenta":  # una receta que aumenta no se cuenta en horas
            minutos = 0
        else:
            minutos = r["minutos_ahorrados"] if r["minutos_ahorrados"] is not None else round(p["antes_min"] - p["despues_min"], 1)
        usos = sum(r["usos_mes"].values())
        otros = sorted(e for e in r["usos_mes"] if e != r["dueno"])
        horas = {e: round(u * minutos / 60, 1) for e, u in r["usos_mes"].items()}
        for e, u in r["usos_mes"].items():
            aporta[e]["usos"] += u
            aporta[e]["usos_aumenta"] += u if r["tipo"] == "aumenta" else 0
            aporta[e]["usos_recibidos"] += u if e != r["dueno"] else 0
        filas.append({"id": r["id"], "nombre": r["nombre"], "tipo": r["tipo"], "dueno": r["dueno"], "version": r["versiones"][-1]["v"],
                      "usos_por_equipo": r["usos_mes"], "usos_fuera_mes": sum(u for e, u in r["usos_mes"].items() if e != r["dueno"]),
                      "versiones": r["versiones"], "usos_mes": usos, "reutilizan": otros, "minutos": minutos,
                      "horas_mes": round(sum(horas.values()), 1),
                      "horas_fuera_mes": round(sum(h for e, h in horas.items() if e != r["dueno"]), 1),
                      "revisadas": r["revisadas"], "correcciones_pct": pct(r["corregidas"], r["revisadas"])})
        aporta[r["dueno"]]["recetas"] += 1
        for v in r["versiones"][1:]:
            aporta[v["aporta"]]["correcciones"] += 1
        for e, h in horas.items():
            if e != r["dueno"]:
                aporta[e]["horas_recibidas"] = round(aporta[e]["horas_recibidas"] + h, 1)
    filas.sort(key=lambda f: (f["tipo"], -f["usos_fuera_mes"]))
    usos = sum(f["usos_mes"] for f in filas)
    fuera = sum(f["usos_fuera_mes"] for f in filas)
    return {"recetas": filas,
            "aportacion": [{"equipo": e, **v, "pct_aumenta": pct(v["usos_aumenta"], v["usos"])} for e, v in aporta.items()],
            "usos_mes": usos, "usos_fuera_mes": fuera, "permeabilidad_pct": pct(fuera, usos),
            "usos_aumenta_mes": sum(f["usos_mes"] for f in filas if f["tipo"] == "aumenta"),
            "pct_usos_aumenta": pct(sum(f["usos_mes"] for f in filas if f["tipo"] == "aumenta"), usos),
            "horas_mes": round(sum(f["horas_mes"] for f in filas), 1),
            "horas_fuera_mes": round(sum(f["horas_fuera_mes"] for f in filas), 1),
            "reutilizadas": sum(1 for f in filas if f["reutilizan"])}


def donde(g: dict) -> dict:
    """Dónde puede correr cada caso según el dato que toca. El agente va a los datos, no al revés."""
    disponible = g["supuestos"]["entorno_cliente_disponible"]
    filas = []
    for c in g["casos"]:
        donde_corre, bloqueado = entorno(c["dato"], c["contrato_permite_portal"], disponible)
        filas.append({**c, "dato_txt": DATOS[c["dato"]], "entorno": donde_corre, "bloqueado": bloqueado,
                      "motivo": ("El dato no puede salir del entorno del cliente y hoy no hay dónde correr allí."
                                 if bloqueado else "Puede correr hoy.")})
    bloqueadas = [f for f in filas if f["bloqueado"]]
    por_equipo: dict[str, int] = {}
    for f in bloqueadas:
        por_equipo[f["equipo"]] = por_equipo.get(f["equipo"], 0) + f["horas_mes"]
    return {"casos": filas, "bloqueados": len(bloqueadas), "horas_bloqueadas_mes": sum(f["horas_mes"] for f in bloqueadas),
            "horas_abiertas_mes": sum(f["horas_mes"] for f in filas if not f["bloqueado"]),
            "por_equipo": sorted(por_equipo.items(), key=lambda x: -x[1]), "entorno_cliente_disponible": disponible}


def propuestas(g: dict) -> list[dict]:
    """La regla de las tres veces. Lo que se repite poco no merece un piloto."""
    filas = []
    for p in g["propuestas"]:
        horas = round(p["veces_mes"] * p["minutos"] / 60, 1)
        if p["parecida"]:
            ruta, motivo = "Reutilizar", f"Ya existe la receta {p['parecida']}. Se adapta, no se empieza otra."
        elif p["veces_mes"] <= 3:
            ruta, motivo = "No ahora", "Se hace tres veces al mes o menos. No compensa el piloto."
        else:
            ruta, motivo = "Piloto", "Se repite más de tres veces al mes y no hay receta parecida."
        filas.append({**p, "horas_mes": horas, "ruta": ruta, "motivo": motivo, "dato_txt": DATOS[p["dato"]]})
    return filas

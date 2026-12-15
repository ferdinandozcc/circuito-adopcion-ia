"""Procesos enteros, de la petición a la aprobación. Una tarea asistida hace más rápido un paso. Un proceso rediseñado
cambia qué pasos hay, en qué orden y quién se los pasa a quién. Aquí se mide eso. No se miden horas por tarea.
"""
from statistics import mean

from circuito import calculo, descubrir

VERSIONES = [("hoy", "Hoy"), ("redisenado", "Rediseñado"), ("nativo", "Nativo de IA")]
TIPOS = {"trabajo": "Trabajo", "espera": "Espera", "revision": "Revisión", "decision": "Decisión de una persona"}
PELDANOS = [("asistida", "Tarea asistida", "El proceso es el mismo. Un paso sale más rápido o mejor."),
            ("redisenado", "Proceso rediseñado", "Se quitan, se juntan o se adelantan pasos y cambia quién se los pasa a quién."),
            ("nativo", "Proceso nativo de IA", "Una forma de trabajar que no existiría sin IA. Empieza cuando el dato cambia, no cuando alguien pregunta.")]


def medir(pasos: list[dict], horas_dia: float = 8) -> dict:
    """Las medidas de una versión de un proceso. Ciclo en días de calendario, no horas de trabajo."""
    devoluciones = sum(p["vueltas"] * p["dias_vuelta"] for p in pasos)
    dias = sum(p["dias"] for p in pasos)
    espera = sum(p["dias"] for p in pasos if p["tipo"] == "espera") + devoluciones
    ciclo = dias + devoluciones
    horas: dict[str, float] = {}
    for p in pasos:
        horas[p["quien"]] = round(horas.get(p["quien"], 0) + p["horas"], 2)
    duenos = [p["quien"] for p in pasos]
    trabajo = sum(p["horas"] for p in pasos)
    return {"pasos": len(pasos), "ciclo_dias": round(ciclo, 1), "trabajo_horas": round(trabajo, 1),
            # de todo el tiempo que el encargo está abierto, cuánto hay alguien trabajando en él
            "flujo_pct": calculo.pct(trabajo, ciclo * horas_dia) if ciclo else 0.0,
            "espera_dias": round(espera, 1), "espera_pct": calculo.pct(espera, ciclo), "devoluciones_dias": round(devoluciones, 1),
            "traspasos": sum(1 for a, b in zip(duenos, duenos[1:], strict=False) if a != b),
            "decisiones": sorted({p["decide"] for p in pasos if p["decide"]}), "horas_por_equipo": horas}


def que_pasa_con_los_pasos(hoy: list[dict], nueva: list[dict]) -> dict:
    """Qué le pasa a cada paso de hoy en la versión nueva. Se quita una espera, se juntan varios, uno se adelanta o aparece uno nuevo."""
    destino = {n: p for p in nueva for n in p["viene_de"]}
    adelantados = []
    for i, p in enumerate(nueva):
        despues = [n for q in nueva[i + 1:] for n in q["viene_de"]]
        adelantados += [hoy[n - 1]["paso"] for n in p["viene_de"] if any(m < n for m in despues) and len(p["viene_de"]) > 1]
    return {"desaparecen": [hoy[i]["paso"] for i in range(len(hoy)) if i + 1 not in destino],
            "esperas_quitadas": [h["paso"] for i, h in enumerate(hoy, 1) if h["tipo"] == "espera" and (i not in destino or destino[i]["tipo"] != "espera")],
            "se_juntan": sum(len(p["viene_de"]) for p in nueva if len(p["viene_de"]) > 1),
            "en": sum(1 for p in nueva if len(p["viene_de"]) > 1),
            "nuevos": [p["paso"] for p in nueva if not p["viene_de"]], "se_adelantan": adelantados}


def decisiones_que_faltan(hoy: list[dict], nueva: list[dict]) -> list[str]:
    """Las decisiones de una persona que hay hoy y no aparecen en la versión nueva. Un rediseño no puede quitar ninguna."""
    return sorted({p["decide"] for p in hoy if p["decide"]} - {p["decide"] for p in nueva if p["decide"]})


def decidir(piloto: dict, faltan: list[str], s: dict, menos_trabajo: float = 0.0) -> tuple[str, str]:
    """La decisión de un proceso rediseñado que ya se ha medido. El listón se pone antes."""
    if faltan:
        return "En espera", "El rediseño quita una decisión que hoy toma una persona. No se decide hasta que vuelva."
    if not piloto["seguidos"]:
        return "En espera", "Los ciclos medidos se eligieron a mano. Hay que medir ciclos seguidos."
    n = min(len(piloto["antes"]), len(piloto["despues"]))
    if n < s["proceso_minimo_ciclos"]:
        return "Seguir midiendo", f"Hay {n} ciclos medidos y hacen falta {s['proceso_minimo_ciclos']}."
    reduccion = 1 - mean(piloto["despues"]) / mean(piloto["antes"])
    if reduccion < s["proceso_reduccion"]:
        if menos_trabajo >= s["proceso_trabajo_sin_ciclo"]:  # se ha acelerado el trabajo y no el proceso
            return "Arreglar", "El trabajo baja y el ciclo casi no. El cuello de botella es una espera que el rediseño no tocó."
        return "Parar", "El ciclo no baja lo acordado. El rediseño no compensa el cambio."
    if piloto["vueltas_despues"] > piloto["vueltas_antes"]:
        return "Arreglar", "El ciclo baja, pero vuelve más veces de fuera."
    if calculo.azar(piloto["pares"], piloto["pares"] - piloto["preferidas"]) <= s["aumento_azar_maximo"]:
        return "Arreglar", "El ciclo baja, pero a ciegas se prefiere lo que salía antes."
    return "Escalar", "El ciclo baja, no vuelve más veces y lo que sale no es peor."


def procesos(g: dict) -> dict:
    s = g["supuestos"]
    carpeta = {r["id"]: r for r in descubrir.leer_recetas()}
    filas = []
    for p in g["procesos"]:
        versiones = {}
        for clave, nombre in VERSIONES:
            if not p[clave]:
                continue
            m = medir(p[clave], s["horas_por_dia"])
            usadas = sorted({r for paso in p[clave] for r in paso["recetas"]}, key=lambda r: int(r[1:]))
            publicadas = [r for r in usadas if carpeta[r]["estado"] == "publicada"]
            m.update({"clave": clave, "nombre": nombre, "pasos_lista": p[clave], "recetas": usadas,
                      "recetas_sin_publicar": [{"id": r, "nombre": carpeta[r]["nombre"], "estado": carpeta[r]["estado"]}
                                               for r in usadas if r not in publicadas],
                      "cobertura_pct": calculo.pct(len(publicadas), len(usadas)) if usadas else 0.0,
                      "faltan_decisiones": decisiones_que_faltan(p["hoy"], p[clave]) if clave != "hoy" else [],
                      "cambios": que_pasa_con_los_pasos(p["hoy"], p[clave]) if clave != "hoy" else None})
            versiones[clave] = m
        hoy, red = versiones["hoy"], versiones["redisenado"]
        piloto = None
        if p["piloto"]:
            decision, motivo = decidir(p["piloto"], red["faltan_decisiones"], s, 1 - red["trabajo_horas"] / hoy["trabajo_horas"])
            antes, despues = mean(p["piloto"]["antes"]), mean(p["piloto"]["despues"])
            piloto = {**p["piloto"], "ciclos": min(len(p["piloto"]["antes"]), len(p["piloto"]["despues"])),
                      "antes_dias": round(antes, 1), "despues_dias": round(despues, 1), "reduccion_pct": round(100 * (1 - despues / antes), 1),
                      "decision": decision, "motivo": motivo}
            estado, por_que = ("Rediseñado y medido" if decision == "Escalar" else "Rediseño en piloto"), motivo
        elif red["faltan_decisiones"]:
            estado, por_que = "No se puede", "El rediseño quita una decisión que hoy toma una persona."
        elif red["cobertura_pct"] >= 100 * s["proceso_cobertura"] and hoy["espera_pct"] >= 100 * s["proceso_espera"]:
            estado, por_que = "Listo para pilotar", "Al menos la mitad de sus recetas ya están publicadas y hoy la espera pesa mucho en el ciclo."
        elif red["cobertura_pct"] < 100 * s["proceso_cobertura"]:
            estado, por_que = "Faltan recetas por medir", "Menos de la mitad de las recetas que necesita están publicadas."
        else:
            estado, por_que = "Gana poco", "Hoy la espera pesa poco en el ciclo. Lo que se gana es juntar pasos, y eso es más difícil de sostener."
        dias_mes = round((hoy["ciclo_dias"] - red["ciclo_dias"]) * p["ciclos_mes"], 1)
        filas.append({"id": p["id"], "nombre": p["nombre"], "empieza": p["empieza"], "termina": p["termina"], "ciclos_mes": p["ciclos_mes"],
                      "versiones": versiones, "estado": estado, "por_que": por_que, "piloto": piloto,
                      "ciclo_menos_pct": round(100 * (1 - red["ciclo_dias"] / hoy["ciclo_dias"]), 1), "dias_devueltos_mes": dias_mes,
                      "trabajo_menos_pct": round(100 * (1 - red["trabajo_horas"] / hoy["trabajo_horas"]), 1),
                      "nativo_estado": ("Espera al entorno del cliente" if not s["entorno_cliente_disponible"] else "Propuesto") if p["nativo"] else None,
                      "equipos": sorted(hoy["horas_por_equipo"].keys() | red["horas_por_equipo"].keys()),
                      "papeles": [{"equipo": e, "deja": d, "empieza": em, "sigue": si, "horas_hoy": hoy["horas_por_equipo"].get(e, 0),
                                   "horas_despues": red["horas_por_equipo"].get(e, 0)} for e, (d, em, si) in p["papeles"].items()],
                      "se_aprende": p["se_aprende"], "nativo_porque": p["nativo_porque"], "nativo_depende": p["nativo_depende"],
                      "ciclos_mes_nativo": p["ciclos_mes_nativo"]})
    # La escalera. Cuánto del uso de hoy es todavía asistir una tarea suelta.
    usos = calculo.recetas(g)
    dentro = 0
    for f in filas:
        if f["piloto"]:
            equipos = set(f["equipos"])
            for r in usos["recetas"]:
                if r["id"] in f["versiones"]["redisenado"]["recetas"]:
                    dentro += sum(u for e, u in r["usos_por_equipo"].items() if e in equipos)
    escalera = [{"clave": "asistida", "procesos": 0, "usos_mes": usos["usos_mes"] - dentro},
                {"clave": "redisenado", "procesos": sum(1 for f in filas if f["piloto"]), "usos_mes": dentro},
                {"clave": "nativo", "procesos": 0, "usos_mes": 0}]
    for e, (_, nombre, que) in zip(escalera, PELDANOS, strict=True):
        e.update({"nombre": nombre, "que": que, "pct_usos": calculo.pct(e["usos_mes"], usos["usos_mes"])})
    orden = sorted(filas, key=lambda f: -f["dias_devueltos_mes"])
    return {"procesos": filas, "escalera": escalera, "nativos_propuestos": sum(1 for f in filas if "nativo" in f["versiones"]),
            "por_cual_empezar": [f["id"] for f in orden],
            "liston": {"ciclos": s["proceso_minimo_ciclos"], "reduccion_pct": round(100 * s["proceso_reduccion"]),
                       "cobertura_pct": round(100 * s["proceso_cobertura"]), "espera_pct": round(100 * s["proceso_espera"])}}


def de_un_equipo(g: dict, equipo: str) -> list[dict]:
    """Los procesos en los que participa un equipo y lo que cambia para él."""
    salida = []
    for f in procesos(g)["procesos"]:
        papel = next((x for x in f["papeles"] if x["equipo"] == equipo), None)
        if papel:
            salida.append({"id": f["id"], "nombre": f["nombre"], "estado": f["estado"], **papel})
    return salida

"""Los primeros noventa días. No es un plan cerrado. Son hipótesis con lo que las desmentiría, un árbol de decisión
que se lee cada semana con los datos de cada equipo y una definición de activación y retención que no depende de la formación.
"""
from circuito import calculo, descubrir
from circuito.calculo import es

RAMAS = {
    "no_empieza": ("No sabe por dónde empezar", "Usa poco y tampoco busca. No es resistencia, es que no ve su trabajo en la herramienta.",
                   "Quince minutos en su reunión de equipo, con un trabajo suyo y una receta que ya se puede usar.",
                   "Las búsquedas por persona", "Si en cuatro semanas no sube, el caso elegido no era el suyo. Se cambia el caso, no el equipo."),
    "no_encuentra": ("Busca y no encuentra", "Tiene interés y lo que busca no existe todavía o no puede correr.",
                     "Pilotar lo que más ha buscado sin salida, con alguien del equipo como dueño.",
                     "La parte de sus búsquedas que encuentra algo que usar", "Si el piloto no pasa el listón, se dice y se prueba el segundo de la cola."),
    "no_entra": ("Encuentra y no la usa", "Hay recetas para su trabajo y no entran en su semana.",
                 "Que quien lleva el equipo elija una tarea fija de cada semana y la haga con la receta delante de todos.",
                 "El uso semanal", "Si no sube en cuatro semanas, el freno es otro y hay que volver a preguntar."),
    "no_repite": ("Prueba y lo deja", "La usa una semana y no vuelve. Algo no le compensa.",
                  "Sentarse con quien la dejó y apuntar dónde se atascó. Arreglar eso antes de proponer nada nuevo.",
                  "Los que repiten sobre los que la usan", "Si el atasco es de la receta, se corrige y se publica la versión nueva con su nombre de equipo."),
    "pide_mas": ("Usa lo que hay y pide más", "Ya es un hábito y se le queda corta la oferta.",
                 "Darle la cola de lo que busca y que pilote lo primero. Es el equipo que más rápido crea recetas para otros.",
                 "Los casos que pasan de búsqueda a piloto", "Si acapara los pilotos, se reparte la cola con el equipo que menos tiene."),
    "no_devuelve": ("Usa y no devuelve", "Aprovecha las recetas de otros y no corrige ni publica.",
                    "Pedirle una corrección concreta a una receta que usa cada semana.",
                    "Las correcciones que aporta", "Si no llega ninguna, se revisa si corregir es demasiado difícil."),
    "sostenido": ("Sostenido", "Busca, encuentra, repite y aporta.",
                  "Que enseñe cómo lo hace a un equipo que todavía no ha empezado, y que sea el primero en rediseñar un proceso entero.",
                  "Los usos de sus recetas en otros equipos", "Si baja el uso propio, vuelve al árbol como cualquier otro."),
}
NO_EL_PRIMER_DIA = [
    ("Un portal nuevo", "Todo esto se apoya en el portal que ya existe. Aquí solo hay método y medida."),
    ("Una cifra por persona", "Medir personas mata la adopción. El equipo es la unidad."),
    ("Un precio en euros para lo que aumenta", "Hacer mejor un trabajo se demuestra comparando, no multiplicando horas."),
    ("Seis equipos a la vez", "Dos primero. Uno que ya tira y uno que no ha empezado."),
    ("Una receta sin dueño", "Lo que nadie mantiene deja de ser fiable en dos meses."),
]


def activacion(g: dict) -> list[dict]:
    """Un equipo está activado cuando en una ventana de 30 días entrega al menos tres trabajos reales hechos con una receta.
    Está retenido cuando sigue activo en dos de las tres ventanas siguientes. Haber hecho la formación no cuenta."""
    minimo = g["supuestos"]["activacion_entregas"]
    filas = []
    for equipo, ventanas in g["ventanas"].items():
        activo = [v >= minimo for v in ventanas]
        primera = activo.index(True) if True in activo else None
        siguientes = activo[primera + 1:primera + 4] if primera is not None else []
        if primera is None:
            estado, retenido = "Sin activar", None
        elif len(siguientes) < 3:
            estado, retenido = "Activado, pronto para saber si dura", None
        elif sum(siguientes) >= 2:
            estado, retenido = "Activado y retenido", True
        else:
            estado, retenido = "Se activó y no duró", False
        filas.append({"equipo": equipo, "ventanas": ventanas, "activo": activo, "ventana_activacion": None if primera is None else primera + 1,
                      "retenido": retenido, "estado": estado})
    return filas


def camino(m: dict, u: dict) -> tuple[str, list[str]]:
    """El árbol. Devuelve la rama y las preguntas que se le han hecho al equipo, en orden. No a todos se les hacen las mismas.
    A un equipo que usa poco se le pregunta si busca y si encuentra. A uno que ya la usa, si repite, si le falta oferta y si aporta."""
    if m["pct_semanal"] < u["pct_semanal"]:
        if m["busquedas_por_persona"] < u["busquedas_por_persona"]:
            return "no_empieza", ["pct_semanal", "busquedas_por_persona"]
        hechas = ["pct_semanal", "busquedas_por_persona", "pct_listo"]
        return ("no_encuentra" if m["pct_listo"] < u["pct_listo"] else "no_entra"), hechas
    if m["repite_de_semanal"] < u["repite_de_semanal"]:
        return "no_repite", ["pct_semanal", "repite_de_semanal"]
    if m["pct_listo"] < u["pct_listo"]:
        return "pide_mas", ["pct_semanal", "repite_de_semanal", "pct_listo"]
    hechas = ["pct_semanal", "repite_de_semanal", "pct_listo", "pct_aportan"]
    return ("sostenido" if m["pct_aportan"] >= u["pct_aportan"] else "no_devuelve"), hechas


def rama(m: dict, u: dict) -> str:
    return camino(m, u)[0]


def rangos(valores: list[float]) -> list[float]:
    orden = sorted(valores)
    return [sum(i + 1 for i, v in enumerate(orden) if v == x) / orden.count(x) for x in valores]


def correlacion_de_rangos(a: list[float], b: list[float]) -> float:
    """Spearman. Dice si ordenar los equipos por una medida los ordena también por la otra. Con seis equipos es una pista, no una prueba."""
    ra, rb = rangos(a), rangos(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    arriba = sum((x - ma) * (y - mb) for x, y in zip(ra, rb, strict=True))
    abajo = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return round(arriba / abajo, 2) if abajo else 0.0


def arbol(g: dict) -> dict:
    u = g["supuestos"]["arbol"]
    demanda = {f["equipo"]: f for f in descubrir.demanda(g)["por_equipo"]}
    filas = []
    for f in calculo.embudo(g)["equipos"]:
        d = demanda[f["equipo"]]
        m = {"pct_semanal": f["pct"]["semanal"], "busquedas_por_persona": d["por_persona"], "pct_listo": d["pct_listo"],
             "repite_de_semanal": calculo.pct(f["n"]["repiten"], f["n"]["semanal"]), "pct_aportan": f["pct"]["aportan"]}
        clave, hechas = camino(m, u)
        nombre, lectura, accion, mirar, cambiar = RAMAS[clave]
        serie = f["serie"]
        filas.append({"equipo": f["equipo"], **m, "rama": clave, "rama_txt": nombre, "lectura": lectura, "accion": accion, "mirar": mirar,
                      "cambiar": cambiar, "preguntas_hechas": hechas, "serie": serie, "cambio_4_semanas": serie[-1] - serie[-5], "mas_pedido": d["mas_pedido"]})
    tira = max(([f for f in filas if f["rama"] != "sostenido"] or filas), key=lambda f: f["busquedas_por_persona"])
    parado = min((f for f in filas if f["equipo"] != tira["equipo"]), key=lambda f: f["pct_semanal"])
    cuenta: dict[str, int] = {}
    for f in filas:
        cuenta[f["rama_txt"]] = cuenta.get(f["rama_txt"], 0) + 1
    return {"equipos": filas, "umbrales": u, "empezar_con": [tira["equipo"], parado["equipo"]], "cuenta": cuenta,
            "preguntas": [("¿La usa cada semana al menos el " + es(u["pct_semanal"]) + "% del equipo?", "pct_semanal"),
                          ("¿Busca casos, al menos " + es(u["busquedas_por_persona"]) + " por persona?", "busquedas_por_persona"),
                          ("¿Encuentra algo que usar hoy en el " + es(u["pct_listo"]) + "% de sus búsquedas?", "pct_listo"),
                          ("¿Repite al menos el " + es(u["repite_de_semanal"]) + "% de quienes la usan?", "repite_de_semanal"),
                          ("¿Aporta al menos el " + es(u["pct_aportan"]) + "% del equipo?", "pct_aportan")]}


def hipotesis(g: dict) -> list[dict]:
    """Cada hipótesis dice qué se vería si fuera cierta, qué la desmentiría y qué dicen hoy los datos.
    La regla que la da por sostenida comprueba justo lo que el texto dice que la desmentiría."""
    e, d, r, a = calculo.embudo(g), descubrir.demanda(g), calculo.recetas(g), calculo.pilotos_aumento(g)
    s = g["supuestos"]
    listo = {f["equipo"]: f["pct_listo"] for f in d["por_equipo"]}
    formadas = [f["pct"]["formadas"] for f in e["equipos"]]
    semanal = [f["pct"]["semanal"] for f in e["equipos"]]
    forma_uso = correlacion_de_rangos(formadas, semanal)
    oferta_uso = correlacion_de_rangos([listo[f["equipo"]] for f in e["equipos"]], semanal)
    filas = [
        ("La formación ya no es el freno", "Casi todos formados, menos de la mitad usándola, y que ordenar los equipos por formación diga poco de quién la usa.",
         "Que los equipos con más formación fueran con claridad los que más la usan.",
         f"El {es(e['pct_total']['formadas'])}% está formado y el {es(e['pct_total']['semanal'])}% la usa cada semana. "
         f"La relación entre el orden por formación y el orden por uso es de {es(forma_uso, 2)}, en una escala de -1 a 1.", forma_uso < s["correlacion_clara"]),
        ("Los equipos buscan hacer mejor su trabajo más que ahorrarse tiempo", "Más de la mitad de las búsquedas son para aumentar.",
         "Que menos de la mitad de las búsquedas fueran para aumentar.",
         f"En {es(d['sesiones'])} búsquedas, el {es(d['pct_aumenta'])}% buscaba hacer mejor un trabajo.", d["pct_aumenta"] > 50),
        ("Lo que frena es no encontrar un caso propio que se pueda usar hoy", "Muchas búsquedas sin nada que usar, y más uso en los equipos que más encuentran.",
         "Que los equipos que más encuentran no fueran los que más la usan.",
         f"El {es(d['pct_sin_salida'])}% de las búsquedas no encontró algo que usar. "
         f"La relación entre encontrar y usar, equipo a equipo, es de {es(oferta_uso, 2)} en la misma escala.",
         d["pct_sin_salida"] >= 20 and oferta_uso >= s["correlacion_minima"]),
        ("Una receta vale más cuando la usa otro equipo", "Una parte grande de los usos ocurre fuera del equipo que la mantiene.",
         "Que menos de una cuarta parte de los usos saliera del equipo que la creó.",
         f"El {es(r['permeabilidad_pct'])}% de los usos ocurre fuera del equipo que mantiene la receta.", r["permeabilidad_pct"] >= 25),
        ("En lo que aumenta, el criterio sigue siendo de la persona", "La persona cambia su trabajo unas veces sí y otras no.",
         "Que casi nunca cambiara nada, o que lo cambiara siempre.",
         f"En los pilotos que se escalan, la persona cambió su trabajo en {es(a['cambio_escalar'])} de {es(a['pares_escalar'])} ocasiones, "
         f"el {es(a['cambio_escalar_pct'])}%.", s["criterio_bajo"] * 100 <= a["cambio_escalar_pct"] <= s["criterio_alto"] * 100),
    ]
    return [{"hipotesis": h, "veriamos": v, "desmiente": x, "hoy": hoy, "se_sostiene": bool(ok)} for h, v, x, hoy, ok in filas]


def hitos(g: dict) -> list[dict]:
    """Qué esperar en cada tramo y qué hacer si no se ve. Los tramos se leen con las mismas medidas del árbol."""
    a = arbol(g)
    uno, dos = a["empezar_con"]
    return [
        {"tramo": "Semanas 1 a 4", "hago": f"Escuchar a los seis equipos y empezar con dos, {uno} y {dos}. Uno ya busca por su cuenta y el otro es el que menos la usa.",
         "espero": "Que los dos equipos tengan un caso propio en marcha y que suban sus búsquedas.",
         "si_no": "Si no hay búsquedas, el caso no era suyo. Vuelvo a sentarme con el equipo antes de tocar nada más."},
        {"tramo": "Semanas 5 a 8", "hago": "Medir los primeros pilotos con el listón puesto antes y publicar lo que pase como receta con dueño.",
         "espero": "Al menos un equipo activado, con tres entregas reales en treinta días, y una receta usada por un equipo que no la creó.",
         "si_no": "Si nadie se activa, el freno no era la oferta. Miro la encuesta de barreras y a quien lleva cada equipo."},
        {"tramo": "Semanas 9 a 12", "hago": "Abrir el circuito a los otros cuatro equipos, de dos en dos, con los primeros como ejemplo.",
         "espero": "Que el primer equipo siga activo dos ventanas seguidas y que la cola de lo que se busca sin salida baje.",
         "si_no": "Si el uso cae al dejar de acompañar, era un pico. La receta tiene que entrar en una tarea fija de cada semana."},
    ]


def todo(g: dict) -> dict:
    return {"arbol": arbol(g), "hipotesis": hipotesis(g), "activacion": activacion(g), "hitos": hitos(g),
            "no_el_primer_dia": [{"que": q, "por_que": p} for q, p in NO_EL_PRIMER_DIA], "minimo_entregas": g["supuestos"]["activacion_entregas"]}

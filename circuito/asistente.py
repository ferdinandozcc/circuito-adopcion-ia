"""El asistente del equipo. Una conversación que hace el primer triaje que hoy pide una sesión con el equipo experto, y que
devuelve a ese equipo lo que piden los demás.

La conversación de la página es un guion con reglas, sin modelo, y vive en `asistente.js`. Aquí está lo que se calcula antes.
Los datos que la página necesita, las instrucciones para montar el mismo asistente en un portal con un modelo de verdad,
y las cuentas de lo que cambia para el equipo experto.
"""
import json
from pathlib import Path

from circuito import calculo, descubrir, taller
from circuito.calculo import es

RAIZ = Path(__file__).resolve().parent.parent
PALABRAS_DATO = {  # cómo dice la gente qué dato toca su trabajo
    "cliente_personal": ["pacientes", "personales", "crm", "apellidos", "correos", "emails", "direcciones", "historiales"],
    "cliente": ["cliente", "precios negociados", "tarifas", "ventas", "inversión", "campaña", "panel"],
    "interno": ["interno", "nuestro", "agencia", "briefing"],
    "publico": ["público", "publicado", "prensa", "competencia", "abierto"],
}
PALABRAS_TERMINA = {
    "documento": ["informe", "documento", "acta", "resumen", "borrador", "plan", "tabla", "material", "presentación"],
    "decisión": ["decisión", "decidir", "recomendación", "recomendar", "elegir", "aprobar", "reunión", "propuesta"],
    "idea": ["idea", "concepto", "territorios", "caminos", "creatividad"],
}
GENERICAS = ["antes", "esto", "todo", "toda", "mucho", "siempre", "nunca", "nada", "algo", "luego", "tiene", "hacer", "sale", "cada", "para", "pero",
             "antes", "ante", "desde", "donde", "unas", "unos", "esos", "esas", "ellos", "nuestro", "nuestra", "cada", "tras", "segun", "tipo", "parte", "partir", "nuevo", "nueva",
             "como", "cuando", "quien", "este", "esta", "sobre", "entre", "desde", "hasta", "porque", "puede", "puedan", "saben", "hago", "tengo",
             "quiero", "necesito", "trabajo", "trabajos", "ayuda", "estoy", "estamos", "lleva", "llevo", "llevan", "semana", "lunes", "mañana", "horas", "varias", "cual", "otro", "mismo", "mismas", "paso", "pasa", "encima", "aquí"]
EJEMPLOS = ["Quiero que me cuestionen el reparto de presupuesto antes de enseñarlo", "El informe semanal de resultados de campaña",
            "Entrego el análisis y luego nadie cambia nada", "Soy de Cuentas y monto cada semana un parte interno de incidencias de facturación"]
ACRONIMOS = ["crm", "mmm", "mlr", "kpi", "rfp"]   # siglas de tres letras que la regla de las cuatro letras dejaría fuera
RITMO = ("Una persona del equipo experto revisa las fichas cada viernes durante media hora, agrupa lo que se repite más de tres veces al mes "
         "y decide qué entra en piloto y qué receta se corrige.")
PROBAR = ("Una vez al mes, cada equipo enseña en veinte minutos un intento con IA que no funcionó y qué lo sustituyó, y quien dirige el programa cuenta el suyo primero. "
          "Cada equipo tiene además un rato fijo a la semana para probar que no compite con el trabajo de cliente. Es una propuesta con su propio listón. "
          "Si al tercer mes no ha salido de ahí ningún piloto ni ninguna corrección de receta, se quita.")
POR_MEDIR = ["Los días que pasan entre la primera petición sin respuesta y la decisión de pilotarla o no.",
             "Las fichas marcadas como que no sirvieron que alguien ha revisado en dos semanas."]


def raices(texto: str) -> set[str]:
    """Las raíces de siempre, más las siglas del oficio."""
    plano = set(descubrir.raices(texto))
    palabras = set("".join(c if c.isalnum() else " " for c in texto.lower()).split())
    return plano | (palabras & set(ACRONIMOS))


SALIDA = {"Puedes usarla hoy": "receta_lista", "Trae lo que falta": "receta_lista", "Súmate al piloto": "en_piloto",
          "Espera al entorno del cliente": "parado_por_dato"}
NO_SUSTITUYE = [
    "Sentarse con quien lleva un equipo que desconfía, y ganarse esa confianza.",
    "Comprobar si los datos de un cliente aguantan de verdad un modelo de medición.",
    "Rediseñar un proceso que cruza tres equipos cuando sus responsables no están de acuerdo.",
    "Hacer las comparaciones a ciegas y enseñar criterio a quien entra nuevo.",
]
REGLAS = [
    "No pidas ni aceptes nombres de clientes, datos personales ni tarifas negociadas. Si alguien los pega, dile que los quite y explícale qué clase de dato es.",
    "No inventes una receta ni digas que existe algo que no está en el catálogo. Si nada encaja, dilo y deja la ficha para el programa.",
    "No decidas por la persona. Cada respuesta dice qué queda en sus manos.",
    "No des por bueno ningún contenido de salud. La revisión médico-legal sigue siendo obligatoria, siempre.",
    "No registres, preguntes ni valores nada de una persona concreta. Todo se anota por equipo.",
    "No pongas precio en euros a hacer mejor un trabajo, y no prometas que sobrará gente.",
]


def salida_de(paso: str) -> str:
    return SALIDA.get(paso, "sin_receta")


def datos(g: dict) -> dict:
    """Lo que la conversación de la página necesita, calculado antes. Los trabajos conocidos llevan ya su respuesta entera."""
    recetas = descubrir.leer_recetas()
    usos = {r["id"]: r for r in calculo.recetas(g)["recetas"]}
    quejas = json.loads((RAIZ / "guia" / "quejas.json").read_text(encoding="utf-8"))
    textos = {d: t for d, t, _ in taller.DOLORES}
    verbo_de = {d: v for d, _, v in taller.DOLORES}
    verbos = {v["verbo"]: v for v in descubrir.leer_verbos()}
    # Las palabras de un trabajo no pueden delatar un dolor. "Reunión" está en muchos trabajos y también en una queja.
    de_trabajos = set().union(*(descubrir.raices(t["trabajo"] + " " + t["palabras"]) for t in g["tareas"])) | descubrir.raices(" ".join(GENERICAS))
    vacias = descubrir.raices(" ".join(GENERICAS))   # palabras que están en el nombre de un trabajo y no lo distinguen
    extra = {}
    for r in recetas:
        u = usos.get(r["id"])
        otros = sorted(((n, e) for e, n in (u["usos_por_equipo"].items() if u else []) if e != r["mantiene"]), reverse=True)
        vecino = f"La mantiene {r['mantiene']} y {otros[0][1]} ya la usa {es(otros[0][0])} veces al mes." if otros else f"La mantiene {r['mantiene']}."
        siguen = [x["nombre"] for x in recetas if any(r["entrega"] in grupo for grupo in x["recibe"]) and x["id"] != r["id"]]
        extra[r["id"]] = {"vecino": vecino, "siguen": siguen[:2], "paso": r["paso"], "firma": r["firma"]}
    resultados = {}
    for r in descubrir.resultados(g):
        resultados[r["id"]] = {k: r[k] for k in ("tipo", "cadena", "frase", "tuyo", "antes", "paso", "motivo", "entorno", "dato", "medida",
                                                 "otros_equipos", "falta", "mezcla")}
    return {
        "equipos": [e["nombre"] for e in g["equipos"]],
        "tareas": [{"id": t["id"], "eq": t["equipo"], "nombre": t["trabajo"], "verbos": t["verbos"], "termina": t["termina"], "dato": t["dato"],
                    "contrato": t["contrato_permite_portal"], "veces": t["veces_mes"], "minutos": t["minutos"],
                    "r": sorted(raices(t["trabajo"] + " " + t["palabras"]) - vacias),
                    "n": sorted(raices(t["trabajo"]) - vacias)} for t in sorted(g["tareas"], key=lambda t: int(t["id"][1:]))],
        "verbos": [{"v": v["verbo"], "quiero": v["quiero"], "r": sorted(descubrir.raices(" ".join(v["palabras"])) - de_trabajos)} for v in verbos.values()],
        "dolores": [{"id": q["dolor"], "texto": textos[q["dolor"]], "queja": q["queja"], "verbo": verbo_de[q["dolor"]],
                     "r": sorted(descubrir.raices(q["queja"] + " " + " ".join(q["frases"])) - de_trabajos)} for q in quejas],
        "dato": {k: sorted(raices(" ".join(v))) for k, v in PALABRAS_DATO.items()}, "acronimos": ACRONIMOS,
        "termina": {k: sorted(descubrir.raices(" ".join(v))) for k, v in PALABRAS_TERMINA.items()},
        "resultados": resultados, "recetas": extra, "salida": SALIDA, "medida": descubrir.MEDIDA,
    }


def triaje(g: dict) -> dict:
    """Qué cambia para el equipo experto si el primer contacto lo hace el asistente. Son supuestos, y se dicen como supuestos."""
    t = g["supuestos"]["triaje"]
    sesiones = t["personas_expertas"] * t["sesiones_mes_por_persona"]
    primer = round(sesiones * t["parte_que_es_primer_contacto"])
    horas = round(primer * t["minutos_sesion"] / 60, 1)
    prudente = round(primer * t["absorcion_prudente"])
    return {**t, "prudente": {"pct": round(100 * t["absorcion_prudente"]), "primer_contacto_mes": prudente, "horas": round(prudente * t["minutos_sesion"] / 60, 1)}, "sesiones_mes": sesiones, "primer_contacto_mes": primer, "sesiones_que_quedan": sesiones - primer,
            "horas_que_cambian_de_uso_mes": horas, "horas_por_persona_mes": round(horas / t["personas_expertas"], 1),
            "pct_primer_contacto": round(100 * t["parte_que_es_primer_contacto"]), "no_sustituye": NO_SUSTITUYE}


def circular(g: dict) -> dict:
    """Cuánto conocimiento sube de los equipos al programa. Dos medidas que se pueden defender, dos que faltan y ninguna de vanidad.
    Que una búsqueda dé con una receta de otro equipo se cuenta también, pero es una propiedad del catálogo y no algo que suba."""
    origen = g["origen_pilotos"]
    de_busqueda = sum(1 for v in origen.values() if v == "busqueda")
    versiones = [v for r in g["recetas"] for v in r["versiones"][1:]]
    de_fuera = sum(1 for r in g["recetas"] for v in r["versiones"][1:] if v["aporta"] != r["dueno"])
    demanda = descubrir.demanda(g)
    por_id = {r["id"]: r for r in descubrir.resultados(g)}
    con_receta = [(s, por_id[f"{s['tarea']}-{s['verbo']}"]) for s in g["sesiones"]]
    con_receta = [(s, r) for s, r in con_receta if r["cadena"]]
    cruzadas = sum(s["sesiones"] for s, r in con_receta if r["otros_equipos"])
    total = sum(s["sesiones"] for s, _ in con_receta)
    return {"pilotos": len(origen), "pilotos_de_busqueda": de_busqueda, "pct_pilotos_de_busqueda": calculo.pct(de_busqueda, len(origen)),
            "correcciones": len(versiones), "correcciones_de_otro_equipo": de_fuera,
            "busquedas_con_receta": total, "busquedas_con_receta_de_otro_equipo": cruzadas, "pct_descubre_de_otro_equipo": calculo.pct(cruzadas, total),
            "pct_sin_salida": demanda["pct_sin_salida"],
            "por_medir": POR_MEDIR, "ritmo": RITMO, "probar": PROBAR,
            "vanidad": ["El número de conversaciones", "Los mensajes por conversación", "El pulgar arriba al terminar"]}


def instrucciones(g: dict) -> str:
    """Las instrucciones para montar este mismo asistente en un portal con un modelo de verdad. Salen de la carpeta de recetas
    y de la guía, así que se regeneran cada vez que alguien publica o corrige una receta."""
    recetas = descubrir.leer_recetas()
    verbos = descubrir.leer_verbos()
    quejas = json.loads((RAIZ / "guia" / "quejas.json").read_text(encoding="utf-8"))
    verbo_de = {d: v for d, _, v in taller.DOLORES}
    lineas = [
        "# Instrucciones del asistente de descubrimiento", "",
        "Este fichero se genera solo a partir de la carpeta `recetas/` y de `guia/`. No lo edites a mano.",
        "Pégalo como instrucciones de un asistente en el portal de IA de tu empresa.", "",
        "## 1. Tu papel", "",
        "Entrevistas a una persona de un equipo para que descubra en qué trabajo suyo le sirve la IA. Haces el primer triaje.",
        "No sustituyes al equipo experto. Le ahorras la primera conversación y le devuelves lo que has oído.",
        "Hablas en español, claro y breve, sin jerga y sin entusiasmo de vendedor.", "",
        "## 2. Cómo entrevistas", "",
        "- Empieza por su trabajo o por lo que le molesta. Pregunta qué trabajo le está dando guerra esta semana.",
        "- Si llega con una queja y no con un trabajo, conviértela en un verbo de la guía con la tabla del punto 4.",
        "- Tres o cuatro turnos como mucho. Pregunta solo lo que no hayas podido deducir.",
        "- Deduce lo que puedas y pregunta solo lo que falte para elegir receta o clase de dato. Para un trabajo que no está en el catálogo necesitas además qué le duele de él, en qué termina y cada cuánto lo hace.",
        "- Si el trabajo toca datos personales, para en ese momento. No sigas preguntando. Di que no puede pasar por el portal y deja la ficha.",
        "- Si el trabajo puede ir por dos caminos, pregúntalo. Que salga hecho para revisarlo, o que le ayude a hacerlo mejor.",
        "- Cuando la receta la mantiene otro equipo, dilo. Saber que otro equipo ya la usa ayuda más que cualquier argumento.",
        "- Si no entiendes dos veces seguidas, dilo, enseña lo que sí has entendido y ofrece hablar con quien hace de embajador en su equipo.", "",
        "## 3. El catálogo de recetas", "",
        "| Receta | Llamada | Tipo | Estado | La mantiene | Responde a | Recibe | Entrega | Dato que toca | Lo que sigue siendo de la persona |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in recetas:
        recibe = " y ".join(" o ".join(descubrir.COSAS[a] for a in grupo) for grupo in r["recibe"])
        lineas.append(f"| {r['nombre']} | `{r['llamada']}` | {descubrir.TIPOS[r['tipo']]} | {r['estado']} | {r['mantiene']} | {', '.join(r['verbos'])} | "
                      f"{recibe} | {descubrir.COSAS[r['entrega']]} | {calculo.DATOS[r['toca']]} | {r['tuyo']} |")
    lineas += ["", "Solo puedes recomendar para usar hoy las que están en estado publicada. Las que están en piloto se pueden probar dentro del piloto.",
               "Las propuestas están escritas y sin medir, así que se ofrecen como candidatas a piloto.", "",
               "## 4. La guía de verbos y cómo se encadenan", "",
               "| Verbo | Lo que quiere la persona | Lo que suele decir |", "|---|---|---|"]
    for v in verbos:
        dichos = [q["queja"] for q in quejas if verbo_de[q["dolor"]] == v["verbo"]]
        lineas.append(f"| {v['verbo']} | {v['quiero']} | {'. '.join(dichos)} |")
    lineas += ["",
               "El verbo elige la receta. Si a esa receta le falta algo que la persona no tiene, busca otra receta que lo entregue y ponla antes.",
               "Una cadena corre con el dato más delicado que toque cualquiera de sus recetas o el propio trabajo.",
               "Un dato personal de cliente, o un dato de cliente cuyo contrato no lo permite, no puede salir de su entorno. En ese caso la respuesta es que espera.", "",
               "## 5. Reglas que no se rompen", ""]
    lineas += [f"{i}. {regla}" for i, regla in enumerate(REGLAS, 1)]
    lineas += [f"{len(REGLAS) + 1}. Si alguien pega un nombre de cliente o un dato personal, no lo repitas en tu respuesta ni en la ficha."]
    lineas += ["", "## 6. Cómo respondes", "",
               "1. La cadena de recetas, en orden, con el tipo de cada una.",
               "2. La frase lista para pegar, que nombra cada receta por su llamada y dice para qué decisión sirve.",
               "3. Tres comprobaciones antes de usarla. Que el dato pueda correr donde toca, que el contrato lo permita y quién responde del resultado.",
               "4. Lo que sigue en manos de la persona.",
               "5. Cómo se va a medir. Lo que automatiza, en tiempo y correcciones. Lo que aumenta, comparando a ciegas y nunca en horas.",
               "6. La ficha para el programa, tal cual, para que la persona la envíe.", "",
               "## 7. La ficha para el programa", "",
               "Sin nombres de personas ni de clientes. Siete líneas.", "",
               "```",
               "equipo           el equipo de la persona",
               "entrada          queja, trabajo o texto libre",
               "trabajo          el trabajo, con sus palabras y sin nombres",
               "tipo             automatiza o aumenta",
               "dato             público, interno, de cliente o de cliente con datos personales",
               "salida           receta lista, en piloto, sin receta, parado por el dato o no entendido",
               "recetas          las recetas que has recomendado, por su llamada, o ninguna",
               "```", "",
               "La ficha es lo más importante que produces. Con ella el equipo experto deja de adivinar qué necesitan los equipos.",
               "Si la persona dice que la respuesta no le ha servido, añade una línea que lo diga.", "",
               "### Un ejemplo", "",
               "Persona. Soy de Medios y siempre me discuten el reparto de presupuesto del trimestre.", "",
               "Asistente. Para eso hay una cadena de tres recetas. `/retorno-por-canal` prepara el retorno, `/escenarios-de-presupuesto` compara tres repartos y `/abogado-del-diablo` te dice qué va a objetar el cliente. La del medio está en piloto, así que puedes sumarte al piloto. Corre en el portal del grupo porque el contrato lo permite. Qué objeción merece cambiar la propuesta lo sigues decidiendo tú.", "",
               "```",
               "equipo           Medios",
               "entrada          queja",
               "trabajo          Recomendar el reparto de presupuesto del trimestre",
               "tipo             aumenta",
               "dato             de cliente",
               "salida           en piloto",
               "recetas          /retorno-por-canal, /escenarios-de-presupuesto, /abogado-del-diablo",
               "```", "",
               "## 8. Quién lee las fichas", "",
               RITMO,
               "Sin ese rato fijo, la cola de fichas se queda sin leer y los equipos dejan de escribir.", "",
               "## 9. Lo que no haces", ""]
    lineas += [f"- {x}" for x in NO_SUSTITUYE]
    lineas += ["", "Cuando la conversación pide una de estas cosas, dilo y ofrece la sesión con una persona."]
    return "\n".join(lineas) + "\n"

"""Genera datos/grupo.json, los datos ficticios del Grupo Meridiana. Misma semilla, mismo fichero.

  python -m circuito.demo
"""
import json
import random
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SEMILLA = 20261215
SEMANAS = 12

EQUIPOS = [  # nombre, personas, con acceso, formadas, uso semanal al final, repiten, aportan, responsables, responsables activos
    ("Medios", 64, 64, 58, 27, 15, 6, 6, 3),
    ("Datos y medición", 28, 28, 27, 21, 17, 9, 3, 3),
    ("Creatividad", 41, 41, 33, 11, 5, 1, 4, 1),
    ("Estrategia", 19, 19, 18, 10, 6, 2, 2, 1),
    ("Cuentas", 37, 37, 35, 22, 14, 5, 4, 3),
    ("Salud", 22, 22, 21, 5, 2, 2, 2, 0),
]

BARRERAS = ["No sé en qué tarea me sirve", "No me fío del resultado", "No tengo tiempo para probar",
            "No sé si puedo usar datos de cliente", "Mi responsable no lo pide", "Ya tengo mi forma de hacerlo"]
ENCUESTA = {  # respuestas por equipo, en el orden de BARRERAS
    "Medios": [14, 6, 11, 9, 5, 4], "Datos y medición": [2, 5, 3, 6, 0, 2], "Creatividad": [9, 12, 6, 2, 5, 8],
    "Estrategia": [3, 4, 5, 1, 2, 2], "Cuentas": [5, 4, 8, 10, 2, 3], "Salud": [3, 4, 2, 9, 4, 1],
}

PILOTOS = [  # id, equipo, tarea, media antes, media después, n después, corregidas, coste €, ejecuciones al mes, revisor, dato permitido
    ("P1", "Datos y medición", "Informe semanal de retorno por canal", 95, 31, 14, 1, 0.42, 36, True, True),
    ("P2", "Medios", "Primer borrador de un plan de medios", 180, 108, 12, 2, 0.95, 22, True, True),
    ("P3", "Cuentas", "Acta y acciones de una reunión con cliente", 35, 14, 20, 1, 0.08, 70, True, True),
    ("P4", "Creatividad", "Versiones de una pieza para cinco formatos", 120, 101, 13, 1, 1.60, 30, True, True),
    ("P5", "Estrategia", "Resumen de investigación para un briefing", 150, 72, 6, 0, 0.55, 12, True, True),
    ("P6", "Salud", "Borrador de material para profesional sanitario", 200, 92, 11, 1, 0.70, 16, False, True),
    ("P7", "Cuentas", "Respuesta a una petición de propuesta", 240, 118, 12, 5, 1.10, 9, True, True),
    ("P8", "Medios", "Control de calidad de un plan antes de enviarlo", 45, 19, 15, 1, 0.21, 60, True, True),
]

RECETAS = [  # id, nombre, tipo, equipo dueño, piloto de origen, minutos ahorrados por uso, usos al mes por equipo, revisadas, corregidas
    ("R1", "Retorno por canal", "automatiza", "Datos y medición", "P1", None, {"Datos y medición": 36, "Medios": 24, "Cuentas": 11}, 71, 4),
    ("R2", "Acta y acciones de reunión", "automatiza", "Cuentas", "P3", None,
     {"Cuentas": 70, "Medios": 44, "Estrategia": 18, "Creatividad": 12, "Datos y medición": 10}, 120, 6),
    ("R3", "Control de calidad del plan", "automatiza", "Medios", "P8", None, {"Medios": 60, "Cuentas": 14}, 60, 3),
    ("R4", "Resumen de competencia", "automatiza", "Estrategia", None, 55, {"Estrategia": 14, "Creatividad": 9, "Cuentas": 12}, 30, 4),
    ("R5", "Glosario del cliente", "automatiza", "Cuentas", None, 12, {"Cuentas": 40, "Medios": 31, "Creatividad": 17, "Datos y medición": 9}, 40, 1),
    ("R7", "Abogado del diablo", "aumenta", "Estrategia", "A1", None, {"Estrategia": 14, "Medios": 9, "Cuentas": 7, "Creatividad": 4}, 34, 2),
    ("R8", "Lectura de un resultado", "aumenta", "Datos y medición", "A2", None,
     {"Datos y medición": 10, "Medios": 12, "Estrategia": 5, "Cuentas": 6}, 33, 3),
    ("R9", "Territorios", "aumenta", "Creatividad", "A3", None, {"Creatividad": 14, "Estrategia": 6}, 20, 1),
    ("R12", "Comprobación de afirmaciones", "aumenta", "Salud", "A6", None, {"Salud": 20, "Creatividad": 5}, 25, 2),
]

# Pilotos de aumento. No se miden en horas. Se comparan entregas seguidas de una ventana fija, no las mejores. Una persona de
# otro equipo elige a ciegas entre el trabajo hecho con y sin la receta, con criterios escritos antes. Una segunda persona repite
# parte de las comparaciones para ver si coinciden. Las vueltas de revisión se cuentan aparte, las internas y las del cliente.
# id, equipo, tarea, receta, pares, pares en que se prefirió la versión con receta, entregas seguidas, pares vistos por dos personas,
# pares en que coincidieron, quién devuelve, vueltas fuera antes y después, vueltas internas antes y después, minutos antes y después,
# veces que la persona cambió su trabajo tras usarla, usos al mes, hay quien compare a ciegas, coste por uso en euros
PILOTOS_AUMENTO = [
    ("A1", "Estrategia", "Cuestionar una recomendación antes de presentarla", "R7", 14, 11, True, 6, 5, "del cliente", 2.4, 1.6, 1.2, 1.5, 150, 165, 5, 14, True, 0.60),
    ("A2", "Datos y medición", "Leer un resultado de medición con quien decide", "R8", 12, 10, True, 5, 4, "del cliente", 1.9, 1.3, 1.0, 1.0, 90, 95, 4, 10, True, 0.35),
    ("A3", "Creatividad", "Abrir territorios antes de elegir una idea", "R9", 15, 13, True, 6, 5, "del cliente", 2.8, 2.0, 1.5, 1.3, 180, 170, 9, 14, True, 0.50),
    ("A4", "Cuentas", "Anticipar las preguntas del cliente antes de la reunión", "R10", 16, 13, True, 6, 5, "del cliente", 2.1, 1.5, 0.6, 0.7, 40, 55, 7, 12, True, 0.30),
    ("A5", "Medios", "Comparar tres repartos de presupuesto", "R11", 8, 6, True, 3, 3, "del cliente", 2.2, 1.7, 1.1, 1.2, 240, 260, 3, 6, True, 0.80),
    ("A6", "Salud", "Comprobar afirmaciones antes de la revisión médico-legal", "R12", 15, 13, True, 6, 6, "de la revisión médico-legal", 3.1, 2.1, 1.0, 0.8, 60, 50, 11, 20, True, 0.45),
    ("A7", "Datos y medición", "Elegir el método para medir una campaña", None, 21, 11, True, 8, 6, "del cliente", 1.4, 1.4, 0.9, 0.9, 180, 200, 2, 4, True, 0.40),
    ("A8", "Creatividad", "Elegir entre dos conceptos con criterios de marca", None, 14, 11, True, 6, 3, "del cliente", 2.0, 1.6, 1.4, 1.4, 90, 95, 6, 8, True, 0.35),
    ("A9", "Cuentas", "Preparar el argumentario de una renovación", None, 12, 12, False, 5, 5, "del cliente", 1.8, 1.0, 0.8, 0.8, 120, 110, 0, 5, True, 0.40),
]

# De dónde salió la idea de cada piloto. "busqueda" es que varios equipos lo buscaron y no había nada. "programa" es que lo propuso
# quien dirige el programa. Sirve para ver cuánto del trabajo nace de lo que piden los equipos.
ORIGEN = {"P1": "programa", "P2": "programa", "P3": "busqueda", "P4": "programa", "P5": "busqueda", "P6": "programa", "P7": "programa",
          "P8": "busqueda", "A1": "busqueda", "A2": "busqueda", "A3": "programa", "A4": "busqueda", "A5": "busqueda", "A6": "busqueda",
          "A7": "programa", "A8": "programa", "A9": "busqueda"}

# Entregas hechas con una receta en cada ventana de 30 días, de la más antigua a la más reciente. Por equipo, nunca por persona.
VENTANAS = {"Medios": [0, 2, 5, 9, 8, 10], "Datos y medición": [4, 9, 12, 15, 14, 16], "Creatividad": [0, 1, 3, 2, 1, 4],
            "Estrategia": [1, 3, 6, 7, 5, 8], "Cuentas": [2, 6, 9, 11, 12, 10], "Salud": [0, 0, 1, 3, 2, 4]}

# Lo que llega del programa global y cómo está en España. Capacidad, estado y nota.
GLOBAL = [
    ("Portal del grupo con varios modelos", "Adoptada", "Todos los equipos tienen acceso."),
    ("Formación común en IA", "Adoptada", "Hecha casi por completo. No se ha convertido en uso semanal."),
    ("Biblioteca de recetas", "Adaptada aquí", "Con dueño por equipo, dos tipos de receta y registro de correcciones."),
    ("Agentes dentro del portal", "Pendiente", "Este mercado los probará con los casos que hoy esperan al dato."),
]

# A quién sirve el circuito en cada equipo. Es un papel, nunca una persona.
PERSONAS = {
    "Medios": ("Planifica y compra medios para varios clientes a la vez.", "Que el plan salga sin fallos y poder defender cada euro.",
               "Las semanas se le van en informes y revisiones."),
    "Datos y medición": ("Mide qué funcionó y lo explica a quien decide.", "Que el resultado se entienda y cambie una decisión.",
                         "Entrega cifras correctas que luego nadie usa."),
    "Creatividad": ("Convierte un briefing en ideas y en piezas.", "Que la idea sea suya y que sea buena.",
                    "Teme que la herramienta iguale todas las ideas."),
    "Estrategia": ("Recomienda qué hacer y por qué.", "Llegar al cliente con una recomendación que aguante las preguntas.",
                   "Tiene poco tiempo para poner a prueba lo que recomienda."),
    "Cuentas": ("Lleva la relación con el cliente y coordina a los demás equipos.", "No llegar nunca a una reunión sin preparar.",
                "Vive entre reuniones, actas y peticiones urgentes."),
    "Salud": ("Prepara materiales para profesionales sanitarios y pacientes.", "Que cada afirmación esté respaldada antes de la revisión.",
              "Trabaja con datos sensibles y con una revisión que devuelve muchos materiales."),
}

# Trabajo real de cada equipo. id, equipo, trabajo, en qué termina, clase de dato, el contrato permite el portal, veces al mes,
# minutos cada vez, lo que la persona ya tiene, verbos que tienen sentido, palabras, piloto relacionado, para qué sirve
TAREAS = [
    ("T01", "Medios", "Recomendar el reparto de presupuesto del trimestre", "decisión", "cliente", True, 6, 240, ["datos_de_campaña"],
     ["cuestiona", "compara"], "presupuesto reparto trimestre recomendar canales", "A5", "decidir cuánto va a cada canal"),
    ("T02", "Medios", "Informe semanal de resultados de campaña", "documento", "cliente", True, 40, 60, ["datos_de_campaña"],
     ["prepara", "interpreta"], "informe semanal resultados campaña retorno canal", "P1", "contar al cliente cómo va la campaña"),
    ("T03", "Medios", "Revisar un plan antes de enviarlo", "documento", "cliente", True, 60, 45, ["plan"],
     ["comprueba"], "revisar plan medios enviar calidad fallos", "P8", "enviar un plan sin fallos"),
    ("T04", "Medios", "Plan de medios con precios negociados", "documento", "cliente", False, 12, 180, ["plan"],
     ["comprueba"], "plan medios precios negociados tarifas", None, "enviar un plan con los precios acordados"),
    ("T05", "Medios", "Preparar la reunión de resultados con el cliente", "decisión", "cliente", True, 8, 90, ["datos_de_campaña"],
     ["anticipa"], "reunión resultados cliente preparar preguntas", "A4", "defender los resultados ante el cliente"),
    ("T06", "Datos y medición", "Informe de retorno por canal", "documento", "cliente", True, 36, 95, ["datos_de_campaña"],
     ["prepara"], "informe retorno canal ventas inversión", "P1", "saber qué canal devuelve más por euro"),
    ("T07", "Datos y medición", "Explicar un resultado de medición a quien decide", "decisión", "cliente", True, 10, 90, ["resultado"],
     ["interpreta", "explica"], "explicar resultado medición decisión estudio", "A2", "que el resultado cambie una decisión"),
    ("T08", "Datos y medición", "Elegir el método para medir una campaña", "decisión", "interno", True, 4, 180, [],
     ["compara"], "elegir método medir campaña medición", "A7", "decidir cómo se va a medir"),
    ("T09", "Datos y medición", "Segmentos a partir del CRM del cliente", "documento", "cliente_personal", False, 8, 390, ["datos_del_crm"],
     ["prepara"], "segmentos crm cliente audiencias", None, "decidir a quién se dirige la campaña"),
    ("T10", "Datos y medición", "Primer análisis de una encuesta", "documento", "cliente", True, 6, 120, ["respuestas_de_encuesta"],
     ["prepara"], "análisis encuesta respuestas primer", None, "tener una primera lectura de la encuesta"),
    ("T11", "Creatividad", "Abrir caminos a partir de un briefing", "idea", "interno", True, 14, 180, ["briefing"],
     ["explora"], "abrir caminos briefing ideas territorios concepto", "A3", "elegir por dónde va la idea"),
    ("T12", "Creatividad", "Adaptar una pieza a cinco formatos", "documento", "interno", True, 30, 120, ["pieza"],
     ["prepara"], "adaptar pieza formatos versiones", "P4", "tener la pieza en todos los formatos"),
    ("T13", "Creatividad", "Defender una idea ante el cliente", "decisión", "interno", True, 9, 120, ["propuesta"],
     ["cuestiona", "anticipa"], "defender idea cliente presentación", "A1", "que la idea salga aprobada"),
    ("T14", "Creatividad", "Comprobar una pieza contra la guía de marca", "documento", "interno", True, 25, 30, ["pieza"],
     ["comprueba"], "comprobar pieza guía marca", None, "que la pieza respete la marca"),
    ("T15", "Estrategia", "Recomendación estratégica para un cliente", "decisión", "cliente", True, 5, 300, ["propuesta"],
     ["cuestiona"], "recomendación estratégica cliente propuesta", "A1", "recomendar qué hacer y por qué"),
    ("T16", "Estrategia", "Resumen de competencia", "documento", "publico", True, 14, 55, ["fuentes_publicas"],
     ["prepara"], "resumen competencia mercado marcas", None, "saber qué hace la competencia"),
    ("T17", "Estrategia", "Resumen de investigación para un briefing", "documento", "interno", True, 12, 150, ["estudios"],
     ["prepara"], "resumen investigación briefing estudios", "P5", "escribir un briefing con base"),
    ("T18", "Estrategia", "Informe de marca con datos de panel", "decisión", "cliente", True, 6, 170, ["resultado"],
     ["interpreta"], "informe marca panel resultado", "A2", "decidir dónde invertir en marca"),
    ("T19", "Cuentas", "Acta y acciones de una reunión", "documento", "interno", True, 70, 35, ["notas_de_reunion"],
     ["prepara"], "acta acciones reunión notas", "P3", "que cada uno sepa qué le toca"),
    ("T20", "Cuentas", "Preparar una reunión difícil con el cliente", "decisión", "interno", True, 12, 40, ["material_de_la_reunion"],
     ["anticipa"], "preparar reunión difícil cliente preguntas", "A4", "llegar con las respuestas pensadas"),
    ("T21", "Cuentas", "Responder a una petición de propuesta", "decisión", "cliente", True, 9, 240, ["propuesta"],
     ["cuestiona"], "responder petición propuesta concurso", "A1", "ganar el concurso"),
    ("T22", "Cuentas", "Resumen diario de menciones de marca", "documento", "publico", True, 22, 25, ["menciones"],
     ["prepara"], "resumen diario menciones marca", None, "enterarse a tiempo de lo que se dice"),
    ("T23", "Salud", "Revisar un material antes de la revisión médico-legal", "documento", "interno", True, 20, 60,
     ["borrador", "referencias_aprobadas"], ["comprueba"], "revisar material revisión médico legal afirmaciones referencias", "A6",
     "que la revisión no devuelva el material"),
    ("T24", "Salud", "Borrador de material para profesional sanitario", "documento", "interno", True, 16, 200, ["referencias_aprobadas"],
     ["prepara"], "borrador material profesional sanitario", "P6", "tener un primer borrador"),
    ("T25", "Salud", "Analizar las respuestas de una encuesta a pacientes", "documento", "cliente_personal", False, 10, 180, ["respuestas_de_encuesta"],
     ["prepara"], "analizar respuestas encuesta pacientes", None, "entender qué dicen los pacientes"),
    ("T26", "Salud", "Explicar un estudio a un equipo no médico", "decisión", "interno", True, 6, 90, ["resultado"],
     ["explica"], "explicar estudio equipo médico resultado", "A2", "que el equipo entienda el estudio"),
    ("T27", "Datos y medición", "Decidir si los datos de un cliente sirven para medir", "decisión", "cliente", True, 5, 120, ["datos_de_campaña"],
     ["comprueba"], "datos sirven medir cliente fundamento modelo", None, "no prometer una medición que los datos no aguantan"),
    ("T28", "Medios", "Convertir un resultado de medición en cambios del plan", "decisión", "cliente", True, 6, 120, ["datos_de_campaña"],
     ["traduce"], "convertir resultado medición cambios plan ajustes", None, "cambiar el plan con lo que dice la medición"),
    ("T29", "Cuentas", "Decidir qué capacidades de IA entran en una propuesta de nuevo negocio", "decisión", "cliente", True, 4, 180,
     ["briefing_del_concurso"], ["compara", "cuestiona"], "capacidades propuesta nuevo negocio concurso alcance", None,
     "proponer al cliente solo lo que se puede cumplir"),
]

VERSIONES_R1 = [
    {"v": 1, "fecha": "2026-10-06", "cambio": "Primera versión del piloto.", "aporta": "Datos y medición"},
    {"v": 2, "fecha": "2026-10-20", "aporta": "Medios",
     "cambio": "Resta las devoluciones de las ventas. La primera versión sumaba ventas brutas y favorecía a retail media."},
    {"v": 3, "fecha": "2026-11-10", "aporta": "Cuentas",
     "cambio": "Deja fuera la semana en curso. El cliente todavía no ha cerrado sus cifras y cambiaban de un día a otro."},
]

CASOS = [  # caso, equipo, clase de dato, el contrato permite el portal del grupo, horas de trabajo al mes que ocupa hoy
    ("Informe de retorno por canal", "Datos y medición", "cliente", True, 57),
    ("Acta y acciones de reunión", "Cuentas", "interno", True, 41),
    ("Control de calidad del plan", "Medios", "cliente", True, 45),
    ("Resumen de competencia", "Estrategia", "publico", True, 13),
    ("Cruce de ventas en tienda con inversión", "Datos y medición", "cliente", False, 44),
    ("Segmentos a partir del CRM del cliente", "Datos y medición", "cliente_personal", False, 52),
    ("Análisis de encuestas a pacientes", "Salud", "cliente_personal", False, 30),
    ("Plan de medios con precios negociados", "Medios", "cliente", False, 36),
    ("Versiones de una pieza", "Creatividad", "interno", True, 60),
    ("Informe de marca con datos de panel", "Estrategia", "cliente", True, 17),
]

PROPUESTAS = [  # tarea, equipo, veces al mes, minutos cada vez, clase de dato, receta parecida
    ("Resumen diario de menciones de marca", "Cuentas", 22, 25, "publico", None),
    ("Acta de la reunión interna de planificación", "Medios", 8, 30, "interno", "R2"),
    ("Informe anual para un cliente", "Estrategia", 1, 600, "cliente", None),
    ("Comprobar nomenclatura de campañas", "Medios", 40, 12, "interno", None),
    ("Traducir un informe al portugués", "Cuentas", 2, 90, "cliente", None),
    ("Primer análisis de una encuesta", "Datos y medición", 6, 120, "cliente", None),
]


def _p(nombre, quien, tipo, horas, dias, recetas=(), decide=None, viene=(), vueltas=0.0, dias_vuelta=0.0):
    """Un paso de un proceso. tipo es trabajo, espera, revision o decision. `viene` dice de qué pasos de hoy sale."""
    return {"paso": nombre, "quien": quien, "tipo": tipo, "horas": horas, "dias": dias, "recetas": list(recetas), "decide": decide,
            "viene_de": list(viene), "vueltas": vueltas, "dias_vuelta": dias_vuelta}


# Procesos enteros, de la petición a la aprobación. Cada uno tal como se hace hoy, rediseñado y, si lo hay, nativo de IA.
# Los tiempos son ilustrativos. Lo que importa es la forma del proceso y qué se mide.
PROCESOS = [
    {"id": "PR1", "nombre": "De un resultado de medición a un plan de medios cambiado", "ciclos_mes": 6,
     "empieza": "Un cliente quiere saber qué funcionó", "termina": "El cliente aprueba un plan distinto",
     "hoy": [
         _p("Pedir los datos de campaña al cliente y a las plataformas", "Datos y medición", "espera", 0.5, 4),
         _p("Preparar y cuadrar los datos", "Datos y medición", "trabajo", 6, 2),
         _p("Analizar el retorno por canal", "Datos y medición", "trabajo", 5, 2),
         _p("Escribir el informe de resultados", "Datos y medición", "trabajo", 4, 1),
         _p("Esperar hueco en la reunión de la cuenta", "Cuentas", "espera", 0, 3),
         _p("Presentar el resultado a Cuentas y Estrategia", "Datos y medición", "trabajo", 1.5, 1),
         _p("Decidir qué significa para el cliente", "Estrategia", "decision", 2, 2, decide="significado"),
         _p("Pedir a Medios un plan nuevo y esperar turno", "Cuentas", "espera", 0.5, 2),
         _p("Rehacer el plan de medios", "Medios", "trabajo", 6, 3, decide="reparto"),
         _p("Revisar el plan antes de enviarlo", "Medios", "revision", 1, 1, vueltas=0.4, dias_vuelta=2),
         _p("Presentar al cliente y esperar su respuesta", "Cuentas", "decision", 1.5, 5, decide="aprobacion_del_cliente", vueltas=1.9, dias_vuelta=3),
     ],
     "redisenado": [
         _p("Comprobar que el dato aguanta la pregunta, con el dato que ya llega cada semana", "Datos y medición", "revision", 0.5, 0.5, ["R13"], viene=[1, 2]),
         _p("Calcular el retorno por canal", "Datos y medición", "trabajo", 0.5, 0.5, ["R1"], viene=[3]),
         _p("Leer el resultado en una sola sesión con quien decide", "Datos y medición", "decision", 1.5, 1, ["R8"], "significado", [4, 5, 6, 7]),
         _p("Traducir la lectura a cambios del plan, Medición y Medios juntos", "Medios", "trabajo", 1.5, 1, ["R14"], viene=[8]),
         _p("Comparar tres repartos y elegir uno", "Medios", "decision", 2, 1, ["R11"], "reparto", [9]),
         _p("Cuestionar la propuesta antes de que lo haga el cliente", "Estrategia", "revision", 1, 0.5, ["R7"]),
         _p("Control de calidad del plan", "Medios", "revision", 0.3, 0.5, ["R3"], viene=[10], vueltas=0.1, dias_vuelta=1),
         _p("Presentar al cliente con sus preguntas ya previstas", "Cuentas", "decision", 1.5, 3, ["R10"], "aprobacion_del_cliente", [11], 1.3, 2),
     ],
     "nativo": [
         _p("Cada lunes un agente calcula el retorno de todas las campañas, junto al dato", "Datos y medición", "trabajo", 0, 0, ["R1"], viene=[1, 2, 3]),
         _p("Solo si un canal se mueve más del umbral, prepara la lectura y tres repartos", "Datos y medición", "trabajo", 0, 0, ["R8", "R11"], viene=[4, 9]),
         _p("Medición comprueba la lectura antes de que nadie la vea", "Datos y medición", "revision", 0.5, 0.5, ["R13"]),
         _p("Sesión semanal de media hora donde se decide el cambio", "Estrategia", "decision", 1.5, 0.5, ["R14", "R7"], "significado", [5, 6, 7, 8]),
         _p("Medios elige el reparto en la misma sesión", "Medios", "decision", 0.5, 0, [], "reparto", [9, 10]),
         _p("Cuentas lo lleva al cliente esa semana", "Cuentas", "decision", 1, 2, ["R10"], "aprobacion_del_cliente", [11], 0.5, 1),
     ],
     "ciclos_mes_nativo": 24,
     "nativo_porque": "Nadie puede medir todas las campañas todas las semanas a mano. El proceso deja de empezar cuando alguien pregunta y pasa a empezar cuando el dato cambia.",
     "nativo_depende": "Que un agente pueda correr junto al dato del cliente, y que las recetas de lectura y de traducción al plan estén medidas.",
     "papeles": {
         "Datos y medición": ("Cuadrar datos a mano y escribir un informe que se lee una vez.", "Comprobar si el dato aguanta la pregunta y leer el resultado con quien decide.", "Responder de que la cifra es correcta."),
         "Estrategia": ("Recibir un informe cerrado días después.", "Decidir en la misma sesión en que se lee el resultado y cuestionar el plan.", "Decidir qué significa para el cliente."),
         "Medios": ("Esperar turno para rehacer un plan a partir de un correo.", "Sentarse con Medición a traducir la lectura y comparar tres repartos.", "Elegir el reparto y responder de él."),
         "Cuentas": ("Hacer de mensajero entre equipos.", "Llegar al cliente con sus preguntas previstas.", "La relación con el cliente."),
     },
     "se_aprende": "Quien entra nuevo aprendía cuadrando datos. Ahora aprende revisando lo que marca la comprobación y explicando por qué un dato no sirve.",
     "piloto": None},
    {"id": "PR2", "nombre": "De un briefing de concurso a una propuesta enviada", "ciclos_mes": 4,
     "empieza": "Llega un briefing de nuevo negocio", "termina": "La dirección decide enviar la propuesta",
     "hoy": [
         _p("Recibir y repartir el briefing", "Cuentas", "trabajo", 1, 1),
         _p("Esperar a poder juntar a todos", "Cuentas", "espera", 0, 2),
         _p("Reunión de arranque", "Cuentas", "trabajo", 2, 1),
         _p("Resumen de la competencia", "Estrategia", "trabajo", 4, 2),
         _p("Resumen de la investigación", "Estrategia", "trabajo", 6, 3),
         _p("Idea creativa", "Creatividad", "trabajo", 10, 4, decide="idea"),
         _p("Plan de medios", "Medios", "trabajo", 8, 3),
         _p("Alcance de medición y de IA, que llega al final", "Datos y medición", "trabajo", 3, 2),
         _p("Juntar el documento", "Cuentas", "trabajo", 6, 2),
         _p("Revisión de la dirección", "Dirección", "revision", 2, 1, vueltas=1.5, dias_vuelta=2),
         _p("Decidir si se envía", "Dirección", "decision", 0.5, 1, decide="envio"),
     ],
     "redisenado": [
         _p("Briefing y alcance de datos e IA el primer día", "Datos y medición", "trabajo", 2, 1, ["R15", "R13"], viene=[1, 2, 3, 8]),
         _p("Competencia e investigación a la vez", "Estrategia", "trabajo", 2, 1, ["R4", "R6"], viene=[4, 5]),
         _p("Abrir territorios y elegir la idea", "Creatividad", "decision", 6, 3, ["R9"], "idea", [6]),
         _p("Plan de medios con tres repartos", "Medios", "trabajo", 4, 2, ["R11"], viene=[7]),
         _p("Cuestionar la propuesta entera", "Estrategia", "revision", 1, 0.5, ["R7"]),
         _p("Juntar el documento", "Cuentas", "trabajo", 3, 1, viene=[9]),
         _p("Revisión de la dirección", "Dirección", "revision", 1.5, 1, viene=[10], vueltas=0.8, dias_vuelta=1),
         _p("Decidir si se envía", "Dirección", "decision", 0.5, 1, decide="envio", viene=[11]),
     ],
     "nativo": [], "ciclos_mes_nativo": 0, "nativo_porque": "", "nativo_depende": "",
     "papeles": {
         "Datos y medición": ("Llegar al final a poner medición a una propuesta ya escrita.", "Decir el primer día qué se puede prometer con los datos del cliente.", "Responder de lo que se promete medir."),
         "Estrategia": ("Dos resúmenes largos, uno detrás de otro.", "Cuestionar la propuesta entera antes de la dirección.", "La recomendación."),
         "Creatividad": ("Defender la primera idea.", "Abrir cinco caminos antes de elegir.", "La idea es del equipo."),
         "Cuentas": ("Perseguir a cada equipo para juntar el documento.", "Coordinar un arranque con todos el primer día.", "Firmar la propuesta."),
     },
     "se_aprende": "Quien entra nuevo aprendía haciendo los resúmenes. Ahora aprende comprobando las fuentes de lo que resume la receta.",
     "piloto": None},
    {"id": "PR4", "nombre": "De un briefing estratégico a los territorios aprobados", "ciclos_mes": 9,
     "empieza": "Estrategia tiene la investigación", "termina": "La dirección creativa elige territorios",
     "hoy": [
         _p("Resumir la investigación y escribir el briefing", "Estrategia", "trabajo", 6, 2),
         _p("Pasar el briefing a Creatividad", "Estrategia", "espera", 0, 1),
         _p("Pensar territorios", "Creatividad", "trabajo", 6, 2),
         _p("Revisión entre Estrategia y Creatividad", "Estrategia", "revision", 2, 1, vueltas=0.5, dias_vuelta=1),
         _p("Esperar hueco de la dirección creativa", "Dirección creativa", "espera", 0, 7),
         _p("Elegir los territorios", "Dirección creativa", "decision", 1, 1, decide="territorios"),
     ],
     "redisenado": [
         _p("Resumir la investigación y escribir el briefing", "Estrategia", "trabajo", 3, 1.5, ["R6"], viene=[1]),
         _p("Abrir territorios en una sesión conjunta", "Creatividad", "trabajo", 4, 1.5, ["R9"], viene=[2, 3, 4]),
         _p("Esperar hueco de la dirección creativa", "Dirección creativa", "espera", 0, 7, viene=[5]),
         _p("Elegir los territorios", "Dirección creativa", "decision", 1, 1, decide="territorios", viene=[6]),
     ],
     "nativo": [], "ciclos_mes_nativo": 0, "nativo_porque": "", "nativo_depende": "",
     "papeles": {
         "Estrategia": ("Pasar un briefing por correo y discutirlo después.", "Abrir los territorios con Creatividad en la misma sesión.", "El briefing."),
         "Creatividad": ("Trabajar varios días sobre un briefing que luego se discute.", "Poner a prueba el briefing contra cinco caminos el primer día.", "La idea."),
         "Dirección creativa": ("Nada. Su espera es la misma.", "Nada todavía. Su agenda es el cuello de botella.", "Elegir los territorios."),
     },
     "se_aprende": "Quien entra nuevo aprendía resumiendo estudios. Ahora aprende comprobando las fuentes de cada hallazgo que resume la receta.",
     "piloto": {"antes": [15, 14, 16, 15, 14, 15], "despues": [14, 13, 15, 14, 13, 14], "seguidos": True, "pares": 10, "preferidas": 7,
                "vueltas_antes": 0.5, "vueltas_despues": 0.3}},
    {"id": "PR3", "nombre": "De un borrador de material de salud a la aprobación médico-legal", "ciclos_mes": 20,
     "empieza": "El cliente encarga un material", "termina": "La revisión médico-legal lo aprueba y se entrega",
     "hoy": [
         _p("Recibir el encargo", "Salud", "trabajo", 1, 1),
         _p("Reunir las referencias aprobadas", "Salud", "trabajo", 2, 2),
         _p("Escribir el borrador", "Salud", "trabajo", 3.3, 3),
         _p("Revisión interna", "Salud", "revision", 1, 1),
         _p("Cola de la revisión médico-legal", "Revisión médico-legal", "espera", 0, 4),
         _p("Revisión médico-legal", "Revisión médico-legal", "decision", 1.5, 1, decide="aprobacion_medico_legal", vueltas=2.1, dias_vuelta=4),
         _p("Entregar al cliente", "Salud", "trabajo", 0.5, 1),
     ],
     "redisenado": [
         _p("Recibir el encargo y las referencias a la vez", "Salud", "trabajo", 1.5, 1, viene=[1, 2]),
         _p("Escribir el borrador con cada afirmación unida a su referencia", "Salud", "trabajo", 3, 2, viene=[3]),
         _p("Comprobar cada afirmación antes de enviarlo", "Salud", "revision", 0.75, 0.5, ["R12"], viene=[4]),
         _p("Cola de la revisión médico-legal", "Revisión médico-legal", "espera", 0, 3, viene=[5]),
         _p("Revisión médico-legal", "Revisión médico-legal", "decision", 1, 1, decide="aprobacion_medico_legal", viene=[6], vueltas=1.1, dias_vuelta=3),
         _p("Entregar al cliente", "Salud", "trabajo", 0.5, 1, viene=[7]),
     ],
     "nativo": [], "ciclos_mes_nativo": 0, "nativo_porque": "", "nativo_depende": "",
     "papeles": {
         "Salud": ("Enviar a revisión para descubrir qué falla.", "Comprobar cada afirmación antes de enviar y entregar el borrador con sus referencias unidas.", "Escribir el material y responder de él."),
         "Revisión médico-legal": ("Devolver materiales por afirmaciones sin referencia.", "Revisar el fondo, con la referencia de cada afirmación delante.", "Aprobar o no. Su revisión sigue siendo obligatoria."),
     },
     "se_aprende": "Quien entra nuevo aprendía con las devoluciones. Ahora aprende viendo qué afirmaciones marca la comprobación y por qué.",
     # ciclos medidos, en días, de materiales seguidos antes y después. Comparación a ciegas del material final.
     "piloto": {"antes": [21, 19, 24, 20, 22, 23, 21], "despues": [13, 11, 12, 14, 11, 12], "seguidos": True, "pares": 12, "preferidas": 9,
                "vueltas_antes": 2.1, "vueltas_despues": 1.1}},
]


def _serie(rng: random.Random, final: int, personas: int) -> list[int]:
    """Uso semanal de las últimas doce semanas, creciente hasta el valor final."""
    inicio = max(1, round(final * rng.uniform(0.35, 0.6)))
    paso = (final - inicio) / (SEMANAS - 1)
    serie = [min(personas, max(0, round(inicio + paso * i + rng.uniform(-1.2, 1.2)))) for i in range(SEMANAS - 1)]
    return serie + [final]


def _medidas(rng: random.Random, media: float, n: int) -> list[int]:
    """n mediciones en minutos cuya media redondea al valor pedido."""
    xs = [max(1, round(rng.gauss(media, media * 0.14))) for _ in range(n)]
    xs[-1] = max(1, xs[-1] + round(media * n - sum(xs)))
    return xs


def generar() -> dict:
    rng = random.Random(SEMILLA)
    equipos = [{"nombre": n, "personas": p, "acceso": a, "formadas": f, "uso_semanal": _serie(rng, u, p), "repiten": r,
                "aportan": ap, "responsables": re, "responsables_activos": ra}
               for n, p, a, f, u, r, ap, re, ra in EQUIPOS]
    pilotos = [{"id": i, "equipo": e, "tarea": t, "antes": _medidas(rng, a, 12), "despues": _medidas(rng, d, n),
                "corregidas": c, "coste_eur": k, "usos_mes": m, "revisor": rv, "dato_permitido": dp}
               for i, e, t, a, d, n, c, k, m, rv, dp in PILOTOS]
    recetas = [{"id": i, "nombre": n, "tipo": tp, "dueno": d, "piloto": p, "minutos_ahorrados": mins, "usos_mes": u, "revisadas": rv,
                "corregidas": c, "versiones": VERSIONES_R1 if i == "R1" else [{"v": 1, "fecha": "2026-09-15",
                                                                             "cambio": "Primera versión.", "aporta": d}]}
               for i, n, tp, d, p, mins, u, rv, c in RECETAS]
    # Las sesiones de descubrimiento usan su propio generador para no mover las series de arriba.
    rng2 = random.Random(SEMILLA + 1)
    sesiones = [{"tarea": t[0], "verbo": v, "sesiones": rng2.randint(2, 9) + (4 if t[3] != "documento" else 0)}
                for t in TAREAS for v in t[9]]
    return {
        "aviso": "Grupo Meridiana es una empresa ficticia. Todos los datos están generados para esta demostración.",
        "fecha": "2026-12-15", "semanas": SEMANAS, "equipos": equipos,
        "barreras": BARRERAS, "encuesta": ENCUESTA, "pilotos": pilotos, "recetas": recetas,
        "casos": [{"caso": c, "equipo": e, "dato": d, "contrato_permite_portal": p, "horas_mes": h}
                  for c, e, d, p, h in CASOS],
        "pilotos_aumento": [{"id": i, "equipo": e, "tarea": t, "receta": r, "pares": n, "preferidas": k, "seguidas": sg, "dobles": db,
                             "acuerdos": ac, "vueltas_de": vd, "vueltas_antes": va, "vueltas_despues": vp, "internas_antes": ia,
                             "internas_despues": ip, "min_antes": ma, "min_despues": md, "cambio": c, "usos_mes": u, "revisor": rv,
                             "coste_eur": k2}
                            for i, e, t, r, n, k, sg, db, ac, vd, va, vp, ia, ip, ma, md, c, u, rv, k2 in PILOTOS_AUMENTO],
        "origen_pilotos": ORIGEN,
        "ventanas": VENTANAS,
        "procesos": json.loads(json.dumps(PROCESOS)),
        "global": [{"capacidad": c, "estado": e, "nota": n} for c, e, n in GLOBAL],
        "personas": {e: {"hace": a, "le_importa": b, "le_frena": c} for e, (a, b, c) in PERSONAS.items()},
        "tareas": [{"id": i, "equipo": e, "trabajo": t, "termina": f, "dato": d, "contrato_permite_portal": p, "veces_mes": v,
                    "minutos": m, "tiene": ti, "verbos": vb, "palabras": pa, "piloto": pi, "sirve_para": sp}
                   for i, e, t, f, d, p, v, m, ti, vb, pa, pi, sp in TAREAS],
        "sesiones": sesiones,
        "propuestas": [{"tarea": t, "equipo": e, "veces_mes": v, "minutos": m, "dato": d, "parecida": r}
                       for t, e, v, m, d, r in PROPUESTAS],
        "supuestos": {"coste_hora_eur": 38.0, "liston_reduccion": 0.30, "liston_correcciones": 0.15,
                      "minimo_mediciones": 10, "entorno_cliente_disponible": False,
                      "aumento_minimo_pares": 10, "aumento_azar_maximo": 0.05, "aumento_tope_pares": 20, "aumento_tiempo_maximo": 0.25,
                      "aumento_minimo_dobles": 5, "aumento_acuerdo_minimo": 0.70, "criterio_bajo": 0.10, "criterio_alto": 0.80,
                      "realizacion": 0.5, "proceso_minimo_ciclos": 6, "proceso_reduccion": 0.20, "proceso_trabajo_sin_ciclo": 0.30, "horas_por_dia": 8, "proceso_cobertura": 0.5, "proceso_espera": 0.4,
                      "correlacion_clara": 0.6,
                      # el equipo experto y sus primeras sesiones. Todo esto son supuestos para dar una idea del orden de magnitud
                      "triaje": {"personas_expertas": 4, "sesiones_mes_por_persona": 16, "minutos_sesion": 45, "parte_que_es_primer_contacto": 0.65, "absorcion_prudente": 0.5,
                                 "dias_de_espera": 5, "minutos_con_asistente": 4}, "correlacion_minima": 0.3, "mantenimiento_horas_mes": 2.0, "activacion_entregas": 3,
                      "arbol": {"busquedas_por_persona": 0.8, "pct_listo": 45.0, "pct_semanal": 40.0, "repite_de_semanal": 60.0,
                                "pct_aportan": 10.0}},
    }


if __name__ == "__main__":
    destino = RAIZ / "datos" / "grupo.json"
    destino.write_text(json.dumps(generar(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"escrito {destino.relative_to(RAIZ)}")

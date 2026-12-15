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
    ("Salud", 22, 22, 21, 5, 2, 0, 2, 0),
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
    ("P3", "Cuentas", "Acta y acciones de una reunión con cliente", 35, 9, 20, 1, 0.08, 140, True, True),
    ("P4", "Creatividad", "Versiones de una pieza para cinco formatos", 120, 101, 13, 1, 1.60, 30, True, True),
    ("P5", "Estrategia", "Resumen de investigación para un briefing", 150, 72, 6, 0, 0.55, 12, True, True),
    ("P6", "Salud", "Borrador de material para profesional sanitario", 200, 92, 11, 1, 0.70, 16, False, True),
    ("P7", "Cuentas", "Respuesta a una petición de propuesta", 240, 118, 12, 5, 1.10, 9, True, True),
    ("P8", "Medios", "Control de calidad de un plan antes de enviarlo", 45, 19, 15, 1, 0.21, 60, True, True),
]

RECETAS = [  # id, nombre, equipo dueño, piloto de origen, minutos ahorrados por uso, usos al mes por equipo, revisadas, corregidas
    ("R1", "Retorno por canal", "Datos y medición", "P1", None, {"Datos y medición": 36, "Medios": 24, "Cuentas": 11}, 71, 4),
    ("R2", "Acta y acciones de reunión", "Cuentas", "P3", None,
     {"Cuentas": 140, "Medios": 85, "Estrategia": 30, "Creatividad": 22, "Datos y medición": 18}, 120, 6),
    ("R3", "Control de calidad del plan", "Medios", "P8", None, {"Medios": 60, "Cuentas": 14}, 60, 3),
    ("R4", "Resumen de competencia", "Estrategia", None, 55, {"Estrategia": 14, "Creatividad": 9, "Cuentas": 12}, 30, 4),
    ("R5", "Glosario del cliente", "Cuentas", None, 12, {"Cuentas": 40, "Medios": 31, "Creatividad": 17, "Datos y medición": 9}, 40, 1),
]

VERSIONES_R1 = [
    {"v": 1, "fecha": "2026-10-06", "cambio": "Primera versión del piloto.", "aporta": "Datos y medición"},
    {"v": 2, "fecha": "2026-10-20", "aporta": "Medios",
     "cambio": "Resta las devoluciones de las ventas. La primera versión sumaba ventas brutas y favorecía a retail media."},
    {"v": 3, "fecha": "2026-11-10", "aporta": "Cuentas",
     "cambio": "Deja fuera la semana en curso. El cliente todavía no ha cerrado sus cifras y cambiaban de un día a otro."},
]

CASOS = [  # caso, equipo, clase de dato, el contrato permite el portal del grupo, horas al mes en juego
    ("Informe de retorno por canal", "Datos y medición", "cliente", True, 38),
    ("Acta y acciones de reunión", "Cuentas", "interno", True, 61),
    ("Control de calidad del plan", "Medios", "cliente", True, 26),
    ("Resumen de competencia", "Estrategia", "publico", True, 12),
    ("Cruce de ventas en tienda con inversión", "Datos y medición", "cliente", False, 44),
    ("Segmentos a partir del CRM del cliente", "Datos y medición", "cliente_personal", False, 52),
    ("Respuesta a encuestas de pacientes", "Salud", "cliente_personal", False, 30),
    ("Plan de medios con precios negociados", "Medios", "cliente", False, 35),
    ("Versiones de una pieza", "Creatividad", "interno", True, 9),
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
    recetas = [{"id": i, "nombre": n, "dueno": d, "piloto": p, "minutos_ahorrados": mins, "usos_mes": u, "revisadas": rv,
                "corregidas": c, "versiones": VERSIONES_R1 if i == "R1" else [{"v": 1, "fecha": "2026-09-15",
                                                                             "cambio": "Primera versión.", "aporta": d}]}
               for i, n, d, p, mins, u, rv, c in RECETAS]
    return {
        "aviso": "Grupo Meridiana es una empresa ficticia. Todos los datos están generados para esta demostración.",
        "fecha": "2026-12-15", "semanas": SEMANAS, "equipos": equipos,
        "barreras": BARRERAS, "encuesta": ENCUESTA, "pilotos": pilotos, "recetas": recetas,
        "casos": [{"caso": c, "equipo": e, "dato": d, "contrato_permite_portal": p, "horas_mes": h}
                  for c, e, d, p, h in CASOS],
        "propuestas": [{"tarea": t, "equipo": e, "veces_mes": v, "minutos": m, "dato": d, "parecida": r}
                       for t, e, v, m, d, r in PROPUESTAS],
        "supuestos": {"coste_hora_eur": 38.0, "liston_reduccion": 0.30, "liston_correcciones": 0.15,
                      "minimo_mediciones": 10, "entorno_cliente_disponible": False},
    }


if __name__ == "__main__":
    destino = RAIZ / "datos" / "grupo.json"
    destino.write_text(json.dumps(generar(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"escrito {destino.relative_to(RAIZ)}")

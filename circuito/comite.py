"""Una página para el comité local. La escribe el código a partir de los hechos, sin modelo.

La comprobación vale también para un borrador escrito por un modelo. Falla si el texto cita una cifra
que no está en los hechos.
"""
import re

from circuito import calculo, descubrir, medicion, procesos
from circuito.calculo import es

NUMERO = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)*")


def hechos(g: dict) -> dict:
    e, p, r, d = calculo.embudo(g), calculo.pilotos(g), calculo.recetas(g), calculo.donde(g)
    b, c = calculo.barreras(g), medicion.comparar()
    a, dm = calculo.pilotos_aumento(g), descubrir.demanda(g)
    pr = procesos.procesos(g)
    medido = next((f for f in pr["procesos"] if f["estado"] == "Rediseñado y medido"), None)
    listo = next((f for f in pr["procesos"] if f["estado"] == "Listo para pilotar"), None)
    peor = min(e["equipos"], key=lambda f: f["pct"]["semanal"])
    return {
        "fecha": g["fecha"], "personas": e["personas"], "pct_formadas": e["pct_total"]["formadas"],
        "pct_semanal": e["pct_total"]["semanal"], "pct_repiten": e["pct_total"]["repiten"], "pct_aportan": e["pct_total"]["aportan"],
        "equipo_menor_uso": peor["equipo"], "pct_menor_uso": peor["pct"]["semanal"],
        "barrera_principal": b["grupo"][0]["barrera"], "pct_barrera_principal": b["grupo"][0]["pct"],
        "pilotos": len(p["pilotos"]), "escalar": [f["tarea"] for f in p["pilotos"] if f["decision"] == "Escalar"],
        "arreglar": [f["tarea"] for f in p["pilotos"] if f["decision"] == "Arreglar"],
        "parar": [f["tarea"] for f in p["pilotos"] if f["decision"] == "Parar"],
        "en_espera": [f["tarea"] for f in p["pilotos"] if f["decision"] == "En espera"],
        "n_escalar": p["cuenta"].get("Escalar", 0), "horas_mes_escalar": p["horas_mes_escalar"], "valor_mes_escalar_eur": p["valor_mes_escalar_eur"],
        "recetas": len(r["recetas"]), "recetas_reutilizadas": r["reutilizadas"], "horas_fuera_mes": r["horas_fuera_mes"],
        "casos_bloqueados": d["bloqueados"], "horas_bloqueadas_mes": d["horas_bloqueadas_mes"],
        "aumento_escalar": [f["tarea"] for f in a["pilotos"] if f["decision"] == "Escalar"],
        "aumento_n_escalar": a["cuenta"].get("Escalar", 0), "aumento_pilotos": len(a["pilotos"]),
        "aumento_pares": a["pares_escalar"], "aumento_preferidas": a["preferidas_escalar"],
        "aumento_vueltas_mes": a["vueltas_evitadas_mes"], "aumento_cambio": a["cambio_escalar"],
        "busquedas": dm["sesiones"], "semanas": dm["semanas"], "pct_busquedas_aumenta": dm["pct_aumenta"],
        "pct_busquedas_sin_salida": dm["pct_sin_salida"], "mas_buscado_sin_salida": dm["huecos"][0]["trabajo"],
        "permeabilidad_pct": r["permeabilidad_pct"], "pct_usos_aumenta": r["pct_usos_aumenta"],
        "aumento_cambio_pct": a["cambio_escalar_pct"], "aumento_arreglar": [f["tarea"] for f in a["pilotos"] if f["decision"] == "Arreglar"],
        "aumento_en_espera": [f["tarea"] for f in a["pilotos"] if f["decision"] == "En espera"],
        "avisos_criterio": a["avisos_criterio"], "valor_bruto_mes_escalar_eur": p["valor_bruto_mes_escalar_eur"],
        "realizacion_pct": p["realizacion_pct"], "equipos_sin_dato": [e for e, _ in d["por_equipo"]],
        "global": g["global"],
        "procesos": len(pr["procesos"]), "pct_uso_en_tareas": pr["escalera"][0]["pct_usos"],
        "proceso_medido": medido and {"nombre": medido["nombre"], "antes_dias": medido["piloto"]["antes_dias"],
                                      "despues_dias": medido["piloto"]["despues_dias"], "ciclos": medido["piloto"]["ciclos"]},
        "proceso_listo": listo and {"nombre": listo["nombre"], "hoy_dias": listo["versiones"]["hoy"]["ciclo_dias"],
                                    "despues_dias": listo["versiones"]["redisenado"]["ciclo_dias"],
                                    "faltan": len(listo["versiones"]["redisenado"]["recetas_sin_publicar"])},
        "turnos_una_a_una": c["una_a_una"]["turnos"], "turnos_un_programa": c["un_programa"]["turnos"],
        "coste_una_a_una_eur": c["una_a_una"]["coste_eur"], "coste_un_programa_eur": c["un_programa"]["coste_eur"],
    }


def _procesos_txt(h: dict) -> str:
    texto = f"El {es(h['pct_uso_en_tareas'])}% del uso de recetas sigue siendo asistir una tarea suelta. Hay {es(h['procesos'])} procesos mapeados de principio a fin."
    if h["proceso_medido"]:
        m = h["proceso_medido"]
        texto += f" «{m['nombre']}» ya está rediseñado y medido, de {es(m['antes_dias'])} a {es(m['despues_dias'])} días en {es(m['ciclos'])} ciclos seguidos."
    if h["proceso_listo"]:
        x = h["proceso_listo"]
        texto += f" «{x['nombre']}» está listo para pilotar y pasaría de {es(x['hoy_dias'])} a {es(x['despues_dias'])} días, con {es(x['faltan'])} recetas todavía por medir."
    return texto


def _lista(xs: list[str]) -> str:
    return "; ".join(xs) if xs else "ninguno"


def redactar(h: dict) -> list[tuple[str, str]]:
    """Cada punto es un titular y una frase. Las cifras se copian de los hechos."""
    return [
        ("Dónde estamos", f"De {es(h['personas'])} personas, el {es(h['pct_formadas'])}% está formado, el {es(h['pct_semanal'])}% usa la IA cada semana "
                          f"y el {es(h['pct_aportan'])}% ha aportado una receta o una corrección."),
        ("Dónde actuar primero", f"{h['equipo_menor_uso']} es el equipo con menos uso semanal, un {es(h['pct_menor_uso'])}%. "
                                 f"La barrera más citada en el grupo es «{h['barrera_principal']}», con un {es(h['pct_barrera_principal'])}% de las respuestas."),
        ("Lo que piden los equipos", f"En {es(h['semanas'])} semanas hubo {es(h['busquedas'])} búsquedas de caso. El {es(h['pct_busquedas_aumenta'])}% buscaba hacer mejor un trabajo "
                                     f"y el {es(h['pct_busquedas_sin_salida'])}% no encontró algo que usar. Lo más buscado sin salida es «{h['mas_buscado_sin_salida']}»."),
        ("Escalar, porque el trabajo sale mejor", f"{_lista(h['aumento_escalar'])}. En {es(h['aumento_preferidas'])} de {es(h['aumento_pares'])} comparaciones a ciegas "
                                                  f"se prefirió el trabajo hecho con la receta, hay {es(h['aumento_vueltas_mes'])} vueltas de revisión menos al mes y la persona cambió su trabajo el {es(h['aumento_cambio_pct'])}% de las veces."),
        ("Escalar, porque ahorra tiempo", f"{_lista(h['escalar'])}. Entre los {es(h['n_escalar'])} ahorran {es(h['horas_mes_escalar'])} horas al mes, "
                                f"unos {es(h['valor_mes_escalar_eur'])} euros netos al mes contando solo el {es(h['realizacion_pct'])}% de esas horas y restando el coste de uso y el mantenimiento."),
        ("Arreglar antes de escalar", f"{_lista(h['arreglar'])}. Ahorran tiempo, pero se corrigen más de lo acordado."),
        ("Parar", f"{_lista(h['parar'])}. No llegó al listón fijado antes de empezar."),
        ("Asignar un revisor", f"{_lista(h['en_espera'])}. No se decide hasta que tenga quien lo revise."),
        ("Del uso al proceso", _procesos_txt(h)),
        ("Lo que ya se comparte", f"{es(h['recetas_reutilizadas'])} de {es(h['recetas'])} recetas las usa algún equipo que no las creó, y el {es(h['permeabilidad_pct'])}% de los usos ocurre fuera del equipo que las mantiene. "
                                  f"Eso son {es(h['horas_fuera_mes'])} horas al mes ahorradas fuera del equipo de origen."),
        ("Lo que hoy no se puede hacer", f"{es(h['casos_bloqueados'])} casos están parados porque el dato no puede salir del entorno del cliente. "
                                         f"Hay {es(h['horas_bloqueadas_mes'])} horas al mes en juego."),
        ("Lo que cuesta cada forma de trabajar", f"El mismo análisis de medición cuesta {es(h['coste_una_a_una_eur'], 2)} euros en {es(h['turnos_una_a_una'])} turnos "
                                                 f"llamando a las herramientas una a una, y {es(h['coste_un_programa_eur'], 2)} euros en {es(h['turnos_un_programa'])} turnos con un programa."),
    ]


def _numeros(x: object) -> set[str]:
    if isinstance(x, dict):
        return set().union(*(_numeros(v) for v in x.values())) if x else set()
    if isinstance(x, list):
        return set().union(*(_numeros(v) for v in x)) if x else set()
    if isinstance(x, bool):
        return set()
    if isinstance(x, int | float):
        return {es(x), es(x, 2)}
    return set(NUMERO.findall(str(x)))


def comprobar(texto: str, h: dict) -> list[str]:
    """Las cifras del texto que no están en los hechos. Lista vacía si todo cuadra."""
    permitidas = _numeros({k: v for k, v in h.items() if k != "fecha"})
    return sorted({n for n in NUMERO.findall(texto) if n not in permitidas})


def bloques(h: dict) -> dict:
    """Lo que el comité necesita además del resumen. El puente con el programa global, los riesgos y lo que queda por decidir.
    Todo sale de los mismos hechos y pasa la misma comprobación de cifras."""
    devuelve = [
        f"{es(h['casos_bloqueados'])} casos y {es(h['horas_bloqueadas_mes'])} horas al mes esperan a que un agente pueda correr junto al dato del cliente. "
        f"Los equipos afectados son {_lista(h['equipos_sin_dato']).replace('; ', ', ')}.",
        f"El {es(h['pct_busquedas_aumenta'])}% de lo que buscan los equipos es hacer mejor un trabajo. La oferta global está pensada sobre todo para automatizar.",
        "Un listón para medir lo que aumenta, con comparación a ciegas, que otros mercados pueden copiar tal cual.",
    ]
    riesgos = [
        f"{h['equipo_menor_uso']} usa la IA cada semana en un {es(h['pct_menor_uso'])}% y trabaja con el dato más delicado.",
        f"El {es(h['pct_busquedas_sin_salida'])}% de las búsquedas termina sin nada que usar. Si no baja, los equipos dejan de buscar.",
    ]
    if h["avisos_criterio"]:
        riesgos.append(f"En {es(h['avisos_criterio'])} pilotos de aumento la persona casi nunca cambia nada o lo cambia casi todo. Hay que mirar si la receta ayuda al criterio o lo sustituye.")
    if h["aumento_arreglar"]:
        riesgos.append(f"Hay pilotos que gustan y todavía no se pueden escalar. Son {_lista(h['aumento_arreglar'])}.")
    pendientes = [f"Asignar quien revise «{t}»." for t in h["en_espera"]]
    pendientes += [f"Repetir «{t}» con entregas seguidas en vez de elegidas." for t in h["aumento_en_espera"]]
    pendientes += [f"Decidir quién arregla «{t}» y para cuándo." for t in h["arreglar"]]
    if h["proceso_listo"]:
        pendientes.append(f"Decidir si se pilota el rediseño de «{h['proceso_listo']['nombre']}» y qué tres equipos lo firman.")
    pendientes.append("Pedir al programa global un entorno donde un agente corra junto al dato del cliente.")
    return {"devuelve": devuelve, "riesgos": riesgos, "pendientes": pendientes}


def texto_completo(h: dict) -> str:
    b = bloques(h)
    return " ".join([t for _, t in redactar(h)] + b["devuelve"] + b["riesgos"] + b["pendientes"])

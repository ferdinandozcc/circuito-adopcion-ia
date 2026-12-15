"""Monta docs/index.html, una sola página sin dependencias externas."""
import json
from html import escape as h

from circuito import calculo, comite, medicion
from circuito.calculo import ETAPAS, es

COLOR = {"Escalar": "si", "Arreglar": "arreglar", "Parar": "no", "Seguir midiendo": "medir", "En espera": "espera",
         "Piloto": "si", "Reutilizar": "arreglar", "No ahora": "medir"}
PASOS = [("adopcion", "Mira dónde se cae la adopción", "#adopcion table"),
         ("barreras", "Mira por qué no se usa", "#barreras .dos"),
         ("pilotos", "Mira un piloto con su listón", "#pilotos table"),
         ("medir", "Compara una a una con un programa", "#medir .cmp"),
         ("donde", "Mira qué casos esperan al dato", "#donde table"),
         ("recetas", "Mira qué se reutiliza y quién aporta", "#recetas table"),
         ("comite", "Lee la página para el comité", "#comite .hoja")]
TABS = [("adopcion", "Adopción"), ("barreras", "Barreras"), ("pilotos", "Pilotos"), ("medir", "Medir antes de escalar"),
        ("donde", "Dónde corre"), ("recetas", "Recetas"), ("comite", "Comité")]


def chip(texto: str) -> str:
    return f'<span class="chip {COLOR.get(texto, "medir")}">{h(texto)}</span>'


def barra(p: float, clase: str = "") -> str:
    return f'<span class="barra {clase}"><i style="width:{max(0, min(100, p)):.1f}%"></i></span>'


def chispa(serie: list[int]) -> str:
    alto, ancho, tope = 26, 96, max(serie) or 1
    puntos = " ".join(f"{i * ancho / (len(serie) - 1):.1f},{alto - 2 - (v / tope) * (alto - 4):.1f}" for i, v in enumerate(serie))
    return (f'<svg class="chispa" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}" role="img" '
            f'aria-label="Uso semanal, de {serie[0]} a {serie[-1]} personas"><polyline points="{puntos}"/></svg>')


def ficha(valor: str, texto: str) -> str:
    return f'<div class="ficha"><b>{h(valor)}</b><span>{h(texto)}</span></div>'


def tabla(cabeceras: list[str], filas: list[list[str]], clase: str = "") -> str:
    th = "".join(f"<th>{c}</th>" for c in cabeceras)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return f'<div class="rueda"><table class="{clase}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _adopcion(g: dict) -> str:
    e = calculo.embudo(g)
    claves = [k for k, _ in ETAPAS]
    caidas = [(e["pct_total"][a] - e["pct_total"][b], a, b) for a, b in zip(claves, claves[1:], strict=False)]
    _, a, b = max(caidas)
    nombre = dict(ETAPAS)
    fichas = "".join([ficha(es(e["personas"]), "personas en seis equipos")]
                     + [ficha(es(e["pct_total"][k]) + "%", t.lower()) for k, t in ETAPAS[1:]])
    filas = []
    for f in e["equipos"]:
        celdas = [f"<b>{h(f['equipo'])}</b><small>{f['personas']} personas</small>"]
        for k, _ in ETAPAS[1:]:
            celdas.append(f"{barra(f['pct'][k])}<span class='n'>{es(f['pct'][k])}%</span>")
        celdas += [chispa(f["serie"]), f"{f['responsables_activos']} de {f['responsables']}",
                   f"<b>{h(f['mayor_caida'])}</b><small>{es(f['puntos_caida'])} puntos menos</small>"]
        filas.append(celdas)
    return f"""<section id="adopcion" class="tab">
<h2>Dónde está la adopción</h2>
<p class="lead">La caída mayor del grupo está entre {h(nombre[a].lower())} y {h(nombre[b].lower())}. Formar y dar acceso ya está hecho. Lo que falta es que la herramienta entre en el trabajo de cada semana.</p>
<div class="fichas">{fichas}</div>
{tabla(["Equipo", "Formadas", "Uso semanal", "Uso repetido", "Aportan", f"Últimas {e['semanas']} semanas", "Responsables que la usan", "Dónde se cae"], filas)}
<p class="nota">Uso repetido significa haberla usado al menos tres de las últimas cuatro semanas. Aportar significa haber publicado una receta o corregido una. Todas las cifras son por equipo. No hay ninguna por persona.</p>
</section>"""


def _barreras(g: dict) -> str:
    b = calculo.barreras(g)
    grupo = "".join(f"<div class='fila'><span>{h(x['barrera'])}</span>{barra(x['pct'] * 4, 'ancha')}<b>{es(x['pct'])}%</b></div>" for x in b["grupo"])
    filas = [[f"<b>{h(x['equipo'])}</b><small>{x['respuestas']} respuestas</small>",
              f"{h(x['principal'])}<small>{es(x['barreras'][0]['pct'])}% de sus respuestas</small>", h(x["accion"])] for x in b["equipos"]]
    return f"""<section id="barreras" class="tab">
<h2>Por qué no se usa</h2>
<p class="lead">La resistencia al cambio tiene motivos concretos y cada motivo pide una acción distinta. Una encuesta corta los separa, y la acción de cada equipo sale de una regla fija.</p>
<div class="dos"><div class="caja"><h3>Lo que frena al grupo</h3><div class="lista">{grupo}</div><p class="nota">{b['respuestas']} respuestas. Cada persona elige la barrera que más le frena.</p></div>
<div class="caja"><h3>Lo que frena a cada equipo, y qué hacer</h3>{tabla(["Equipo", "Barrera principal", "Acción"], filas, "compacta")}</div></div>
</section>"""


def _pilotos(g: dict) -> str:
    p = calculo.pilotos(g)
    filas = [[f"<b>{h(f['tarea'])}</b><small>{h(f['equipo'])}</small>", f"{es(f['antes_min'])} min", f"{es(f['despues_min'])} min",
              f"{es(f['reduccion_pct'])}%", f"{es(f['correcciones_pct'])}%<small>{f['corregidas']} de {f['n']}</small>",
              f"{chip(f['decision'])}<small>{h(f['motivo'])}</small>", f"{es(f['horas_mes'])} h", f"{es(f['coste_mes_eur'], 2)} €"]
             for f in p["pilotos"]]
    engano = max((f for f in p["pilotos"] if f["decision"] == "Arreglar"), key=lambda f: f["reduccion_pct"])
    cuenta = " · ".join(f"{n} {d.lower()}" for d, n in p["cuenta"].items())
    prop = [[f"<b>{h(x['tarea'])}</b><small>{h(x['equipo'])}</small>", f"{x['veces_mes']} {'vez' if x['veces_mes'] == 1 else 'veces'} al mes", f"{es(x['horas_mes'])} h al mes",
             h(x["dato_txt"]), f"{chip(x['ruta'])}<small>{h(x['motivo'])}</small>"] for x in calculo.propuestas(g)]
    return f"""<section id="pilotos" class="tab">
<h2>Pilotos con el listón puesto antes</h2>
<p class="lead">Cada equipo trae una tarea propia y la mide dos semanas. El listón se acuerda antes de empezar y la decisión la calcula el código.</p>
<div class="regla"><b>El listón.</b> Al menos un {p['liston_reduccion_pct']}% menos de tiempo, como mucho un {p['liston_correcciones_pct']}% de resultados corregidos, {p['minimo']} mediciones como mínimo y una persona que revise.</div>
<div class="fichas">{ficha(str(len(p['pilotos'])), "pilotos medidos")}{ficha(es(p['horas_mes_escalar']) + " h", "al mes en los que se escalan")}{ficha(es(p['valor_mes_escalar_eur']) + " €", "netos al mes, a " + es(p['coste_hora_eur']) + " € la hora")}</div>
{tabla(["Tarea", "Antes", "Después", "Menos tiempo", "Corregidos", "Decisión", "Horas al mes", "Coste al mes"], filas)}
<p class="nota">{h(cuenta)}. «{h(engano['tarea'])}» ahorra un {es(engano['reduccion_pct'])}% de tiempo y aun así no se escala, porque se corrige el {es(engano['correcciones_pct'])}% de las veces. El coste por hora es un supuesto y se cambia en un solo sitio.</p>
<h3>Tareas propuestas este mes</h3>
<p>Cualquier persona puede proponer una tarea. La regla es sencilla. Si se hace más de tres veces al mes y no hay una receta parecida, entra como piloto.</p>
{tabla(["Tarea", "Frecuencia", "Tiempo", "Dato que usa", "Ruta"], prop, "compacta")}
</section>"""


def _modo(r: dict) -> str:
    datos = [("Turnos del modelo", es(r["turnos"])), ("Herramientas que carga", es(r["herramientas_cargadas"])),
             ("Texto que lee, en tokens", es(r["tokens_leidos"])), ("Filas que pasan por el modelo", es(r["filas_leidas"])),
             ("Coste estimado", es(r["coste_eur"], 2) + " €"), ("Tiempo estimado", es(r["segundos"]) + " s"), ("Quién hace la suma", r["quien_suma"])]
    return f"<div class='caja modo'><h3>{h(r['modo'])}</h3><dl>" + "".join(f"<dt>{h(a)}</dt><dd>{h(b)}</dd>" for a, b in datos) + "</dl></div>"


def _medir() -> str:
    c = medicion.comparar()
    a, b, s = c["una_a_una"], c["un_programa"], c["supuestos"]
    res = [[f"<b>{h(f['canal'])}</b>", es(f["gasto_eur"]) + " €", es(f["ventas_eur"]) + " €", es(f["ventas_por_euro"], 2)] for f in c["tabla"]]
    cambios = {v["v"]: v for v in calculo.cargar()["recetas"][0]["versiones"]}
    ver = [[f"Versión {v['v']}", h(cambios[v["v"]]["cambio"]), h(cambios[v["v"]]["aporta"]),
            f"<b>{h(v['primero'])}</b><small>{es(v['tabla'][0]['ventas_por_euro'], 2)} por euro</small>"] for v in c["versiones"]]
    return f"""<section id="medir" class="tab">
<h2>Mide antes de escalar</h2>
<p class="lead">El mismo análisis de medición, hecho de dos maneras. En la primera el modelo llama a cada herramienta y lee cada resultado. En la segunda escribe un programa, el programa hace el trabajo en un entorno aislado y el modelo solo lee la tabla final.</p>
<div class="regla"><b>La pregunta.</b> {h(c['pregunta'])}</div>
<div class="cmp">{_modo(a)}<div class="frente"><b>{es(c['veces_menos_lectura'])}</b><span>veces menos texto leído</span><b>{es(c['veces_menos_coste'])}</b><span>veces menos coste</span></div>{_modo(b)}</div>
<p class="nota">Aquí no se llama a ningún modelo. Se mide el texto que un modelo tendría que leer y escribir en cada modo, con las mismas {c['herramientas_totales']} herramientas y las mismas filas. Los tokens se estiman a {s['caracteres_por_token']} caracteres por token. Los precios son un supuesto de {es(s['eur_millon_entrada'])} € por millón de tokens leídos y {es(s['eur_millon_salida'])} € por millón escritos. El tiempo supone {es(s['segundos_por_turno'])} segundos por turno y {es(s['segundos_por_llamada'])} por llamada. Con caché de contexto la diferencia de coste se reduce. La de turnos y la de tiempo no.</p>
<div class="dos"><div class="caja"><h3>La tabla que sale en los dos modos</h3>{tabla(["Canal", "Gasto", "Ventas netas", "Ventas por euro"], res, "compacta")}<p class="nota">Es una suma por canal con las ventas que el cliente atribuye. No es un modelo de medición.</p></div>
<div class="caja"><h3>Lo que se revisa, mejora</h3><p>El programa queda escrito. Una persona lo lee, lo corrige y la corrección pasa a ser la versión siguiente de la receta.</p>{tabla(["", "Qué cambió", "Lo aportó", "Canal que sale primero"], ver, "compacta")}</div></div>
<details><summary>Ver el programa de la versión 3</summary><pre><code>{h(c['programa'])}</code></pre></details>
</section>"""


def _donde(g: dict) -> str:
    d = calculo.donde(g)
    filas = [[f"<b>{h(f['caso'])}</b><small>{h(f['equipo'])}</small>", h(f["dato_txt"]), h(f["entorno"]),
              (chip("En espera") if f["bloqueado"] else chip("Escalar").replace("Escalar", "Puede correr")) + f"<small>{h(f['motivo'])}</small>",
              f"{es(f['horas_mes'])} h"] for f in sorted(d["casos"], key=lambda f: (not f["bloqueado"], -f["horas_mes"]))]
    equipos = ", ".join(f"{h(e)} con {es(n)} horas" for e, n in d["por_equipo"])
    return f"""<section id="donde" class="tab">
<h2>El agente va a los datos</h2>
<p class="lead">Cada caso se etiqueta por el dato que toca, y el dato decide dónde puede correr. Si el dato no puede salir del entorno del cliente, el agente tiene que correr allí.</p>
<div class="fichas">{ficha(es(d['horas_abiertas_mes']) + " h", "al mes en casos que ya pueden correr")}{ficha(es(d['horas_bloqueadas_mes']) + " h", "al mes en casos que esperan")}{ficha(str(d['bloqueados']), "casos parados por dónde está el dato")}</div>
{tabla(["Caso", "Dato que toca", "Dónde tiene que correr", "Estado", "Horas al mes"], filas)}
<p class="nota">Las horas que esperan están en {equipos}. Son la razón para pedir un entorno donde el agente corra junto al dato. En esta demostración ese entorno no existe todavía, y por eso los casos aparecen parados.</p>
</section>"""


def _recetas(g: dict) -> str:
    r = calculo.recetas(g)
    filas = [[f"<b>{h(f['nombre'])}</b><small>Versión {f['version']}</small>", h(f["dueno"]),
              ", ".join(h(x) for x in f["reutilizan"]) or "Nadie todavía", es(f["usos_mes"]), f"{es(f['horas_mes'])} h",
              f"{es(f['horas_fuera_mes'])} h", f"{es(f['correcciones_pct'])}%"] for f in r["recetas"]]
    apo = [[f"<b>{h(a['equipo'])}</b>", str(a["recetas"]), str(a["correcciones"]), f"{es(a['horas_recibidas'])} h"]
           for a in sorted(r["aportacion"], key=lambda a: (-a["recetas"], -a["correcciones"]))]
    return f"""<section id="recetas" class="tab">
<h2>Lo que se reutiliza y quién aporta</h2>
<p class="lead">Un piloto que pasa el listón se publica como receta con un equipo que la mantiene. El valor de verdad aparece cuando la usa un equipo que no la creó.</p>
<div class="fichas">{ficha(str(len(r['recetas'])), "recetas publicadas")}{ficha(es(r['horas_mes']) + " h", "ahorradas al mes")}{ficha(es(r['horas_fuera_mes']) + " h", "de ellas, fuera del equipo que la creó")}</div>
{tabla(["Receta", "La mantiene", "La reutilizan", "Usos al mes", "Horas al mes", "Horas en otros equipos", "Corregidas en revisión"], filas)}
<h3>Lo que aporta y lo que recibe cada equipo</h3>
<p>El reconocimiento va al equipo. Un equipo aporta cuando mantiene una receta o cuando corrige la de otro, y recibe cuando usa las de los demás.</p>
{tabla(["Equipo", "Recetas que mantiene", "Correcciones a recetas de otros", "Horas al mes que recibe de otros"], apo, "compacta")}
</section>"""


def _comite(g: dict) -> str:
    hechos = comite.hechos(g)
    puntos = comite.redactar(hechos)
    fallos = comite.comprobar(" ".join(t for _, t in puntos), hechos)
    cuerpo = "".join(f"<div class='punto'><b>{h(t)}</b><p>{h(x)}</p></div>" for t, x in puntos)
    sello = ("<span class='chip si'>Pasa</span> Cada cifra de esta página está en los datos calculados."
             if not fallos else f"<span class='chip no'>Falla</span> Cifras sin respaldo: {h(', '.join(fallos))}")
    return f"""<section id="comite" class="tab">
<h2>Una página para el comité local</h2>
<p class="lead">El comité no necesita un panel. Necesita saber dónde está la adopción, qué decide hoy y qué le falta para decidir lo demás.</p>
<div class="hoja"><div class="fecha">Grupo Meridiana · {h(calculo.fecha_larga(hechos['fecha']))}</div>{cuerpo}</div>
<p class="nota"><b>Comprobación de cifras.</b> {sello} La misma comprobación bloquearía un borrador escrito por un modelo que citara una cifra inventada.</p>
</section>"""


def pagina(g: dict, css: str, js: str) -> str:
    nav = "".join(f'<a href="#{i}" data-t="{i}">{h(t)}</a>' for i, t in TABS)
    pasos = json.dumps([{"t": t, "tab": i, "el": el} for i, t, el in PASOS], ensure_ascii=False)
    principios = "".join(f'<a class="principio" href="#{i}" data-ir="{i}"><b>{h(t)}</b><span>{h(x)}</span></a>' for i, t, x in [
        ("medir", "Mide antes de escalar", "El coste y el tiempo de cada análisis, antes de llevarlo a más equipos."),
        ("donde", "El agente va a los datos", "Los casos que hoy se quedan fuera porque el dato no puede moverse."),
        ("recetas", "Lo que se revisa, mejora", "Cada corrección de una persona es la versión siguiente de la receta.")])
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Circuito de adopción de IA</title><style>{css}</style></head><body>
<header><div class="in"><div><h1>Circuito de adopción de IA</h1><p>Del acceso al uso que aporta. Un grupo de agencias, seis equipos y lo que pasa después de la formación.</p></div>
<div class="aviso">{h(g['aviso'])}</div></div></header>
<main>
<div class="principios">{principios}</div>
<nav class="tabs" aria-label="Secciones">{nav}</nav>
{_adopcion(g)}{_barreras(g)}{_pilotos(g)}{_medir()}{_donde(g)}{_recetas(g)}{_comite(g)}
</main>
<footer>Empresa y datos ficticios. El código, las reglas y las fuentes de cada idea están en el <a href="https://github.com/ferdinandozcc/circuito-adopcion-ia">repositorio</a>. Hecho por Ferdinando Zanardi.</footer>
<script>window.GUIA={{titulo:"Empieza aquí",mira:"Mira aquí",pasos:{pasos}}};{js}</script>
</body></html>
"""

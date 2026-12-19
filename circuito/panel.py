"""Monta las tres páginas de docs/, sin dependencias externas. Una portada, la página del equipo y la del programa."""
import json
from html import escape as h
from urllib.parse import quote

from circuito import arranque, asistente, calculo, comite, descubrir, equipo, medicion, procesos
from circuito.calculo import ETAPAS, es
from circuito.equipo import etq

COLOR = {"Escalar": "si", "Arreglar": "arreglar", "Parar": "no", "Seguir midiendo": "medir", "En espera": "espera",
         "Piloto": "si", "Reutilizar": "arreglar", "No ahora": "medir"}
# pestaña, título, qué resaltar, respuesta que abrir, si entra en el recorrido corto
PASOS = [("asistente", "Habla con el asistente", "#charla", None, True),
         ("taller", "Usa el taller y mira su hoja de ruta", "#t-ruta", None, True),
         ("descubre", "Mira cómo se combinan tres recetas", "#res-T01-cuestiona .cadena", "T01-cuestiona", True),
         ("demanda", "Mira llegar tu ficha al programa", "#cola-viva", None, True),
         ("pilotos", "Compara los dos listones", "#pilotos .listones", None, True),
         ("procesos", "Mira un proceso entero, antes y después", "#procesos .proc.on .tiras", None, True),
         ("arranque", "Lee el árbol de los primeros 90 días", "#arranque .arbol", None, True),
         ("comite", "Lee la página para el comité", "#comite .hoja", None, True),
         ("tuequipo", "Conoce a un equipo como cliente", "#tuequipo .eq.on .viaje", None, False),
         ("descubre", "Descubre un caso con tus palabras", "#descubre .libre", None, False),
         ("biblioteca", "Mira la guía de verbos y la carpeta", "#biblioteca .verbos", None, False),
         ("triaje", "Mira qué agenda libera el asistente", "#triaje .antesdespues", None, False),
         ("adopcion", "Mira dónde se cae la adopción", "#adopcion table", None, False),
         ("demanda", "Mira lo que piden los equipos", "#demanda .huecos", None, False),
         ("medir", "Compara una a una con un programa", "#medir .cmp", None, False),
         ("recetas", "Mira lo que cruza de un equipo a otro", "#recetas .matriz", None, False)]
TABS = [("asistente", "El asistente", "equipo"), ("tuequipo", "Tu equipo", "equipo"), ("taller", "El taller de tu equipo", "equipo"),
        ("descubre", "Descubre tu caso", "equipo"), ("biblioteca", "Recetas y guía", "equipo"),
        ("arranque", "Primeros 90 días", "programa"), ("adopcion", "Adopción y barreras", "programa"),
        ("pilotos", "Pilotos", "programa"), ("procesos", "Procesos", "programa"), ("demanda", "Lo que piden los equipos", "programa"),
        ("triaje", "Lo que libera el asistente", "programa"), ("medir", "Coste y dato", "programa"),
        ("recetas", "Lo que se comparte", "programa"), ("comite", "Comité", "programa")]
PAGINAS = {"equipo": ("equipo.html", "Para tu equipo"), "programa": ("programa.html", "Para quien dirige el programa")}
REPO = "https://github.com/ferdinandozcc/circuito-adopcion-ia"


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
    return f"""<section id="adopcion" class="tab" data-modo="programa">
<h2>Dónde está la adopción</h2>
<p class="lead">La caída mayor del grupo está entre {h(nombre[a].lower())} y {h(nombre[b].lower())}. Formar y dar acceso ya está hecho. Lo que falta es que la herramienta entre en el trabajo de cada semana.</p>
<div class="fichas">{fichas}</div>
{tabla(["Equipo", "Formadas", "Uso semanal", "Uso repetido", "Aportan", f"Últimas {e['semanas']} semanas", "Responsables que la usan", "Dónde se cae"], filas)}
<p class="nota">Uso repetido significa haberla usado al menos tres de las últimas cuatro semanas. Aportar significa haber publicado una receta o corregido una. Todas las cifras son por equipo. No hay ninguna por persona.</p>
{_barreras(g)}
</section>"""


def _barreras(g: dict) -> str:
    b = calculo.barreras(g)
    grupo = "".join(f"<div class='fila'><span>{h(x['barrera'])}</span>{barra(x['pct'] * 4, 'ancha')}<b>{es(x['pct'])}%</b></div>" for x in b["grupo"])
    filas = [[f"<b>{h(x['equipo'])}</b><small>{x['respuestas']} respuestas</small>",
              f"{h(x['principal'])}<small>{es(x['barreras'][0]['pct'])}% de sus respuestas</small>", h(x["accion"])] for x in b["equipos"]]
    return f"""<div id="barreras" class="sub">
<h3 class="grande">Por qué no se usa</h3>
<p class="lead">La resistencia al cambio tiene motivos concretos y cada motivo pide una acción distinta. Una encuesta corta los separa, y la acción de cada equipo sale de una regla fija.</p>
<div class="dos"><div class="caja"><h3>Lo que frena al grupo</h3><div class="lista">{grupo}</div><p class="nota">{b['respuestas']} respuestas. Cada persona elige la barrera que más le frena.</p></div>
<div class="caja"><h3>Lo que frena a cada equipo, y qué hacer</h3>{tabla(["Equipo", "Barrera principal", "Acción"], filas, "compacta")}</div></div>
</div>"""


def _pilotos(g: dict) -> str:
    p = calculo.pilotos(g)
    filas = [[f"<b>{h(f['tarea'])}</b><small>{h(f['equipo'])}</small>", f"{es(f['antes_min'])} min", f"{es(f['despues_min'])} min",
              f"{es(f['reduccion_pct'])}%", f"{es(f['correcciones_pct'])}%<small>{f['corregidas']} de {f['n']}</small>",
              f"{chip(f['decision'])}<small>{h(f['motivo'])}</small>", f"{es(f['horas_mes'])} h", f"{es(f['coste_mes_eur'], 2)} €"]
             for f in p["pilotos"]]
    engano = max((f for f in p["pilotos"] if f["decision"] == "Arreglar"), key=lambda f: f["reduccion_pct"])
    cuenta = ", ".join(f"{n} {d.lower()}" for d, n in p["cuenta"].items())
    cuenta = cuenta[0].upper() + cuenta[1:]
    prop = [[f"<b>{h(x['tarea'])}</b><small>{h(x['equipo'])}</small>", f"{x['veces_mes']} {'vez' if x['veces_mes'] == 1 else 'veces'} al mes", f"{es(x['horas_mes'])} h al mes",
             h(x["dato_txt"]), f"{chip(x['ruta'])}<small>{h(x['motivo'])}</small>"] for x in calculo.propuestas(g)]
    a = calculo.pilotos_aumento(g)
    filas_a = [[f"<b>{h(f['tarea'])}</b><small>{h(f['equipo'])}</small>",
                f"{es(f['preferida_pct'])}%<small>{f['preferidas']} de {f['pares']} {'seguidas' if f['seguidas'] else 'elegidas a mano'}</small>", f"{es(f['azar_pct'])}%",
                f"{es(f['acuerdo_pct'])}%<small>{f['acuerdos']} de {f['dobles']}</small>",
                f"{es(f['vueltas_antes'])} a {es(f['vueltas_despues'])}<small>{h(f['vueltas_de'])}</small><small>internas {es(f['internas_antes'])} a {es(f['internas_despues'])}</small>",
                f"{'+' if f['tiempo_pct'] > 0 else ''}{es(f['tiempo_pct'])}%<small>{es(f['coste_por_entrega_eur'], 2)} € por entrega</small>",
                f"{es(f['cambio_pct'])}%<small>{f['cambio']} de {f['pares']}</small>" + (f"<small class='aviso-c'>{h(f['criterio_txt'])}</small>" if f["criterio"] == "Aviso" else ""),
                f"{chip(f['decision'])}<small>{h(f['motivo'])}</small>"] for f in a["pilotos"]]
    cuenta_a = ", ".join(f"{n} {d.lower()}" for d, n in a["cuenta"].items())
    return f"""<section id="pilotos" class="tab" data-modo="programa">
<h2>Pilotos con el listón puesto antes</h2>
<p class="lead">Cada equipo trae una tarea propia y la mide. El listón se acuerda antes de empezar y la decisión la calcula el código. Hay dos listones, porque automatizar un trabajo y hacerlo mejor no se miden igual.</p>
<div class="listones">
<div class="liston aum"><div class="liston-t">{etq('aumenta')}<h3>El trabajo lo hace la persona y sale mejor</h3></div>
<div class="regla"><b>El listón.</b> Se comparan entregas seguidas de una ventana fija, no las mejores. Una persona de otro equipo elige a ciegas entre el trabajo hecho con la receta y sin ella, con criterios escritos antes. Hacen falta {a['minimo_pares']} comparaciones, que una segunda persona repita al menos {a['minimo_dobles']} y coincida en el {a['acuerdo_minimo_pct']}%, que la preferencia tenga menos de un {a['azar_maximo_pct']}% de probabilidad de ser azar, que no vuelva más veces de fuera y que no cueste más de un {a['tiempo_maximo_pct']}% de tiempo añadido. Las horas ahorradas no cuentan.</div>
<div class="fichas">{ficha(f"{a['preferidas_escalar']} de {a['pares_escalar']}", "veces se prefirió a ciegas, en los que se escalan")}{ficha(es(a['cambio_escalar_pct']) + "%", "de las veces la persona cambió su trabajo. Su criterio manda")}{ficha(es(a['vueltas_evitadas_mes']), "vueltas de fuera menos al mes")}</div>
{tabla(["Tarea", "Se prefirió con receta", "Probabilidad de azar", "Coinciden quienes comparan", "Vueltas de revisión", "Tiempo y coste", "La persona cambió su trabajo", "Decisión"], filas_a)}
<p class="nota">{h(cuenta_a[0].upper() + cuenta_a[1:])}. La probabilidad de azar es la de ver ese resultado si quien compara eligiera a cara o cruz. Con {a['tope_pares']} comparaciones sin distinguirse, el piloto se para. Si quienes comparan no coinciden, el problema son los criterios y no la receta. Que la persona cambie su trabajo no es un listón, es un aviso. Si no lo cambia nunca o lo cambia siempre, la receta no está ayudando a su criterio. Aquí no se pone precio en euros a hacer mejor un trabajo.</p></div>
<div class="liston auto"><div class="liston-t">{etq('automatiza')}<h3>El trabajo sale hecho y la persona lo revisa</h3></div>
<div class="regla"><b>El listón.</b> Al menos un {p['liston_reduccion_pct']}% menos de tiempo, como mucho un {p['liston_correcciones_pct']}% de resultados corregidos, {p['minimo']} mediciones como mínimo y una persona que revise.</div>
<div class="fichas">{ficha(str(len(p['pilotos'])), "pilotos medidos")}{ficha(es(p['horas_mes_escalar']) + " h", "al mes en los que se escalan")}{ficha(es(p['valor_mes_escalar_eur']) + " €", "netos al mes, contando la mitad de las horas")}</div>
<p class="nota"><b>La cuenta.</b> {es(p['horas_mes_escalar'])} horas a {es(p['coste_hora_eur'])} € son {es(p['valor_bruto_mes_escalar_eur'])} € brutos. Una hora ahorrada no es una hora facturada, así que solo se cuenta el {p['realizacion_pct']}%. Se restan {es(p['coste_usos_mes_escalar_eur'], 2)} € de lo que cuesta cada uso y {es(p['mantenimiento_mes_eur'])} € de mantener las recetas, a {es(p['mantenimiento_horas_mes'])} horas al mes cada una. El porcentaje y las horas de mantenimiento son supuestos.</p>
{tabla(["Tarea", "Antes", "Después", "Menos tiempo", "Corregidos", "Decisión", "Horas al mes", "Coste al mes"], filas)}
<p class="nota">{h(cuenta)}. «{h(engano['tarea'])}» ahorra un {es(engano['reduccion_pct'])}% de tiempo y aun así no se escala, porque se corrige el {es(engano['correcciones_pct'])}% de las veces. El coste por hora es un supuesto y se cambia en un solo sitio.</p></div>
</div>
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
    return f"""<section id="medir" class="tab" data-modo="programa">
<h2>Mide antes de escalar</h2>
<p class="lead">El mismo análisis de medición, hecho de dos maneras. En la primera el modelo llama a cada herramienta y lee cada resultado. En la segunda escribe un programa, el programa hace el trabajo en un entorno aislado y el modelo solo lee la tabla final.</p>
<div class="regla"><b>La pregunta.</b> {h(c['pregunta'])}</div>
<div class="cmp">{_modo(a)}<div class="frente"><b>{es(c['veces_menos_lectura'])}</b><span>veces menos texto leído</span><b>{es(c['veces_menos_coste'])}</b><span>veces menos coste</span></div>{_modo(b)}</div>
<p class="nota">Aquí no se llama a ningún modelo. El modo una a una supone una herramienta por turno, sin llamadas en paralelo, que es el caso más lento. Se mide el texto que un modelo tendría que leer y escribir en cada modo, con las mismas {c['herramientas_totales']} herramientas y las mismas filas. Los tokens se estiman a {s['caracteres_por_token']} caracteres por token. Los precios son un supuesto de {es(s['eur_millon_entrada'])} € por millón de tokens leídos y {es(s['eur_millon_salida'])} € por millón escritos. El tiempo supone {es(s['segundos_por_turno'])} segundos por turno y {es(s['segundos_por_llamada'])} por llamada. Con caché de contexto la diferencia de coste se reduce. La de turnos y la de tiempo no.</p>
<div class="dos"><div class="caja"><h3>La tabla que sale en los dos modos</h3>{tabla(["Canal", "Gasto", "Ventas netas", "Ventas por euro"], res, "compacta")}<p class="nota">Es una suma por canal con las ventas que el cliente atribuye. No es un modelo de medición.</p></div>
<div class="caja"><h3>Lo que se revisa, mejora</h3><p>El programa queda escrito. Una persona lo lee, lo corrige y la corrección pasa a ser la versión siguiente de la receta.</p>{tabla(["", "Qué cambió", "Lo aportó", "Canal que sale primero"], ver, "compacta")}</div></div>
<details><summary>Ver el programa de la versión 3</summary><pre><code>{h(c['programa'])}</code></pre></details>
{_donde(calculo.cargar())}
</section>"""


def _donde(g: dict) -> str:
    d = calculo.donde(g)
    filas = [[f"<b>{h(f['caso'])}</b><small>{h(f['equipo'])}</small>", h(f["dato_txt"]), h(f["entorno"]),
              (chip("En espera") if f["bloqueado"] else chip("Escalar").replace("Escalar", "Puede correr")) + f"<small>{h(f['motivo'])}</small>",
              f"{es(f['horas_mes'])} h"] for f in sorted(d["casos"], key=lambda f: (not f["bloqueado"], -f["horas_mes"]))]
    equipos = ", ".join(f"{h(e)} con {es(n)} horas" for e, n in d["por_equipo"])
    return f"""<div id="donde" class="sub">
<h3 class="grande">El agente va a los datos</h3>
<p class="lead">Cada caso se etiqueta por el dato que toca, y el dato decide dónde puede correr. Si el dato no puede salir del entorno del cliente, el agente tiene que correr allí.</p>
<div class="fichas">{ficha(es(d['horas_abiertas_mes']) + " h", "al mes en casos que ya pueden correr")}{ficha(es(d['horas_bloqueadas_mes']) + " h", "al mes en casos que esperan")}{ficha(str(d['bloqueados']), "casos parados por dónde está el dato")}</div>
{tabla(["Caso", "Dato que toca", "Dónde tiene que correr", "Estado", "Horas al mes"], filas)}
<p class="nota">Las horas que esperan están en {equipos}. Son la razón para pedir un entorno donde el agente corra junto al dato. En esta demostración ese entorno no existe todavía, y por eso los casos aparecen parados.</p>
</div>"""


def _recetas(g: dict) -> str:
    r = calculo.recetas(g)
    filas = [[f"{etq(f['tipo'], True)}", f"<b>{h(f['nombre'])}</b><small>Versión {f['version']}</small>", h(f["dueno"]),
              ", ".join(h(x) for x in f["reutilizan"]) or "Nadie todavía", es(f["usos_mes"]), es(f["usos_fuera_mes"]),
              f"{es(f['horas_fuera_mes'])} h" if f["tipo"] == "automatiza" else "No se mide en horas", f"{es(f['correcciones_pct'])}%"]
             for f in r["recetas"]]
    apo = [[f"<b>{h(a['equipo'])}</b>", str(a["recetas"]), str(a["correcciones"]), es(a["usos_recibidos"]), f"{es(a['horas_recibidas'])} h",
            f"{barra(a['pct_aumenta'], 'aum')}<span class='n'>{es(a['pct_aumenta'])}%</span>"]
           for a in sorted(r["aportacion"], key=lambda a: (-a["recetas"], -a["correcciones"]))]
    equipos = [e["nombre"] for e in g["equipos"]]
    tope = max(u for f in r["recetas"] for e, u in f["usos_por_equipo"].items() if e != f["dueno"])
    celdas = []
    for dueno in equipos:
        fila = [f"<th>{h(dueno)}</th>"]
        for usa in equipos:
            n = sum(f["usos_por_equipo"].get(usa, 0) for f in r["recetas"] if f["dueno"] == dueno)
            if dueno == usa:
                fila.append(f'<td class="propio">{es(n) if n else ""}</td>')
            else:
                fila.append(f'<td style="background:rgba(44,106,111,{0.08 + 0.6 * n / tope:.2f})">{es(n)}</td>' if n else "<td></td>")
        celdas.append("<tr>" + "".join(fila) + "</tr>")
    matriz = ("<div class='rueda'><table class='matriz'><thead><tr><th>Quien la mantiene, en filas</th>" + "".join(f"<th>{h(e)}</th>" for e in equipos)
              + "</tr></thead><tbody>" + "".join(celdas) + "</tbody></table></div>")
    return f"""<section id="recetas" class="tab" data-modo="programa">
<h2>Lo que se comparte entre equipos</h2>
<p class="lead">Un piloto que pasa el listón se publica como receta con un equipo que la mantiene. El valor de verdad aparece cuando la usa un equipo que no la creó. Eso es lo que hace que el sistema sea permeable.</p>
<div class="fichas">{ficha(str(len(r['recetas'])), "recetas publicadas")}{ficha(es(r['permeabilidad_pct']) + "%", "de los usos ocurren fuera del equipo que la mantiene")}{ficha(es(r['horas_fuera_mes']) + " h", "ahorradas al mes en otros equipos")}{ficha(es(r['pct_usos_aumenta']) + "%", "de los usos son para hacer mejor un trabajo")}</div>
<h3>Quién usa lo de quién</h3>
<p>Cada fila es el equipo que mantiene las recetas y cada columna el equipo que las usa, en usos al mes. La diagonal es el uso propio.</p>
{matriz}
<h3>Las recetas publicadas</h3>
{tabla(["Tipo", "Receta", "La mantiene", "La reutilizan", "Usos al mes", "Usos en otros equipos", "Horas en otros equipos", "Corregidas en revisión"], filas)}
<h3>Lo que aporta y lo que recibe cada equipo</h3>
<p>El reconocimiento va al equipo. Un equipo aporta cuando mantiene una receta o cuando corrige la de otro, y recibe cuando usa las de los demás.</p>
{tabla(["Equipo", "Recetas que mantiene", "Correcciones a recetas de otros", "Usos al mes que recibe", "Horas al mes que recibe", "De sus usos, para hacerlo mejor"], apo, "compacta")}
</section>"""


def _demanda(g: dict) -> str:
    d = descubrir.demanda(g)
    eq = [[f"<b>{h(f['equipo'])}</b>", es(f["sesiones"]), es(f["por_persona"], 2), f"{barra(f['pct_aumenta'], 'aum')}<span class='n'>{es(f['pct_aumenta'])}%</span>",
           f"{es(f['pct_listo'])}%", f"{h(f['mas_pedido'])}<small>{etq(f['mas_pedido_tipo'], True)}</small>"] for f in d["por_equipo"]]
    hue = [[f"<b>{h(f['trabajo'])}</b><small>{h(f['equipo'])}</small>", etq(f["tipo"], True), es(f["sesiones"]),
            f"{equipo.chip_paso(f['paso'])}<small>{h(f['motivo'])}</small>"] for f in d["huecos"]]
    sal = "".join(f"<div class='fila'><span>{h(p)}</span>{barra(100 * n / d['sesiones'] * 2, 'ancha')}<b>{es(n)}</b></div>" for p, n in d["salidas"])
    return f"""<section id="demanda" class="tab" data-modo="programa">
<h2>Lo que piden los equipos</h2>
<p class="lead">Cada vez que alguien busca su caso deja dicho qué trabajo le importa y qué le ayudaría. Sumado por equipo, eso es la demanda del programa. Nadie ha tenido que rellenar una encuesta.</p>
<div id="cola-viva"></div>
<div class="fichas">{ficha(es(d['sesiones']), f"búsquedas en {d['semanas']} semanas")}{ficha(es(d['pct_aumenta']) + "%", "buscaban hacer mejor un trabajo")}{ficha(es(d['pct_sin_salida']) + "%", "no encontraron algo que usar")}</div>
<div class="dos"><div class="caja"><h3>Con qué se encontraron</h3><div class="lista">{sal}</div></div>
<div class="caja"><h3>Por equipo</h3>{tabla(["Equipo", "Búsquedas", "Por persona", "Para hacerlo mejor", "Con algo que usar hoy", "Lo más buscado"], eq, "compacta")}</div></div>
<h3>Lo que se busca y todavía no se puede usar</h3>
<p>Es la cola de trabajo del programa, ordenada por las veces que se ha buscado.</p>
<div class="huecos">{tabla(["Trabajo", "Tipo", "Búsquedas", "Qué pasa con él"], hue, "compacta")}</div>
<p class="nota">Las búsquedas se cuentan por equipo y por trabajo. No se guarda quién buscó. El recuadro de arriba lee lo que el asistente ha guardado en este navegador. Las cifras de debajo son las del grupo ficticio.</p>
<script>window.EQUIPOS={json.dumps([e["equipo"] for e in d["por_equipo"]], ensure_ascii=False)};</script>
</section>"""


def _triaje(g: dict) -> str:
    t, c = asistente.triaje(g), asistente.circular(g)
    return f"""<section id="triaje" class="tab" data-modo="programa">
<h2>Lo que libera el asistente</h2>
<p class="lead">El asistente hace el primer triaje y recoge lo que piden los equipos. Libera la agenda del equipo experto para los casos difíciles, y le devuelve escrito lo que ha oído. No lo sustituye.</p>
<div class="antesdespues"><div class="caja hoy"><h3>Hoy, con sesiones uno a uno</h3>
<div class="fichas">{ficha(es(t['sesiones_mes']), "sesiones al mes entre " + es(t['personas_expertas']) + " personas expertas")}{ficha(es(t['dias_de_espera']) + " días", "de espera para tener hueco")}</div>
<p>{es(t['pct_primer_contacto'])}% de esas sesiones son un primer contacto. Alguien pregunta por dónde empezar, y la respuesta ya está escrita en la carpeta de recetas.</p></div>
<div class="caja con"><h3>Con el asistente delante, como mucho</h3>
<div class="fichas">{ficha("hasta " + es(t['primer_contacto_mes']), "primeras conversaciones al mes que puede hacer el asistente")}{ficha("hasta " + es(t['horas_que_cambian_de_uso_mes']) + " h", "al mes que cambian de uso")}{ficha(es(t['minutos_con_asistente']) + " min", "sin esperar hueco")}</div>
<p>Ese es el techo, {es(t['horas_por_persona_mes'])} horas al mes por persona experta si el asistente absorbe todo el primer contacto. No lo hará. Un equipo que desconfía no abre un asistente por su cuenta, y su primera conversación seguirá siendo con una persona. Si absorbe el {es(t['prudente']['pct'])}%, son {es(t['prudente']['primer_contacto_mes'])} conversaciones y {es(t['prudente']['horas'])} horas al mes.</p></div></div>
<p class="nota">Estas cifras salen de supuestos que el programa cambia por los suyos. {es(t['sesiones_mes_por_persona'])} sesiones al mes por persona, {es(t['minutos_sesion'])} minutos cada una y {es(t['pct_primer_contacto'])}% de primer contacto. Son horas que cambian de uso. No son un ahorro en euros.</p>
<div class="dos"><div class="caja"><h3>En qué se usan esas horas</h3><ul>{"".join(f"<li>{h(x)}</li>" for x in t['no_sustituye'])}</ul></div>
<div class="caja"><h3>Lo que vuelve de los equipos al programa</h3>
<div class="fichas">{ficha(f"{es(c['pilotos_de_busqueda'])} de {es(c['pilotos'])}", "pilotos que nacieron de una búsqueda de un equipo")}{ficha(es(c['pct_sin_salida']) + "%", "de las búsquedas no encontraron nada que usar")}</div>
<p>Las {es(c['correcciones'])} correcciones de receta que hay hasta hoy vinieron de un equipo distinto del que la mantiene. Son pocas todavía para sacar una conclusión. Lo que no encuentra nada es la cola de trabajo del programa, y está en <a href="#demanda" data-ir="demanda">Lo que piden los equipos</a>.</p>
<p><b>Quién lee la cola.</b> {h(c['ritmo'])} Sin ese rato fijo, la cola se queda sin leer.</p>
<p><b>Probar sin miedo.</b> {h(c['probar'])}</p>
<p><b>Lo que falta por medir desde el primer día.</b> {h(c['por_medir'][0])} {h(c['por_medir'][1])} La demo no tiene todavía esos dos datos.</p>
<p class="nota">No se mira {h(c['vanidad'][0].lower())}, ni {h(c['vanidad'][1].lower())}, ni {h(c['vanidad'][2].lower())}. Ninguna de las tres dice si un equipo trabaja de otra manera.</p></div></div>
<h3>Para llevarlo a un portal de IA de verdad</h3>
<p>La conversación de esta demo sigue un guion. En un portal con un modelo, el mismo catálogo y las mismas reglas son las instrucciones del asistente. El fichero se genera solo desde la carpeta de recetas, así que cuando una receta cambia, el asistente cambia con ella.</p>
<div class="ops"><button type="button" id="kit-copia">Copiar las instrucciones</button><a href="{REPO}/blob/main/docs/asistente.md">Verlas en el repositorio</a></div>
<details><summary>Leer las instrucciones</summary><pre id="kit">{h(asistente.instrucciones(g))}</pre></details>
</section>"""


def _comite(g: dict) -> str:
    hechos = comite.hechos(g)
    puntos = comite.redactar(hechos)
    fallos = comite.comprobar(comite.texto_completo(hechos), hechos)
    b = comite.bloques(hechos)
    glob = [[f"<b>{h(x['capacidad'])}</b>", chip({"Adoptada": "Escalar", "Pendiente": "En espera"}.get(x["estado"], "Arreglar")).replace(">Escalar<", ">Adoptada<").replace(">En espera<", ">Pendiente<").replace(">Arreglar<", f">{h(x['estado'])}<"), h(x["nota"])] for x in hechos["global"]]

    def lista(xs: list[str]) -> str:
        return "<ul>" + "".join(f"<li>{h(x)}</li>" for x in xs) + "</ul>"
    cuerpo = "".join(f"<div class='punto'><b>{h(t)}</b><p>{h(x)}</p></div>" for t, x in puntos)
    sello = ("<span class='chip si'>Pasa</span> Cada cifra de esta página está en los datos calculados."
             if not fallos else f"<span class='chip no'>Falla</span> Cifras sin respaldo. {h(', '.join(fallos))}")
    return f"""<section id="comite" class="tab" data-modo="programa">
<h2>Una página para el comité local</h2>
<p class="lead">El comité no necesita un panel. Necesita saber dónde está la adopción, qué decide hoy y qué le falta para decidir lo demás.</p>
<div class="hoja"><div class="fecha">Grupo Meridiana, {h(calculo.fecha_larga(hechos['fecha']))}</div>{cuerpo}</div>
<h3>El puente con el programa global</h3>
<div class="dos"><div class="caja"><h3>Lo que llega de global y cómo está aquí</h3>{tabla(["Capacidad", "Estado", "Nota"], glob, "compacta")}</div>
<div class="caja"><h3>Lo que este mercado devuelve a global</h3>{lista(b['devuelve'])}</div></div>
<div class="dos"><div class="caja"><h3>Riesgos</h3>{lista(b['riesgos'])}</div><div class="caja"><h3>Decisiones pendientes</h3>{lista(b['pendientes'])}</div></div>
<p class="nota"><b>Comprobación de cifras.</b> {sello} Vale para el resumen y para los cuatro bloques. La misma comprobación bloquearía un borrador escrito por un modelo que citara una cifra inventada.</p>
</section>"""


def _arranque(g: dict) -> str:
    t = arranque.todo(g)
    a = t["arbol"]
    hip = [[f"<b>{h(x['hipotesis'])}</b>", h(x["veriamos"]), h(x["desmiente"]), h(x["hoy"]),
            chip("Escalar").replace(">Escalar<", ">Se sostiene<") if x["se_sostiene"] else chip("Arreglar").replace(">Arreglar<", ">En duda<")] for x in t["hipotesis"]]
    medidas = [("pct_semanal", "%"), ("busquedas_por_persona", ""), ("pct_listo", "%"), ("repite_de_semanal", "%"), ("pct_aportan", "%")]
    arb = []
    for f in a["equipos"]:
        celdas = [f"<b>{h(f['equipo'])}</b>"]
        for clave, unidad in medidas:
            if clave not in f["preguntas_hechas"]:
                celdas.append(f"<span class='nopreg' title='No se le pregunta en su rama'>{es(f[clave])}{unidad}</span>")
            else:
                celdas.append(f"<span class='{'pasa' if f[clave] >= a['umbrales'][clave] else 'nopasa'}'>{es(f[clave])}{unidad}</span>")
        signo = "+" if f["cambio_4_semanas"] > 0 else ""
        celdas += [f"{chispa(f['serie'])}<small>{signo}{f['cambio_4_semanas']} {'persona' if abs(f['cambio_4_semanas']) == 1 else 'personas'} en cuatro semanas</small>",
                   f"<b>{h(f['rama_txt'])}</b><small>{h(f['lectura'])}</small>", f"{h(f['accion'])}<small><b>Miro cada semana</b> {h(f['mirar'].lower())}. {h(f['cambiar'])}</small>"]
        arb.append(celdas)
    cab = ["Equipo"] + [h(p) for p, _ in a["preguntas"]] + ["Semana a semana", "Dónde está", "Qué haría y cuándo cambiaría de plan"]
    act = []
    for f in t["activacion"]:
        cajas = "".join(f"<i class='{'si' if ok else 'no'}' title='{v} entregas'>{v}</i>" for v, ok in zip(f["ventanas"], f["activo"], strict=True))
        act.append([f"<b>{h(f['equipo'])}</b>", f"<span class='ventanas'>{cajas}</span>", h(f["estado"])])
    hitos = "".join(f"<div class='hito'><b>{h(x['tramo'])}</b><p>{h(x['hago'])}</p><span>Qué espero ver</span><p>{h(x['espero'])}</p><span>Si no lo veo</span><p>{h(x['si_no'])}</p></div>" for x in t["hitos"])
    nodia = "".join(f"<li><b>{h(x['que'])}.</b> {h(x['por_que'])}</li>" for x in t["no_el_primer_dia"])
    sostienen = sum(1 for x in t["hipotesis"] if x["se_sostiene"])
    return f"""<section id="arranque" class="tab" data-modo="programa">
<h2>Los primeros 90 días</h2>
<p class="lead">Así arrancaría yo este trabajo. No es un plan cerrado. Son cinco hipótesis con lo que las desmentiría, un árbol de decisión que se lee cada semana con los datos de cada equipo y lo que espero ver en cada tramo.</p>
<h3>Las hipótesis de partida</h3>
{tabla(["Hipótesis", "Si es cierta veré", "La desmentiría", "Qué dicen hoy los datos", ""], hip, "compacta")}
<p class="nota">{sostienen} de {len(t['hipotesis'])} se sostienen con los datos de la demo. Si una hipótesis queda en duda no se esconde, marca qué se mira primero. Con seis equipos la relación entre dos medidas es una pista y no una prueba.</p>
<h3>El árbol, equipo por equipo</h3>
<p>No a todos los equipos se les pregunta lo mismo. Si un equipo usa poco, se mira si busca y si encuentra. Si ya la usa cada semana, se mira si repite, si le falta oferta y si aporta. La primera pregunta de su camino que no pasa dice dónde está. Las cifras en gris no se le preguntan. Los umbrales son supuestos y se cambian en un solo sitio.</p>
<div class="arbol">{tabla(cab, arb)}</div>
<p class="nota">Empezaría con {h(a['empezar_con'][0])} y {h(a['empezar_con'][1])}. El primero es el que más busca por su cuenta y el segundo el que menos la usa. Los demás entran después, de dos en dos.</p>
<h3>Qué espero ver y qué hago si no lo veo</h3>
<div class="hitos">{hitos}</div>
<div class="dos"><div class="caja"><h3>Activación y retención, sin contar la formación</h3>
<p>Un equipo está activado cuando en 30 días entrega al menos {t['minimo_entregas']} trabajos reales hechos con una receta. Está retenido cuando sigue activo en dos de las tres ventanas siguientes.</p>
{tabla(["Equipo", "Entregas con receta, por ventana de 30 días", "Estado"], act, "compacta")}</div>
<div class="caja"><h3>Lo que no haría el primer día</h3><ul class="nodia">{nodia}</ul></div></div>
</section>"""


ESTADO_PROCESO = {"Rediseñado y medido": "si", "Rediseño en piloto": "arreglar", "Listo para pilotar": "espera",
                  "Faltan recetas por medir": "medir", "Gana poco": "medir", "No se puede": "no"}


def _tira(v: dict, tope: float) -> str:
    """Un proceso dibujado como una tira de días. El ancho de cada tramo es el tiempo de calendario que ocupa."""
    tramos = []
    for i, p in enumerate(v["pasos_lista"], 1):
        if p["dias"] > 0:
            tramos.append(f'<i class="t-{p["tipo"]}" style="flex:{p["dias"]}" title="{i}. {h(p["paso"])}, {es(p["dias"])} días">{i}</i>')
        if p["vueltas"] * p["dias_vuelta"] > 0:
            d = p["vueltas"] * p["dias_vuelta"]
            tramos.append(f'<i class="t-vuelta" style="flex:{d:.2f}" title="Devoluciones del paso {i}, {es(round(d, 1))} días">↺</i>')
    return (f'<div class="tira-f"><b>{h(v["nombre"])}</b><div class="tira-c"><div class="tira" style="width:{max(6, 100 * v["ciclo_dias"] / tope):.1f}%">'
            f'{"".join(tramos)}</div></div><span>{es(v["ciclo_dias"])} días</span></div>')


def _pasos(v: dict, carpeta: dict) -> str:
    filas = []
    for i, p in enumerate(v["pasos_lista"], 1):
        recetas = " ".join(f'{etq(carpeta[r]["tipo"], True)}<small>{h(carpeta[r]["nombre"])}, {h(carpeta[r]["estado"])}</small>' for r in p["recetas"])
        dev = f"<small>Vuelve {es(p['vueltas'])} veces de media, {es(p['dias_vuelta'])} días cada una</small>" if p["vueltas"] else ""
        filas.append([f"<span class='num t-{p['tipo']}'>{i}</span>", f"<b>{h(p['paso'])}</b>{dev}", h(p["quien"]), h(procesos.TIPOS[p["tipo"]]),
                      f"{es(p['horas'])} h", f"{es(p['dias'])} d", recetas])
    return tabla(["", "Paso", "Quién", "Qué es", "Trabajo", "Calendario", "Con qué receta"], filas, "compacta pasos")


def _procesos(g: dict) -> str:
    r = procesos.procesos(g)
    carpeta = {x["id"]: x for x in descubrir.leer_recetas()}
    esc = "".join(f"<div class='peld p-{e['clave']}'><b>{h(e['nombre'])}</b><span>{h(e['que'])}</span>"
                  f"<em>{es(e['pct_usos'])}% del uso de recetas</em></div>" for e in r["escalera"])
    botones = "".join(f'<button type="button" class="prb" data-pr="{f["id"]}">{h(f["nombre"])}</button>' for f in r["procesos"])
    fichas_p = []
    for f in r["procesos"]:
        vs = list(f["versiones"].values())
        tope = max(v["ciclo_dias"] for v in vs)
        hoy, red = f["versiones"]["hoy"], f["versiones"]["redisenado"]
        medidas = [("Días de calendario, de principio a fin", "ciclo_dias", ""), ("Horas de trabajo", "trabajo_horas", ""),
                   ("Parte del ciclo que es espera o devolución", "espera_pct", "%"),
                   ("Del tiempo que está abierto, cuánto se trabaja en él", "flujo_pct", "%"), ("Traspasos entre equipos", "traspasos", ""),
                   ("Pasos", "pasos", "")]
        tab = [[h(n)] + [f"<b>{es(v[k])}{u}</b>" for v in vs] for n, k, u in medidas]
        tab.append(["Decisiones que toma una persona"] + [f"<b>{len(v['decisiones'])}</b>" for v in vs])
        tab.append(["Veces al mes que se hace"] + [f"<b>{es(f['ciclos_mes_nativo'] if v['clave'] == 'nativo' else f['ciclos_mes'])}</b>" for v in vs])
        c = red["cambios"]
        cambios = []
        if c["esperas_quitadas"]:
            cambios.append(f"<li><b>Se quitan {len(c['esperas_quitadas'])} esperas.</b> {h('. '.join(c['esperas_quitadas']))}.</li>")
        if c["en"]:
            cambios.append(f"<li><b>{c['se_juntan']} pasos se juntan en {c['en']}.</b> Lo que eran entregas de un equipo a otro pasa a hacerse a la vez.</li>")
        if c["se_adelantan"]:
            cambios.append(f"<li><b>Se adelanta.</b> {h('. '.join(c['se_adelantan']))}.</li>")
        if c["nuevos"]:
            cambios.append(f"<li><b>Paso nuevo.</b> {h('. '.join(c['nuevos']))}.</li>")
        cambios.append(f"<li><b>Ninguna decisión de una persona desaparece.</b> Hoy hay {len(hoy['decisiones'])} y siguen las {len(red['decisiones'])}.</li>")
        if red["recetas_sin_publicar"]:
            faltan = ", ".join(f"{h(x['nombre'])} ({h(x['estado'])})" for x in red["recetas_sin_publicar"])
            listo = f"<p class='nota'>Necesita {len(red['recetas'])} recetas y {len(red['recetas']) - len(red['recetas_sin_publicar'])} están publicadas. Quedan por medir {faltan}. Cada piloto de receta que pasa su listón acerca este proceso.</p>"
        else:
            listo = f"<p class='nota'>Las {len(red['recetas'])} recetas que necesita están publicadas.</p>"
        pil = ""
        if f["piloto"]:
            p = f["piloto"]
            pil = f"""<div class="regla"><b>Medido.</b> En {p['ciclos']} ciclos seguidos el ciclo pasó de {es(p['antes_dias'])} a {es(p['despues_dias'])} días, un {es(p['reduccion_pct'])}% menos. Las devoluciones de fuera bajaron de {es(p['vueltas_antes'])} a {es(p['vueltas_despues'])}. A ciegas, lo que sale del proceso nuevo se prefirió en {p['preferidas']} de {p['pares']}. Según el mapa, el trabajo baja un {es(f['trabajo_menos_pct'])}%. {chip(p['decision'])} {h(p['motivo'])}</div>"""
        papeles = [[f"<b>{h(x['equipo'])}</b>", h(x["deja"]), h(x["empieza"]), h(x["sigue"]), f"{es(x['horas_hoy'])} h a {es(x['horas_despues'])} h"] for x in f["papeles"]]
        nativo = ""
        if "nativo" in f["versiones"]:
            n = f["versiones"]["nativo"]
            nativo = f"""<div class="caja nativo"><h3>La versión nativa de IA</h3><p>{h(f['nativo_porque'])}</p>
<p>Pasa de {es(f['ciclos_mes'])} ciclos al mes a {es(f['ciclos_mes_nativo'])}, con {es(n['trabajo_horas'])} horas de personas por ciclo y las mismas {len(n['decisiones'])} decisiones tomadas por personas.</p>
<p class="nota"><b>De qué depende.</b> {h(f['nativo_depende'])} <span class="chip espera">{h(f['nativo_estado'])}</span> Está propuesto y no medido.</p>
<details><summary>Ver sus pasos</summary>{_pasos(n, carpeta)}</details></div>"""
        fichas_p.append(f"""<div class="proc" data-pr="{f['id']}">
<p class="de-a"><b>Empieza</b> {h(f['empieza'].lower())}. <b>Termina</b> {h(f['termina'].lower())}. {es(f['ciclos_mes'])} veces al mes. <span class="chip {ESTADO_PROCESO[f['estado']]}">{h(f['estado'])}</span> {h(f['por_que'])}</p>
<div class="tiras">{"".join(_tira(v, tope) for v in vs)}
<div class="ley"><span><i class="t-trabajo"></i>Trabajo</span><span><i class="t-espera"></i>Espera</span><span><i class="t-revision"></i>Revisión</span><span><i class="t-decision"></i>Decisión de una persona</span><span><i class="t-vuelta"></i>Devoluciones</span></div></div>
{pil}
<div class="dos"><div class="caja"><h3>Lo que se mide de un proceso</h3>{tabla([""] + [h(v["nombre"]) for v in vs], tab, "compacta")}</div>
<div class="caja"><h3>Qué cambia, además de ir más rápido</h3><ul>{"".join(cambios)}</ul>{listo}</div></div>
<h3>Qué cambia para cada equipo</h3>
{tabla(["Equipo", "Deja de", "Empieza a", "Sigue siendo suyo", "Horas por ciclo"], papeles, "compacta")}
<p class="nota"><b>Cómo se aprende ahora.</b> {h(f['se_aprende'])} La regla es que cada semana quien entra nuevo revise con alguien sénior un resultado de la receta y diga qué cambiaría. Las horas que baja un equipo no son puestos. Son las horas que hoy se van en esperar, cuadrar y reenviar, y lo que se gana es llegar a clientes y campañas que hoy no se miran.</p>
{nativo}
<details><summary>Ver los pasos de hoy y los del rediseño</summary><h3>Hoy</h3>{_pasos(hoy, carpeta)}<h3>Rediseñado</h3>{_pasos(red, carpeta)}</details>
</div>""")
    por = {f["id"]: f for f in r["procesos"]}
    orden = [[f"<b>{h(por[i]['nombre'])}</b>", f"{es(por[i]['versiones']['hoy']['ciclo_dias'])} a {es(por[i]['versiones']['redisenado']['ciclo_dias'])} días",
              f"{es(por[i]['ciclos_mes'])}", f"<b>{es(por[i]['dias_devueltos_mes'])}</b>", f"{es(por[i]['versiones']['redisenado']['cobertura_pct'])}%",
              f"<span class='chip {ESTADO_PROCESO[por[i]['estado']]}'>{h(por[i]['estado'])}</span>"] for i in r["por_cual_empezar"]]
    li = r["liston"]
    return f"""<section id="procesos" class="tab" data-modo="programa">
<h2>De asistir tareas a rediseñar procesos</h2>
<p class="lead">Que la gente use la IA no basta. Una tarea asistida hace más rápido un paso de un proceso que sigue igual. El valor grande aparece cuando el proceso entero cambia. Aquí se ven cuatro procesos de principio a fin, como son hoy y rediseñados. Uno de ellos se rediseñó y no funcionó, y se enseña igual.</p>
<div class="escalera">{esc}</div>
<p class="nota">Casi todo el uso de hoy está en el primer peldaño. Es normal al empezar, y es la razón de esta pestaña.</p>
<div class="ops">{botones}</div>
{"".join(fichas_p)}
<h3>Por cuál empezar</h3>
<p>Se ordenan por los días de calendario que devuelven al mes. Un proceso se pilota cuando al menos el {li['cobertura_pct']}% de las recetas que necesita ya están publicadas y hoy la espera pasa del {li['espera_pct']}% del ciclo. Se escala cuando, en {li['ciclos']} ciclos seguidos, el ciclo baja un {li['reduccion_pct']}%, no vuelve más veces de fuera, lo que sale no es peor a ciegas y ninguna decisión de una persona ha desaparecido.</p>
{tabla(["Proceso", "Ciclo", "Veces al mes", "Días devueltos al mes", "Recetas publicadas", "Estado"], orden, "compacta")}
<div class="regla"><b>Cómo se pilota un proceso que cruza tres equipos sin mandar en ninguno.</b> Un solo cliente durante cuatro semanas, no el departamento entero. Una persona de cada equipo que lo apadrina. Un equipo que lleva el mapa de principio a fin. Y una salida pactada. Si el ciclo o las devoluciones no mejoran, se vuelve a lo de antes. La regla propone candidatos y los tres equipos eligen cuál se pilota.</div>
<p class="nota">Los tiempos de cada paso son ilustrativos. En un caso real salen de seguir diez ciclos con cada equipo, no de una estimación. Los días devueltos son tiempo de calendario para el cliente, no horas de nadie.</p>
</section>"""


def _cabeza(g: dict, titulo: str, css: str, larga: bool) -> str:
    resto = ('<p>El reto es convertir esa adopción en nuevas formas de trabajar, en procesos rediseñados y pensados desde la IA, en mejores decisiones y en valor que se pueda medir. '
             'Aquí seis equipos descubren en qué les sirve, y quien dirige el programa ve qué escalar y qué proceso rediseñar.</p>') if larga else ""
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(titulo)}</title>
<meta name="description" content="Conseguir que la gente use la IA es importante. No es suficiente. Seis equipos descubren en qué les sirve, y quien dirige el programa ve qué escalar.">
<meta property="og:type" content="website"><meta property="og:title" content="Circuito de adopción de IA">
<meta property="og:description" content="Conseguir que la gente use la IA es importante. No es suficiente. Seis equipos descubren en qué les sirve, y quien dirige el programa ve qué escalar.">
<meta property="og:image" content="https://ferdinandozcc.github.io/circuito-adopcion-ia/portada.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>{css}</style></head><body>
<header><div class="in"><div><h1>Circuito de adopción de IA</h1><p class="idea">Conseguir que la gente use la IA es importante. No es suficiente.</p>{resto}</div>
<div class="aviso">{h(g['aviso'])}</div></div></header>
<main>"""


PIE = f'</main>\n<footer>Empresa y datos ficticios. El código, las reglas y las fuentes de cada idea están en el <a href="{REPO}">repositorio</a>. Hecho por Ferdinando Zanardi.</footer>'
TIPOS = f"<div class=\"tipos\"><span>{etq('automatiza')} El trabajo sale hecho y tú lo revisas.</span><span>{etq('aumenta')} El trabajo lo haces tú y sale mejor.</span></div>"
PUERTAS = {"equipo": "Un asistente que hace la primera conversación, un taller con vuestro trabajo, hoja de ruta de 90 días y cómo medirlo.",
           "programa": "Dónde está la adopción, qué se escala, qué piden los equipos, qué libera el asistente y qué se comparte."}


def _puertas(actual: str | None) -> str:
    aqui = {m: (' on', ' aria-current="page"') if m == actual else ("", "") for m in PAGINAS}
    return '<div class="modos">' + "".join(
        f'<a class="modo{aqui[m][0]}" href="{PAGINAS[m][0]}"{aqui[m][1]}><b>{PAGINAS[m][1]}</b><span>{PUERTAS[m]}</span></a>' for m in PAGINAS) + "</div>"


def _recorrido() -> list[dict]:
    modo = {i: m for i, _, m in TABS}
    return [{"t": t, "tab": i, "el": el, "res": res, "pral": pral, "pag": modo[i]} for i, t, el, res, pral in PASOS]


def pagina(g: dict, css: str, js: str, cual: str) -> str:
    """La página de una de las dos entradas, `equipo` o `programa`."""
    nav = '<nav class="tabs" aria-label="Secciones">' + "".join(f'<a href="#{i}" data-t="{i}">{h(t)}</a>' for i, t, m in TABS if m == cual) + "</nav>"
    if cual == "equipo":
        extra, cuerpo = "", equipo.el_asistente(g) + equipo.tu_equipo(g) + equipo.el_taller(g) + equipo.descubre(g) + equipo.biblioteca(g)
    else:
        extra = '<div class="principios">' + "".join(f'<a class="principio" href="#{i}" data-ir="{i}"{baja}><b>{h(t)}</b><span>{h(x)}</span></a>' for i, t, x, baja in [
            ("medir", "Mide antes de escalar", "El coste y el tiempo de cada análisis, antes de llevarlo a más equipos.", ""),
            ("medir", "El agente va a los datos", "Los casos que hoy se quedan fuera porque el dato no puede moverse.", ' data-baja="donde"'),
            ("recetas", "Lo que se revisa, mejora", "Cada corrección de una persona es la versión siguiente de la receta.", "")]) + "</div>"
        cuerpo = _arranque(g) + _adopcion(g) + _pilotos(g) + _procesos(g) + _demanda(g) + _triaje(g) + _medir() + _recetas(g) + _comite(g)
    guia = json.dumps({"titulo": "Empieza aquí", "mira": "Mira aquí", "mas": "Recorrido completo", "menos": "Recorrido corto", "pasos": _recorrido()}, ensure_ascii=False)
    return f"""{_cabeza(g, "Circuito de adopción de IA. " + PAGINAS[cual][1], css, False)}
<p class="volver"><a href="index.html">Portada</a></p>
{_puertas(cual)}
{TIPOS}
{extra}{nav}
{cuerpo}
{PIE}
<script>window.GUIA={guia};{js}</script>
</body></html>
"""


def inicio(g: dict, css: str) -> str:
    """La portada. La idea, las dos puertas y el recorrido corto. No lleva código."""
    t, c = asistente.triaje(g), asistente.circular(g)
    pasos = "".join(f'<li><a href="{PAGINAS[p["pag"]][0]}?paso={n}#{p["tab"]}"><span>{h(p["t"])}</span><small>{"Equipo" if p["pag"] == "equipo" else "Programa"}</small></a></li>'
                    for n, p in enumerate(_recorrido()))
    ejemplos = "".join(f'<a href="equipo.html?di={quote(x)}#asistente">{h(x)}</a>' for x in asistente.EJEMPLOS)
    return f"""{_cabeza(g, "Circuito de adopción de IA", css, True)}
<div class="entrada"><h2>Empieza por el asistente</h2>
<p class="lead">Escribe un trabajo que repites o algo que te molesta de él. Te dice si hay una receta, cómo pedirla y qué sigue siendo tuyo, y deja una ficha para el programa. Es la primera conversación que hoy pide hueco en la agenda del equipo experto. Aquí no hay ningún modelo. Sigue un guion, y lo dice.</p>
<form class="libre" action="equipo.html#asistente" method="get"><label for="di">Tu trabajo o tu queja</label><input type="text" id="di" name="di" maxlength="300" required autocomplete="off" placeholder="Por ejemplo, siempre me discuten el reparto de presupuesto"><button type="submit">Preguntar al asistente</button></form>
<div class="ejemplos"><span>O prueba con</span>{ejemplos}</div></div>
<h2>Dos entradas</h2>
<p class="lead">La misma carpeta de recetas se ve desde dos sitios. Un equipo entra a resolver su trabajo. Quien dirige el programa entra a decidir qué escalar. Lo que un equipo pide en su página llega a la del programa.</p>
{_puertas(None)}
{TIPOS}
<h2>Tres tensiones y lo que propone la demo</h2>
<div class="hitos"><div class="caja"><h3>Llegar a todos los equipos</h3><p>Un asistente hace la primera conversación. De {es(t['sesiones_mes'])} sesiones al mes, {es(t['primer_contacto_mes'])} son un primer contacto, y el asistente puede hacer hasta ese número sin esperar hueco.</p></div>
<div class="caja"><h3>Demostrar que el trabajo mejora</h3><p>Un listón para lo que se automatiza y otro, distinto, para lo que se hace mejor. Los dos se ven siempre con colores distintos.</p></div>
<div class="caja"><h3>Aprender de los equipos</h3><p>{es(c['pilotos_de_busqueda'])} de {es(c['pilotos'])} pilotos nacieron de lo que un equipo buscó. Lo que se pide y no existe es la cola de trabajo del programa.</p></div></div>
<h2>El recorrido</h2>
<p>Dieciséis paradas en orden. Cada una abre la página que toca y señala dónde mirar. Las ocho primeras caben en cinco minutos.</p>
<ol class="recorrido">{pasos}</ol>
{PIE}
</body></html>
"""

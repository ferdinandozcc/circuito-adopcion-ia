"""La parte del panel que mira cada equipo. Su recorrido, el descubrimiento de su caso y la carpeta de recetas."""
import json
from html import escape as h

from circuito import asistente, calculo, descubrir, procesos, taller
from circuito.calculo import ETAPAS, es

PASO = {"Puedes usarla hoy": "si", "Súmate al piloto": "arreglar", "Proponlo como piloto": "espera", "Ya hay un piloto": "medir",
        "Trae lo que falta": "medir", "No ahora": "medir", "Se probó y se paró": "no", "Espera al entorno del cliente": "espera"}
OFRECE = {"acceso": "Tiene la herramienta.", "formadas": "Sabe qué es. Aún no sabe para qué le sirve en su trabajo.",
          "semanal": "La usa cada semana en una tarea suya.", "repiten": "Ya forma parte de cómo trabaja.",
          "aportan": "Mejora lo que usan otros equipos."}
EMPUJA = {"Formadas": "Formación con tareas del propio equipo, no con ejemplos genéricos.",
          "Uso semanal": "Descubrir un caso propio que se pueda usar hoy.",
          "Uso repetido": "Que la receta entre en una tarea que se repite cada semana.",
          "Aportan": "Pedirle que corrija una receta de otro equipo que ya usa."}


def etq(tipo: str, corta: bool = False) -> str:
    clase, signo = ("auto", "↻") if tipo == "automatiza" else ("aum", "↗")
    texto = descubrir.TIPOS[tipo] if not corta else ("Automatiza" if tipo == "automatiza" else "Aumenta")
    return f'<span class="tipo {clase}"><i aria-hidden="true">{signo}</i>{h(texto)}</span>'


def chip_paso(paso: str) -> str:
    return f'<span class="chip {PASO[paso]}">{h(paso)}</span>'


def _slug(equipo: str) -> str:
    return "".join(c for c in equipo.lower() if c.isalpha())[:6]


def _viaje(e: dict) -> str:
    nodos = []
    for k, nombre in ETAPAS:
        cae = nombre == e["se_cae_en"]
        nodos.append(f'<li class="{"cae" if cae else ""}"><b>{es(e["pct"][k])}%</b><span>{h(nombre)}</span><small>{h(OFRECE[k])}</small>'
                     + ('<em>Aquí se cae</em>' if cae else "") + "</li>")
    return f'<ol class="viaje">{"".join(nodos)}</ol>'


def _casos(filas: list[dict], tipo: str) -> str:
    if not filas:
        return "<p class='nota'>Ninguno todavía.</p>"
    vistos, items = set(), []
    for r in filas:
        if r["tarea"] in vistos:
            continue
        vistos.add(r["tarea"])
        valor = f"{es(r['horas_mes'])} horas al mes en juego" if tipo == "automatiza" else f"{r['veces_mes']} veces al mes"
        items.append(f'<button type="button" class="caso" data-res="{r["id"]}"><b>{h(r["trabajo"])}</b><small>{valor}</small>{chip_paso(r["paso"])}</button>')
    return "".join(items)


def _guion(e: dict, por_id: dict) -> str:
    """Quince minutos en la reunión del equipo. Lo lleva alguien del propio equipo que hace de embajador, no el programa."""
    if not e["primero"]:
        return ""
    r = por_id[e["primero"]]
    return f"""<div class="guion"><b>Guion de quince minutos para quien hace de embajador en el equipo</b>
<ol><li><b>Un trabajo de esta semana.</b> {h(r['trabajo'])}.</li>
<li><b>Una receta que ya se puede usar.</b> {h(r['cadena'][-1]['nombre'])}, que mantiene {h(r['cadena'][-1]['mantiene'])}. Se hace en directo, con el trabajo de verdad.</li>
<li><b>Una pregunta al equipo.</b> «{h(e['barrera'])}» es lo que más os frena. ¿Sigue siendo verdad después de verlo?</li>
<li><b>Una cosa que se apunta.</b> Dónde se atascó, para que quien mantiene la receta la corrija.</li></ol></div>"""


def _sus_procesos(g: dict, equipo: str) -> str:
    suyos = procesos.de_un_equipo(g, equipo)
    if not suyos:
        return ""
    items = "".join(f"<li><b>{h(x['nombre'])}.</b> Dejas de {h(x['deja'][0].lower() + x['deja'][1:])} Empiezas a {h(x['empieza'][0].lower() + x['empieza'][1:])} "
                    f"<small>{h(x['estado'])}</small></li>" for x in suyos)
    return f"""<div class="guion sus"><b>Después de usar recetas viene rediseñar el proceso entero</b><ul>{items}</ul>
<a href="#procesos" data-ir="procesos">Ver los procesos, antes y después</a></div>"""


def tu_equipo(g: dict) -> str:
    eqs = descubrir.equipos(g)
    por_id = {r["id"]: r for r in descubrir.resultados(g)}
    botones = "".join(f'<button type="button" class="eqb" data-eq="{_slug(e["equipo"])}">{h(e["equipo"])}</button>' for e in eqs)
    fichas = []
    for e in eqs:
        fichas.append(f"""<div class="eq" data-eq="{_slug(e['equipo'])}">
<div class="persona"><div><span>Qué hace</span><p>{h(e['hace'])}</p></div><div><span>Qué le importa</span><p>{h(e['le_importa'])}</p></div><div><span>Qué le frena</span><p>{h(e['le_frena'])}</p></div></div>
<h3>Su recorrido</h3>
{_viaje(e)}
<div class="regla"><b>Lo que más frena a este equipo.</b> «{h(e['barrera'])}». {h(e['accion'])} <b>Lo que le haría avanzar.</b> {h(EMPUJA[e['se_cae_en']])}</div>
{_guion(e, por_id)}
{_sus_procesos(g, e['equipo'])}
<h3>Los casos que más valor le dan</h3>
<p class="nota">Salen del trabajo real del equipo. {e['listos']} de {e['casos']} se pueden usar hoy. Pulsa uno para ver cómo se haría.</p>
<div class="dos"><div class="carril auto"><div class="carril-t">{etq('automatiza')}<span>Trabajo que se repite. Se ordena por las horas que ocupa.</span></div>{_casos(e['por_ti'], 'automatiza')}</div>
<div class="carril aum"><div class="carril-t">{etq('aumenta')}<span>Trabajo que termina en un juicio. Se ordena por las veces que ocurre.</span></div>{_casos(e['mejor'], 'aumenta')}</div></div>
</div>""")
    return f"""<section id="tuequipo" class="tab" data-modo="equipo">
<h2>Tu equipo, visto como cliente</h2>
<p class="lead">Cada equipo trabaja de una manera y le frena algo distinto. Aquí se describe un papel, nunca a una persona. Elige el tuyo.</p>
<div class="ops">{botones}</div>
{"".join(fichas)}
</section>"""


def _frase_html(r: dict) -> str:
    texto = h(r["frase"])
    for paso in r["cadena"]:
        verbo = paso["paso"].split(" ", 1)[0]
        texto = texto.replace(h(paso["llamada"]) + ", " + verbo, f"<b>{h(paso['llamada'])}</b>, <b>{verbo}</b>", 1)
    return texto


def _resultado(r: dict) -> str:
    if r["cadena"]:
        pasos = "".join(
            f'<li class="{"auto" if p["tipo"] == "automatiza" else "aum"}">{etq(p["tipo"], True)}<b>{h(p["nombre"])}</b><code>{h(p["llamada"])}</code>'
            f'<small>La mantiene {h(p["mantiene"])}. {h(p["estado"].capitalize())}.</small>'
            f'<small>Entrega {h(descubrir.COSAS[p["entrega"]])}.</small></li>' for p in r["cadena"])
        notas = []
        if r["mezcla"]:
            notas.append("Una receta que automatiza prepara el material y las que aumentan trabajan sobre él.")
        if r["otros_equipos"]:
            notas.append(f"Esta cadena usa recetas que mantiene {h(' y '.join(r['otros_equipos']))}.")
        if r["falta"]:
            notas.append(f"Tienes que traer {h(' y '.join(r['falta']))}.")
        cuerpo = f"""<ol class="cadena">{pasos}</ol>{f'<p class="nota">{" ".join(notas)}</p>' if notas else ''}
<div class="frase"><span>La frase para tu portal</span><p>{_frase_html(r)}</p></div>"""
    else:
        cuerpo = f"""<div class="hueco"><b>No hay receta para esto todavía.</b>
<p>Tu búsqueda no se pierde. Así llega al programa.</p>
<dl><dt>Equipo</dt><dd>{h(r['equipo'])}</dd><dt>Trabajo</dt><dd>{h(r['trabajo'])}</dd><dt>Lo que ayudaría</dt><dd>{h(r['verbo'])}</dd><dt>Frecuencia</dt><dd>{r['veces_mes']} veces al mes</dd></dl></div>"""
    piloto = f"<small>Piloto {h(r['piloto']['id'])}. {h(r['piloto']['decision'])}.</small>" if r["piloto"] else ""
    return f"""<div class="res {'auto' if r['tipo'] == 'automatiza' else 'aum'}" id="res-{r['id']}" hidden>
<div class="res-cab">{etq(r['tipo'])}<b>{h(r['trabajo'])}</b><span>{h(r['equipo'])}. Sirve para {h(r['sirve_para'])}.</span></div>
{cuerpo}
<div class="antes"><span>Antes de usarla</span>{"".join(f'<div class="{"ok" if ok else "ko"}"><i aria-hidden="true">{"✓" if ok else "✕"}</i><b>{h(t)}</b><small>{h(x)}</small></div>' for t, ok, x in r["antes"])}</div>
<div class="cuatro"><div><span>Lo que sigue siendo tuyo</span><p>{h(r['tuyo'] or 'Todo, hasta que haya receta.')}</p></div>
<div><span>Cómo sabremos si funciona</span><p>{h(r['medida'])}</p>{piloto}</div>
<div><span>Dónde puede correr</span><p>{h(r['entorno'])}.</p></div>
<div><span>Siguiente paso</span><p>{chip_paso(r['paso'])}</p><small>{h(r['motivo'])}</small></div></div>
</div>"""


def descubre(g: dict) -> str:
    res = descubrir.resultados(g)
    verbos = {v["verbo"]: v for v in descubrir.leer_verbos()}
    equipos = "".join(f'<button type="button" class="eqb" data-eq="{_slug(e["nombre"])}">{h(e["nombre"])}</button>' for e in g["equipos"])
    tareas = "".join(f'<button type="button" class="tb" data-eq="{_slug(t["equipo"])}" data-t="{t["id"]}">{h(t["trabajo"])}</button>' for t in g["tareas"])
    quiero = "".join(f'<button type="button" class="vb" data-t="{t["id"]}" data-res="{t["id"]}-{v}">{h(verbos[v]["quiero"])}</button>'
                     for t in g["tareas"] for v in t["verbos"])
    indice = {"tareas": [{"id": t["id"], "eq": _slug(t["equipo"]), "nombre": t["trabajo"], "v": t["verbos"],
                          "r": sorted(descubrir.raices(t["trabajo"] + " " + t["palabras"]))}
                         for t in sorted(g["tareas"], key=lambda t: int(t["id"][1:]))],
              "verbos": [{"v": v["verbo"], "r": sorted(descubrir.raices(" ".join(v["palabras"])))} for v in verbos.values()]}
    return f"""<section id="descubre" class="tab" data-modo="equipo">
<h2>Descubre tu caso</h2>
<p class="lead">Tres preguntas sobre tu trabajo de verdad. La respuesta dice qué recetas combinar, con qué frase pedirlo y qué queda en tus manos.</p>
<div class="chat">
<div class="msg">¿De qué equipo eres?</div>
<div class="ops">{equipos}</div>
<div class="msg">¿Qué trabajo quieres quitarte de encima o hacer mejor? Elige uno o escríbelo con tus palabras.</div>
<div class="ops" id="ops-t">{tareas}</div>
<form class="libre" id="libre"><label for="texto">Con tus palabras</label><input id="texto" type="text" autocomplete="off" placeholder="Por ejemplo, que alguien me cuestione el reparto de presupuesto"><button type="submit">Buscar</button></form>
<div class="msg tu" id="dicho" hidden></div>
<div class="msg" id="entendido" hidden></div>
<div id="b-verbo" hidden><div class="msg">¿Qué te ayudaría más?</div><div class="ops" id="ops-v">{quiero}</div></div>
<div id="respuestas">{"".join(_resultado(r) for r in res)}
<div class="res" id="res-nada" hidden><div class="hueco"><b>No encuentro un trabajo ni una receta que se parezca.</b>
<p>Tu búsqueda no se pierde. Llegaría al programa tal como la has escrito, con el nombre de tu equipo, para que alguien la mire.</p></div></div></div>
</div>
<p class="nota">Aquí no hay ningún modelo. La búsqueda compara las palabras que escribes con las de cada trabajo y cada verbo de la guía, y por eso enseña lo que ha entendido antes de contestar. En un portal real ese paso lo haría el modelo. La cadena de recetas sí sale de una regla. Cada receta dice qué recibe y qué entrega, y se encadenan cuando una entrega lo que la siguiente necesita.</p>
<script>window.DESC={json.dumps(indice, ensure_ascii=False)};</script>
</section>"""


def biblioteca(g: dict) -> str:
    recetas = descubrir.leer_recetas()
    usos = {r["id"]: r for r in calculo.recetas(g)["recetas"]}
    carpetas: dict[str, list[dict]] = {}
    for r in recetas:
        carpetas.setdefault(r["ruta"].split("/")[1], []).append(r)
    bloques = []
    for carpeta, lista in carpetas.items():
        tarjetas = []
        for r in lista:
            recibe = " y ".join(" o ".join(descubrir.COSAS[a] for a in grupo) for grupo in r["recibe"])
            uso = (f"{es(usos[r['id']]['usos_mes'])} usos al mes, {es(usos[r['id']]['usos_fuera_mes'])} en otros equipos" if r["id"] in usos
                   else ("En piloto, todavía sin publicar" if r["estado"] == "en piloto" else "Propuesta, todavía sin medir"))
            tarjetas.append(f"""<div class="rec {'auto' if r['tipo'] == 'automatiza' else 'aum'}">{etq(r['tipo'])}<b>{h(r['nombre'])}</b><code>{h(r['llamada'])}</code>
<p>{h(r['hace'])}</p><small><b>Recibe</b> {h(recibe)}. <b>Entrega</b> {h(descubrir.COSAS[r['entrega']])}.</small>
<small><b>Responde a</b> {h(', '.join(r['verbos']))}. <b>La mantiene</b> {h(r['mantiene'])}.</small><small>{uso}.</small></div>""")
        bloques.append(f'<div class="carpeta"><div class="carpeta-t">recetas/{h(carpeta)}/</div><div class="recs">{"".join(tarjetas)}</div></div>')
    filas = []
    for v in descubrir.leer_verbos():
        responden = [r for r in recetas if v["verbo"] in r["verbos"]]
        filas.append(f"<tr><td><b>{h(v['verbo'])}</b></td><td>{h(v['quiero'])}</td><td>{h(', '.join(v['palabras'][1:]))}</td>"
                     f"<td>{' '.join(etq(t, True) for t in sorted({r['tipo'] for r in responden}))}</td><td>{h(', '.join(r['nombre'] for r in responden))}</td></tr>")
    n_auto = sum(1 for r in recetas if r["tipo"] == "automatiza")
    return f"""<section id="biblioteca" class="tab" data-modo="equipo">
<h2>La carpeta de recetas y la guía para combinarlas</h2>
<p class="lead">Una receta es una carpeta con un fichero que cualquiera puede leer y corregir. Hay {len(recetas)}. {n_auto} hacen un trabajo por ti y {len(recetas) - n_auto} te ayudan a hacerlo mejor.</p>
<div class="leyenda"><div class="auto">{etq('automatiza')}<p>El trabajo sale hecho y tú lo revisas. Sirve para lo que se repite y termina en un documento. Se mide en tiempo y en correcciones.</p></div>
<div class="aum">{etq('aumenta')}<p>El trabajo lo sigues haciendo tú y sale mejor. Sirve para lo que termina en un juicio, una recomendación o una idea. Se mide comparando a ciegas, nunca en horas.</p></div></div>
<h3>La guía. Una frase con cuatro partes</h3>
<div class="regla">Un <b>verbo</b> de la guía, el <b>trabajo</b> con su nombre de siempre, <b>para qué decisión</b> sirve y <b>qué te quedas tú</b>. El verbo elige la receta. Si a esa receta le falta algo que no tienes, otra receta lo prepara antes.</div>
<div class="rueda"><table class="compacta verbos"><thead><tr><th>Verbo</th><th>Lo que quieres</th><th>Otras palabras que lo activan</th><th>Tipo</th><th>Recetas que responden</th></tr></thead><tbody>{"".join(filas)}</tbody></table></div>
<h3>La carpeta</h3>
{"".join(bloques)}
</section>"""


def el_asistente(g: dict) -> str:
    """La conversación. Todo lo que contesta lo decide `asistente.js` con reglas, sobre los datos que van en la página."""
    d = asistente.datos(g)
    ejemplos = ["Quiero que me cuestionen el reparto de presupuesto antes de enseñarlo", "El informe semanal de resultados de campaña",
                "Entrego el análisis y luego nadie cambia nada", "Soy de Cuentas y monto cada semana un parte interno de incidencias de facturación"]
    return f"""<section id="asistente" class="tab" data-modo="equipo">
<h2>El asistente</h2>
<p class="lead">Cuéntale un trabajo o una queja. Te dice qué receta hay, cómo pedirla, qué comprobar antes y qué sigue siendo tuyo. Es la primera conversación que hoy pide hueco en la agenda del equipo experto, y aquí dura unos minutos.</p>
<div id="charla" class="charla"><div id="anuncio" class="oculto" aria-live="polite" aria-atomic="true"></div><div class="mensajes"></div>
<div class="ejemplos"><span>Prueba con</span>{"".join(f'<button type="button" data-ejemplo="{h(e)}">{h(e)}</button>' for e in ejemplos)}</div>
<form><label for="c-texto" class="oculto">Tu mensaje</label><input type="text" id="c-texto" maxlength="300" autocomplete="off" placeholder="Escribe aquí tu trabajo o lo que te molesta de él"><button type="submit">Enviar</button></form></div>
<div class="dos"><div class="caja"><h3>Lo que el asistente no hace</h3><p>Hace el primer triaje y recoge lo que piden los equipos. Esto sigue siendo trabajo de personas.</p><ul>{"".join(f"<li>{h(x)}</li>" for x in asistente.NO_SUSTITUYE)}</ul></div>
<div class="caja"><h3>Las reglas que sigue</h3><ul>{"".join(f"<li>{h(x)}</li>" for x in asistente.REGLAS)}</ul></div></div>
<p class="nota">Aquí no hay ningún modelo. El asistente sigue un guion y reconoce palabras, y por eso enseña lo que ha reconocido y dice cuándo no entiende. Lo que escribes se queda en tu navegador. En un programa real, estas mismas reglas y el catálogo de recetas son las instrucciones de un asistente en el portal de IA del grupo. Están escritas en la <a href="programa.html#triaje">página del programa</a>.</p>
<script>window.ASISTENTE={json.dumps(d, ensure_ascii=False)};</script>
</section>"""


def el_taller(g: dict) -> str:
    """La herramienta del equipo. Todo lo que se ve aquí lo calcula `taller.js` en el navegador con lo que la persona escribe."""
    d = taller.datos(g)
    equipos = "".join(f'<button type="button" data-eq="{h(e)}">{h(e)}</button>' for e in d["equipos"])
    barreras = "".join(f"<option>{h(b)}</option>" for b in d["barreras"])
    dolores = "".join(f'<option value="{x["id"]}">{h(x["texto"])}</option>' for x in d["dolores"])
    clases = "".join(f'<option value="{k}">{h(v)}</option>' for k, v in d["datos"].items())
    return f"""<section id="taller" class="tab" data-modo="equipo">
<h2>El taller de tu equipo</h2>
<p class="lead">Esta parte funciona con lo que escribas. Un equipo apunta su trabajo de verdad y lo que le duele de él, y sale con un orden para empezar, una hoja de ruta de 90 días y una forma de medir si le compensa. Media hora en una reunión de equipo, con quien hace de embajador.</p>
<h3>1. Vuestro equipo y lo que más os frena</h3>
<div class="ops t-eq">{equipos}</div>
<div class="form"><label>Lo que más os frena<select id="t-barrera">{barreras}</select></label></div>
<p class="nota" id="t-accion"></p>
<h3>2. Vuestro trabajo de verdad</h3>
<p>Empieza con trabajos habituales del equipo. Quita los que no sean vuestros y añade los que falten, con vuestras palabras.</p>
<div class="rueda"><table class="compacta"><thead><tr><th>Trabajo</th><th>Veces al mes</th><th>Cada vez</th><th>Termina en</th><th>Dato que toca</th><th>Lo que os duele</th><th></th></tr></thead><tbody id="t-trabajos"></tbody></table></div>
<div class="form anade"><label class="ancho">Un trabajo vuestro<input type="text" id="n-nombre" maxlength="90" placeholder="Por ejemplo, informe mensual de inversión para dirección"></label>
<label>Veces al mes<input type="number" id="n-veces" min="1" value="4"></label><label>Minutos cada vez<input type="number" id="n-min" min="1" value="90"></label>
<label>Termina en<select id="n-termina"><option value="documento">Un documento que se repite</option><option value="decisión">Una decisión o una recomendación</option><option value="idea">Una idea</option></select></label>
<label>Dato que toca<select id="n-dato">{clases}</select></label><label class="ck"><input type="checkbox" id="n-contrato" checked>El contrato permite usar el portal</label>
<label>Lo que os duele de él<select id="n-dolor">{dolores}</select></label><button type="button" id="t-anade">Añadir</button></div>
<p class="nota aviso-t" id="t-aviso" role="status" hidden></p>
<h3>3. Por dónde empezar</h3>
<p>Primero lo que cuesta menos empezar. Dentro de eso, lo que más horas os ocupa.</p>
<div class="rueda"><table class="compacta"><thead><tr><th></th><th>Trabajo</th><th>Tipo</th><th>Receta</th><th>Dónde corre</th><th>Lo que hay en juego</th><th>Siguiente paso</th></tr></thead><tbody id="t-orden"></tbody></table></div>
<p class="nota" id="t-resumen"></p>
<h3>4. Vuestra hoja de ruta de 90 días</h3>
<p>Dos casos como mucho en cada tramo. Un equipo no puede cambiarlo todo a la vez.</p>
<div class="hitos" id="t-ruta"></div>
<p class="nota" id="t-cola"></p>
<h3>5. Medid un caso y mirad qué dicen las medidas</h3>
<p>Elegid un caso y apuntad cada vez que lo hagáis. La decisión sale de la misma regla que usa el programa, y cambia según apuntáis.</p>
<div class="form"><label class="ancho">Caso<select id="t-caso"></select></label></div>
<div id="t-medir"></div>
<h3>Llevaos el plan</h3>
<div class="ops"><button type="button" id="t-baja">Descargar el plan del equipo</button><button type="button" id="t-copia">Copiar el resumen para el programa</button><button type="button" id="t-cero">Empezar de cero</button></div>
<textarea id="t-texto" rows="10" hidden readonly aria-label="Resumen para el programa"></textarea>
<p class="nota">Lo que escribes se queda en tu navegador y no se envía a ningún sitio. Aquí no hay ningún modelo. Emparejar un trabajo con una receta es una coincidencia de palabras, así que si la receta no encaja, cambia lo que os duele o el nombre del trabajo. En un programa real, el resumen que se copia es lo que el equipo lleva a la reunión con quien dirige el programa, y así entra su demanda sin formularios.</p>
<script>window.TALLER={json.dumps(d, ensure_ascii=False)};</script>
</section>"""

"""El mismo análisis hecho de dos maneras, y lo que cuesta cada una.

Una a una: el modelo llama a cada herramienta, lee el resultado y decide la siguiente.
Un programa: el modelo busca lo que necesita, escribe un programa y solo lee el resultado final.

Aquí no se llama a ningún modelo. Se mide el texto que un modelo tendría que leer y escribir en cada modo,
con las mismas fuentes y las mismas filas. Los tokens se estiman a cuatro caracteres por token.
"""
import json
import random
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLATAFORMAS = {"buscador": "Anuncios en buscador", "social": "Anuncios en redes sociales", "retail": "Retail media"}
SEMANAS = [f"2026-S{n}" for n in range(38, 51)]
PREGUNTA = ("¿Qué canal devolvió más ventas por euro invertido en la campaña de otoño de Lumbre, "
            "y qué tabla le enseñarías al cliente?")
SISTEMA = ("Eres el asistente de medición del grupo. Responde solo con cifras que salgan de las fuentes. "
           "Si un dato no está, dilo. Una persona del equipo revisa la respuesta antes de enviarla.")
SUPUESTOS = {"caracteres_por_token": 4, "eur_millon_entrada": 3.0, "eur_millon_salida": 15.0,
             "segundos_por_turno": 4.0, "segundos_por_llamada": 0.8}
_OBJETIVO = {"buscador": (14000, 3.35, 0.06), "social": (10850, 2.80, 0.09), "retail": (7400, 3.87, 0.22)}


def _param(nombre: str, tipo: str, descripcion: str) -> dict:
    return {nombre: {"type": tipo, "description": descripcion}}


def definiciones() -> list[dict]:
    """Las herramientas tal como las vería el modelo si se le dieran todas a la vez."""
    comunes = _param("cuenta_id", "string", "Identificador de la cuenta publicitaria del cliente en la plataforma.")
    campana = _param("campana_id", "string", "Identificador de la campaña, tal como lo devuelve listar_campanas.")
    fechas = {**_param("desde", "string", "Primera semana del periodo, en formato AAAA-Snn."),
              **_param("hasta", "string", "Última semana del periodo, en formato AAAA-Snn. Incluida.")}
    plantilla = [
        ("listar_cuentas", "Devuelve las cuentas publicitarias a las que tiene acceso el usuario, con su moneda y su zona horaria.", {}),
        ("listar_campanas", "Devuelve las campañas de una cuenta con su objetivo, su estado y su presupuesto. No incluye métricas.", comunes),
        ("obtener_campana", "Devuelve la configuración completa de una campaña, incluidas pujas, fechas y segmentación.", {**comunes, **campana}),
        ("gasto_semanal_campana", "Devuelve el gasto de una campaña semana a semana, con impresiones y clics. Una fila por semana.", {**comunes, **campana, **fechas}),
        ("conversiones_semanal_campana", "Devuelve las conversiones que la plataforma se atribuye, por semana y tipo de conversión.", {**comunes, **campana, **fechas}),
        ("listar_grupos_de_anuncios", "Devuelve los grupos de anuncios de una campaña con su estado y su puja.", {**comunes, **campana}),
        ("obtener_anuncio", "Devuelve el texto, los recursos y el estado de revisión de un anuncio.", {**comunes, **_param("anuncio_id", "string", "Identificador del anuncio.")}),
        ("listar_audiencias", "Devuelve las audiencias disponibles en la cuenta con su tamaño estimado.", comunes),
        ("alcance_y_frecuencia", "Devuelve el alcance único y la frecuencia media de una campaña en un periodo.", {**comunes, **campana, **fechas}),
        ("estado_del_presupuesto", "Devuelve el presupuesto consumido y el ritmo de gasto de una campaña frente a su plan.", {**comunes, **campana}),
        ("informe_personalizado", "Lanza un informe con las dimensiones y métricas indicadas. Puede tardar y devuelve hasta mil filas.",
         {**comunes, **fechas, **_param("dimensiones", "array", "Lista de dimensiones, por ejemplo campaña, dispositivo o región."),
          **_param("metricas", "array", "Lista de métricas, por ejemplo gasto, clics o conversiones.")}),
        ("historial_de_cambios", "Devuelve los cambios hechos en una campaña, con quién los hizo y cuándo.", {**comunes, **campana, **fechas}),
    ]
    defs = [{"name": f"{p}_{nombre}", "description": f"{PLATAFORMAS[p]}. {desc}",
             "input_schema": {"type": "object", "properties": props, "required": list(props)}}
            for p in PLATAFORMAS for nombre, desc, props in plantilla]
    canal = _param("canal", "string", "Canal al que el cliente atribuye la venta. Uno de buscador, social o retail. Vacío para todos.")
    for nombre, desc, props in [
        ("ventas_semanales_por_canal", "Ventas que el cliente atribuye a cada canal, por semana. Indica si la semana está cerrada.", {**fechas, **canal}),
        ("devoluciones_semanales_por_canal", "Devoluciones por semana y canal, en euros. Se restan de las ventas para obtener la venta neta.", {**fechas, **canal}),
        ("listar_tiendas", "Devuelve las tiendas físicas y en línea del cliente con su región.", {}),
        ("ventas_por_tienda", "Ventas por tienda y semana. No distingue el canal publicitario.", {**fechas, **_param("tienda_id", "string", "Identificador de la tienda.")}),
        ("catalogo_de_productos", "Devuelve el catálogo con categoría, precio y margen de cada producto.", {}),
        ("ventas_por_producto", "Ventas por producto y semana, en unidades y euros.", {**fechas, **_param("producto_id", "string", "Identificador del producto.")}),
        ("clientes_nuevos_semanal", "Número de clientes nuevos por semana y canal de captación.", {**fechas, **canal}),
        ("margen_por_categoria", "Margen bruto por categoría de producto y semana.", fechas),
    ]:
        defs.append({"name": f"ventas_{nombre}" if not nombre.startswith("ventas") else nombre, "description": f"Ventas propias del cliente. {desc}",
                     "input_schema": {"type": "object", "properties": props, "required": [k for k in props if k != "canal"]}})
    return defs


class Fuentes:
    """Las cuatro fuentes ficticias. Mismas filas en los dos modos. Cuenta cada llamada que recibe."""

    def __init__(self) -> None:
        self.llamadas: list[tuple] = []
        self.esperas = 0  # veces que el programa se queda esperando. Un bloque en paralelo cuenta como una
        self._dentro = False

    def listar_campanas(self, plataforma: str) -> list[dict]:
        self.llamadas.append(("listar_campanas", plataforma))
        self.esperas += 0 if self._dentro else 1
        nombres = ["Marca", "Genérica", "Catálogo", "Novedades", "Recuperación", "Ofertas de otoño"]
        return [{"id": f"{plataforma[:3]}-{i + 1:02d}", "nombre": f"Lumbre · {n}", "objetivo": "ventas", "estado": "activa",
                 "presupuesto_diario_eur": 150 + 35 * i, "inicio": "2026-09-14", "fin": "2026-12-13",
                 "segmentacion": "España, de 25 a 54 años", "puja": "maximizar el valor de conversión"}
                for i, n in enumerate(nombres)]

    def gasto_semanal_campana(self, plataforma: str, campana_id: str) -> list[dict]:
        self.llamadas.append(("gasto_semanal_campana", plataforma, campana_id))
        self.esperas += 0 if self._dentro else 1
        rng = random.Random(f"gasto-{campana_id}")
        base = _OBJETIVO[plataforma][0] / 6
        filas = []
        for s in SEMANAS:
            gasto = round(base * rng.uniform(0.78, 1.22), 2)
            impresiones = round(gasto * rng.uniform(95, 140))
            filas.append({"semana": s, "campana_id": campana_id, "gasto_eur": gasto, "moneda": "EUR", "impresiones": impresiones,
                          "clics": round(impresiones * rng.uniform(0.011, 0.024)), "cpm_eur": round(1000 * gasto / impresiones, 2)})
        return filas

    def _ventas(self) -> list[tuple[str, str, float, float]]:
        filas = []
        for canal, (gasto, retorno, devol) in _OBJETIVO.items():
            rng = random.Random(f"ventas-{canal}")
            for i, s in enumerate(SEMANAS):
                bruto = gasto * retorno * rng.uniform(0.85, 1.15) * (1.35 if i == len(SEMANAS) - 1 and canal == "social" else 1)
                filas.append((s, canal, round(bruto, 2), round(bruto * devol * rng.uniform(0.8, 1.2), 2)))
        return filas

    def ventas_semanales_por_canal(self) -> list[dict]:
        self.llamadas.append(("ventas_semanales_por_canal",))
        self.esperas += 0 if self._dentro else 1
        return [{"semana": s, "canal": c, "ventas_eur": v, "moneda": "EUR", "pedidos": round(v / 61), "cerrada": s != SEMANAS[-1]}
                for s, c, v, _ in self._ventas()]

    def devoluciones_semanales_por_canal(self) -> list[dict]:
        self.llamadas.append(("devoluciones_semanales_por_canal",))
        self.esperas += 0 if self._dentro else 1
        return [{"semana": s, "canal": c, "devoluciones_eur": d, "moneda": "EUR"} for s, c, _, d in self._ventas()]

    def en_paralelo(self, peticiones: list[tuple]) -> list:
        self.esperas += 1
        self._dentro = True
        try:
            return [getattr(self, nombre)(*args) for nombre, *args in peticiones]
        finally:
            self._dentro = False


def programa(version: int = 3) -> str:
    return (RAIZ / "recetas" / "medicion" / "retorno-por-canal" / f"v{version}.py").read_text(encoding="utf-8")


def ejecutar(codigo: str) -> tuple[list[dict], Fuentes]:
    """Ejecuta el programa sin `import`, sin `open` y con las fuentes como única cosa a mano. Devuelve lo que deja en `resultado`.
    Esto impide los descuidos, no los ataques. Quitar funciones a `exec` no es un aislamiento de verdad, y un programa
    escrito por un agente tendría que correr en un contenedor o en un entorno aislado."""
    fuentes = Fuentes()
    permitido = {"sum": sum, "round": round, "sorted": sorted, "len": len, "min": min, "max": max, "set": set, "dict": dict, "list": list}
    espacio: dict = {"__builtins__": permitido, "fuentes": fuentes}
    exec(compile(codigo, "<receta>", "exec"), espacio)  # noqa: S102  el programa es de este repositorio y se revisa en cada versión
    return espacio["resultado"], fuentes


def _j(x: object) -> str:
    return json.dumps(x, ensure_ascii=False)


def _tokens(caracteres: int) -> int:
    return round(caracteres / SUPUESTOS["caracteres_por_token"])


def _respuesta(tabla: list[dict]) -> str:
    mejor = tabla[0]
    return (f"El canal con más ventas netas por euro es {mejor['canal']}, con {mejor['ventas_por_euro']} euros por euro invertido. "
            + " ".join(f"{f['canal']}: {f['gasto_eur']} de gasto, {f['ventas_eur']} de ventas netas, {f['ventas_por_euro']} por euro." for f in tabla)
            + " Queda fuera la semana en curso, que el cliente no ha cerrado.")


def _resumen(nombre: str, turnos: list[dict], llamadas_modelo: int, llamadas_fuentes: int, herramientas: int, defs: int,
             esperas: int) -> dict:
    entrada = sum(t["lee"] for t in turnos)
    salida = sum(t["escribe"] for t in turnos)
    s = SUPUESTOS
    coste = _tokens(entrada) * s["eur_millon_entrada"] / 1e6 + _tokens(salida) * s["eur_millon_salida"] / 1e6
    segundos = len(turnos) * s["segundos_por_turno"] + esperas * s["segundos_por_llamada"]
    return {"modo": nombre, "turnos": len(turnos), "llamadas_del_modelo": llamadas_modelo, "llamadas_a_fuentes": llamadas_fuentes,
            "herramientas_cargadas": herramientas, "tokens_definiciones": _tokens(defs), "tokens_leidos": _tokens(entrada),
            "tokens_escritos": _tokens(salida), "mayor_contexto_tokens": _tokens(max(t["lee"] for t in turnos)),
            "coste_eur": round(coste, 2), "coste_exacto_eur": coste, "segundos": round(segundos, 1), "esperas": esperas, "detalle": turnos}


def una_a_una() -> dict:
    """El modelo recibe todas las herramientas y llama a las que necesita, una por turno."""
    fuentes = Fuentes()
    defs = definiciones()
    contexto = len(SISTEMA) + len(_j(defs)) + len(PREGUNTA)
    pasos: list[tuple[str, dict, object]] = []
    for p in PLATAFORMAS:
        campanas = fuentes.listar_campanas(p)
        pasos.append((f"{p}_listar_campanas", {"cuenta_id": f"lumbre-{p}"}, campanas))
        for c in campanas:
            pasos.append((f"{p}_gasto_semanal_campana", {"cuenta_id": f"lumbre-{p}", "campana_id": c["id"], "desde": SEMANAS[0], "hasta": SEMANAS[-1]},
                          fuentes.gasto_semanal_campana(p, c["id"])))
    pasos.append(("ventas_semanales_por_canal", {"desde": SEMANAS[0], "hasta": SEMANAS[-1]}, fuentes.ventas_semanales_por_canal()))
    pasos.append(("ventas_devoluciones_semanales_por_canal", {"desde": SEMANAS[0], "hasta": SEMANAS[-1]}, fuentes.devoluciones_semanales_por_canal()))
    turnos = []
    for nombre, args, resultado in pasos:
        llamada = _j({"herramienta": nombre, "argumentos": args})
        turnos.append({"que": f"Llama a {nombre}", "lee": contexto, "escribe": len(llamada)})
        contexto += len(llamada) + len(_j(resultado))
    tabla, _ = ejecutar(programa())
    turnos.append({"que": "Suma las filas que ha leído y redacta la respuesta", "lee": contexto, "escribe": len(_respuesta(tabla))})
    r = _resumen("Una a una", turnos, len(pasos), len(fuentes.llamadas), len(defs), len(_j(defs)), fuentes.esperas)
    r["quien_suma"] = "El modelo, leyendo las filas"
    r["filas_leidas"] = sum(len(res) for _, _, res in pasos)
    return r


def un_programa() -> dict:
    """El modelo recibe dos herramientas, busca lo que necesita, escribe un programa y lee solo el resultado."""
    defs = [{"name": "buscar", "description": "Busca funciones en las fuentes del cliente por lo que hacen. Devuelve su firma y una línea de descripción.",
             "input_schema": {"type": "object", "properties": _param("consulta", "string", "Qué necesitas hacer, en una frase."), "required": ["consulta"]}},
            {"name": "ejecutar", "description": "Ejecuta un programa en un entorno aislado con acceso a las fuentes. Devuelve lo que el programa deje en `resultado`.",
             "input_schema": {"type": "object", "properties": _param("codigo", "string", "El programa completo."), "required": ["codigo"]}}]
    firmas = ["fuentes.listar_campanas(plataforma) -> lista de campañas con id y nombre",
              "fuentes.gasto_semanal_campana(plataforma, campana_id) -> filas con semana y gasto_eur",
              "fuentes.ventas_semanales_por_canal() -> filas con semana, canal, ventas_eur y cerrada",
              "fuentes.devoluciones_semanales_por_canal() -> filas con semana, canal y devoluciones_eur",
              "fuentes.en_paralelo(peticiones) -> ejecuta varias llamadas a la vez"]
    codigo = programa()
    tabla, fuentes = ejecutar(codigo)
    contexto = len(SISTEMA) + len(_j(defs)) + len(PREGUNTA)
    busca = _j({"herramienta": "buscar", "argumentos": {"consulta": "gasto semanal por campaña, ventas y devoluciones por canal"}})
    turnos = [{"que": "Busca las funciones que necesita", "lee": contexto, "escribe": len(busca)}]
    contexto += len(busca) + len(_j(firmas))
    ejecuta = _j({"herramienta": "ejecutar", "argumentos": {"codigo": codigo}})
    turnos.append({"que": "Escribe el programa y lo manda a ejecutar", "lee": contexto, "escribe": len(ejecuta)})
    contexto += len(ejecuta) + len(_j(tabla))
    turnos.append({"que": "Lee la tabla final y redacta la respuesta", "lee": contexto, "escribe": len(_respuesta(tabla))})
    r = _resumen("Un programa", turnos, 2, len(fuentes.llamadas), len(defs), len(_j(defs)), fuentes.esperas)
    r["quien_suma"] = "El programa, que queda registrado"
    r["filas_leidas"] = len(tabla)
    return r


def comparar() -> dict:
    a, b = una_a_una(), un_programa()
    tabla, _ = ejecutar(programa())
    versiones = []
    for v in (1, 2, 3):
        t, _ = ejecutar(programa(v))
        versiones.append({"v": v, "tabla": t, "primero": t[0]["canal"]})
    return {"pregunta": PREGUNTA, "una_a_una": a, "un_programa": b, "tabla": tabla, "respuesta": _respuesta(tabla),
            "programa": programa(), "versiones": versiones, "supuestos": SUPUESTOS,
            "veces_menos_lectura": round(a["tokens_leidos"] / b["tokens_leidos"], 1),
            "veces_menos_coste": round(a["coste_exacto_eur"] / b["coste_exacto_eur"], 1),
            "herramientas_totales": len(definiciones())}

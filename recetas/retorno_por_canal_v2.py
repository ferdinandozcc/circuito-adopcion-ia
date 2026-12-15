# Receta R1, versión 2. Resta las devoluciones. Corrección aportada por Medios.
gasto = {}
for plataforma in ("buscador", "social", "retail"):
    campanas = fuentes.listar_campanas(plataforma)
    bloques = fuentes.en_paralelo([("gasto_semanal_campana", plataforma, c["id"]) for c in campanas])
    gasto[plataforma] = sum(f["gasto_eur"] for bloque in bloques for f in bloque)

ventas = {}
for f in fuentes.ventas_semanales_por_canal():
    ventas[f["canal"]] = ventas.get(f["canal"], 0) + f["ventas_eur"]
for f in fuentes.devoluciones_semanales_por_canal():
    ventas[f["canal"]] -= f["devoluciones_eur"]

resultado = sorted(
    ({"canal": c, "gasto_eur": round(gasto[c]), "ventas_eur": round(ventas[c]),
      "ventas_por_euro": round(ventas[c] / gasto[c], 2)} for c in gasto),
    key=lambda fila: -fila["ventas_por_euro"])

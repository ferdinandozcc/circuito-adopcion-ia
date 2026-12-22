import json
from pathlib import Path

import pytest

from circuito import calculo, demo

RAIZ = Path(__file__).resolve().parent.parent
G = calculo.cargar()
S = G["supuestos"]


def test_los_datos_del_repositorio_salen_del_generador():
    assert json.loads((RAIZ / "datos" / "grupo.json").read_text(encoding="utf-8")) == demo.generar()


def test_el_embudo_no_sube_de_una_etapa_a_la_siguiente():
    for f in calculo.embudo(G)["equipos"]:
        valores = [f["pct"][k] for k, _ in calculo.ETAPAS]
        assert valores == sorted(valores, reverse=True), f["equipo"]


def _claves(x: object) -> set[str]:
    if isinstance(x, dict):
        return set(x) | set().union(*(_claves(v) for v in x.values())) if x else set()
    if isinstance(x, list):
        return set().union(*(_claves(v) for v in x)) if x else set()
    return set()


# responde: vigilar
def test_no_hay_ninguna_cifra_por_persona():
    """Ningún campo de los datos identifica a alguien. `personas` es un recuento y los nombres de equipo son las únicas etiquetas."""
    texto = (RAIZ / "datos" / "grupo.json").read_text(encoding="utf-8")
    prohibido = ("persona_", "nombre_", "empleado", "usuario", "autor", "email", "correo", "dni", "apellido")
    equipos = {e["nombre"] for e in G["equipos"]}
    for clave in _claves(G) - equipos:
        assert clave != "persona" and not any(p in clave.lower() for p in prohibido), clave
    assert "@" not in texto


@pytest.mark.parametrize(("reduccion", "correcciones", "n", "revisor", "dato", "esperado"), [
    (0.50, 0.05, 12, True, True, "Escalar"),
    (0.50, 0.40, 12, True, True, "Arreglar"),      # ahorra mucho y se corrige demasiado
    (0.10, 0.00, 12, True, True, "Parar"),
    (0.90, 0.00, 9, True, True, "Seguir midiendo"),  # un resultado brillante con pocas mediciones no decide nada
    (0.90, 0.00, 30, False, True, "En espera"),      # sin revisor no se decide, por bueno que sea
    (0.90, 0.00, 30, True, False, "En espera"),
    (0.30, 0.15, 10, True, True, "Escalar"),         # el listón justo cuenta como pasado
])
def test_la_decision_de_un_piloto(reduccion, correcciones, n, revisor, dato, esperado):
    assert calculo.decidir(reduccion, correcciones, n, revisor, dato, S)[0] == esperado


def test_un_piloto_que_ahorra_la_mitad_no_se_escala_si_se_corrige_demasiado():
    p7 = next(f for f in calculo.pilotos(G)["pilotos"] if f["id"] == "P7")
    assert p7["reduccion_pct"] > 50 and p7["decision"] == "Arreglar"


def test_las_horas_de_los_pilotos_que_se_escalan_cuadran():
    p = calculo.pilotos(G)
    suma = sum(f["horas_mes"] for f in p["pilotos"] if f["decision"] == "Escalar")
    assert p["horas_mes_escalar"] == pytest.approx(suma, abs=0.05)


def test_las_horas_en_otros_equipos_no_cuentan_al_equipo_que_mantiene_la_receta():
    r = calculo.recetas(G)
    for f in r["recetas"]:
        assert f["dueno"] not in f["reutilizan"]
        assert f["horas_fuera_mes"] <= f["horas_mes"]
    assert sum(a["horas_recibidas"] for a in r["aportacion"]) == pytest.approx(r["horas_fuera_mes"], abs=0.3)


def test_una_correccion_cuenta_para_el_equipo_que_la_aporto():
    aporta = {a["equipo"]: a for a in calculo.recetas(G)["aportacion"]}
    assert aporta["Medios"]["correcciones"] == 1 and aporta["Cuentas"]["correcciones"] == 1
    assert aporta["Datos y medición"]["correcciones"] == 0  # la primera versión no es una corrección


# responde: tocar
def test_un_dato_personal_de_cliente_nunca_corre_en_el_portal_del_grupo():
    for f in calculo.donde(G)["casos"]:
        if f["dato"] == "cliente_personal":
            assert f["entorno"] == "Entorno del cliente"


def test_los_casos_bloqueados_se_abren_cuando_existe_el_entorno_del_cliente():
    g = json.loads(json.dumps(G))
    antes = calculo.donde(g)
    g["supuestos"]["entorno_cliente_disponible"] = True
    despues = calculo.donde(g)
    assert antes["bloqueados"] == 4 and despues["bloqueados"] == 0
    assert despues["horas_abiertas_mes"] == antes["horas_abiertas_mes"] + antes["horas_bloqueadas_mes"]


def test_la_regla_de_las_tres_veces():
    rutas = {p["tarea"]: p["ruta"] for p in calculo.propuestas(G)}
    assert rutas["Informe anual para un cliente"] == "No ahora"
    assert rutas["Acta de la reunión interna de planificación"] == "Reutilizar"
    assert rutas["Comprobar nomenclatura de campañas"] == "Piloto"


def test_cada_barrera_tiene_su_accion():
    assert set(G["barreras"]) == set(calculo.ACCIONES)


@pytest.mark.parametrize(("valor", "texto"), [(4713, "4.713"), (45.5, "45,5"), (91.0, "91"), (0.01, "0,01"), (279098, "279.098")])
def test_los_numeros_se_escriben_a_la_espanola(valor, texto):
    assert calculo.es(valor) == texto

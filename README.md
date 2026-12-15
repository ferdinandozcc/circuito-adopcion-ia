![Recorrido por el panel en siete pasos](docs/cabecera.gif)

# Circuito de adopción de IA

**[Abrir la demo en vivo](https://ferdinandozcc.github.io/circuito-adopcion-ia/)**

Una empresa puede formar a casi toda su plantilla, dar acceso a todos y tener a menos de la mitad usando la IA cada semana. Este repositorio trata de lo que pasa después de la formación. Mide si cada equipo usa la IA en su propio trabajo, si le compensa y si lo que aprende llega a otros equipos.

Todo corre sobre el Grupo Meridiana, un grupo de agencias ficticio con seis equipos y 211 personas. Los datos están generados para esta demostración. El método, las reglas y las pruebas son reales.

## Si tienes cinco minutos

Abre la demo y pulsa los siete pasos de **Empieza aquí**, en orden.

| Paso | Qué vas a ver | Qué demuestra |
|---|---|---|
| 1. Dónde se cae la adopción | El 91% está formado y el 45,5% la usa cada semana | El problema ya no es el acceso ni la formación |
| 2. Por qué no se usa | La barrera principal de cada equipo y la acción que le toca | La resistencia al cambio tiene motivos distintos y no se trata igual en todos |
| 3. Un piloto con su listón | Ocho pilotos, cada uno con su decisión calculada | Un piloto que ahorra la mitad del tiempo puede no escalarse |
| 4. Una a una frente a un programa | El mismo análisis de medición en 24 turnos o en 3 | Cómo se usa el agente cambia el coste más que el modelo que se elige |
| 5. Qué casos esperan al dato | 161 horas al mes paradas por dónde está el dato | Hay valor que solo aparece si el agente corre junto al dato |
| 6. Qué se reutiliza y quién aporta | Cinco recetas y las horas que ahorran fuera del equipo que las creó | El valor crece cuando un equipo usa lo que hizo otro |
| 7. La página para el comité | Nueve puntos con las decisiones de hoy | Cada cifra está calculada y una comprobación lo verifica |

## El circuito

1. **Un equipo trae una tarea propia.** La regla es que la haga más de tres veces al mes y que no exista ya una receta parecida.
2. **Se mide dos semanas.** El listón se acuerda antes de empezar. Pide un 30% menos de tiempo, como mucho un 15% de resultados corregidos, diez mediciones y una persona que revise.
3. **El código decide.** Escalar, arreglar, parar, seguir midiendo o esperar a un control. Nadie teclea la decisión.
4. **Lo que pasa el listón se publica como receta.** Tiene un equipo que la mantiene y un registro de versiones.
5. **Se cuenta quién la reutiliza.** El reconocimiento va al equipo que aporta, nunca a una persona.

## Tres principios

| Principio | Qué significa | Dónde está |
|---|---|---|
| Mide antes de escalar | El coste y el tiempo de cada análisis se miden en el piloto, antes de llevarlo a más equipos | `circuito/medicion.py` |
| El agente va a los datos | El dato que toca un caso decide dónde puede correr. Si el dato no puede moverse, el agente corre donde está | `circuito/calculo.py`, función `donde` |
| Lo que se revisa, mejora | El programa que escribe el agente queda registrado. Una persona lo corrige y la corrección es la versión siguiente | `recetas/` |

La receta de ejemplo tiene tres versiones que se pueden ejecutar. La primera sumaba ventas brutas y ponía retail media en cabeza. El equipo de Medios pidió restar las devoluciones y el primer canal pasó a ser el buscador. Una prueba lo comprueba.

## La comparación, sin trampa

`circuito/medicion.py` hace el mismo análisis de dos maneras, con las mismas 44 herramientas y las mismas filas.

- **Una a una.** El modelo recibe todas las herramientas, llama a una por turno y vuelve a leer todo lo anterior en cada turno.
- **Un programa.** El modelo recibe dos herramientas, busca lo que necesita, escribe un programa y lee solo la tabla final.

| | Una a una | Un programa |
|---|---|---|
| Turnos del modelo | 24 | 3 |
| Herramientas que carga | 44 | 2 |
| Texto que lee, en tokens estimados | 279.098 | 1.307 |
| Filas que pasan por el modelo | 330 | 3 |
| Quién hace la suma | El modelo | El programa |

**Lo que hay que saber antes de creerse la tabla**

- Aquí no se llama a ningún modelo. Se mide el texto que un modelo tendría que leer y escribir en cada modo.
- Los tokens se estiman a cuatro caracteres por token. Es una aproximación.
- Los precios y los tiempos son supuestos declarados en `SUPUESTOS`, en el mismo fichero.
- La diferencia se debe sobre todo a que el modo una a una relee el contexto en cada turno. Con caché de contexto el coste se acerca. Los turnos y el tiempo no.
- El programa de ejemplo está escrito a mano y hace de lo que escribiría el agente.
- La tabla de resultado es una suma por canal. No es un modelo de medición.

## De dónde salen las ideas

Nada de esto es invención propia. Cada pieza adapta algo que una empresa ha contado en público.

| Idea en este repositorio | Quién la aplica | Lo que han publicado |
|---|---|---|
| La regla de las tres veces, un dueño por receta y que cualquiera pueda proponer una | Brainlabs | Unas 400 recetas escritas por empleados en cuatro semanas y un 91% de adopción en Norteamérica. [Caso de Brainlabs](https://claude.com/customers/brainlabs) |
| Que los responsables la usen primero y un panel que sigue el avance | Horizon Media | El 85% de la plantilla certificada en siete meses, con su presidente sacando la certificación en público. [Caso de Horizon Media](https://casestudies.sectionai.com/case-studies/horizonmedia) |
| Que quien crea las recetas sea la gente del negocio | Horizon Media | Más del 80% de sus agentes los crearon empleados sin perfil técnico. [Caso en Google Cloud](https://cloud.google.com/customers/horizon-media) |
| Una biblioteca común de lo que funciona | WPP | Sus equipos han creado miles de agentes a medida con herramientas sin código. [Nota de WPP](https://www.wpp.com/en/news/2026/01/wpp-launches-agent-hub-on-wpp-open-providing-clients-with-access-to-advanced-agentic-ai) |
| Las horas ahorradas como medida principal | Tinuiti | Un 87% menos de ejecución manual y más de 200 horas a la semana. [Nota de Tinuiti y Gigi](https://www.morningstar.com/news/business-wire/20261118252245/gigi-and-tinuiti-connect-proprietary-agency-intelligence-to-ai-powered-media-execution) |
| Que el agente escriba un programa en vez de llamar a las herramientas una a una | Cloudflare | Más de 2.500 funciones de su plataforma con dos herramientas y unos mil tokens, frente a 1,17 millones. [Code Mode](https://blog.cloudflare.com/code-mode-mcp/) |
| Que el agente corra donde está el dato | Cloudflare | Su plataforma en la infraestructura del cliente, para algunas organizaciones que no pueden mover sus datos. [Cloudflare Everywhere](https://cloudflare.net/news/news-details/2026/Cloudflare-Announces-Cloudflare-Everywhere-Bringing-Its-Platform-to-Customers-Own-Data-Centers-and-Private-Clouds/default.aspx) |

Las cifras son las que cada empresa ha publicado sobre sí misma. No las he verificado por mi cuenta.

## Cómo se ejecuta

```bash
python -m circuito.demo        # vuelve a generar los datos ficticios, siempre iguales
python build.py                # monta docs/index.html y docs/hechos.json
python -m pytest -q            # 35 pruebas
ruff check .
python tools/cabecera.py       # rehace la animación de arriba, necesita playwright y Pillow
```

El paquete `circuito` usa solo la biblioteca estándar de Python.

## Qué hay en cada sitio

| Ruta | Qué hace |
|---|---|
| `circuito/demo.py` | Genera `datos/grupo.json` con una semilla fija |
| `circuito/calculo.py` | Embudo, barreras, decisión de cada piloto, recetas, dónde corre cada caso y la regla de las tres veces |
| `circuito/medicion.py` | Las fuentes ficticias, la ejecución aislada del programa y la comparación de los dos modos |
| `circuito/comite.py` | La página del comité y la comprobación de que cada cifra está en los hechos |
| `circuito/panel.py` | La página, con su guía de siete pasos |
| `recetas/` | Las tres versiones del programa de la receta de ejemplo |
| `tests/` | Las pruebas, con nombres que dicen lo que protegen |

## Reglas que el código hace cumplir

- **Los números los calcula el código.** La página del comité falla si cita una cifra que no está en los hechos.
- **Ninguna cifra por persona.** Todo se mide por equipo y una prueba lo vigila.
- **El listón no se toca después.** La decisión de un piloto sale de una función con siete casos de prueba.
- **Un dato personal de cliente no corre en el portal del grupo.** Otra prueba.
- **El programa solo ve las fuentes.** No puede importar módulos ni abrir ficheros.

## Supuestos

- El coste de una hora de trabajo es de 38 euros. Se cambia en `datos/grupo.json`.
- Los precios por token y los tiempos por turno están en `circuito/medicion.py`.
- Uso repetido significa haber usado la herramienta al menos tres de las últimas cuatro semanas.
- En el grupo ficticio todavía no existe un entorno donde un agente corra junto al dato del cliente.

## Límites

- Los datos son inventados. En una empresa real el embudo saldría de los registros de uso de su portal y la encuesta de sus equipos.
- No se conecta a ninguna plataforma publicitaria ni a ningún portal de IA.
- No hay modelo en ninguna parte. La comparación mide texto, no calidad de respuesta.
- La encuesta de barreras admite una sola respuesta por persona. Una real pediría ordenar varias.
- El ahorro de tiempo de un piloto no se contrasta con un grupo que no lo usa. Con pocas mediciones puede ser ruido, y por eso hay un mínimo.

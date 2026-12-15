![Recorrido por el panel en diez pasos](docs/cabecera.gif)

# Circuito de adopción de IA

**[Abrir la demo en vivo](https://ferdinandozcc.github.io/circuito-adopcion-ia/)**

Una empresa puede formar a casi toda su plantilla, dar acceso a todos y tener a menos de la mitad usando la IA cada semana. Este repositorio trata de lo que pasa después de la formación.

Tiene dos entradas, porque la adopción tiene dos lados.

| | Para tu equipo | Para quien dirige el programa |
|---|---|---|
| La pregunta | En qué trabajo mío me sirve y cómo lo pido | Dónde está la adopción y qué se escala |
| Lo que ve | Su recorrido, sus casos de más valor, las recetas que puede combinar | El embudo por equipo, los pilotos, lo que piden los equipos y lo que se comparte |
| Lo que deja | Una búsqueda que dice qué trabajo le importa | Una decisión calculada y una página para el comité |

Todo corre sobre el Grupo Meridiana, un grupo de agencias ficticio con seis equipos y 211 personas. Los datos están generados para esta demostración. El método, las reglas y las pruebas son reales.

## Automatizar y aumentar no son lo mismo

Casi todo lo que se publica sobre adopción de IA cuenta horas ahorradas. Eso mide bien el trabajo que se repite y mal el trabajo que termina en un juicio. En este repositorio los dos tipos se distinguen en cada pantalla, con su color, su signo y su nombre.

| | ↻ Lo hace por ti | ↗ Lo haces mejor |
|---|---|---|
| Qué es | Automatizar. El trabajo sale hecho y la persona lo revisa | Aumentar. El trabajo lo hace la persona y sale mejor |
| Para qué trabajo | El que se repite y termina en un documento | El que termina en una recomendación, una decisión o una idea |
| Ejemplo | El informe semanal de retorno por canal | Cuestionar una recomendación antes de presentarla |
| Cómo se mide | Tiempo ahorrado y veces que se corrige | Comparación a ciegas y vueltas de revisión. Nunca horas |
| Qué pide el listón | Un 30% menos de tiempo, como mucho un 15% corregido, diez mediciones | Diez comparaciones, que la preferencia no sea azar, que no vuelva más veces y que no cueste más de un 25% de tiempo añadido |

### Cómo se mide que un trabajo sale mejor

Una valoración a ojo no sirve, porque quien valora sabe qué versión usó la receta. Aquí se hace de otra manera.

1. Los criterios se escriben antes de empezar.
2. Una persona de otro equipo recibe dos versiones del mismo trabajo, una hecha con la receta y otra sin ella. No sabe cuál es cuál.
3. Elige la mejor según los criterios. Se cuentan las veces que elige la versión con receta.
4. El código calcula la probabilidad de ver ese resultado si eligiera a cara o cruz. Si pasa del 10%, la preferencia todavía puede ser azar.
5. Aparte se cuentan las vueltas de revisión con el cliente, que no dependen de la opinión de nadie, y las veces que el trabajo cambió después de usar la receta.

En los datos de la demo hay siete pilotos de este tipo. Cuatro se escalan, uno se arregla porque mejora el trabajo y cuesta demasiado tiempo, uno sigue midiendo y uno se para tras 21 comparaciones sin distinguirse. En los que se escalan se prefirió la versión con receta en 47 de 56 comparaciones.

**Lo que esta medida no resuelve.** Quien compara sigue siendo una persona con su criterio. La comparación a ciegas quita el sesgo de saber cuál es cuál, no el de sus gustos. Las vueltas de revisión dependen también del cliente. Y diez comparaciones son pocas. La medida sirve para decidir si se escala una receta, no para ponerle precio.

## Si tienes cinco minutos

Abre la demo y pulsa los diez pasos de **Empieza aquí**, en orden.

| Paso | Qué vas a ver | Qué demuestra |
|---|---|---|
| 1. Un equipo como cliente | Qué hace, qué le importa, qué le frena y dónde se cae su recorrido | Cada equipo es un cliente distinto del programa |
| 2. Descubre un caso | Tres preguntas, o una frase con tus palabras | El equipo encuentra su caso sin que nadie se lo asigne |
| 3. Tres recetas combinadas | Una receta que automatiza prepara el material para dos que aumentan | Las recetas se encadenan por lo que reciben y entregan |
| 4. La guía y la carpeta | Ocho verbos y doce recetas, cada una en su carpeta | Pedir bien es elegir un verbo, no escribir un texto largo |
| 5. Dónde se cae la adopción | El 91% está formado y el 45,5% la usa cada semana | El problema ya no es el acceso ni la formación |
| 6. Los dos listones | Siete pilotos que aumentan y ocho que automatizan | Un piloto puede escalarse aunque tarde más, si el trabajo sale mejor |
| 7. Lo que piden los equipos | 230 búsquedas, el 63% para hacer mejor un trabajo | La demanda sale del uso, sin encuestas |
| 8. Una a una frente a un programa | El mismo análisis en 24 turnos o en 3 | Cómo se usa el agente cambia el coste más que el modelo |
| 9. Lo que cruza de un equipo a otro | El 49,1% de los usos ocurre fuera del equipo que mantiene la receta | El valor crece cuando un equipo usa lo que hizo otro |
| 10. La página para el comité | Once puntos con las decisiones de hoy | Cada cifra está calculada y una comprobación lo verifica |

## El circuito

1. **Un equipo descubre su caso.** Elige un trabajo suyo y dice qué le ayudaría. Si hay recetas, las usa hoy. Si no, la búsqueda llega al programa.
2. **Lo que se busca mucho y no existe entra como piloto.** La regla es que se haga más de tres veces al mes y que no haya una receta parecida.
3. **Se mide con el listón puesto antes.** Un listón para lo que automatiza y otro para lo que aumenta.
4. **El código decide.** Escalar, arreglar, parar, seguir midiendo o esperar a un control. Nadie teclea la decisión.
5. **Lo que pasa el listón se publica como receta.** Tiene un equipo que la mantiene y un registro de versiones.
6. **Otros equipos la usan y la corrigen.** El reconocimiento va al equipo que aporta, nunca a una persona.

El circuito es permeable en los dos sentidos. Lo que un equipo busca sube al programa sin formularios, y lo que un equipo publica o corrige llega a los demás.

## Descubrir un caso

Las recetas viven en `recetas/`, una carpeta por receta con un `RECETA.md` que cualquiera puede leer. En otras empresas se llaman skills. La cabecera dice a qué verbos responde, qué recibe y qué entrega.

```
recetas/
  medicion/retorno-por-canal/RECETA.md      recibe los datos de la campaña, entrega un resultado
  medios/escenarios-de-presupuesto/RECETA.md recibe un resultado, entrega una propuesta
  estrategia/abogado-del-diablo/RECETA.md    recibe una propuesta, entrega las objeciones
```

La guía de `guia/verbos.json` tiene ocho verbos. Prepara, comprueba, cuestiona, compara, explora, anticipa, interpreta y explica. El verbo elige la receta. Si a esa receta le falta algo que la persona no tiene, otra receta lo prepara antes. Así, quien quiere que le cuestionen el reparto de presupuesto y solo tiene los datos de la campaña recibe una cadena de tres recetas, mantenidas por tres equipos.

La respuesta trae la frase para pegar en el portal, lo que sigue en manos de la persona, cómo se medirá, dónde puede correr según el dato y el siguiente paso.

**Lo que hay que saber.** La página no llama a ningún modelo. Entender lo que alguien escribe es aquí una coincidencia de palabras, y por eso la página enseña lo que ha entendido antes de contestar. En un portal real ese paso lo haría el modelo. La cadena de recetas sí es una regla, y está probada.

## Tres principios

| Principio | Qué significa | Dónde está |
|---|---|---|
| Mide antes de escalar | El coste y el tiempo de cada análisis se miden en el piloto, antes de llevarlo a más equipos | `circuito/medicion.py` |
| El agente va a los datos | El dato que toca un caso decide dónde puede correr. Si el dato no puede moverse, el agente corre donde está | `circuito/calculo.py`, función `entorno` |
| Lo que se revisa, mejora | El programa que escribe el agente queda registrado. Una persona lo corrige y la corrección es la versión siguiente | `recetas/medicion/retorno-por-canal/` |

La receta de retorno por canal tiene tres versiones que se pueden ejecutar. La primera sumaba ventas brutas y ponía retail media en cabeza. El equipo de Medios pidió restar las devoluciones y el primer canal pasó a ser el buscador. Una prueba lo comprueba.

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
| Las horas ahorradas como medida principal | Tinuiti | Un 87% menos de ejecución manual y más de 200 horas a la semana. [Reseña del anuncio de Tinuiti y Gigi](https://briefglance.com/articles/tinuiti-and-gigi-bridge-ai-agents-to-defend-agency-turf-against-big-tech) |
| Que el agente escriba un programa en vez de llamar a las herramientas una a una | Cloudflare | Más de 2.500 funciones de su plataforma con dos herramientas y unos mil tokens, frente a 1,17 millones. [Code Mode](https://blog.cloudflare.com/code-mode-mcp/) |
| Que el agente corra donde está el dato | Cloudflare | Su plataforma en la infraestructura del cliente, para algunas organizaciones que no pueden mover sus datos. [Cloudflare Everywhere](https://cloudflare.net/news/news-details/2026/Cloudflare-Announces-Cloudflare-Everywhere-Bringing-Its-Platform-to-Customers-Own-Data-Centers-and-Private-Clouds/default.aspx) |

Las cifras son las que cada empresa ha publicado sobre sí misma. No las he verificado por mi cuenta.

## Cómo se ejecuta

```bash
python -m circuito.demo        # vuelve a generar los datos ficticios, siempre iguales
python build.py                # monta docs/index.html y docs/hechos.json
python -m pytest -q            # 76 pruebas
ruff check .
python tools/cabecera.py       # rehace la animación de arriba, necesita playwright y Pillow
```

El paquete `circuito` usa solo la biblioteca estándar de Python.

## Qué hay en cada sitio

| Ruta | Qué hace |
|---|---|
| `circuito/demo.py` | Genera `datos/grupo.json` con una semilla fija |
| `circuito/calculo.py` | Embudo, barreras, los dos listones, recetas compartidas, dónde corre cada caso y la regla de las tres veces |
| `circuito/descubrir.py` | Lee la carpeta de recetas y la guía, encadena recetas, arma la frase y suma lo que piden los equipos |
| `circuito/medicion.py` | Las fuentes ficticias, la ejecución aislada del programa y la comparación de los dos modos |
| `circuito/comite.py` | La página del comité y la comprobación de que cada cifra está en los hechos |
| `circuito/equipo.py` | La parte de la página que mira cada equipo |
| `circuito/panel.py` | La parte de quien dirige el programa y el montaje de la página |
| `recetas/` | Doce recetas, una carpeta cada una |
| `guia/verbos.json` | Los ocho verbos y las palabras que los activan |
| `tests/` | Las pruebas, con nombres que dicen lo que protegen |

## Reglas que el código hace cumplir

- **Los números los calcula el código.** La página del comité falla si cita una cifra que no está en los hechos.
- **Ninguna cifra por persona.** Todo se mide por equipo, las búsquedas no guardan quién buscó y dos pruebas lo vigilan.
- **El listón no se toca después.** La decisión de cada piloto sale de una función con sus casos de prueba, una por tipo.
- **Una receta que aumenta no suma horas.** Otra prueba.
- **En una cadena, cada receta tiene lo que necesita antes de empezar.** Otra prueba.
- **Un dato personal de cliente no corre en el portal del grupo,** aunque haya receta.
- **El programa solo ve las fuentes.** No puede importar módulos ni abrir ficheros.

## Supuestos

- El coste de una hora de trabajo es de 38 euros. Se cambia en `datos/grupo.json`.
- Los precios por token y los tiempos por turno están en `circuito/medicion.py`.
- Uso repetido significa haber usado la herramienta al menos tres de las últimas cuatro semanas.
- En el grupo ficticio todavía no existe un entorno donde un agente corra junto al dato del cliente.
- Los umbrales del listón de aumento están en `datos/grupo.json`. Diez comparaciones, un 10% de probabilidad de azar como mucho, veinte comparaciones como tope y un 25% de tiempo añadido.

## Límites

- Los datos son inventados. En una empresa real el embudo saldría de los registros de uso de su portal y la encuesta de sus equipos.
- No se conecta a ninguna plataforma publicitaria ni a ningún portal de IA.
- No hay modelo en ninguna parte. La comparación mide texto, no calidad de respuesta.
- La encuesta de barreras admite una sola respuesta por persona. Una real pediría ordenar varias.
- Los trabajos de cada equipo son verosímiles, no reales. En una empresa de verdad saldrían de una semana sentado con cada equipo.
- Descubrir un caso solo conoce los trabajos y las palabras que tiene escritos. Lo que no se parece a nada se registra y no se contesta.
- El ahorro de tiempo de un piloto no se contrasta con un grupo que no lo usa. Con pocas mediciones puede ser ruido, y por eso hay un mínimo.

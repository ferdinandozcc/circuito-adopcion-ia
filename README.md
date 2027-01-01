# Circuito de adopción de IA

[English version](README.en.md)

<a href="https://ferdinandozcc.github.io/circuito-adopcion-ia/"><img src="docs/cabecera.gif" alt="Recorrido corto por la demo" width="100%"></a>

Conseguir que la gente use la IA es importante y no es suficiente. Este repositorio trata de lo que pasa después de la formación, cuando hay que convertir ese uso en otra forma de trabajar y en valor que se pueda medir.

**[▶ Abrir la demo en vivo](https://ferdinandozcc.github.io/circuito-adopcion-ia/)** · sin instalar nada · no llama a ningún modelo

<picture><source media="(prefers-color-scheme:dark)" srcset="leeme/scorecard-dark.svg"><img src="leeme/scorecard-light.svg" alt="211 personas en 6 equipos, un grupo de agencias ficticio. 45,5% usa la IA cada semana, con el 91% de la plantilla ya formada. 17 pilotos, con el listón puesto antes, 7 se escalan, y lo decide el código. 9 recetas publicadas, el 48,8% del uso viene de otro equipo." width="100%"></picture>

Una empresa puede formar a casi toda su plantilla, dar acceso a todos y tener a menos de la mitad usando la IA cada semana. La demo tiene dos entradas, una para cada equipo y otra para quien dirige el programa, porque la adopción tiene dos lados.

## Cómo funciona

<picture><source media="(prefers-color-scheme:dark)" srcset="leeme/flow-dark.svg"><img src="leeme/flow-light.svg" alt="El circuito. Un equipo descubre su caso (elige un trabajo suyo y dice qué le ayudaría), Entra como piloto (si se busca mucho y todavía no existe), Se mide (con el listón puesto antes de empezar), El código decide (escalar, arreglar, parar o seguir midiendo), Se publica la receta (otros equipos la usan y la corrigen)." width="100%"></picture>

El circuito es permeable en los dos sentidos. Lo que un equipo busca sube al programa sin formularios, y lo que un equipo publica o corrige llega a los demás.

## Cómo se lleva a tu empresa

<picture><source media="(prefers-color-scheme:dark)" srcset="leeme/adapt-dark.svg"><img src="leeme/adapt-light.svg" alt="Tus equipos. Aquí son seis equipos ficticios. Cambia el generador por tus equipos y por el trabajo que hacen de verdad. Tu listón. Lo fijas antes de empezar, uno para lo que automatiza y otro para lo que aumenta. No se mueve para que un piloto pase. Tus recetas. Cada receta tiene un equipo que la mantiene y un registro de versiones. El reconocimiento va al equipo, nunca a una persona. Tu comité. Una página que solo cita cifras calculadas, todas por equipo. Si cita una cifra que no está en los hechos, falla." width="100%"></picture>

Este repositorio no tiene licencia, así que se usa con permiso. Si quieres llevarlo a tu empresa, abre una incidencia en el repositorio y lo hablamos.

<picture><source media="(prefers-color-scheme:dark)" srcset="leeme/strip-dark.svg"><img src="leeme/strip-light.svg" alt="Tres preguntas respondidas con tests. Qué puede tocar, quién lo vigila y cómo se para. Cada respuesta es el nombre de un test del repositorio." width="100%"></picture>

## Pruébalo

```bash
python -m circuito.demo        # vuelve a generar los datos ficticios, siempre iguales
python build.py                # monta las tres páginas de docs/, asistente.md y hechos.json
python -m pytest -q
```

Todo corre sobre el Grupo Meridiana, un grupo de agencias ficticio con seis equipos y 211 personas. Los datos están generados para esta demostración. El método, las reglas y las pruebas son reales.

## Qué demuestra y qué no

Demuestra un método y que sus reglas se cumplen. El listón se fija antes de empezar, el código decide cada piloto, ninguna cifra es de una persona y la página del comité solo cita cifras calculadas. Cada regla tiene una prueba con su nombre.

No demuestra resultados. El grupo y sus cifras son inventados, así que nada de aquí dice cuánto ahorra o cuánto mejora la IA en una empresa.

Tampoco demuestra que un modelo respete estas reglas. Las pruebas vigilan un guion que reconoce palabras. Un modelo en su lugar tendría que pasar una medida propia, con un listón escrito antes de la primera corrida, y esa medida no está en este repositorio.

## El detalle

<details><summary><b>Las dos entradas de la demo</b></summary>

| | Para tu equipo | Para quien dirige el programa |
|---|---|---|
| La pregunta | En qué trabajo mío me sirve y cómo lo pido | Dónde está la adopción y qué se escala |
| Lo que ve | Un asistente que hace la primera conversación, su recorrido, sus casos de más valor y las recetas que puede combinar | El embudo por equipo, los pilotos, lo que piden los equipos y lo que se comparte |
| Lo que deja | Una ficha que dice qué trabajo le importa, y que llega a la otra página | Una decisión calculada y una página para el comité |

</details>

<details><summary><b>Si tienes cinco minutos</b></summary>

Abre la demo. Lo primero que ves es el asistente, con una caja para escribir tu trabajo o tu queja. Debajo está el recorrido, dieciséis paradas en orden. Cada una abre la página que toca y señala dónde mirar, y las ocho primeras son estas.

| Paso | Qué vas a ver | Qué demuestra |
|---|---|---|
| 1. El asistente | Una conversación que acaba en una receta, una frase para pedirla y una ficha para el programa | La primera conversación no necesita la agenda de una persona experta |
| 2. El taller del equipo | Una herramienta que funciona con lo que escribas. Añade un trabajo y mira cómo cambian el orden y la hoja de ruta | Los equipos descubren su caso y salen con un plan propio |
| 3. Tres recetas combinadas | Una receta que automatiza prepara el material para dos que aumentan, y tres comprobaciones antes de usarla | Las recetas se encadenan por lo que reciben y entregan |
| 4. Tu ficha llega al programa | La ficha que enviaste en el paso 1, en la cola de lo que piden los equipos | El conocimiento va de los equipos al programa, y no solo al revés |
| 5. Los dos listones | Nueve pilotos que aumentan y ocho que automatizan | Un piloto puede escalarse aunque tarde más, si el trabajo sale mejor |
| 6. Un proceso entero, antes y después | Tres tiras de días, una por versión, con las esperas en gris | La diferencia entre asistir una tarea y rediseñar un proceso se ve en diez segundos |
| 7. Los primeros 90 días | Cinco hipótesis, un árbol de decisión por equipo y lo que se espera en cada tramo | Cómo se arranca sin autoridad sobre los equipos |
| 8. La página para el comité | Doce puntos, el puente con el programa global, los riesgos y lo que queda por decidir | Cada cifra está calculada y una comprobación lo verifica |

El recorrido completo añade un equipo visto como cliente, la búsqueda con tus palabras, la agenda que libera el asistente, la guía de verbos y la carpeta, dónde se cae la adopción, lo que piden los equipos, la comparación de una a una frente a un programa y lo que cruza de un equipo a otro.

</details>

<details><summary><b>Cómo se ejecuta</b></summary>

```bash
python -m circuito.demo        # vuelve a generar los datos ficticios, siempre iguales
python build.py                # monta las tres páginas de docs/, asistente.md y hechos.json
python -m pytest -q
ruff check .
python tools/cabecera.py       # rehace la animación de arriba, necesita playwright y Pillow
```

Las pruebas del taller y del asistente necesitan Node para ejecutar las reglas de la página. Sin Node se saltan.

Las páginas usan la tipografía Schibsted Grotesk, que `build.py` incrusta en cada una para que se vean igual sin conexión. Su licencia SIL Open Font License está en `circuito/fuentes/`. La paleta y la guía de pasos son las mismas que en el resto de mis demos, y lo que se automatiza y lo que se hace mejor conservan cada uno su color.

El paquete `circuito` usa solo la biblioteca estándar de Python.\n\nLas imágenes de este archivo las dibuja `tools/readme_art.py` con las cifras de `docs/hechos.json`, y CI comprueba que están al día.

</details>

<details><summary><b>Qué hay en cada sitio</b></summary>

| Ruta | Qué hace |
|---|---|
| `circuito/demo.py` | Genera `datos/grupo.json` con una semilla fija |
| `circuito/calculo.py` | Embudo, barreras, los dos listones, recetas compartidas, dónde corre cada caso y la regla de las tres veces |
| `circuito/arranque.py` | Las hipótesis, el árbol de decisión por equipo y la activación y retención |
| `circuito/taller.py` y `taller.js` | El taller del equipo. Las mismas reglas en los dos sitios, con pruebas que comprueban que coinciden |
| `circuito/asistente.py` y `asistente.js` | El asistente. Python prepara el catálogo, las cifras del triaje y las instrucciones para un portal. La conversación corre en la página y las pruebas la ejecutan entera |
| `circuito/procesos.py` | Los procesos enteros, sus medidas, la regla que protege las decisiones y cuándo se pilota y se escala cada uno |
| `circuito/descubrir.py` | Lee la carpeta de recetas y la guía, encadena recetas, arma la frase y suma lo que piden los equipos |
| `circuito/medicion.py` | Las fuentes ficticias, la ejecución aislada del programa y la comparación de los dos modos |
| `circuito/comite.py` | La página del comité y la comprobación de que cada cifra está en los hechos |
| `circuito/equipo.py` | La parte de la página que mira cada equipo |
| `circuito/panel.py` | La parte de quien dirige el programa, la portada y el montaje de las tres páginas |
| `recetas/` | Quince recetas, una carpeta cada una |
| `guia/verbos.json` | Los nueve verbos y las palabras que los activan |
| `guia/quejas.json` | Nueve quejas con sus palabras, y a qué dolor lleva cada una |
| `tests/` | Las pruebas, con nombres que dicen lo que protegen |

</details>

<details><summary><b>Reglas que el código hace cumplir</b></summary>

- **Los números los calcula el código.** La página del comité falla si cita una cifra que no está en los hechos. La comprobación detecta cifras sin respaldo. No detecta una cifra buena puesta en la frase equivocada.
- **Ninguna cifra por persona.** Todo se mide por equipo, las búsquedas no guardan quién buscó y dos pruebas lo vigilan.
- **El listón no se toca después.** La decisión de cada piloto sale de una función con sus casos de prueba, una por tipo.
- **Una receta que aumenta no suma horas ni lleva euros.** Dos pruebas.
- **Lo que calcula la página coincide con lo que calcula el código.** Las pruebas ejecutan las reglas del taller con Node y las comparan caso por caso.
- **El asistente no se inventa una receta.** Si no reconoce el trabajo dos veces, lo dice y ofrece una persona. Una prueba ejecuta esa conversación.
- **La respuesta del asistente es la que calcula el código.** Una prueba recorre todos los trabajos conocidos y compara la cadena, la frase y el siguiente paso.
- **La ficha que llega al programa no lleva a ninguna persona.** Lleva el equipo, y lo que se lee del navegador se limpia antes de enseñarlo. El asistente pide no escribir nombres de clientes y quita lo que parece un nombre propio. No los detecta todos.
- **Dos palabras corrientes no bastan para dar un trabajo por bueno.** Diez frases de prueba tienen que acabar en una pregunta y no en una respuesta.
- **Con datos personales el asistente para sin más preguntas.** Otra prueba.
- **Unos trabajos elegidos a mano no deciden un piloto,** por buenos que salgan.
- **Un rediseño no quita una decisión que hoy toma una persona.** Si lo hace, no se puede pilotar.
- **Un proceso más rápido y peor no se escala.** Otra prueba.
- **Una cadena corre con el dato más delicado que toca.** Otra prueba.
- **En una cadena, cada receta tiene lo que necesita antes de empezar.** Otra prueba.
- **Un dato personal de cliente no corre en el portal del grupo,** aunque haya receta.
- **Un agente que programa aquí sigue las mismas reglas.** Están en [CLAUDE.md](CLAUDE.md), cada una con la prueba que la hace cumplir, y un guarda le impide editar a mano los datos del grupo y las páginas publicadas. Es un cinturón de seguridad. Lo que para un mal cambio es CI y la revisión.
- **El programa de la receta corre sin `import` y sin `open`.** Eso impide los descuidos, no los ataques. Un programa escrito por un agente tendría que correr en un contenedor o en un entorno aislado.

</details>

<details><summary><b>Límites</b></summary>

- Los datos son inventados. En una empresa real el embudo saldría de los registros de uso de su portal y la encuesta de sus equipos.
- No se conecta a ninguna plataforma publicitaria ni a ningún portal de IA.
- El asistente de la demo reconoce palabras y no entiende frases. Con un modelo detrás entendería más, y también habría que probar que respeta las reglas, cosa que aquí garantiza el guion.
- Las fichas del asistente viven en el navegador de quien prueba la demo. En un programa real irían a un registro del portal.
- No hay modelo en ninguna parte. La comparación mide texto, no calidad de respuesta.
- La encuesta de barreras admite una sola respuesta por persona. Una real pediría ordenar varias.
- Las cifras de los pilotos están puestas para que se vean todos los casos, incluidos los que salen mal. No son resultados de nadie.
- Los trabajos de cada equipo son verosímiles, no reales. En una empresa de verdad saldrían de una semana sentado con cada equipo.
- Descubrir un caso solo conoce los trabajos y las palabras que tiene escritos. Lo que no se parece a nada se registra y no se contesta.
- El ahorro de tiempo de un piloto no se contrasta con un grupo que no lo usa. Con pocas mediciones puede ser ruido, y por eso hay un mínimo.

</details>

El método entero está en [DETALLE.md](DETALLE.md). Explica por qué automatizar y aumentar se miden aparte, cómo trabajan el asistente y el taller, los primeros 90 días y cómo se pasa de asistir tareas a rediseñar procesos.

## Dónde encaja

Es una pieza de una misma manera de trabajar. Los repositorios están separados y ninguno necesita a otro para ejecutarse.

| Repositorio | Qué guarda | Qué no | Cómo se enlaza con otro |
|---|---|---|---|
| circuito-adopcion-ia, este | El método de adopción por equipos, sobre un grupo inventado | No corre ningún modelo | Con ninguno |
| [permeable](https://github.com/ferdinandozcc/permeable) | Un mapa de una empresa con quién es dueño de cada número, quién decide y qué ha confirmado cada equipo | No nombra a ninguna persona, y una confirmación solo la da un equipo | pmo-data-foundation guarda una copia de una exportación suya, fijada a un commit |
| [pmo-data-foundation](https://github.com/ferdinandozcc/pmo-data-foundation) | Una corrida semanal sobre una cartera ficticia, con hechos calculados, un borrador de un modelo, una comprobación por código y la aprobación de una persona | Su comprobación lee cifras y fechas, no palabras | Copia el mapa de permeable y comprueba en cada cambio que la copia es la de ese commit |
| [overruled](https://github.com/ferdinandozcc/overruled) | Casos fijos para medir comprobadores, con lo que cada uno acierta y falla | No da tasas, da recuentos sobre pocos casos | Ejecuta la comprobación de pmo-data-foundation, fijada a un commit, y copia el lector de cifras de Agents |
| [Agents](https://github.com/ferdinandozcc/Agents) | Agentes pequeños sobre un mismo bucle, con evaluaciones, aprobaciones y corridas guardadas | Sus corridas con modelo las arranca una persona | overruled copia su lector de cifras, fijado a un commit |

## Summary in English

The English version of this page is [README.en.md](README.en.md). The demo itself is in Spanish.

## Supuestos

- El coste de una hora de trabajo es de 38 euros. Se cambia en `datos/grupo.json`.
- Los precios por token y los tiempos por turno están en `circuito/medicion.py`.
- Uso repetido significa haber usado la herramienta al menos tres de las últimas cuatro semanas.
- En el grupo ficticio todavía no existe un entorno donde un agente corra junto al dato del cliente.
- Los umbrales del listón de aumento están en `datos/grupo.json`. Diez comparaciones, cinco repetidas por una segunda persona con un 70% de acuerdo, un 5% de probabilidad de azar como mucho, veinte comparaciones como tope y un 25% de tiempo añadido.
- De las horas ahorradas solo se cuenta la mitad, y cada receta cuesta dos horas al mes de mantener. Los dos números son supuestos.
- Los umbrales del árbol de los 90 días también son supuestos.
- El triaje supone cuatro personas expertas, dieciséis sesiones al mes cada una, 45 minutos por sesión y un 65% de primer contacto. Un programa real pone sus cifras en `datos/grupo.json`.

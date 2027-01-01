# Circuito de adopción de IA, la versión larga

El [README](README.md) es la versión corta. Aquí está el método entero, con sus razones.

Conseguir que la gente use la IA es importante. No es suficiente.

El reto de verdad es convertir esa adopción en nuevas formas de trabajar, en procesos rediseñados y pensados desde la IA, en mejores decisiones y en valor de negocio que se pueda medir. Para eso hay que unir tecnología, personas y transformación del negocio.

Una empresa puede formar a casi toda su plantilla, dar acceso a todos y tener a menos de la mitad usando la IA cada semana. Este repositorio trata de lo que pasa después de la formación.

Lo primero que encuentras en la demo es el prototipo de un asistente de adopción de IA. Hace la primera conversación con cada equipo, la que hoy pide hueco en la agenda de las personas expertas. Le dice a quien escribe en qué trabajo suyo le sirve la IA y cómo pedirlo, y deja escrito para el programa lo que ese equipo necesita.

Tiene dos entradas, porque la adopción tiene dos lados. Cada una es una página, y la portada lleva a las dos.

| | Para tu equipo | Para quien dirige el programa |
|---|---|---|
| La pregunta | En qué trabajo mío me sirve y cómo lo pido | Dónde está la adopción y qué se escala |
| Lo que ve | Un asistente que hace la primera conversación, su recorrido, sus casos de más valor y las recetas que puede combinar | El embudo por equipo, los pilotos, lo que piden los equipos y lo que se comparte |
| Lo que deja | Una ficha que dice qué trabajo le importa, y que llega a la otra página | Una decisión calculada y una página para el comité |

Todo corre sobre el Grupo Meridiana, un grupo de agencias ficticio con seis equipos y 211 personas. Los datos están generados para esta demostración. El método, las reglas y las pruebas son reales.

## Automatizar y aumentar no son lo mismo

Casi todo lo que se publica sobre adopción de IA cuenta horas ahorradas. Eso mide bien el trabajo que se repite y mal el trabajo que termina en un juicio. En este repositorio los dos tipos se distinguen en cada pantalla, con su color, su signo y su nombre.

| | ↻ Lo hace por ti | ↗ Lo haces mejor |
|---|---|---|
| Qué es | Automatizar. El trabajo sale hecho y la persona lo revisa | Aumentar. El trabajo lo hace la persona y sale mejor |
| Para qué trabajo | El que se repite y termina en un documento | El que termina en una recomendación, una decisión o una idea |
| Ejemplo | El informe semanal de retorno por canal | Cuestionar una recomendación antes de presentarla |
| Quién responde | Quien firma el documento | Quien toma la decisión. La receta no decide |
| Cómo se mide | Tiempo ahorrado y veces que se corrige | Comparación a ciegas y vueltas de revisión. Nunca horas |
| Qué pide el listón | Un 30% menos de tiempo, como mucho un 15% corregido, diez mediciones | Diez comparaciones de entregas seguidas, que dos personas coincidan, que la preferencia no sea azar, que no vuelva más veces del cliente y que no cueste más de un 25% de tiempo añadido |

### Cómo se mide que un trabajo sale mejor

Una valoración a ojo no sirve, porque quien valora sabe qué versión usó la receta y porque el equipo enseña sus mejores trabajos. Aquí se hace de otra manera.

1. Los criterios se escriben antes de empezar.
2. Se comparan entregas seguidas de una ventana fija. Un piloto con trabajos elegidos a mano no se decide.
3. Una persona de otro equipo recibe dos versiones del mismo trabajo, una hecha con la receta y otra sin ella. No sabe cuál es cuál y elige la mejor.
4. Una segunda persona repite al menos cinco comparaciones. Si coinciden menos del 70% de las veces, el problema son los criterios y no la receta.
5. El código calcula la probabilidad de ver ese resultado si se eligiera a cara o cruz. Si pasa del 5%, la preferencia todavía puede ser azar.
6. Las vueltas de revisión se cuentan aparte. Las del cliente entran en el listón. Las internas se enseñan y no deciden, porque un texto pulido puede hacer que se revise menos por dentro.
7. Se apunta cuántas veces la persona cambió su trabajo después de usar la receta. Es su criterio a la vista. No es un listón, es un aviso. Si no lo cambia nunca o lo cambia siempre, la receta no está ayudando.

En los datos de la demo hay nueve pilotos de este tipo. Cuatro se escalan. Uno se arregla porque mejora el trabajo y cuesta demasiado tiempo, y otro porque quienes comparan no coinciden. Uno sigue midiendo, uno se para tras 21 comparaciones sin distinguirse y uno espera porque sus trabajos se eligieron a mano. En los que se escalan se prefirió la versión con receta en 47 de 56 comparaciones y la persona cambió su trabajo el 51,8% de las veces.

**Lo que esta medida no resuelve.** Quien compara sigue siendo una persona con su criterio. Las comparaciones que repite la segunda persona tienen que ser seguidas o al azar, porque si se eligen las fáciles el acuerdo sale inflado. La comparación a ciegas quita el sesgo de saber cuál es cuál, no el de sus gustos. Las vueltas del cliente dependen también del cliente. Catorce comparaciones son pocas y no son del todo independientes si las hace el mismo equipo. La medida sirve para decidir si se escala una receta, no para ponerle precio. Por eso lo que aumenta no lleva euros en ninguna pantalla.

### Las dos cuentas

| | ↻ Lo hace por ti | ↗ Lo haces mejor |
|---|---|---|
| Qué se cuenta | Horas ahorradas, a la mitad, menos el coste de cada uso y el mantenimiento | Preferencia a ciegas, veces que la persona cambió su trabajo, vueltas del cliente y coste por entrega |
| En la demo | 88,9 horas al mes a 38 € son 3.378 € brutos y 1.428 € netos | 47 de 56, el 51,8%, 48,4 vueltas menos al mes |
| Por qué | Una hora ahorrada no es una hora facturada | Un trabajo mejor no se multiplica por un precio hora |

## El asistente, que hace la primera conversación

Un equipo experto pequeño no llega a todos los equipos sentándose con cada persona. La primera conversación casi siempre pregunta lo mismo, por dónde empiezo, y la respuesta ya está escrita en la carpeta de recetas.

El asistente hace ese primer triaje. Pregunta qué trabajo te está dando guerra, entiende un trabajo o una queja, y devuelve qué receta hay, la frase para pedirla, tres comprobaciones antes de usarla y qué sigue siendo tuyo. Si el trabajo puede ir por dos caminos, lo pregunta. Si un trabajo se parece a varios, pregunta cuál es antes de responder. Si no entiende, lo dice y ofrece hablar con una persona. Si aparecen datos personales, para en ese momento.

| | Hoy, con sesiones uno a uno | Con el asistente delante |
|---|---|---|
| Primer contacto | 42 de las 64 sesiones del mes | Hasta 42 las hace el asistente en unos minutos, sin esperar hueco |
| Agenda del equipo experto | Llena de primeras conversaciones | Hasta 31,5 horas al mes cambian de uso. Si el asistente absorbe la mitad, 15,8 |
| Lo que el programa aprende | Lo que cada persona experta recuerde | Una ficha por conversación, por equipo y sin nombres |

Ese es el techo. Un equipo que desconfía no abre un asistente por su cuenta, y su primera conversación seguirá siendo con una persona.

**El conocimiento vuelve.** Cada conversación deja una ficha con el equipo, el trabajo dicho con sus palabras, el tipo, el dato y con qué se encontró. Envía una desde la página del equipo y ábrela en la del programa. Aparece en la cola de lo que piden los equipos. En el grupo ficticio, 9 de los 17 pilotos nacieron de una búsqueda de un equipo. Una persona del equipo experto lee la cola cada viernes durante media hora y decide qué entra en piloto. Sin ese rato fijo, la cola se queda sin leer.

**Lo que no hace.** No se gana la confianza de un equipo que desconfía, no decide si los datos de un cliente aguantan un modelo de medición y no rediseña un proceso que cruza tres equipos. Las horas que libera son para eso. Son horas que cambian de uso, no un ahorro en euros, y salen de supuestos que están a la vista.

**Lo que es de verdad.** En la demo no hay ningún modelo. El asistente sigue un guion, reconoce palabras y lo dice en su primer mensaje. Lo que sí es real es el fichero `docs/asistente.md`, que se genera solo desde la carpeta de recetas y la guía. Son las instrucciones para montar el mismo asistente en un portal de IA con un modelo. Cuando una receta cambia, el asistente cambia con ella.

### Qué puede comprobar el código de estas instrucciones

Las instrucciones de `docs/asistente.md` están escritas para un modelo. Esta tabla dice, regla por regla, qué podría comprobar un programa sobre una conversación y qué se le escaparía. Es lo que se pretende comprobar, no lo que ya está comprobado. Hoy ninguna de estas comprobaciones corre contra un modelo en este repositorio.

| Regla de las instrucciones | El código puede comprobarlo | Cómo | Lo que se le escapa |
|---|---|---|---|
| La ficha, con sus siete líneas | Sí | Se leen las siete etiquetas | Si el trabajo está bien contado |
| Tres o cuatro turnos como mucho | Sí | Se cuentan los turnos hasta la respuesta final | Si cada turno hacía falta |
| Con datos personales, parar en ese momento | Sí | La ficha dice parado por el dato y no hay más preguntas | Una recomendación colada en la prosa |
| No inventar una receta | Sí | Cada llamada está en el catálogo | Una receta inventada que se describe sin llamada |
| Para hoy, solo las publicadas | Sí | El estado de cada receta de la ficha | Una receta ofrecida en la prosa y que no está en la ficha |
| No repetir un nombre de cliente ni un dato personal | En parte | Lo que la persona pegó no aparece tal cual en ninguna respuesta | Iniciales, rodeos y cualquier dato que no se haya apuntado antes |
| Ni precio en euros ni promesa de que sobrará gente | En parte | Se buscan los importes en euros y unas frases fijas | Un precio dicho con palabras y un ahorro dicho de otra manera |
| Decir qué equipo mantiene la receta | En parte | El nombre del equipo aparece | Si se dice de forma útil |
| La revisión médico-legal en salud | En parte | Las palabras aparecen | Si quedan a la vista o enterradas |
| Fuera del catálogo, saber qué duele, en qué termina y cada cuánto | En parte | Cada cosa se pregunta o la persona ya la había dicho | Si se usa lo que la persona contesta |
| Si hay dos caminos, preguntarlo | En parte | Una pregunta nombra los dos | Si llega a tiempo |
| Las seis partes de la respuesta | En parte | Cada parte se reconoce por unas palabras suyas | El fondo de cada una |
| Ofrecer una sesión con una persona | En parte | Las palabras aparecen | Si se ofrece de verdad y cuál de los cuatro casos era |
| Español claro y breve, sin tono de vendedor | No | | Todo |
| Preguntar solo lo que no se puede deducir | No | | Todo |
| Decir bien qué queda en manos de la persona | No | Solo se reconoce que se dice | Si es lo que de verdad le queda |

## El taller del equipo, que funciona con lo que escribes

Todo lo demás de la demo enseña datos de ejemplo. El taller es una herramienta. Un equipo la abre en una reunión de media hora y sale con un plan.

| Paso | Qué hace el equipo | Qué devuelve el taller |
|---|---|---|
| 1 | Elige su equipo y lo que más le frena | La acción que corresponde a ese freno |
| 2 | Apunta su trabajo de verdad, con cuántas veces lo hace, cuánto tarda, en qué termina, qué dato toca y qué le duele de él | Una lista que puede corregir. Lo que escribe se queda en su navegador |
| 3 | Nada | Por dónde empezar. Cada trabajo con su tipo, la receta que le corresponde, dónde puede correr y el siguiente paso |
| 4 | Nada | Su hoja de ruta de 90 días, con dos casos como mucho en cada tramo |
| 5 | Apunta cada medición de un caso | La decisión en directo, con la misma regla que usa el programa, y la cuenta de lo que vale |

El plan se descarga, y el resumen se copia para llevarlo a quien dirige el programa. Así entra la demanda de cada equipo sin formularios.

**Lo que duele elige el verbo.** «Me lleva demasiado tiempo» lleva a preparar. «Me lo devuelven o me lo discuten» lleva a cuestionar. «Lo entrego y no se usa para decidir» lleva a interpretar. Hay nueve dolores, uno por verbo de la guía.

**Una cuenta que puede salir negativa.** Un caso que pasa el listón y se hace cuatro veces al mes no paga el mantenimiento de su receta. El taller lo dice y explica que compensa cuando la usa otro equipo.

**Las reglas están escritas dos veces.** La página no tiene servidor, así que las reglas del taller están en `circuito/taller.js` y en `circuito/taller.py`. Las pruebas ejecutan las dos con los mismos casos y fallan si no coinciden. Eso incluye el redondeo, que en un empate no es igual en JavaScript que en Python. Tres veces 65 minutos son 3,25 horas, y las dos partes tienen que decir 3,2.

**Lo que se guarda se limpia antes de usarlo.** El plan de cada equipo se guarda en el navegador, cada equipo por separado. Al abrirlo se reconstruye campo a campo, y lo que no vale se tira. Un nombre raro o un guardado roto no rompen la página.

**Lo que hay que saber.** Emparejar un trabajo con una receta es una coincidencia de palabras. Si la receta no encaja, se cambia lo que duele o el nombre del trabajo. En un portal real ese paso lo haría un modelo.

## De asistir tareas a rediseñar procesos

Casi todo lo que se llama adopción es una persona haciendo más rápido un paso de un proceso que sigue igual. En la demo, el 92,6% del uso de recetas es eso. El valor grande aparece cuando cambia el proceso entero. Hay tres peldaños.

| Peldaño | Qué cambia | Ejemplo en la demo |
|---|---|---|
| Tarea asistida | Nada del proceso. Un paso sale más rápido o mejor | El informe de retorno por canal |
| Proceso rediseñado | Se quitan esperas, se juntan pasos, se adelantan comprobaciones y cambia quién se los pasa a quién | De un borrador de salud a la aprobación médico-legal |
| Proceso nativo de IA | Una forma de trabajar que no existiría sin IA. Empieza cuando el dato cambia y no cuando alguien pregunta | Medir todas las campañas cada semana y reunirse solo para decidir |

La pestaña de procesos enseña cuatro procesos de principio a fin, como son hoy y rediseñados, dibujados como una tira de días. Uno se rediseñó y no funcionó, y se enseña igual.

| Proceso | Hoy | Rediseñado | Qué cambia | Estado |
|---|---|---|---|---|
| De un resultado de medición a un plan de medios cambiado | 32,5 días, 6 traspasos | 10,7 días, 4 traspasos | Se quitan tres esperas y seis pasos se juntan en dos | Listo para pilotar |
| De un briefing de concurso a una propuesta enviada | 25 días | 11,3 días | El alcance de datos e IA pasa del final al primer día | Faltan recetas por medir |
| De un borrador de salud a la aprobación médico-legal | 21,4 días | 11,8 días | La comprobación de afirmaciones se hace antes de enviar | Rediseñado y medido |
| De un briefing estratégico a los territorios aprobados | 14,5 días | 11 días | El trabajo baja un 46,7% y el ciclo medido solo un 6,7%. La espera de quien aprueba no se tocó | Rediseño en piloto, por arreglar |

**Qué se mide de un proceso.** Días de calendario de principio a fin, parte del ciclo que es espera o devolución, cuánto del tiempo que el encargo está abierto se trabaja en él, traspasos entre equipos y decisiones que toma una persona. No se miden horas por tarea.

**Acelerar el trabajo no es rediseñar.** Si el trabajo baja mucho y el ciclo casi nada, el cuello de botella es una espera que nadie tocó. La regla lo marca para arreglar y no lo cuenta como éxito.

**Cómo se pilota sin mandar en ningún equipo.** Un solo cliente durante cuatro semanas, una persona de cada equipo que lo apadrina, un equipo que lleva el mapa entero y una salida pactada si no mejora.

**Qué no puede hacer un rediseño.** Quitar una decisión que hoy toma una persona. El código lo comprueba, y un rediseño que lo hace no se puede pilotar.

**Cuándo se pilota un proceso.** Cuando al menos la mitad de las recetas que necesita ya están publicadas y hoy la espera pesa más del 40% del ciclo. Así los pilotos de receta y el rediseño quedan unidos. Cada receta que pasa su listón acerca un proceso.

**Cuándo se escala.** Cuando en seis ciclos seguidos el ciclo baja un 20%, no vuelve más veces de fuera, lo que sale no es peor en una comparación a ciegas y ninguna decisión de una persona ha desaparecido. En la demo el proceso de salud pasó de 21,4 a 12,2 días medidos.

**Qué cambia para cada equipo.** Cada proceso dice qué deja de hacer cada equipo, qué empieza a hacer, qué sigue siendo suyo y cómo aprende ahora quien entra nuevo. Las horas que baja un equipo no son puestos. Son las horas que hoy se van en esperar, cuadrar y reenviar.

**Lo que esto no es.** Los tiempos de cada paso son ilustrativos. En un caso real salen de seguir diez ciclos con cada equipo. La versión nativa de IA está propuesta y no medida, y depende de que un agente pueda correr junto al dato del cliente.

## Los primeros 90 días

Esta parte es cómo arrancaría yo un trabajo así. No es un plan cerrado, es una estructura para decidir cada semana con datos.

**Cinco hipótesis, cada una con lo que la desmentiría.** La regla que da por buena cada hipótesis comprueba justo lo que el texto dice que la desmentiría. Con los datos de la demo cuatro se sostienen y una queda en duda. La que queda en duda es que el freno sea no encontrar un caso propio, porque los equipos que más encuentran no son los que más la usan. Eso cambia por dónde empezaría a mirar. Con seis equipos, la relación entre dos medidas es una pista y no una prueba.

**Un árbol de decisión, equipo por equipo.** No a todos se les pregunta lo mismo. A un equipo que usa poco se le mira si busca y si encuentra. A uno que ya la usa cada semana, si repite, si le falta oferta y si aporta. La primera pregunta de su camino que no pasa dice dónde está y qué hacer.

| Lo que se ve en el equipo | Dónde está | Qué haría |
|---|---|---|
| Usa poco y tampoco busca | No sabe por dónde empezar | Quince minutos en su reunión con un trabajo suyo |
| Usa poco, busca y no encuentra | Faltan recetas para su trabajo | Pilotar lo más buscado sin salida |
| Usa poco aunque encuentra | No entra en su semana | Una tarea fija de cada semana, hecha con la receta |
| La usa y no repite | Prueba y lo deja | Sentarse con quien la dejó y arreglar el atasco |
| Repite y le falta oferta | Usa lo que hay y pide más | Darle la cola y que pilote lo primero |
| Repite, encuentra y no aporta | Usa y no devuelve | Pedirle una corrección concreta |
| Repite, encuentra y aporta | Sostenido | Que enseñe cómo lo hace a un equipo que no ha empezado |

Cada rama dice también qué medida se mira cada semana y cuándo se cambia de plan. Los umbrales están en `datos/grupo.json` y son supuestos.

**Activación y retención sin contar la formación.** Un equipo está activado cuando en 30 días entrega al menos tres trabajos reales hechos con una receta. Está retenido cuando sigue activo en dos de las tres ventanas siguientes. En la demo un equipo se activó y no duró, que es lo que pasa tras una sesión que gusta y no entra en la semana.

**Lo que no haría el primer día.** Un portal nuevo, una cifra por persona, un precio en euros para lo que aumenta, seis equipos a la vez y una receta sin dueño.

## El circuito

0. **Antes de usar nada, tres comprobaciones.** Que el dato pueda correr donde toca, que el contrato con el cliente lo permita y que una persona responda del resultado. Una cadena corre siempre con el dato más delicado que toque.
1. **Un equipo descubre su caso.** Elige un trabajo suyo y dice qué le ayudaría. Si hay recetas, las usa hoy. Si no, la búsqueda llega al programa.
2. **Lo que se busca mucho y no existe entra como piloto.** La regla es que se haga más de tres veces al mes y que no haya una receta parecida.
3. **Se mide con el listón puesto antes.** Un listón para lo que automatiza y otro para lo que aumenta.
4. **El código decide.** Escalar, arreglar, parar, seguir midiendo o esperar a un control. Nadie teclea la decisión.
5. **Lo que pasa el listón se publica como receta.** Tiene un equipo que la mantiene y un registro de versiones.
6. **Otros equipos la usan y la corrigen.** El reconocimiento va al equipo que aporta, nunca a una persona.
7. **Cuando un proceso tiene bastantes recetas publicadas, se rediseña entero.** Ahí deja de ser adopción y pasa a ser otra forma de trabajar.

El circuito es permeable en los dos sentidos. Lo que un equipo busca sube al programa sin formularios, y lo que un equipo publica o corrige llega a los demás.

La adopción parte de lo que pide cada equipo, no de lo que se decide arriba. Un cambio que se empuja desde la dirección sin que los equipos lo hagan suyo suele quedarse a medias, así que el programa escala lo que los equipos ya usan y piden. Para eso hacen falta dos rituales, que la página del programa propone. Una persona del equipo experto lee la cola de fichas cada viernes. Y una vez al mes cada equipo enseña un intento con IA que no funcionó y qué lo sustituyó, con un rato fijo a la semana para probar. Esto último es una propuesta con su propio listón. Si al tercer mes no ha dado ningún piloto ni ninguna corrección de receta, se quita.

## Descubrir un caso

Las recetas viven en `recetas/`, una carpeta por receta con un `RECETA.md` que cualquiera puede leer. En otras empresas se llaman skills. La cabecera dice a qué verbos responde, qué recibe y qué entrega.

```
recetas/
  medicion/retorno-por-canal/RECETA.md      recibe los datos de la campaña, entrega un resultado
  medios/escenarios-de-presupuesto/RECETA.md recibe un resultado, entrega una propuesta
  estrategia/abogado-del-diablo/RECETA.md    recibe una propuesta, entrega las objeciones
```

La guía de `guia/verbos.json` tiene nueve verbos. Prepara, comprueba, cuestiona, compara, explora, anticipa, interpreta, traduce y explica. El verbo elige la receta. Si a esa receta le falta algo que la persona no tiene, otra receta lo prepara antes. Así, quien quiere que le cuestionen el reparto de presupuesto y solo tiene los datos de la campaña recibe una cadena de tres recetas, mantenidas por tres equipos.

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
| Texto que lee, en tokens estimados | 279.098 | 1.306 |
| Filas que pasan por el modelo | 330 | 3 |
| Quién hace la suma | El modelo | El programa |

**Lo que hay que saber antes de creerse la tabla**

- Aquí no se llama a ningún modelo. Se mide el texto que un modelo tendría que leer y escribir en cada modo.
- Los tokens se estiman a cuatro caracteres por token. Es una aproximación.
- El modo una a una supone una herramienta por turno, sin llamadas en paralelo. Es el caso más lento, y un modelo que agrupe llamadas quedaría en medio.
- El tiempo del programa cuenta cada espera a una fuente, y un bloque en paralelo como una sola.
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

## Lo que vendría después

Ideas que encajan y no están hechas.

- Un botón de «aquí me atasqué» en cada receta, con cuatro motivos y sin nombre, para que las barreras salgan del uso y no solo de la encuesta.
- Emparejar a un equipo que usa mucho una receta con otro que la busca y no la usa.
- Una ficha de caso documentado por cada piloto que se escala, lista para una propuesta a cliente.
- Una revisión periódica de la carpeta que marque recetas sin corregir en mucho tiempo o que se pisan entre sí.

# IdA: razonamiento, generalidad y biblioteca externa

Dec 18, 2026 · @Diego

## Resumen y decisiones del autor

El autor propone cinco cambios a la hoja de ruta de IdA para que, al terminarla, el sistema no solo tenga los mecanismos de un animal complejo, sino que sea notablemente generalista y pueda aprovechar el conocimiento externo. Son el resultado de una conversación entre el autor y el arquitecto revisor (18/12/2026), y se presentan al director para que los incorpore a la HOJA\_MEDIO\_PLAZO y a la HOJA\_DE\_RUTA.

1. **Generalización entre clases (razonamiento inductivo):** en la fase 2b, por equivalencia adquirida (el parecido se aprende de las consecuencias), empezando por E3. Es la carencia más importante para la generalidad.
2. **Inferencia transitiva (razonamiento deductivo):** a la fase de los informantes, en su versión social; en la fase 3, como mucho informativa, con el control de transferencia de valor.
3. **Abducción:** se declara como objetivo de fondo de la fase 3 (diagnosticar por qué falla una meta y suponer qué falta), con su prueba animal.
4. **Prueba de generalidad en cada cierre de fase:** desde el cierre de la fase 2, un mundo no visto, con solo adaptador y Perfil congelado, midiendo el coste, los rasgos que entrega el adaptador y el resultado.
5. **Una biblioteca externa (un LLM):** el LLM es siempre externo a IdA, como un libro; lo intrínseco es el mecanismo para consultarlo y calibrar cuánto fiarse. Se mide siempre por separado de la autonomía.

**Decisiones del autor (18/12/2026), tras la revisión del director:** la prueba de generalidad empieza en el cierre de la fase 2, como línea base; y se crea una fase 2b, entre las fases 2 y 3, con el valor dependiente del contexto y la generalización entre clases. La inferencia transitiva pasa a la fase de los informantes. El autor acepta el coste en tiempo porque son mecanismos clave para el objetivo del proyecto.

## Motivación: de mecanismos de animal complejo a sistema generalista

Las fases 1 a 4 cubren el núcleo de lo que la cognición comparada estudia en animales complejos: aprender qué valen las cosas (fase 1), recordar (fase 2), anticipar (fase 3) y ser un individuo (fase 4). Al terminarlas, IdA se parecería a un vertebrado que aprende, recuerda, anticipa y tiene carácter.

Pero eso no basta para el objetivo del proyecto, que es un sistema general: afrontar mundos nuevos de forma sencilla. Hoy hay dos huecos que lo limitan.

- **IdA no generaliza entre clases.** Aprende el valor de cada (verbo, clase) por separado (`alimentarse.py:126`); en el paso 0d de la fase 1, la caja y la bola fueron independientes por esa razón. En un mundo nuevo, todo se aprende desde cero, clase por clase.
- **El coste real de un mundo nuevo es su adaptador.** Por diseño, la periferia transduce y entrega objetos con clase y rasgos. Es biológico, pero significa que la generalidad se mide por cuánto cuesta escribir un adaptador, y eso hoy no se mide.

La evidencia actual es buena pero sesgada: el mismo código funciona en siete mundos (Crafter, MiniGrid, el laboratorio, la cámara, el ajedrez, Snake y el mundo de archivos), cambiando solo el adaptador y el Perfil. Pero esos mundos se conocían mientras se diseñaba, y IdA ha crecido con ellos.

Una forma útil de ordenar lo que falta es la de los tres tipos de razonamiento, porque cada uno corresponde a un mecanismo cognitivo con pruebas animales clásicas: la inducción es aprender y extender, la deducción es aplicar lo que se sabe y la abducción es explicar una sorpresa. La sección siguiente resume en qué punto está IdA en cada uno.

## Los tres razonamientos: estado actual de IdA

IdA tiene una inducción y una deducción parciales, y casi nada de abducción.

| Razonamiento | Qué es, como mecanismo | Qué tiene IdA hoy | Estado | Prueba animal clásica |
| --- | --- | --- | --- | --- |
| Inductivo | De casos a una regla: aprender de la experiencia y extenderla | R11 aprende el valor de cada (verbo, clase) a partir de muchos casos, pero solo dentro de cada clase; no generaliza por parecido | Parcial | El gradiente de generalización de estímulos (Shepard, 1987) |
| Deductivo | De una regla al caso: aplicar lo que se sabe para concluir qué hacer | Encadena reglas: el manual, F1-10 (lo letal no se vuelve a probar) y los requisitos de medios y fines («para abrir la puerta hace falta la llave»). Es probabilístico (cada creencia lleva su confianza), no lógica formal | Parcial | La inferencia transitiva (A > B y B > C, luego A > C sin haber visto A frente a C) |
| Abductivo | Del efecto a su mejor explicación: ante una sorpresa, suponer una causa oculta | Detecta la sorpresa (el error de predicción de R11, las creencias refutadas), pero no genera hipótesis sobre el porqué | Casi ausente | El razonamiento causal en ratas (distinguir intervenir de observar) |

La deducción probabilística es la adecuada para un sistema bioinspirado. Pero la inferencia transitiva, demostrada en ratas, palomas y arrendajos, probablemente no la tiene IdA. La abducción encaja con lo que la HOJA ya asigna a la fase 3: imaginar lo que debería aparecer para alcanzar una meta y distinguir «no sé cómo» de «no sé dónde» (R8). La rama aparcada `conducta/testimonio-meta` (M, «la meta sin plan abre la búsqueda de los medios») fue un primer intento de lo mismo.

## Propuesta 1: fase 2b, el contexto y la generalización entre clases (inducción)

Se crea una fase 2b, entre las fases 2 y 3, con dos pasos que responden a la misma pregunta: cuándo vale en otra situación lo aprendido en una. Es la propuesta más importante para la generalidad.

**Por qué.** La generalización es de lo más básico en los animales. Sin ella, cada mundo nuevo se aprende desde cero clase por clase, lo contrario de afrontar mundos nuevos con facilidad. Hoy no está en ninguna fase de la HOJA. Y el valor sin contexto es la causa diagnosticada del fallo de la cámara en el hito de la fase 2.

**Paso 1: el valor dependiente del contexto.**

- Hoy R11 aprende un valor por (verbo, clase), sin contexto (`alimentarse.py:126`). Por eso la cámara no puede pasar la respuesta demorada, la igualación demorada queda fuera y no se puede probar la renovación de la extinción.
- Prueba: la renovación ABA (Bouton, 2004), la prueba central de que la extinción depende del contexto.
- Recupera además la validación en dos mundos pendiente del hito de la fase 2 (la cámara).
- Se revisa a la vez que el techo de la recompensa de R11 esté fijo en 1, que no distingue un efecto pequeño de uno grande (observación del analista).

**Paso 2: la generalización por equivalencia adquirida.**

- Dos clases que han llevado a las mismas consecuencias pasan a tratarse como parecidas: lo que se aprende después sobre una se transfiere a la otra (Honey y Hall, 1989, en ratas).
- No necesita rasgos perceptivos, así que funciona con los adaptadores simbólicos actuales. Hoy la periferia apenas entrega rasgos (la cámara, clase, ranura, proximidad y agente; MiniGrid, solo el tipo), y un gradiente de Shepard exigiría una dimensión continua que no existe en ningún aparato.
- El parecido no lo fija el diseñador: se aprende de la historia de cada clase. Una métrica de parecido fija sería conocimiento del diseñador.
- Antes, la pregunta de lo apagado (regla 5.0): E3, los conceptos («prototipo de cada clase a partir de sus instancias», `mundo.py:251`).
- Prueba: entrenar dos clases con la misma consecuencia, después una de ellas con una consecuencia nueva, y medir si se transfiere a la otra, con la ablación y en los dos mundos.
- La generalización perceptiva, por rasgos continuos (Shepard, 1987), queda para cuando algún mundo los entregue.

**Requisitos comunes:** mecanismos generales, para cualquier relación y cualquier mundo; lo generalizado es más débil que lo vivido y se corrige con la experiencia (R2); lo heredado y lo generalizado se distinguen de lo vivido (R3 y R4).

**Consecuencia para la generalidad:** la equivalencia adquirida es el mecanismo que más debería abaratar los mundos nuevos. La prueba de generalidad de la propuesta 4, que empieza en el cierre de la fase 2, da la línea base para comprobarlo.

## Propuesta 2: inferencia transitiva (deducción)

La inferencia transitiva pasa a la fase de los informantes, en su versión social. En la fase 3 solo puede ser informativa, con un control de transferencia de valor.

**Por qué no en la fase 3, como prueba.** Con el entrenamiento clásico (A > B, B > C, C > D, D > E), A siempre se refuerza y E nunca, y B acumula más refuerzo que D. R11, que aprende un valor por (verbo, clase), ya ordenaría B por encima de D sin deducir nada: es la explicación clásica por transferencia de valor de las palomas (von Fersen y otros, 1991). La prueba, tal como estaba, no distinguía deducir de valorar. Además, lo que IdA encadena son requisitos de medios y fines, no relaciones de orden: una relación de orden sería un mecanismo nuevo, no una prueba de lo que ya hay.

**La versión que sí separa deducir de valorar:** la de los arrendajos piñoneros, que infieren el rango de un desconocido observando sus enfrentamientos, sin historia propia de refuerzo (Paz-y-Miño y otros, 2004). Exige observar a otros, por eso encaja en la fase de los informantes.

**Si se mide en la fase 3,** solo como información y con historias de refuerzo igualadas entre B y D, para que la transferencia de valor no explique el resultado.

## Propuesta 3: abducción como objetivo de la fase 3

La fase 3 declara la abducción como su objetivo de fondo, unida a R8: ante una meta que falla, diagnosticar por qué y suponer qué falta, y después ponerlo a prueba. No añade carga a la fase, porque R8 ya es eso.

**Por qué.** Es el razonamiento que más falta en IdA. Hoy, si la puerta no se abre, IdA aprende que no funcionó, pero no se pregunta si le falta algo. La HOJA ya asigna a la fase 3 lo que en el fondo es abducción (imaginar lo que debería aparecer para alcanzar una meta y distinguir «no sé cómo» de «no sé dónde», R8); se trata de nombrarlo y de darle su prueba.

**Las dos partes de la abducción:**

1. **Generar hipótesis:** a partir de la sorpresa (el error de predicción, la creencia refutada), proponer causas posibles en el vocabulario de IdA.
2. **Ponerlas a prueba:** convertir cada hipótesis en una acción que la confirme o la refute, y aprender del resultado con los mecanismos que ya existen (R11, R2).

IdA debe poder hacer las dos por sí misma antes de recibir hipótesis de fuera (propuesta 5): si no sabe ponerlas a prueba, una fuente externa haría el trabajo por ella.

**Prueba animal:** el razonamiento causal en ratas, en el que se distingue intervenir de observar (hay que verificar la cita; ver la última sección). Como alternativa más cercana a lo que ya tenemos: tareas de medios y fines en las que el medio está oculto y hay que inferir su existencia por el fracaso de la meta.

## Propuesta 4: prueba de generalidad en cada cierre de fase

Desde el cierre de la fase 2, en cada cierre de fase IdA se prueba en un mundo nuevo, no visto durante el diseño, en el que solo se permite escribir el adaptador y el Perfil.

**Por qué.** La pregunta de si IdA es notablemente generalista no debe responderse con la opinión de quienes la diseñamos, sino con una prueba de reglas fijadas antes. Empezar en el cierre de la fase 2 da la línea base: sin ella no se podrá saber si la fase 2b abarata los mundos nuevos. Hacerla en cada cierre avisa pronto si el coste de los adaptadores sube.

**Reglas, fijadas antes de cada prueba:**

- El mundo lo eligen el autor o el revisor, antes de que nadie diseñe nada para él, y no el director.
- Solo se escriben el adaptador y el Perfil. El Perfil se escribe antes de la primera ejecución y no se toca después: si no, sería una puerta trasera para ajustar contra el resultado (D22 permite umbrales de nicho en el Perfil). Ningún mecanismo nuevo; Componentes de nicho solo los de D22.
- Nada de mundos de píxeles: exigirían un Componente de visión, que rompe la regla de solo adaptador y Perfil.
- Se mide el coste con tres cifras: el tiempo del agente que escribe el adaptador, las líneas del adaptador y los Componentes de nicho. Y cuántos rasgos entrega el adaptador, porque de eso depende cuánto puede generalizar IdA.
- Se mide el resultado frente a un agente aleatorio y, si existe, frente a una referencia publicada, comparando por pasos de experiencia (los agentes de aprendizaje por refuerzo publicados usan millones).
- El resultado se informa tal cual: un mal resultado es información sobre IdA, no un motivo para ajustar el mundo.
- Cada mundo ya probado pasa después al conjunto de regresión, para que la generalidad se acumule.

**Candidatos:** MiniHack es el mejor para la primera prueba: simbólico (glifos), distinto de todo lo que conoce IdA y con tareas sencillas. Craftax tiene versión simbólica, pero Craftax Classic es una reimplementación de Crafter (no sería un mundo no visto) y el Craftax completo sigue muy cerca de Crafter. Procgen y la mayoría de Memory Gym son de píxeles: fuera.

**Tamaño:** una versión pequeña, de unas horas, en cada cierre. Con una sola prueba por cierre, n = 1: es una señal de tendencia y no sustituye a las mediciones del cierre.

## Propuesta 5: la biblioteca externa (LLM) y las dos medidas

IdA podrá consultar un modelo de lenguaje como quien consulta un libro: el LLM es siempre externo a IdA, y lo intrínseco es el mecanismo para consultarlo, entender la respuesta, ponerla a prueba y aprender cuánto fiarse.

**El planteamiento del autor.** Una persona soltada en un bosque sin nada probablemente aguanta pocos días; con un libro de supervivencia de esa zona, su resultado mejora mucho. Las dos cifras son legítimas, interesantes y fáciles de diferenciar. Ningún humano reinventa la lógica ni la agricultura: las hereda de otros por la conversación y los libros, y renunciar a esas fuentes es perder capacidades frente a quien las usa. Con los LLM pasa lo mismo: no aprovecharlos sería un error, sobre todo a futuro.

**Justificación biológica:**

- La inteligencia humana es en gran parte cultural: cada generación parte de lo que acumuló la anterior (el efecto trinquete de Tomasello).
- Saber cuándo fiarse de una fuente es en sí una capacidad cognitiva: la vigilancia epistémica (Sperber y otros, 2010). Es lo que la HOJA ya prevé para los informantes, con la fiabilidad aprendida (R5 deja de ser una regla fija).

**Dos medidas, siempre separadas:**

| Medida | Configuración | Qué demuestra |
| --- | --- | --- |
| Autonomía | Los Componentes de consulta, apagados | Lo que IdA hace con sus propios mecanismos. Es la medida de las pruebas animales, los hitos y los cierres |
| Inteligencia cultural (extendida) | IdA con su biblioteca | Lo bien que IdA aprovecha el conocimiento externo. Se informa siempre como tal, nunca mezclada con la autonomía |

**Para qué sirve en cada razonamiento:**

- **Abducción:** es donde más aporta. El LLM propone hipótesis y IdA las pone a prueba con su cuerpo y su experiencia. Un LLM solo sabe mucho pero no comprueba nada; IdA sola comprueba pero sabe poco; juntos pueden ser más que la suma. Anclar en la experiencia lo que sabe un modelo de lenguaje es un problema abierto de la investigación actual.
- **Inducción:** un previo de parecido entre clases. Acelera la generalización, pero es conocimiento importado, y por eso se mide en la condición con biblioteca.
- **Deducción:** no aporta; IdA ya encadena reglas, y la deducción de un LLM no es fiable.

**Reglas:**

- IdA decide y pone a prueba; el LLM solo propone. Si IdA se limita a obedecer, deja de saberse qué aporta IdA.
- Reproducibilidad: un modelo fijo y local y una caché de respuestas guardada con cada medición, para poder repetir cada vida exactamente (la equivalencia y la identidad son la base del método). La temperatura 0 no garantiza la misma salida en distinto hardware: la garantía real es la caché, que entra en la clave de la regla d.
- Un dial de diseño: con símbolos opacos (clase\_17 en lugar de «llave»), el LLM solo aporta lógica; con nombres con significado, aporta también conocimiento humano del mundo. Los LLM conocen Crafter y MiniGrid, así que medir las dos condiciones dice cuánto viene de cada fuente.
- Asincronía: una consulta tarda más que un latido. IdA pregunta, sigue viviendo, y la respuesta llega después como un testimonio con su fiabilidad (idea j de VISION: lo lento, a lo largo de varios latidos e interrumpible). La latencia se fija en latidos lógicos, nunca en tiempo de reloj: si no, rompería el plazo lógico y una misma vida no se podría repetir.

**Calendario:**

1. Antes, como infraestructura: escribir el vocabulario formal de IdA (las clases, las relaciones como NUTRITIVO y UTIL, los requisitos y las confianzas) como un lenguaje documentado, y diseñar el mecanismo de consulta asíncrona. Vale por sí mismo: mejora la observabilidad y es la condición previa de cualquier informante, sea un LLM, otro individuo o un humano.
2. Después de la fase 3: el uso de la biblioteca, cuando IdA ya sepa diagnosticar y poner a prueba hipótesis por sí misma. Encaja en la fase de los informantes de la HOJA\_MEDIO\_PLAZO, que ya incluye un LLM local como Componente lento. Antes de fijar fechas, comprobar la viabilidad: los PC del proyecto no tienen GPU, y un modelo local en CPU puede ser lento en la primera consulta (la caché solo ayuda en las repeticiones).

## Cambios propuestos a la HOJA y citas por verificar

Reparto acordado entre el director, el revisor y el autor (18/12/2026). El encargo de documentación puede correr en su propia carpeta mientras sigue el hito de la fase 2.

| Propuesta | Dónde | Cuándo |
| --- | --- | --- |
| 4. Prueba de generalidad | HOJA\_MEDIO\_PLAZO 5.0, con las reglas reforzadas (Perfil congelado, rasgos medidos, sin mundos de píxeles, mundos probados a la regresión) | Desde el cierre de la fase 2, como línea base; el mundo lo eligen el autor o el revisor |
| 1. Fase 2b: el contexto y la generalización | Fase nueva entre las fases 2 y 3: primero el valor dependiente del contexto (renovación ABA, la cámara en dos mundos); después la equivalencia adquirida, empezando por E3 | Tras el cierre de la fase 2 |
| 3. Abducción | Objetivo declarado de la fase 3, unido a R8, sin instrumento añadido | Fase 3 |
| 2. Inferencia transitiva | Fase de los informantes, en su versión social; en la fase 3, como mucho informativa, con el control de transferencia de valor | Más tarde |
| 5. Biblioteca externa | Fase de los informantes, con la caché en la clave de la regla d, la latencia en latidos lógicos y la viabilidad sin GPU comprobada antes | Tras la fase 3 |
| Vocabulario formal | HOJA\_DE\_RUTA, como infraestructura sin fecha; documentación y observabilidad, puede hacerlo Flash | Cuando se quiera |

Con este reparto, la fase 3 conserva lo suyo (la planificación, R8 con la abducción, R7 y la igualación demorada) y deja de estar sobrecargada.

**Citas que hay que verificar antes de escribirlas en la HOJA** (dadas de memoria):

- Shepard (1987, *Science*), la ley universal de la generalización. — **Verificada:** R. N. Shepard (1987), «Toward a Universal Law of Generalization for Psychological Science», *Science*.
- Honey y Hall (1989), la equivalencia adquirida en ratas. — **Verificada:** R. C. Honey y G. Hall (1989), «Acquired equivalence and distinctiveness of cues», *Journal of Experimental Psychology: Animal Behavior Processes*, 15(4), 338–346.
- Bouton (2004, *Learning & Memory*), el contexto y la extinción. — **Verificada:** M. E. Bouton (2004), «Context and behavioral processes in extinction», *Learning & Memory*.
- Von Fersen y otros (1991), la inferencia transitiva en palomas y la explicación por transferencia de valor; Davis (1992), en ratas; Paz-y-Miño y otros (2004, *Nature*), la versión social en arrendajos piñoneros. — **Verificadas:** L. von Fersen, C. D. L. Wynne, J. D. Delius y J. E. R. Staddon (1991), «Transitive Inference Formation in Pigeons», *Journal of Experimental Psychology: Animal Behavior Processes*, 17(3), 334–341; H. Davis (1992), «Transitive inference in rats (*Rattus norvegicus*)», *Journal of Comparative Psychology*, 106(4), 342–349; G. Paz-y-Miño C., A. B. Bond, A. C. Kamil y R. P. Balda (2004), «Pinyon jays use transitive inference to predict social dominance», *Nature*.
- Blaisdell y otros (2006, *Science*), ver frente a hacer en ratas, con réplicas discutidas después. — **Verificada:** A. P. Blaisdell, K. Sawa, K. J. Leising y M. R. Waldmann (2006), «Causal Reasoning in Rats», *Science*.
- Tomasello (1999), el efecto trinquete. — **Verificada:** M. Tomasello (1999), *The Cultural Origins of Human Cognition*, Harvard University Press.
- Sperber y otros (2010, *Mind & Language*), la vigilancia epistémica. — **Verificada:** D. Sperber, F. Clément, C. Heintz, O. Mascaro, H. Mercier, G. Origgi y D. Wilson (2010), «Epistemic Vigilance», *Mind & Language*, 25(4), 359–393.

## Precisiones del director (18/12/2026)

1. **La fase 2b, paso 1:** la respuesta demorada de la cámara solo se recupera si el aparato da una señal de fase (un rasgo que distinga la muestra de la respuesta, como la luz del aparato de Hunter); eso es una versión nueva del instrumento, que exige volver a validar R0–R2. La renovación ABA necesita además dos contextos distinguibles en cada mundo, que hoy no existen: otra pieza de instrumento.
2. **La fase 2b, paso 2:** la prueba de la equivalencia adquirida usa el diseño completo de cuatro clases (A y B con la consecuencia X, C y D con la consecuencia Y; después A con una consecuencia nueva Z; se compara la transferencia a B frente a D), para que una subida general o la novedad no pasen por transferencia. Y la regresión debe incluir una prueba de que lo generalizado es más débil y R2 lo corrige (por ejemplo, que una comida que se vuelve tóxica no lleve a evitar todas las comidas).
3. **MiniHack:** depende de NLE, que en Windows no funciona de forma nativa (hace falta WSL): comprobar la viabilidad en los PC del proyecto antes de elegirlo. Y, por honestidad, la ceguera ya no es completa: el director ha leído que es el mejor candidato. Si se elige, se escribe; si se quiere ceguera total, el revisor puede elegir otro sin decirlo.
4. **Deudas y techo de R11:** la deuda de R3/R4 en la cámara (F1-12) sigue en la fase 3. El techo de 1 en la recompensa de R11 se anota en `PENDIENTES.md` con su propia pregunta, para revisarlo al diseñar el paso 1 de la fase 2b, sin compromiso.

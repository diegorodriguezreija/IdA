# IdA — Visión a largo plazo: subjetividad, lenguaje y cuerpo físico

> **Estado: horizonte exploratorio, no vinculante.** Es una mezcla de visión y lluvia de ideas del autor (Diego Rodríguez Reija), no un plan aprobado. Orienta, pero no manda: el diseño vigente es [`DISENO_COMPONENTES.md`](DISENO_COMPONENTES.md) y la observabilidad, [`DISENO_OBSERVABILIDAD.md`](DISENO_OBSERVABILIDAD.md). El arquitecto añadió el 28/11/2026 la sección 7, con las implicaciones para el trabajo inmediato.

> **Nota de alcance y humildad.** Este documento complementa [`MARCO_TEORICO.md`](MARCO_TEORICO.md) y describe una visión exploratoria a medio y largo plazo, no capacidades actuales de IdA. Hablar de «subjetividad», «gustos», «aburrimiento» o «comunicación» refiere aquí a dinámicas funcionales implementables en software (valoración diferencial, saciedad de novedad, contraste de creencias), nunca a experiencia consciente ni a equivalencia con seres vivos.

## 1. En qué se diferencia IdA de los LLMs actuales

Para que el proyecto mantenga su identidad al entrar en terrenos de lenguaje y conocimiento, conviene fijar con claridad qué no es IdA. Un gran modelo de lenguaje (LLM) es una herramienta extraordinaria para procesar y generar texto, pero parte de un paradigma opuesto al de un organismo autónomo:

| Dimensión | LLM actual (paradigma asistente) | IdA (paradigma organismo) |
|---|---|---|
| Activación | Pasivo: solo existe cuando recibe un prompt externo. | Activo: tiene un latido continuo y actúa por iniciativa propia. |
| Motivación | Optimizado para ser útil y complacer al usuario en cualquier tema. | Regulado por su Soma, su Arquetipo, sus intereses (S2) y su incertidumbre (S3). |
| Subjetividad y aburrimiento | Sin gustos propios ni saciedad; responde con el mismo tono a cualquier pregunta. | Dos individuos con distinto carácter o linaje valoran el mismo tema de forma distinta; un tema que ya no sorprende pierde interés. |
| Epistemología | Conocimiento implícito y estadístico en pesos congelados; difícil de auditar o refutar en vivo. | Proposiciones explícitas con origen trazable (c_exp empírica frente a c_aut de autoridad), revisables ante contradicción. |
| Continuidad | Memoria limitada a la ventana de contexto o a recuperación externa (RAG). | Historia vital continua, consolidación y transmisión parcial al linaje. |
| Tiempo real | Genera tokens sin noción nativa de urgencia física. | Guillotina cooperativa: si el plazo vence, el cuerpo actúa con lo que tiene. |

El objetivo de IdA no es competir con un LLM en amplitud enciclopédica ni en fluidez verbal, sino explorar algo que los LLMs no tienen por diseño: un agente con cuerpo, historia, criterio propio e iniciativa.

## 2. El mundo de adquisición de conocimiento y los gustos propios

Hoy IdA ya cuenta con una base embrionaria para el conocimiento externo: el puerto hexagonal Biblioteca, el verbo LEER, la atención sostenida de Estudio y la distinción entre evidencia empírica (c_exp) y autoridad (c_aut). El siguiente salto es concebir un mundo epistémico donde el entorno no sea una cuadrícula física, sino un espacio de temas, fuentes e interlocutores.

### 2.1 Subjetividad sin programarla a mano

En lugar de obligar a IdA a aprender un temario fijo, el interés por unos temas u otros puede emerger de mecanismos ya presentes en la arquitectura:

- **Sesgo heredado:** el Arquetipo (apertura, responsabilidad, neuroticismo...) y el legado del linaje predisponen a prestar más atención a ciertos patrones o ámbitos.
- **Sesgo experiencial (S2):** los temas asociados a resoluciones satisfactorias de incertidumbre o a interacciones valiosas ganan Valor en S2; los que generan contradicciones estériles o no aportan nada nuevo pierden peso.
- **Saciedad y aburrimiento:** cuando un tema deja de reducir incertidumbre o de generar sorpresa, su saliencia cae de forma natural y el individuo cambia de foco por iniciativa propia.

### 2.2 Fuentes múltiples con distinta fiabilidad

En este mundo, IdA podría consultar distintas fuentes —bases locales, internet, un LLM local o el propio usuario humano— tratándolas a todas bajo la misma regla: ninguna fuente es verdad absoluta. Cada fuente tendría una fiabilidad inicial que IdA ajusta con la experiencia al detectar coherencias o contradicciones entre ellas. Preguntar al humano dejaría de ser un paso obligado y pasaría a ser una decisión de S3 cuando necesita resolver una duda o contrastar dos versiones opuestas.

## 3. El lenguaje como códec, no como cerebro

El mayor riesgo al conectar IdA con el lenguaje natural es que acabe convirtiéndose en un wrapper de un LLM y pierda su arquitectura cognitiva. Para evitarlo, se establece una frontera estricta inspirada en el Pilar 1:

- **El lenguaje interno es de IdA:** las creencias, dudas, valoraciones e intenciones viven como piezas y proposiciones estructuradas dentro del núcleo.
- **El LLM pequeño actúa solo como códec lingüístico:** su único papel —análogo en lo funcional a las áreas del lenguaje (Broca / Wernicke)— es decodificar lenguaje humano a proposiciones estructuradas que entren por S3 · Sentir · Comunicacion, y codificar una intención comunicativa de IdA en una frase comprensible para el humano.
- **El «qué decir» y el «por qué decirlo» son 100 % de IdA:** el códec nunca decide qué preguntar, si estar de acuerdo ni de qué tema hablar. Si IdA no tiene nada que preguntar o no le interesa la conversación, no habla.

## 4. El horizonte físico: IdA en un cuerpo real (Raspberry Pi)

El destino natural a largo plazo de esta arquitectura no es un videojuego, sino un cuerpo físico autónomo: por ejemplo, una Raspberry Pi montada sobre un chasis móvil (smart car kit) con cámara, sensores básicos y una estación de carga.

En un entorno físico real, las piezas que en simulación parecen abstracciones cobran sentido literal:

| Pieza de IdA | Equivalente físico en el robot |
|---|---|
| Interocepcion y Soma | Nivel real de batería, temperatura de CPU, estado de carga. |
| Recurso vital y Hogar | Base de carga eléctrica a la que debe aprender a regresar antes de agotarse. |
| Exterocepcion | Cámara + detección ligera local (p. ej., objetos conocidos o marcadores visuales) traducida a piezas en bruto. |
| `ida/cuerpos/robot/` | Nueva familia de cuerpos con primitivas motoras físicas (avanzar, girar, detenerse, acoplarse). |
| Guillotina cooperativa | Seguro de tiempo real: impide que el robot siga avanzando contra un obstáculo por quedarse pensando en S3. |
| Códec lingüístico + S2/S3 | Capacidad de acercarse al humano y hablarle para expresar una duda real, pedir ayuda o comentar algo que le llama la atención. |

Además, el coste computacional actual del núcleo de IdA (del orden de unos pocos milisegundos por latido en Python) hace viable que el cerebro cognitivo corra directamente en una Raspberry Pi sin depender de la nube.

## 5. Escalera de progreso deseado

Para llegar a ese horizonte sin perder el rigor ingenieril ni disparar la complejidad antes de tiempo, el camino natural sigue una progresión por capas:

1. **Cierre del ciclo actual (corto plazo):** completar la línea de observabilidad (Fase T), cerrar las brechas de la Fase B en Crafter (B5, B7, B1) y completar la validación independiente (V1, V2, M7) para consolidar la posición en External Knowledge.
2. **Validación en nuevos mundos discretos (medio plazo):** conectar MiniGrid (prueba de reutilización de `ida/cuerpos/cuadricula/` corrigiendo el núcleo solo de forma general, con la auditoría de generalidad de D20, V3) y TextWorld (demostrar que el núcleo funciona sin cuadrícula 2D).
3. **Motor epistémico y mundo de conocimiento (medio-largo plazo):** abordar M6 (motivación por reducción de incertidumbre) y construir el primer mundo de adquisición de conocimiento con gustos propios y códec lingüístico.
4. **Cuerpo continuo en simulación (largo plazo):** crear `ida/cuerpos/continuo/` (velocidad, ángulo, inercia, batería y base de carga en 2D) para resolver la capa motora y los reflejos físicos antes de tocar hardware.
5. **Encarnación física en Raspberry Pi (horizonte final):** conectar el mismo núcleo a sensores reales, cámara, motores y estación de carga, integrando la comunicación por voz/texto con el humano.

## 6. Dudas abiertas y retos a tratar en el futuro

Esta hoja de ruta abre preguntas difíciles que no tienen respuesta trivial y que conviene dejar registradas para investigarlas con método cuando llegue su turno:

1. **El problema del anclaje simbólico (Symbol Grounding):** Si IdA aprende una proposición leyendo texto («el agua daña la electrónica» o «una taza suele estar en la cocina»), ¿cómo conecta ese símbolo abstracto de S3 con lo que detecta su cámara física en Exterocepcion sin cablear un diccionario manual gigante?
2. **Contaminación del códec lingüístico:** Los LLMs locales están entrenados para ser serviciales, completar información que no se les pidió y suavizar contradicciones. ¿Cómo diseñar el códec para garantizar que traduce con fidelidad estricta y no inyecta sesgos, alucinaciones ni «personalidad de asistente» en las proposiciones de IdA?
3. **Punto de partida del mundo de conocimiento:** ¿Conviene empezar con un entorno cerrado y controlado (solo diálogo con el humano y una base local de hechos con contradicciones diseñadas para probar a S3), o exponer a IdA desde el inicio a fuentes abiertas y ruidosas como internet?
4. **Equilibrio entre profundidad y dispersión (gestión del aburrimiento):** Si la novedad decae demasiado rápido, IdA saltará de tema en tema sin consolidar nada; si decae demasiado lento, se quedará atrapado indefinidamente en un único asunto. ¿Cómo calibrar la saciedad epistémica para que emerja un ritmo sano de estudio y cambio de interés?
5. **Evaluación científica de la subjetividad:** En Crafter existe una Score objetiva. En un mundo de intereses propios y diálogo, ¿qué métricas permiten distinguir entre un agente que realmente desarrolla criterio, coherencia y curiosidad útil, frente a otro que simplemente divaga de forma aleatoria?
6. **Cuellos de botella físicos en Raspberry Pi:**
   - *Percepción frente a latido:* ejecutar visión por computador en la Pi puede tardar mucho más que el latido cognitivo; hará falta desacoplar la frecuencia de cámara de la frecuencia del organismo.
   - *Seguridad física fuera de la cognición:* además de la guillotina cooperativa, un robot real necesita reflejos de bajo nivel (p. ej., sensor de distancia/choque) que puedan frenar motores por debajo del ciclo cognitivo.
   - *Acoplamiento a la carga:* encontrar la estación y acoplarse físicamente es uno de los problemas clásicos más duros de la robótica casera; habrá que decidir qué parte resuelve el cuerpo (`ida/cuerpos/robot/`, como primitiva o sinergia motora) y qué parte decide el organismo.

## 7. Implicaciones para el trabajo inmediato (nota del arquitecto, 28/11/2026)

Lo que esta visión cambia de lo que viene ahora, sin comprometer nada más allá:

1. **«El mundo no piensa por el organismo» es requisito, no pulcritud.** Una cámara real no entrega rasgos ya valorados ni recorta lo que ve. B5, B7 y B8 con C7b ([`PENDIENTES.md`](PENDIENTES.md)) son el ensayo general de la encarnación. El trabajo de C1 (el cuerpo define el espacio, `Contexto.espacio`) es lo que permitirá `ida/cuerpos/continuo/` sin tocar el núcleo.
2. **B11 (la dopamina no modula nada) es la semilla de la subjetividad.** El aburrimiento y los gustos de la sección 2.1 salen de una dopamina que funcione: un tema deja de interesar cuando deja de producir errores de predicción, y la curiosidad sigue la reducción esperada de incertidumbre. B10 (activación separada del estrés) también: sin activación agradable no hay «interés». Las dos suben de prioridad en la fase B.
3. **Las fuentes con fiabilidad (2.2) necesitan telemetría que falta:** que el registro del latido diga la fuente de cada saber (`saber[].fuente`) y lo que se olvida (hecho `olvida`), en la sección 15.8 de `DISENO_OBSERVABILIDAD.md`. Conviene hacerlo antes de cualquier mundo de conocimiento.
4. **Una regla comprobable para el códec (duda 2):** en los tests, el códec debe poder sustituirse por un traductor determinista sin que cambie qué decide IdA preguntar, creer o decir. Si cambia, el LLM está contaminando el núcleo. Es el mismo espíritu que la equivalencia y la invariancia.
5. **Fuentes y otros individuos, un solo mecanismo:** para IdA, una fuente de conocimiento y otro individuo (sección 3.4 del Marco teórico) son lo mismo: informantes con una fiabilidad que se aprende.
6. **El robot tiene la arquitectura a favor:** el reflejo por debajo de la cognición encaja con D9 y D10 (la seguridad y las sinergias viven en el cuerpo, `ida/cuerpos/robot/`); el latido con plazo y guillotina ya separa pensar de actuar a tiempo; desacoplar la cámara del latido es la misma idea que la Onda copiada del latido anterior.
7. **Medir la subjetividad (duda 5):** hay criterio si la variación entre individuos (por carácter y linaje) es mayor que la de un mismo individuo en el tiempo; hay curiosidad útil si el saber ganado por unidad de estudio supera al de un explorador aleatorio en el mismo mundo. Ambas cosas se pueden medir con el Laboratorio, las grabaciones y D17.

## 8. Ideas del diseño original (2/12/2026)

No son tareas de la hoja de ruta. Son herramientas de diseño: se consultan al diagnosticar un problema o diseñar una solución, por si alguna da una solución más biológica y funcional.

### a) Las tres dimensiones de la Experiencia (decisión 24, `DISENO_COMPONENTES.md`)

- **Qué es:** reactiva = el presente (la Onda y la memoria a corto plazo); activa = el pasado (la Memoria semántica y episódica); proactiva = el futuro (expectativas, prospectiva, planes e imaginación). Hoy la reactiva es la más fuerte y la proactiva la más débil (O22: el modelo predictivo y los planes están apagados; S3 apenas predice ni refuta). Criterio: cada mejora dice a qué dimensión sirve, además de a qué sistema.
- **Referente biológico:** jerarquía temporal de la cognición (percepción/acción inmediata, memoria declarativa/episódica consolidada, y simulación prospectiva y planificación prefrontal-hipocampal).
- **Qué problema podría resolver:** evitar que todas las mejoras refuercen solo la capa reactiva, equilibrar las capacidades del organismo hacia la memoria y la anticipación, y hacer explícito qué dimensión temporal cubre cada cambio.

### b) El linaje y la herencia

- **Qué es:** existe en el código pero se apaga en las evaluaciones (`--sin-herencia`) para medir sin trampas. Pregunta de diseño: qué se hereda. Genética: predisposiciones (valores previos, umbrales, parámetros), no recuerdos. Cultural: conocimiento transmitido entre individuos. Una posible fase futura, L · Linaje, que entrará cuando un diagnóstico la pida.
- **Referente biológico:** la selección favorece a quien aprende mejor (efecto Baldwin: Hinton y Nowlan, 1987) y la transmisión cultural complementa la herencia genética sin mezclar recuerdos episódicos con predisposiciones innatas.
- **Qué problema podría resolver:** lo que un individuo no puede descubrir en una sola vida (por ejemplo, que la meta alimenta en MiniGrid sin manual) y las curvas de aprendizaje entre generaciones.

### c) El cuerpo como puente entre el núcleo y el mundo

- **Qué es:** lo elige y registra el mundo, porque es lo que ese mundo permite, pero hay familias de cuerpos compartidas entre mundos (la cuadrícula en Crafter y MiniGrid; el robot tendrá la suya). Lo que no depende de ningún mundo es el núcleo.
- **Referente biológico:** cognición encarnada (*embodied cognition*): la morfología y las capacidades sensoriomotoras del cuerpo median la relación entre el cerebro y el entorno.
- **Qué problema podría resolver:** reutilizar familias de cuerpos entre mundos distintos sin filtrar detalles específicos de un mundo hacia el núcleo.

### d) Consolidar la memoria según el momento

- **Qué es:** usar en cada momento la valoración de cada sistema (Core, S1, S2, S3) junto con el arousal de la Onda para decidir cuánto se graba en la memoria; cuantos más sistemas valoran el momento, más se consolida y mejor se recuerda o se predice después. No contradice «medir no es optimizar»: las constantes de O22 siguen siendo observación; esto es un mecanismo de plasticidad. Da sentido a B11: no basta conectar la dopamina; importa que el organismo recuerde más lo que fue significativo para varios de sus sistemas. Sitio natural: el laboratorio animal (fase A).
- **Referente biológico:** lo emocionante se recuerda mejor (amígdala y noradrenalina, McGaugh); marcado y captura sináptica (Frey y Morris); la dopamina abre el hipocampo a lo nuevo y relevante (Lisman y Grace).
- **Qué problema podría resolver:** dar prioridad de consolidación a los episodios y hechos relevantes para varios sistemas a la vez en lugar de grabar con igual peso experiencias triviales, haciendo que el aprendizaje de valor y predicción aproveche la señal dopaminérgica y el arousal.

### e) Las operaciones esenciales del pensamiento y los Componentes que piensan despacio

- **Qué es:** la base de IdA debe ofrecer las operaciones esenciales del pensamiento de los mamíferos como mecanismos generales, para que la capacidad pueda crecer sin límite añadiendo Componentes. Imaginar es generar lo que debería aparecer en la dimensión reactiva para alcanzar una meta, y comparar después con lo que de verdad aparece; ese contraste es aprendizaje.

  | Operación | En IdA | Estado (2/12/2026) |
  |---|---|---|
  | Atender | Onda, Saliencia, amplitud por etapa y admisión por relevancia (G3) | Fuerte; desde G3 el orden de llegada ya no decide quién cabe (aprobado por el autor (2/12/2026)) |
  | Valorar | S2, Valoracion | Bien |
  | Recordar | Memoria | A medias |
  | Predecir | Expectativas, ModeloDirecto | Débil (F1 apagado) |
  | Simular o imaginar | Prospectiva | Casi nada |
  | Encadenar medios y fines | Planificador de requisitos, al servicio de las necesidades (G3) | Cadenas cortas (G3: DoorKey 86–94 %, Unlock 100 %); desde G3-a aprende lo que estorba por contraste y lo suelta (UnlockPickup 10/10 en el diagnóstico corto; aprobado por el autor, 3/12/2026); desde G3-b explora manipulando lo que no sabe usar (aprende el efecto que no es de inventario, como abrir una puerta) y da planes parciales, primero lo que se lleva (medición final con manual: DoorKey, Unlock, UnlockPickup y KeyCorridorS3R1 100 %, S3R2 2 %; aprobado por el autor, 3/12/2026); falta predecir el efecto antes de probar (F1) |
  | Inhibir | Tribunal, plazo | Parcial |
  | Generalizar | s2.signo_primera lo mide | Parcial |

- **Componentes basados en LLM o en agentes:** la Onda funciona como un espacio de trabajo global; un Componente puede ser una regla o un modelo de lenguaje. Lo que permite crecer sin romper IdA es el contrato que cumple todo Componente, sea lo que sea por dentro: publica piezas con dueño, origen y confianza (ninguna fuente es verdad absoluta, sección 2.2); respeta el plazo y el coste (guillotina y amplitud); se mide igual que los demás (D17, O22); y compite en el Tribunal, no está por encima.
- **Pensar despacio sin detener el latido:** el latido nunca espera a un LLM. Las peticiones son asíncronas y pueden tardar muchos latidos en responder. El Componente que las use debe gestionarlas: cada petición lleva una «foto» de la situación (latido, contexto y para qué era); tiene condiciones de validez y caduca o se libera si la situación ya pasó; hay prioridad y orden entre peticiones y respeto del presupuesto de cuota; se guardan puntos de control para no perder resultados parciales; y cuando llega la respuesta, se comprueba si sigue siendo relevante antes de publicarla como pieza, con su origen, su confianza y su retraso.
- **Referente biológico:** espacio de trabajo global (Baars) y sociedad de la mente (Minsky); la imaginación construye escenas con la misma maquinaria que la percepción (Hassabis y Maguire) y permite el viaje mental en el tiempo (Suddendorf y Corballis); pensamiento rápido y lento (Kahneman); incubación y «¡eureka!» (Wallas; Bowden y Jung-Beeman); memoria prospectiva: intenciones a la espera que se activan cuando llega el momento.
- **Qué problema podría resolver:** dar a IdA la dimensión proactiva (predecir, imaginar, planificar) como mecanismos generales, e integrar en el futuro Componentes potentes pero lentos (LLM, agentes) sin perder el tiempo real, la legibilidad ni la regla de que todo compite en igualdad.

### f) Formas de pensar: el arbitraje entre sistemas (anotado en G3, 2/12/2026)

- **Qué es:** las formas de pensar (punto 4 de la hoja de ruta de `PENDIENTES.md`) son conjuntos de Componentes que se activan según las constantes de cada sistema. Una parte es el arbitraje entre sistemas: dar más control al sistema cuyas predicciones son más fiables en ese momento, medido por sus **errores de predicción** (lo que esperaba frente a lo que pasó), no por su propio indicador. G3 dejó el reparto de la atención por relevancia (D14, parte B), sin cuotas por sistema; el arbitraje sería el paso siguiente: que la relevancia de lo que propone cada sistema dependa de lo bien que viene acertando.
- **Referente biológico:** arbitraje por incertidumbre entre el control habitual y el dirigido a metas (Daw, Niv y Dayan, 2005); el córtex prefrontal arbitra según la fiabilidad de cada sistema (Lee, Shimojo y O'Doherty, 2014).
- **Qué problema podría resolver:** que S3 gane peso cuando sus planes aciertan (en MiniGrid, `s3.acierto_requisitos`) y lo pierda cuando fallan, y lo mismo S1 y S2, sin reglas fijas de prioridad.

### Ideas de la conversación de diseño del 8/12/2026 (g–l)

Salen de la parada de diseño tras G5 y del mapa del código ([`ARQUITECTURA_ACTUAL.md`](ARQUITECTURA_ACTUAL.md)). Como las anteriores, no son tareas: la hoja a medio plazo ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md)) dice a qué fase alimenta cada una. Estado: **idea** (sin diseñar), **diseñada** o **implementada**.

### g) Almacenes propios para lo activo y lo proactivo, indexados por la pieza que los evocó · fase 2 · idea

- **Qué es:** hoy solo la dimensión reactiva tiene almacén; lo activo y lo proactivo son barridos que se recalculan. La propuesta es que tengan su propia organización: `[id de la pieza evocadora][clase o id de lo evocado][datos]`, es decir, un índice asociativo («esto que vi me trajo esto otro»). La relación es de muchos a muchos, así que se guarda en los dos sentidos. Primer paso, barato y previo: que toda pieza activa o proactiva declare en `entradas` el id de la pieza que la evocó (hoy varias usan ids propios, como `"vaca|NUTRITIVO"`, y no lo hacen).
- **Referente biológico:** recuperación por claves y completado de patrones en el hipocampo (una pista parcial trae el recuerdo entero); reconsolidación: un recuerdo se modifica al evocarse (Nader, Schafe y LeDoux, 2000).
- **Qué problema podría resolver:** la trazabilidad (qué estímulo evocó cada recuerdo y cada expectativa) y aprender qué pistas sirven: reforzar la asociación que resultó útil y debilitar la que no, lo que también ayuda contra las supersticiones (R2, R4).

### h) Modos de pensamiento elegidos por la Regulación · fase 3 · idea

- **Qué es:** la Regulación ya decide en cada latido el plazo y la atención según el cansancio, el sueño y el peligro. Además elegiría el **modo**, que decide qué líneas de Componentes corren:

  | Modo | Cuándo | Qué corre |
  |---|---|---|
  | Alerta | Peligro o estímulo fuerte | Solo lo rápido y reactivo, con plazo corto |
  | Tarea | Hay un plan en marcha | Lo reactivo y la planificación |
  | Reposo despierto | Calma, nada nuevo, necesidades cubiertas | Reflexión: repasar episodios recientes, revisar planes que fallaron, imaginar alternativas |
  | Sueño | Cansancio | Consolidar y podar (existe hoy) |

  Hoy, en calma, el presupuesto que sobra apenas se usa (solo `Recuerdo` gasta «la potencia que sobra»); el repaso en calma (E6) está escrito y apagado. La regla no cambia: lo reactivo manda; los otros modos usan lo que sobra.
- **Referente biológico:** neuromodulación del modo global, como la noradrenalina, que pasa de explotar una tarea a explorar alternativas (Aston-Jones y Cohen, 2005); la red por defecto, activa cuando no hay tarea externa: recordar, imaginar, planear (Raichle, 2001; Buckner, 2008); repetición y recombinación de trayectorias en reposo despierto (Foster y Wilson, 2006).
- **Qué problema podría resolver:** dar uso al tiempo sin estímulos (reflexión e imaginación), y ordenar de forma biológica cuándo corre cada tipo de pensamiento, en lugar de correr todo siempre.

### i) Componentes que etiquetan lo suyo y un consolidador común · fase 2 · idea

- **Qué es:** cada Componente marca las piezas o episodios que le parecen importantes, con su propio criterio (un voto). Un consolidador común suma los votos por entidad (el mismo id), con un plus por arousal y por sorpresa, y decide qué se consolida. Ya es el patrón de D7 para algunos Componentes (`Amenaza`, `Requisito`, `Apetencia` y `MapaLocal` son dueños de su sección de memoria); el búfer diurno E1 (arousal más los Feedback de S1–S3) es un precedente apagado. Es la forma concreta de la idea d.
- **Referente biológico:** la memoria está distribuida (cada área guarda sus representaciones) y el hipocampo coordina la consolidación; lo emocionante se recuerda mejor (McGaugh); marcado y captura sináptica (Frey y Morris, 1997).
- **Qué problema podría resolver:** que se recuerde mejor lo que fue relevante para varios sistemas a la vez, sin un criterio único escrito a mano.

### j) Dos escalas de tiempo: lo rápido en cada latido y lo lento a lo largo de varios · fase 3 · idea

- **Qué es:** lo reactivo corre entero en cada latido. Lo lento (reflexionar, imaginar y, más adelante, un LLM) avanza poco a poco a lo largo de varios latidos, con su estado guardado, y **siempre se puede interrumpir** (un peligro lo para y se retoma después, o caduca). Es la misma vía para una reflexión interna y para una petición a un LLM: concreta el «pensar despacio sin detener el latido» de la idea e.
- **Referente biológico:** pensamiento rápido y lento (Kahneman); incubación (Wallas); memoria prospectiva: intenciones a la espera que se activan cuando llega el momento.
- **Qué problema podría resolver:** permitir pensamiento complejo sin perder el tiempo real.

### k) Líneas de procesamiento con nombre · fases 2 y 3 · idea

- **Qué es:** conjuntos ordenados de Componentes con nombre (por ejemplo, «huir», «manipular un objeto», «reflexionar»), activados por una condición (las piezas presentes, el modo de la idea h), y con cada activación registrada en el latido. Un Componente sin piezas de sus entradas no se procesa; para eso cada Componente debe declarar sus entradas (hoy 25 de 41 no lo hacen), lo que **no es gratis**: activa el filtro `activo()` y puede cambiar la conducta, así que se hace con la equivalencia como puerta.
- **Referente biológico:** circuitos especializados que se reclutan según la situación (bucles de los ganglios basales y la corteza).
- **Qué problema podría resolver:** legibilidad (saber qué pensó IdA en cada latido), ahorro de cómputo y una forma natural de implementar los modos (idea h).

### l) Componentes de mundo insertados con un ancla · cuando un caso real lo pida · idea

- **Qué es:** D21 permite Componentes de mundo. Hoy el montaje solo sustituye (mismo `tipo` y `preatentivo`) o añade al final. La propuesta es insertar con un ancla («después de `Objeto`») y que el montaje compruebe automáticamente que las entradas del nuevo Componente se producen antes y que su salida la lee alguien después. Solo cuando un caso real lo pida, no por adelantado.
- **Referente biológico:** una misma especie con adaptaciones locales a su entorno, sobre la misma base.
- **Qué problema podría resolver:** resolver lo propio de un mundo sin retorcer los mecanismos generales, y sin romper el orden de producción y lectura de piezas.

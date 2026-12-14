# Arquitectura actual de IdA: mapa y respuestas

> Preparado por el arquitecto director (8/12/2026) leyendo el código de `main` (`cc99b16`): `ida/nucleo/arquitectura.py`, `ida/nucleo/onda.py`, `ida/core/latido.py`, `ida/core/montaje.py`, `ida/nucleo/memoria/`, `ida/nucleo/mundo.py` y `doc-repositorio/componentes.toml`. Las descripciones de cada Componente son las de `componentes.toml` (campo `descripcion`), resumidas.

## 0. Resumen

- **75 elementos**: Componentes, estrategias y bibliotecas del cuerpo. Cada Componente produce **un tipo de pieza** y declara de qué tipos se alimenta (`entradas`).
- **El latido tiene 7 fases fijas.** Dentro de la cognición, S1 → S2 → S3; dentro de cada sistema, Sentir → Interpretar → Reaccionar → Actuar; dentro de cada etapa, tres barridos: **reactivo, activo y proactivo**.
- **Tu idea 2 ya existe en germen**: un Componente solo corre si hay piezas de alguna de sus entradas (`Componente.activo`). Pero 25 de los 41 Componentes no declaran entradas y corren siempre.
- **La Experiencia solo tiene almacén para la dimensión reactiva** (`ei`, `ev`, `acc`, `ef`). Lo activo y lo proactivo son *barridos* que escriben en ese mismo almacén, no almacenes propios.
- **Hay mucha memoria y mucho olvido ya escritos, pero apagados**: búfer diurno, consolidación al grafo, conceptos, reducción nocturna, repaso y reconsolidación (bloque E), y expectativas y planes (bloque F). Se apagaron porque no mejoraban la Score de Crafter. Con las pruebas animales merecen una segunda mirada antes de escribir nada nuevo.

## 1. Los Componentes, en el orden del latido

Notación: **Entrada → Salida** (tipos de pieza). «—» en la entrada significa que no declara ninguna y corre siempre. Clase: G general, O opcional (general, pero solo lo monta quien lo registra), C cuerpo (cuadrícula), M mundo.

### Fase 1–2 · Antes de la cognición (Core)
| Componente | Clase | Entrada → Salida | Qué hace |
|---|---|---|---|
| (metabolismo del Soma) | — | — | Desgaste de las constantes vitales y química (estrés, placer, dopamina) |
| `Regulacion` | G | Soma → plazo, amplitud, potencia | Fija el plazo del latido, cuántas piezas caben en la atención y cuánto arousal se puede repartir, según cansancio, sueño y peligro |

### Fase 3 · Core · Sentir (en bruto, sin coste de atención)
| Componente | Clase | Entrada → Salida | Qué hace |
|---|---|---|---|
| `Interocepcion` | G | Observación → `Interocepcion` | Cada constante vital con su valor y su cambio |
| `Propiocepcion` | G | Observación → `Propiocepcion` | La pieza «yo»: dónde está, hacia dónde mira, qué lleva |
| `Exterocepcion` | G | Observación → `Exterocepcion` | Una pieza por cosa percibida (clase, distancia, movimiento), sin saliencia |
| `Ambiente` | G | Observación → `Ambiente` | Condiciones del entorno (luz del día) |

### Fase 3b · Preatención (S1, exenta; solo modifica piezas de los sensores)
| Componente | Clase | Entrada → Salida | Qué hace |
|---|---|---|---|
| `Amenaza` | O (Crafter) | `Exterocepcion` → `Exterocepcion` (rasgo peligro) | Aprende qué hace daño, cuánto y desde dónde; estima el peligro de cada cosa; atribuye la causa del daño |
| `Valoracion` | G | `Exterocepcion` → `Exterocepcion` (nutritivo, recurso, novedad) | Anota si cada cosa es comestible o útil según la memoria; con espacio, el gradiente a la comida y la novedad de cada lugar |
| `Saliencia` | G | `Exterocepcion` → `Exterocepcion` (arousal) | La saliencia: lo más fuerte entre peligro, nutritivo y novedad. Decide qué entra antes en la atención |

### Fase 4 · Aprender del efecto de la acción anterior
No son Componentes en orden de etapa, sino ganchos `aprender` llamados por fases (D6): «vista» (`Localizacion`), «cuerpo» (`ModeloDirecto`, `MapaLocal`), «efecto» (`Apetencia`, `Requisito`) y «general». Además, el Core aprende proposiciones, la sorpresa y la curiosidad (sección 3). Fuera del latido, en `Organismo.vivir`, la fase «descanso» (`Consolidacion`) corre al dormirse y al final de la vida.

**Core · Memoria** (`CORE.Memoria`, fase 2, paso 0): Componentes del Core que solo aprenden. Viven fuera de los módulos, como `Regulacion`, en todos los mundos: no pagan atención, no cuentan operaciones del plazo lógico y no los corta la guillotina. `Memoria` sigue siendo el almacén; ellos deciden cuándo y con qué se la llama.

| Componente | Clase | Fase (D6) | Qué hace |
|---|---|---|---|
| `Localizacion` | G | «vista»: en `_aprender`, con experiencia, tras registrar la transición y antes de la fase «cuerpo» | La memoria de lo visto (B1): anota en `Memoria.donde` lo que está al alcance, lo que se ve lejos (si el cuerpo sabe dónde está) y lo obtenido tras un éxito de COGER, COMER o USAR |
| `Consolidacion` | G | «descanso»: al dormirse (antes de `al_dormir`) y al final de la vida | Al dormirse, con experiencia: `Memoria.consolidar` (olvido, registros, lugares, búfer y replay; con E4, la reducción nocturna) y, con E2, `consolidar_dia`. En los mundos sin sueño, `consolidar_dia` al final de la vida |

### Fase 5 · Cognición · S1 (supervivencia)
| Etapa | Componente | Clase | Entrada → Salida | Qué hace |
|---|---|---|---|---|
| Sentir | `Imagen` | G | `Exterocepcion`, `Interocepcion` → `Imagen` | Junta lo visto, el cuerpo y el resultado anterior en una imagen del instante |
| Interpretar | `Objeto` | G | `Imagen` → `Objeto` | Pasa a la atención los ~7 cuerpos más salientes; cada uno cuesta 1 de amplitud |
| Interpretar | `Supervivencia` | G | `Objeto`, `Interocepcion` → `Supervivencia` | Peligro de cada objeto según cercanía y número; el neuroticismo cambia la sensibilidad |
| Interpretar | `Apetencia` | O (Crafter) | `Objeto`, `Interocepcion` → `Apetencia` | Deseo de cada comestible según la necesidad del momento (aliestesia) |
| Interpretar | `Recinto` | M (Crafter) | `Propiocepcion` → afordancia | Dónde encerrarse para protegerse y cuánto cuesta |
| Interpretar | `MapaLocal` | C | — → mapa del cuerpo | Mapa de casillas vistas (libres, ocupadas, peligrosas) y qué hace cada acción con una casilla |
| Reaccionar | `Reflejo` | G | `Supervivencia` → `Reflejo` | Sobresalto si el peligro sube de golpe |
| Reaccionar | `Impulso` | G | `Supervivencia` → `Impulso` | Cada necesidad y el peligro, como impulso con intensidad |
| Reaccionar | `Feedback` | G | — → `Feedback` | ¿Bajaron las necesidades y el peligro? (la nota de S1) |
| Reaccionar | `Estrategia` | G | — → `Estrategia` | Elige, mantiene o abandona estrategias (frustración, gracia, enfriamiento). Estrategias de S1: Huir, Defenderse, Sobresalto, QuietoOHuir, Alimentarse, SeguirEnMovimiento; opcionales Afrontar y Proteger; de mundo SalirDelRecinto (Crafter), Defensa (mínimo, archivos) y AlimentarseConPrudencia (archivos) |
| Reaccionar | `Peticion` | G | — → `Peticion` | Pide a S3 lo que necesitan sus estrategias |
| Actuar | `Accion` | G | — → `Accion` (en `acc`) | Propone al Tribunal la acción de cada estrategia activa |
| Actuar | `Anticipacion` | G | — → `Expectativa` | Copia eferente: qué espera que cambie (contraste apagado por defecto, F1) |

### Fase 5 · Cognición · S2 (valor)
| Etapa | Componente | Entrada → Salida | Qué hace |
|---|---|---|---|
| Sentir | `Patron` | `Objeto` → `Patron` | Familiaridad de cada objeto y lo que la experiencia dice de su clase (barrido activo) |
| Sentir | `Emocion` | `Interocepcion`, `Patron` → `Emocion` | El estado afectivo que calcula el cuerpo |
| Sentir | `Recuerdo` | — → `Recuerdo` | Con la potencia que sobra, trae lo que la memoria asocia a lo visto (barrido activo) |
| Interpretar | `Sujeto` | `Patron` → `Sujeto` | Cada objeto como sujeto valorable |
| Interpretar | `Valor` | `Sujeto` → `Valor` | Valor en cuatro dimensiones: satisfacción, fuerza, afecto recordado, novedad |
| Reaccionar | `Exteriorizacion` | — → `Exteriorizacion` | Cómo expresa su afecto (no cambia acciones) |
| Reaccionar | `Impulso` | — → `Impulso` | Impulso de explorar (apertura × novedad; modulado por la curiosidad de M6) |
| Reaccionar | `Feedback` | — → `Feedback` | ¿Subió el placer y bajó el estrés? (la nota de S2) |
| Reaccionar | `Estrategia` | — → `Estrategia` | Explorar (frontera, probar lo no probado), Refugiarse, RecordarComida |
| Reaccionar | `Peticion` | — → `Peticion` | Pide a S3 |
| Actuar | `Accion`, `Anticipacion` | — → `Accion`, `Expectativa` | Como en S1 |

### Fase 5 · Cognición · S3 (verdad)
| Etapa | Componente | Clase | Entrada → Salida | Qué hace |
|---|---|---|---|---|
| Sentir | `Comunicacion` | G | `Exterocepcion` → `Comunicacion` | Lee mensajes que traen las cosas (texto de un fichero) |
| Interpretar | `Agente` | G | `Objeto` → `Agente` | Si cada objeto actúa por sí mismo o no |
| Interpretar | `Predicado` | G | `Agente` → `Predicado` | Describe lo que observa |
| Interpretar | `Proposicion` | G | `Agente` → `Proposicion` | Trae lo que sabe de cada clase presente, con confianza (barrido activo) |
| Interpretar | `Sentencia` | G | `Proposicion` → `Sentencia` | Encadena lo sabido con la situación |
| Interpretar | `Logica` | G | `Sentencia` → `Logica` | Combina y resuelve conflictos (evitar daño prevalece) |
| Interpretar | `Creencia` | G | — → `Creencia` | Cada saber con su estado (hipótesis, demostrada, refutada) y sus fuentes |
| Interpretar | `Requisito` | G | — → `Requisito` | Qué hace falta para cada acción y qué produce; dueño del almacén de requisitos |
| Reaccionar | `Intencion` | G | — → `Intencion` | Los «qué» deliberados: saber más y las metas del mundo |
| Reaccionar | `Impulso` | G | — → `Impulso` | Con lo que sabe con certeza, sube o baja los impulsos de cualquier sistema |
| Reaccionar | `Feedback` | G | — → `Feedback` | ¿Predice mejor que antes? (la nota de S3) |
| Reaccionar | `Estrategia` | G | — → `Estrategia` | EvitarLoPeligroso, ComerLoNutritivo, CogerLoUtil, Estudio, PerseguirMetas (con el balbuceo de G3-b y el juego de M6b); BuscarEnOtraCarpeta (archivos) |
| Reaccionar | `Prudencia` | M (archivos) | — → `Cautela` | Recuerda carpetas con comida dañina |
| Actuar | `Accion` | G | — → `Accion` | Como en S1 |

### Fase 6 · Core · Actuar
| Componente | Clase | Entrada → Salida | Qué hace |
|---|---|---|---|
| (traza de elegibilidad) | — | — | Marca lo presente al actuar, para que el efecto lo refuerce en el latido siguiente |
| `Tribunal` | G | `acc[Accion]` → `Decision` | Elige una acción: con estrés pesa la urgencia; en calma, la confianza; plus de continuidad |
| `Actuador` | G | `Decision` → efecto en el mundo | Ejecuta, a través del `Motor` del cuerpo (intención → primitivas) |
| `ModeloDirecto` | C | — → mapa del cuerpo | Aprende qué hace cada acción con el propio cuerpo |

### Fase 7 · Cierre (Core)
Indicadores del Soma, memoria rápida, búfer diurno (apagado), episodio; el `ef` pasa a ser el `ei` del latido siguiente y se guarda en la memoria a corto plazo (las últimas 8 ondas).

### Bibliotecas del cuerpo cuadrícula (no son Componentes)
`Geometria` (posiciones, vecinos, distancias, búsquedas), `BuscadorPosturas` (cómo quedar mirando a algo), `Motor` (intención → primitivas; juzga el éxito) y `Odometria` (dónde está sumando sus pasos).

## 2. Cómo se monta y se llama a los Componentes

**Montaje (una vez, al nacer; `ida/core/montaje.py`):** Core (verbos, Regulación, Tribunal, sensores, Actuar) → se quitan los opcionales que el mundo no nombra → Componentes del cuerpo → Componentes del mundo (`sustituye` y `añade`) → estrategias del mundo → preatención → comprobaciones → secciones de la Memoria.

**Llamada (cada latido):** cada `Modulo` (una etapa de un sistema) hace tres pasadas sobre sus Componentes, primero todos los reactivos, luego los activos y luego los proactivos; antes de cada llamada mira `comp.activo(onda)` (¿hay piezas de alguna de sus entradas en `ei`, `ev` o `acc`?) y pasa por la guillotina.

### Tu idea 1: Componentes de un mundo entre dos generales, o con el mismo nombre

**Lo que ya existe:**
- **Mismo nombre: sí**, con `sustituye`. El mundo da un sustituto para la clase general, y el montaje exige que produzca **el mismo tipo de pieza** y que sea igual de preatentivo. Así lo hace `AlimentarseConPrudencia` en archivos.
- **Entre dos generales: no.** `añade` siempre pone el Componente **al final** de su etapa, en el orden declarado.

**Mi opinión:**
- **Sustituir con el mismo nombre está bien como está.** Es D21, paso 3. La regla de «mismo tipo de pieza» lo protege, porque quien consume esa pieza no se entera del cambio. El riesgo es de legibilidad: el mismo nombre se comporta distinto según el mundo. Lo compensa el mapa (`componentes.toml`), que ya lo registra.
- **Insertar en medio: útil, pero solo con un ancla y con comprobación.** El orden importa (quien produce una pieza debe correr antes que quien la lee), así que la forma segura sería «después de `Objeto`», y que el montaje compruebe que el nuevo Componente tiene sus entradas producidas antes y que su salida la lee alguien después. Es poco código y muy verificable. Lo haría solo cuando un caso real lo pida, no por adelantado.

### Tu idea 2: no procesar lo que no tiene piezas, y conjuntos de Componentes

**Lo que ya existe:** `Componente.activo()` hace exactamente eso: si ninguna de sus entradas tiene piezas, el Componente no corre. Pero 25 de los 41 Componentes no declaran entradas y corren siempre: sobre todo los de Reaccionar y Actuar, Recuerdo, Creencia y Requisito.

**Conjuntos o líneas de procesamiento:** no existen. Lo más parecido es que los opcionales se montan o no **por mundo**, de forma fija. La idea está anotada como el punto 4 de la hoja de ruta antigua («formas de pensar: conjuntos de Componentes que se activan según las constantes de cada sistema»), y se relaciona con el arbitraje de la idea f de VISION.

**Mi opinión:** es una buena idea y encaja con la biología (redes que se reclutan según la tarea). Dos fases:
1. **Pronto, pero con cuidado**: que cada Componente declare de verdad sus entradas. Ahorra cómputo, hace explícito quién depende de quién y permite dibujar las líneas de procesamiento a partir del código. **No es gratis** (corrección del revisor, 8/12): declarar entradas activa el filtro `activo()`, así que un Componente que hoy corre siempre dejaría de correr cuando no hay piezas de sus entradas, y eso puede cambiar la conducta. Se hace con la equivalencia como puerta; si algo cambia, es un paso de conducta.
2. **Después**: líneas con nombre (por ejemplo, «línea social» o «línea del lenguaje») que se activan por condición. Las condiciones pueden ser «hay piezas de tal tipo» (determinista y legible) o «el sistema X viene acertando» (el arbitraje de la idea f). Empezaría por la primera.

El riesgo de las líneas que se encienden y se apagan solas es la depuración: una conducta puede depender de si una línea estaba activa. Por eso conviene que cada activación quede en el registro del latido.

## 3. Mecanismos fuera de los Componentes

Sí, hay bastantes, y casi todos tienen buenas razones para estar donde están, pero conviene tenerlos a la vista:

| Dónde | Mecanismo |
|---|---|
| `ida/core/latido.py` | Aprender del efecto: proposiciones, sorpresa y RPE (`_aprender`); atribución del daño por contigüidad (L1); aprender del final del episodio (L3) y de la muerte; contraste de expectativas (F1, apagado); **curiosidad** de M6 (`_curiosidad`); **dopamina tónica** de la frustración (`soma.aprender_ritmo`); sueño y despertar (`_dormir`); indicadores; memoria rápida; búfer diurno; **formación de episodios** (`_episodio`); sueño ineludible por agotamiento |
| `ida/nucleo/soma.py` | Metabolismo, química (estrés, placer, dopamina), afecto, curiosidad y ritmo esperado |
| `ida/nucleo/memoria/` | Aprendizaje de proposiciones (confirmar y refutar), manual como autoridad, herencia y legado, **incertidumbre única** (M6-1) y reapertura, olvido y consolidación al dormir (el almacén; desde la fase 2, paso 0, quien decide cuándo es `Consolidacion`), mecanismos E y F |
| `ida/sistemas/estrategia.py` | Ciclo de vida de las estrategias: progreso, agotamiento, frustración, gracia y enfriamiento |
| `ida/core/actuar/tribunal.py` | La decisión, el plus de continuidad |
| `ida/cuerpos/cuadricula/` | Motor (sinergias y juicio de éxito), odometría, frontera, rutas que evitan el peligro (G4a), mirar al girar |
| `ida/nucleo/linaje.py`, `ida/historico.py` | Arquetipo, linaje y retención de generaciones |

Lo más relevante para el diseño: **la curiosidad, la dopamina tónica, la atribución y la formación de episodios viven en el Core, no en Componentes**. Así no compiten ni se ven en el mapa como piezas, y es difícil cambiarlos por mundo o activarlos por línea. Para la Fase 2 (memoria), la formación de episodios y la consolidación deberían pasar a Componentes con dueño, como ya se hizo con Requisito o Apetencia. El sueño con la consolidación y la memoria de lo visto ya pasaron, sin cambiar la conducta, a `Consolidacion` y `Localizacion` (`CORE.Memoria`; fase 2, paso 0).

## 4. Configuración y parametrización, además de `Perfil`

| Elemento | Qué configura |
|---|---|
| `Perfil` (por mundo) | Tiempo real, plazo base, amplitud, perfil de memoria, sueño, hogar, umbrales de episodio, memoria a corto plazo, necesidades, intenciones, reflejo, estrategias (gracia, ritmo esperado, enfriamiento) |
| `MecanismosMemoria` (dentro de Perfil) | Interruptores de los bloques E y F: búfer, consolidación, conceptos, reducción nocturna, evocación, repaso, tasa de herencia, expectativas (F1) y planes (F2). **Todos apagados en todos los mundos** |
| `Escala` (dentro de Perfil, D15) | Constantes de escala del mundo: daño previo, reserva, costes, alcance del gradiente |
| `Necesidad` | Cada necesidad declarada y cómo se calcula su déficit |
| `Registro` (del mundo) | Qué se monta: Componentes (`añade` y `sustituye`), estrategias, opcionales y cuerpo |
| Cuerpo | Locomoción (directa o por giro), sinergias, primitivas |
| `Arquetipo` | Rasgos de carácter: apertura, responsabilidad, neuroticismo, extraversión, umbral de miedo |
| Manual del mundo (`*_manual.json`) | Conocimiento de partida: proposiciones, requisitos, metas, plantillas de misión (D19) |
| `OPCIONES` (por mundo) | Opciones de ejecución que muestran la antesala y la línea de comandos |
| Constantes de clase con dueño (D18.3) | Por ejemplo `PELIGRO_LUGAR`, `REAPERTURA`, `PESO_HERENCIA`, `CONFIANZA_MANUAL`, `AMPLITUD_ACCION`, capacidades de memoria (`MAX_NODOS_MAPA` 200, `MAX_INSTANCIAS` 500…) |
| `componentes.toml` | El mapa (destino, clase, decisión, análogo): no configura la ejecución, la documenta y la comprueba |
| Herramientas | Banderas de medición: `--plazo-logico`, `--manual-ablacion`, `--herencia`, `--semilla-reservada`… |

## 5. Cómo se organizan los datos de la Experiencia

**Dimensión reactiva (la única con almacén).** La Onda de cada latido tiene cuatro derivadas, cada una con la forma `[tipo de pieza][id] → Pieza`:
- **`ei`**: el estado inicial, que es el `ef` del latido anterior, de solo lectura;
- **`ev`**: lo percibido e interpretado ahora (cuesta atención);
- **`acc`**: las acciones candidatas (cuestan atención);
- **`ef`**: el estado final, el registro de todo, con la `Accion` ejecutada.

Además, la **memoria a corto plazo** guarda las últimas 8 ondas (`ef`).

**Dimensiones activa y proactiva: son barridos, no almacenes.** Cada Componente tiene tres métodos: `reactiva`, `activa` (recuperar experiencia) y `proactiva` (anotar expectativas). Lo que producen cae en las mismas derivadas. Por ejemplo, `Recuerdo`, `Patron` y `Proposicion` (barrido activo) emiten piezas en `ev`, y `Anticipacion` (barrido proactivo) escribe `Expectativa` en `ef`, que el latido siguiente lee en `ei`. No hay un `ea` ni un `ep` separados.

**Trazabilidad: existe, pero solo se usa en parte.** Cada pieza lleva `entradas` (los id o tipos que la causaron), `origen` (quién la emitió primero), `sistema` y `registro` (quién la modificó y cuándo). Por ejemplo, `Supervivencia` y `Valor` ponen como entrada el id del objeto, y una acción lleva su origen (impulso y estrategia) hasta `ef`. Así que **sí se puede saber, en muchos casos, qué pieza reactiva evocó a una activa**. Pero no es sistemático: varias piezas activas (los recuerdos, las proposiciones traídas) usan ids propios (`"vaca|NUTRITIVO"`) y no apuntan siempre a la pieza del objeto que las evocó.

**Lo que propongo para la Fase 2:** que toda pieza activa o proactiva declare en `entradas` el id de la pieza reactiva que la evocó. Es barato y daría exactamente lo que preguntas: el grafo «esto se vio → esto se recordó → esto se esperó».

## 6. Almacenar recuerdos de forma autónoma: qué hay y qué propongo

**Lo que hay hoy:**
- **Memoria rápida**: cada latido, las K piezas de mayor arousal, a un búfer (K según el perfil de memoria).
- **Episodios**: se abren con arousal alto, sorpresa o un cambio de vitalidad, y se cierran con calma, sueño, muerte o una longitud máxima. Guardan trayectoria, acciones, arousal máximo y un balance (resuelto o no).
- **Proposiciones y requisitos**: se aprenden del efecto de cada acción.
- **Búfer diurno** (E1, apagado): puntúa cada pieza con su arousal **más el feedback del latido (la suma de las notas de S1, S2 y S3)**, guarda las mejores, y al dormir las pasa a un grafo semántico (E2), relacionando las que coincidieron en el mismo latido.

O sea: **la idea de usar los indicadores de cada sistema para decidir qué se graba ya estuvo implementada (E1 y E2)**, en una versión simple, y se apagó porque no subía la Score de Crafter. Las constantes de O22 son hoy solo observación.

**Lo que propongo para la Fase 2** (idea d de VISION más tu idea del mismo id):
- **Unidad**: la **entidad** (el mismo id a través de los tipos de pieza) dentro de un **episodio**.
- **Relevancia de una entidad en un latido**: cuántos sistemas la han valorado y con qué fuerza. Por ejemplo, la suma, por sistema, del arousal máximo de sus piezas con ese id, multiplicada por (1 + |nota de ese sistema en el latido|), más un plus si hubo sorpresa. Es justo el «plus a las piezas con alto arousal del mismo id» que propones, y es lo que hace la biología: se recuerda mejor lo que movió a varios sistemas a la vez (McGaugh; marcado y captura sináptica, Frey y Morris).
- **Dónde se guarda**: memoria episódica (episodios con sus entidades relevantes) y consolidación al dormir o al morir hacia la semántica (proposiciones). El legado sale solo de lo consolidado.
- **Cómo se comprueba**: con su prueba animal, el realce emocional de la memoria (lo vivido con alta activación se recuerda mejor y más tiempo).

No fijaría la fórmula ahora: sería una hipótesis del diseño de la Fase 2, escrita antes de medir.

## 7. La estructura `[tipo][id][datos]` y el mismo id

Es exactamente la estructura actual, y tu intuición original sigue viva: el tipo de pieza puede ser **intrínseco** (`Objeto`, `Exterocepcion`) o **relacional** (`Supervivencia`, `Valor`, `Apetencia`: la relación de esa cosa con un sistema), y **el mismo objeto conserva su id** en todos los tipos. Por ejemplo, `vaca_3` aparece como `Exterocepcion[vaca_3]`, `Objeto[vaca_3]`, `Supervivencia[vaca_3]` y `Valor[vaca_3]`.

Esto hace que tu propuesta sea **barata de implementar**: agregar por id a través de los tipos ya es posible sin cambiar ninguna estructura. Hoy nadie lo hace: la memoria rápida y el búfer diurno puntúan pieza a pieza, no entidad a entidad.

## 8. Limpieza y poda de lo almacenado

**Lo que hay** (todo al dormir, salvo los límites de tamaño):
- Hipótesis olvidadas si tienen más de 150 latidos sin actualizar y confianza < 0,4; lo demostrado no se olvida.
- Recuerdos olvidados si se vivieron una sola vez, con media pequeña y hace más de 200 latidos.
- Aristas del mapa de lugares olvidadas, y del búfer solo sobrevive lo de arousal ≥ 0,85.
- Límites de tamaño: mapa de 200 nodos, 500 instancias, modelo de 1000 entradas, 30 días.
- Reducción nocturna proporcional con poda (E4, apagada); retención de 20 generaciones en el linaje.

**Dos huecos que importan ahora:**
1. **MiniGrid no duerme** (`duerme=False`), así que en MiniGrid **no se olvida nada** dentro de la vida: todo el olvido ocurre al dormir.
2. **«La pared es útil» se queda en 0,405**, justo por encima del umbral de olvido (0,4). Aunque durmiera, no se olvidaría. Es una pista directa para el pendiente B16 y para la regla R2 de la hoja a medio plazo.

## 9. Lo que conviene rescatar del diseño original

Para que la idea original no se diluya, y sin meter nada con calzador:
1. **Revisar los mecanismos de memoria apagados (bloques E y F) con las pruebas animales antes de escribir nada nuevo.** Se juzgaron solo por la Score de Crafter; buena parte de lo que necesita la Fase 2 (búfer por relevancia, consolidación, reducción nocturna, reconsolidación, expectativas) ya está escrito.
2. **Dar almacén y trazabilidad a las dimensiones activa y proactiva**, como en tu diseño: que lo recordado y lo esperado apunten a lo que lo evocó (sección 5).
3. **La relevancia por entidad y por sistemas**, con el mismo id (secciones 6 y 7).
4. **Declarar entradas en todos los Componentes**, con la equivalencia como puerta (ver sección 2), y, más adelante, las líneas de procesamiento (sección 2).
5. **Pasar a Componentes los mecanismos del Core que deciden conducta** (curiosidad, episodios, consolidación), para que se vean, se midan y se puedan sustituir.

## 10. La periferia del organismo (decisión del autor, 10/12/2026)

Los sensores y los actuadores son del organismo conectado a un mundo, no de la IdA base ni del mundo. El adaptador de cada mundo mezcla hoy dos papeles: el **entorno** (el estado y la física del mundo) y la **periferia del organismo** (la transducción a señales en bruto y los efectores). La regla «el mundo percibe; IdA piensa» se lee como **«la periferia transduce; el organismo interpreta y valora»**: la periferia puede procesar sin valorar (como la retina detecta bordes y movimiento; por ejemplo, el rasgo en bruto «agente» de lo que se mueve solo en MiniGrid), pero nunca dice «peligroso» ni «útil». Los vitales que hoy entrega el mundo serían, biológicamente, interoceptores del organismo. No se refactoriza ahora: se aplica a los mundos nuevos y a la percepción futura.

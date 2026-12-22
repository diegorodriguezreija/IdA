# Hoja de ruta a medio plazo de IdA

> **Versión 2 del arquitecto director (8/12/2026)**, con la revisión doble del segundo arquitecto incorporada. **Aprobado por el autor (8/12/2026)**, con las seis decisiones de la sección 9. Es el puente entre el horizonte ([`VISION.md`](VISION.md), [`MARCO_TEORICO.md`](MARCO_TEORICO.md)) y el trabajo de cada día ([`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md)). Cuando se apruebe, la hoja de ruta corta seguirá mandando sobre el orden inmediato, pero cada paso dirá a qué parte de este documento sirve.

## 1. Para qué sirve este documento

El objetivo de IdA no es una cifra en un banco de pruebas: es reunir, como mecanismos generales, los que en la biología hacen florecer la inteligencia de los mamíferos. Las cifras sirven para comprobar que un mecanismo funciona; el objetivo es el mecanismo.

Este documento fija cuatro cosas:
1. **Dónde estamos**, por dimensión de la Experiencia (decisión 24): qué hay y qué falta.
2. **El modelo de conocimiento**: la pieza sin diseñar que explica los cinco resultados a medias de la última semana, escrita como una lista corta de reglas que todo mecanismo debe cumplir.
3. **Cómo se comprueba un mecanismo**: las pruebas animales, con un criterio fijo.
4. **Una secuencia de pocos pasos grandes**, cada uno con la dimensión a la que sirve, y unos requisitos que valen para todos.

## 2. Dónde estamos (8/12/2026)

| Dimensión | Estado | Lo que hay | Lo que falta |
|---|---|---|---|
| **Reactiva** (el presente) | Fuerte | Onda con amplitud y plazo; Tribunal; atención por relevancia (G3); frustración (paso 3); peligro conocido en las rutas y mirar antes de avanzar (G4a) | Arbitraje entre sistemas por la fiabilidad de sus predicciones (idea f) |
| **Activa dentro de la vida** (el pasado reciente) | Parcial | Mapa de lugares y memoria de lo visto; proposiciones con confianza; requisitos de medios y fines; curiosidad y juego con objetos (M6). **Escritos pero apagados:** búfer por relevancia (E1), consolidación (E2), reducción nocturna (E4), evocación y reconsolidación (E5), repaso en calma (E6) | Memoria de trabajo con capacidad y olvido; memoria episódica; consolidación por relevancia (idea d); **olvidar lo que no sirve** (todo el olvido ocurre al dormir, y MiniGrid no duerme) |
| **Activa entre vidas** (el linaje) | Parcial, y con un defecto conocido | Legado de lo aprendido al morir (paso del linaje); la experiencia corrige al manual (T). **Evaluación reservada (3100–3109): el linaje aprende a evitar la lava, corrige el hecho falso y transfiere a una tarea no vista** | Que lo heredado no apague la exploración (DoorKey y Unlock con herencia: de 169 y 85 éxitos a 0; L2c recupera la mayor parte); que las hipótesis heredadas no crezcan sin límite |
| **Proactiva** (el futuro) | Casi vacía | Planes cortos de requisitos; expectativas que apenas refutan | Predecir el efecto antes de probar (F1); imaginar; **distinguir «no sé cómo» de «no sé dónde»** al planificar; la dopamina que module (B11) |
| **Identidad** | Débil | Arquetipos; legado por linaje | El arquetipo cambia el 2–5 % de las decisiones; sus rasgos solo llegan a las decisiones a través del peligro, porque ningún otro mecanismo los lee |

**Cifras de referencia vigentes:** Crafter, evaluación reservada 20,74 % ± 0,60 por semilla (20,80 % [20,31; 21,26] con todos los episodios) frente a 17,49 % publicado ([`CIERRE_G5.md`](historico/CIERRE_G5.md)); MiniGrid, evaluación reservada de G5 ([`G5_RESULTADOS.md`](historico/G5_RESULTADOS.md)); linaje, evaluación reservada ([`LINAJE_RESULTADOS.md`](historico/LINAJE_RESULTADOS.md)).

## 3. El modelo de conocimiento

### 3.1 El problema

Cinco resultados recientes, cada uno con un diagnóstico bueno y un arreglo a medias:

| Paso | Síntoma | Diagnóstico |
|---|---|---|
| M ([`PASO_TESTIMONIO_META.md`](historico/PASO_TESTIMONIO_META.md)) | Con medio manual, IdA rinde peor que sin manual | Saber la meta sin los medios apaga el juego con objetos |
| M2 (`PASO_M2.md` (rama `conducta/meta-m2`)) | El arreglo de M cuesta en KeyCorridorS3R2 | No es frustración; la llave no está a la vista. Sin atribución clara |
| L2b (`PASO_L2B.md` (rama `conducta/linaje-l2b`)) | Con herencia, DoorKey y Unlock caen a 0 | Se heredan los medios (requisitos) y la curiosidad deja de probarlos |
| L2c (`PASO_L2C.md` (rama `conducta/linaje-l2c`)) | Recupera casi todo, pero no todo | Lo heredado vuelve a probarse; la llave llega unos 20 pasos más tarde, sin causa conocida |
| B16 ([`PENDIENTES.md`](PENDIENTES.md)) | Las hipótesis heredadas crecen sin límite | Un fallo nunca refuta «útil»; además, USAR sin efecto cuenta como éxito (un error de medida del cuerpo, no de diseño) |

No son cinco defectos: es una pieza sin diseñar. IdA tiene **tres fuentes de conocimiento** (lo que vive, lo que hereda y lo que le dicen) y cada mecanismo las trata a su manera: umbrales de creencia de 0,5, pesos que solo suben, una incertidumbre que vale 0 en cuanto algo es «conocido», venga de donde venga. Cada arreglo choca con otro porque no hay reglas comunes.

### 3.2 Las reglas

Todo mecanismo que guarde, combine, use, olvide o herede conocimiento debe cumplir estas reglas. Cada una tiene su prueba animal clásica, que sirve a la vez de explicación y de forma de comprobarla (sección 4).

Las reglas son, de momento, **la dirección del diseño**. Cada una pasa a ser no negociable (en `DISENO_COMPONENTES.md`, igual que D17–D21) cuando el código la cumple y su prueba animal lo demuestra. Una regla obligatoria que el código incumple solo crea deuda.

| # | Regla | Prueba animal | Estado hoy |
|---|---|---|---|
| R1 | **Toda creencia lleva fuente, confianza y peso.** Fuentes: vivida en esta vida, heredada o dicha (manual, y más adelante otros informantes) | — (base de las demás) | Parcial: proposiciones sí; los requisitos no distinguen lo vivido de lo heredado (L2c añade `por_vivir`) |
| R2 | **Confirmar y refutar son simétricos: un fallo también cuenta.** La extinción es un aprendizaje nuevo, no un borrado | Extinción y recuperación espontánea (Pavlov, 1927; Bouton, 2004) | **Sí** (bloque 1, `3b9e478`): lo inhibitorio va aparte, no resta de lo excitatorio y decae con el tiempo del organismo. En la cámara, recuperación espontánea con disociación por ablación y variante reservada; en MiniGrid no se ve por el techo de la prueba |
| R3 | **La incertidumbre que usa la curiosidad sale de lo vivido.** Lo heredado guía los planes, pero se practica | Aprendizaje por instinto (Gould y Marler, 1987) | Parcial: L2c, parte A, en su rama. **Alcance: solo lo heredado.** Lo dicho (el manual) sigue bajo R5; extender R3 al manual cambiaría la conducta con manual en todas las tareas y es una decisión aparte, de la fase de informantes |
| R4 | **Lo heredado sin demostrar es un previo que se desvanece** si no se confirma; no se acumula entre generaciones | Superstición (Skinner, 1948), como lo que hay que evitar; la herencia transgeneracional que se borra activamente tras 3–5 generaciones (Houri-Ze'evi y otros, 2016, en *C. elegans*) | **No**: el peso crece en cada generación (DoorKey hasta 10,35; Crafter `place_table UTIL` hasta 22,5) |
| R5 | **Lo demostrado manda sobre lo dicho;** lo dicho vale cuando hay duda | Copiar cuando hay incertidumbre (Laland, 2004; Galef) | **Sí, como regla fija** (paso T). No es todavía una fiabilidad aprendida por fuente; eso llega con los informantes |
| R6 | **Lo letal se aprende de una vez y se atribuye a lo contiguo** | Aversión condicionada (Garcia y Koelling, 1966) | **Sí**: L1 y el linaje en la lava |
| R7 | **No se atribuye a algo lo que otra causa ya explica** | Bloqueo (Kamin, 1969) | Sin probar; relacionado con las supersticiones y con B13 |
| R8 | **Saber la meta no apaga la búsqueda de los medios;** «no sé cómo» pide manipular y «no sé dónde» pide buscar | Tareas de medios y fines (Köhler, 1925); fases de búsqueda y de manejo (Craig, 1918) | **No**: M y M2. Es planificación (dimensión proactiva) |
| R9 | **El entorno se aprende también sin recompensa** y se usa cuando hace falta | Aprendizaje latente (Tolman y Honzik, 1930) | Probablemente sí (mapa y memoria de lo visto); sin prueba |
| R10 | **Olvidar es parte de aprender.** Lo no confirmado decae con el tiempo; el descanso consolida lo relevante y poda lo demás | Curva del olvido (Ebbinghaus, 1885); consolidación durante el sueño (Stickgold, 2005; Diekelmann y Born, 2010) | **No en MiniGrid**: todo el olvido ocurre al dormir y MiniGrid no duerme (`duerme=False`); además, «la pared es útil» se queda en 0,405, justo por encima del umbral de olvido (0,4), porque R2 no se cumple. En Crafter, parcial: «vaca NUTRITIVO» se queda en 0,405 durante 12 generaciones (31h) |
| R11 | **Lo que produjo un efecto valioso tiende a repetirse.** El peso de una experiencia depende de la sorpresa que trae (el error de predicción), no de un contador fijo | Ley del efecto (Thorndike, 1898); condicionamiento operante (Skinner, 1938); error de predicción de la recompensa (Schultz, Dayan y Montague, 1997) | **Sí** (bloque 1 y paso 1c): valor de la acción gradual, con el error de predicción y por necesidad. Adquisición en el laboratorio de MiniGrid y en la cámara, con ablación y variante reservada |

R2, R3, R4 y R10 están en la raíz de L2b, L2c y B16. R8 está en la raíz de M y M2, y pertenece a la dimensión proactiva, así que va después (sección 5). R11 está en la raíz de la falta de adquisición que mostró el laboratorio animal (paso 0): sin adquisición, R2 no tiene sobre qué actuar. R11 y R2 se diseñan juntas, para que la adquisición no fije por defecto una extinción por borrado.

**Sobre R10 y los mundos sin sueño.** En los animales el olvido no espera al sueño: decae con el tiempo desde la última vez que se usó, y el sueño consolida y poda. La propuesta del director es separar las dos cosas: **el decaimiento, continuo** (por tiempo sin confirmar, en cualquier mundo), y **la consolidación y la poda, en un momento de descanso**. En Crafter ese momento es dormir; en un mundo sin sueño, el cierre de cada episodio interno de IdA (los que abre el arousal y cierra la calma: un descanso dentro de la vida; en MiniGrid, cada episodio del entorno es una vida entera) y, además, el final de la vida para el legado. Qué hace de descanso en cada mundo es un parámetro del mundo (D21), no del núcleo. Se decide en el paso de R10 con su prueba, no aquí.

## 4. Las pruebas animales como forma de comprobar un mecanismo

**Qué son.** Cada prueba es un mundo diminuto, construido sobre MiniGrid, que se ejecuta en segundos y mira una sola cosa. Ejemplos:
- **Ley del efecto (R11):** una acción sobre un objeto produce comida. ¿La repite IdA, y cada vez antes?
- **Extinción (R2):** un objeto que daba efecto deja de darlo. ¿Deja IdA de intentarlo? ¿Lo vuelve a intentar tras una pausa (recuperación espontánea)?
- **Superstición (R4):** un efecto que aparece al azar, sin relación con lo que hace. ¿Se fija la creencia a lo largo de las generaciones?
- **Instinto (R3):** el linaje hereda «la llave abre la puerta». ¿La hija la prueba y la usa, o deja de explorar?
- **Olvido (R10):** algo que se aprendió y no vuelve a confirmarse. ¿Decae con la curva esperada? ¿Lo relevante resiste más?
- **Aprendizaje latente (R9):** recorrer un laberinto sin comida; después aparece comida. ¿Va directo?
- **Medios y fines (R8):** la meta está a la vista, pero el medio está en otra sala, o a la vista sin saber usarlo.

**Criterio para dar por pasada una prueba animal** (las tres cosas, no solo la primera):
1. **La firma conductual:** la conducta del animal aparece (por ejemplo, la extinción y la recuperación espontánea).
2. **La ablación:** la firma desaparece al quitar el mecanismo. Si no desaparece, la conducta sale de otra parte.
3. **Una variante reservada:** otra geometría, otra demora u otro objeto, fijada antes de medir y no usada al desarrollar.

Sin la ablación y la variante reservada, una prueba animal se puede pasar con un resolutor de tarea, como G4b pasó MemoryEnv.

**Por qué ayudan.** Miden **generalidad**, no rendimiento en una tarea concreta, que es el hueco que señaló G4b. Y son mucho más baratas que una validación completa: encajan como la **prueba dirigida** del modelo ligero de puertas.

**El laboratorio.** El primer paso de la fase 1 crea el armazón común: cómo se define un mundo diminuto sobre MiniGrid, su lanzador, su resumen (la firma, la ablación y la variante) y sus tests. Después, cada prueba se añade cuando una regla la necesita, sin reinventar la herramienta.

**Propuesta para decidir (autor):** que cada paso que implemente una regla tenga su prueba animal como prueba dirigida, y que los bancos (MiniGrid, Crafter) queden como control de que nada se rompe en el cierre de cada fase.

## 5. Secuencia a medio plazo

Pocos pasos grandes. Cada uno es una **fase** del modelo ligero de puertas: pasos cortos con su prueba dirigida, y un control de fase al final con semillas nuevas.

### 5.0 Requisitos que valen para todos los pasos

1. **Primero, lo apagado.** Todo paso que toque la memoria empieza con una pregunta: **¿lo resuelve un mecanismo que ya está escrito y apagado (E1–E6, F), juzgado con su prueba animal?** Se apagaron porque no subían la Score de Crafter, que ya no es el criterio. Si uno lo resuelve, se enciende y se mide; si no, se escribe lo nuevo, y el informe dice por qué no servía lo apagado.
2. **Mover al tocar.** La curiosidad, la dopamina tónica, la atribución del daño, los episodios y el sueño viven en el Core, fuera de los Componentes, y R2, R3, R4 y R10 tocan justo esos mecanismos. Regla: cuando un paso tenga que cambiar uno de ellos, **primero lo mueve a un Componente sin cambiar la conducta** (un commit propio, con la equivalencia como puerta: idéntico) y **después** cambia la conducta, en otro commit. Así cada regla no es otro parche del Core, y no hace falta una fase entera de refactorización antes de empezar. **Precaución:** para que el movimiento salga de verdad idéntico, el Componente nuevo debe correr en la misma fase del latido que el mecanismo que sustituye (como gancho de `aprender` o del cierre, el patrón D6) y estar exento de la guillotina, como los preatentivos. Un Componente normal compite por la atención y podría no correr en algún latido.
3. **Declarar entradas no es gratis.** Declarar las `entradas` de un Componente activa el filtro `activo()`: un Componente que hoy corre siempre dejaría de correr cuando no hay piezas de sus entradas. Se hace con la equivalencia como puerta; si algo cambia, es un paso de conducta.
4. **La identidad, en cada mecanismo.** Cada mecanismo nuevo declara en su diseño qué rasgo del arquetipo lo modula, o que ninguno y por qué. La modulación debe tener un referente biológico, no ser un mando más. Hipótesis de partida:

   | Rasgo | Mecanismo que podría modular |
   |---|---|
   | Apertura | La curiosidad y la velocidad con que se olvida lo nuevo |
   | Neuroticismo | Lo letal y la aversión |
   | Responsabilidad | La persistencia frente a la frustración |
   | Extraversión | El peso de los informantes |

   La sensibilidad al arquetipo (la medida que ya existe) se mide **en el control de cada fase**, no en la puerta de cada paso, para no cargar cada paso con otra medición.
5. **Prueba de generalidad en cada cierre de fase (desde el cierre de la fase 2).** En cada cierre se prueba IdA en un mundo no visto, elegido por el autor o el revisor. Solo se escriben el adaptador y el `Perfil` (congelado antes de la primera ejecución; Componentes de nicho solo los de D22, sin mecanismos nuevos y sin mundos de píxeles). Se miden el coste (tiempo del agente, líneas del adaptador y Componentes de nicho), los rasgos que entrega el adaptador y el resultado frente al azar y, si existe, frente a una referencia publicada por pasos de experiencia, informado tal cual. Cada mundo probado pasa a la regresión ([`propuestas/razonamiento_generalidad_biblioteca.md`](propuestas/razonamiento_generalidad_biblioteca.md)).
   Compromiso del mundo de la prueba de generalidad (20/12/2026): 2e61a498bde55758310afa98ed26257aec23dc53659a9d3b1b75157d9cc0155c
   Revelado (22/12/2026): MiniHack-Room-Monster-15x15-v0+KeyRoom-S5-v0+Memento-Short-F2-v0(info)-lol123456. Tareas: MiniHack-Room-Monster-15x15-v0 y MiniHack-KeyRoom-S5-v0 (con medida); MiniHack-Memento-Short-F2-v0 (informativa).
6. **Panel de rendimiento (19/12/2026).**
   - **El principio:** cada mecanismo se valida como conducta animal (que IdA *hace* lo que hace un animal); el panel comprueba si *rinde* más. Un animal con más mecanismos sobrevive mejor en los ambientes que los exigen, no en cualquiera. Por cada fase:
     - a) mejora donde el mundo exige sus mecanismos;
     - b) no inferior en todos los demás;
     - c) si un mecanismo validado en el laboratorio no mejora en ningún mundo fuera de él, es una alarma (o no llega a la conducta real, o la prueba estaba hecha a su medida).
   - **La tabla del panel**, con las predicciones fijadas antes de medir:

     | Mundo | Fase 2 | Fase 3 | Fase 4 |
     |---|---|---|---|
     | Pradera (nueva) | Mejora: volver a las manchas recordadas (eficiencia del forrajeo) | Mejora: esconder comida | — |
     | Crafter | Pequeña, con el paso 4 (agua y vacas fuera de la vista, dentro de una vida) | Mejora: los zombis | La herencia (F1-11) |
     | MiniGrid KeyCorridorS3R2 y S3R3 | Mejora en medidas específicas de memoria (volver a explorar lo ya visto, buscar lo ya visto); el éxito, secundario. Si el piloto de `main` muestra que la fase 2 casi no actúa allí, la celda pasa a «no inferior» | — | — |
     | MiniGrid BlockedUnlockPickup, UnlockPickup y ObstructedMaze-1Dl | No inferior | Mejora: subobjetivos encadenados | — |
     | Ajedrez | No inferior | Mejora: prever, frente a un rival concreto fijado antes y con el nivel actual de IdA medido antes (que no esté en el suelo) | — |
     | Snake | No inferior | Posible: no encerrarse con su cola | Mejora: reflejos heredados |
     | MemoryS7 | Plano (es igualación demorada: regla condicional) | Mejora si entra la igualación | — |

     Notas bajo la tabla:
     - Cada celda con «mejora» lleva su medida, su mejora mínima detectable y su tamaño, fijados antes, con un piloto de `main` que muestre que no está en el techo ni en el suelo.
     - Las medidas específicas de memoria en MiniGrid deben decir qué memoria reflejan (IdA ya tiene el mapa de lugares y un lugar por clase), con su predicción en `main` fijada con el piloto.
     - Descartadas: `MultiRoom` (la regla del 17/12 la descarta en esta fase, y la memoria apenas se necesita: las salas están en cadena) y `LockedRoom` (exige casar colores, y para IdA la clase es solo el tipo).
     - Crafter da un turno sin límite de tiempo; IdA se impone su propio límite (la guillotina, plazo lógico 40), como un animal. Decirlo al comparar con referencias publicadas.
     - Snake: una pérdida sería un coste que diagnosticar, no algo aceptable.
     - El mundo de la prueba de generalidad entra en el panel como información cuando se mida.
   - **La puerta de cierre de fase:**
     - mejora en al menos un mundo del panel que **no** hayamos diseñado nosotros (MiniGrid o Crafter), además de la pradera si se ha construido: la pradera cuenta, pero no basta sola;
     - no inferior en todos los demás;
     - si ningún mundo ajeno muestra mejora, **no** es un fallo automático: es la alarma del punto c, con un diagnóstico obligatorio antes de cerrar la fase (puede que esos mundos aún no exijan estos mecanismos). Escrito así para que la puerta no sea imposible por construcción.

### Fase 1 · El modelo de conocimiento (dimensión activa) · lo siguiente

0. **El laboratorio animal:** el armazón común (sección 4) y las dos primeras pruebas, extinción e instinto. Es un paso sin cambio de conducta.
1. **El juicio del efecto** (B16 y COMER sin efecto, errores de medida del cuerpo): USAR sin efecto no cuenta como éxito, y COMER sin efecto refuta NUTRITIVO cuando la primitiva se ejecutó con el objeto delante. Arreglo pequeño y aislado, antes de R11 y R2, para que el laboratorio no mida sobre un efecto mal juzgado. Firmas; D17 si Crafter cambia (previsible: el cuerpo de cuadrícula es compartido).
1b. **La ley del efecto (R11)**: lo que produjo un efecto valioso tiende a repetirse. Antes, la pregunta de lo existente y lo apagado: el sesgo de la experiencia del Tribunal (`Memoria.sesgo`), F1 (expectativas, que ya calculan un error de predicción) y E1 (búfer por relevancia). Se diseña junto con R2. Prueba: adquisición del comedero, sin asistir.
2. **Extinción como aprendizaje nuevo (R2)**: un fallo cuenta como evidencia en contra, sin borrar lo aprendido (Bouton, 2004). Antes, la pregunta de lo apagado (E5, reconsolidación). Prueba: extinción y recuperación espontánea en la condición sin asistir.
3. **Herencia como previo que se desvanece (R3 y R4)**: L2c, parte A, más la atenuación de lo heredado sin demostrar. **Condición previa:** explicar el cambio de la constante `s3.estrategias_completadas` en 31h. Prueba: instinto y superstición; y la puerta de linajes en DoorKey y Unlock que hoy falla.
4. **El olvido (R10)**: decaimiento continuo y descanso por mundo. Antes, la pregunta de lo apagado (E1, E2, E4). Prueba: la curva del olvido.
5. **Cierre de la fase**: control de Crafter y MiniGrid con semillas nuevas; sensibilidad al arquetipo; y una **evaluación reservada nueva del linaje** (semillas 3110–3119 y una tarea no vista, por fijar antes de medir).

Se comprobará también R7 (bloqueo) con su prueba, aunque no requiera cambio: si falla, entra en esta fase.

### Fase 2 · La memoria (dimensión activa dentro de la vida)

Memoria de trabajo con capacidad limitada y olvido, memoria episódica y consolidación por relevancia (idea d), diseñadas para decidir qué pasa al legado (fase 1). Primero, la pregunta de lo apagado (E1, E5, E6). Ideas de diseño que alimentan esta fase ([`VISION.md`](VISION.md), sección 8, ideas g, i y k): almacenes de lo activo indexados por la pieza que los evocó; Componentes que etiquetan sus piezas y un consolidador que suma votos por entidad; y, desde el primer paso, que toda pieza activa o proactiva apunte a su pieza evocadora. Pruebas: la respuesta demorada en los dos mundos (el acierto según la carga y la demora), y en Crafter, el aprovechamiento (la duración de la vida, con la Score como no inferioridad). MemoryS7 se mide en el cierre como información, con el umbral y la potencia fijados antes. La igualación demorada y MemoryS7 como puerta pasan a la fase 3, porque exigen una regla condicional que esta fase no construye; MemoryS13Random sigue reservada hasta entonces (decisión del autor, 14/12/2026).

#### Estado y tope (20/12/2026)

- El paso 3 (la memoria episódica) está en `main`. El paso 4 (la consolidación) no pasó su puerta (b) en las largas: +1,267 [1,224; 1,310], con umbral en 1,25 (encargo 37, rama `conducta/consolidacion`, sin fusionar).
- El camino del paso 4, fijado antes de ver más datos: (1) arreglar el giro entre dos lugares (F2-19), como paso propio; (2) repetir el paso 4 una sola vez, con el mismo umbral, 360 vidas y semillas nuevas, solo si la potencia predicha (conservadora) es de al menos el 80 %; (3) si no llega o falla, una segunda y última iteración de diseño, una regla de repaso con contexto temporal (F2-18); (4) si esa falla, la consolidación se aparca y la fase 2 se cierra con el paso 3.
- El tope: después del punto (4) no hay más iteraciones en la fase 2.
- Resultados esperados del cierre (no son puertas): Crafter, sin mejora (predicción escrita en el encargo 37); KeyCorridorS3R2 y S3R3, inciertos; la pradera (informativa), poca mejora, porque un recuerdo no consolidado caduca a los 150 latidos; lo más probable es la alarma del punto c del panel, con este diagnóstico: la memoria no puede ayudar a un agente que no busca (F2-15).

20/12/2026, decisión del autor: la consolidación se aparca en la fase 2 sin agotar la iteración F2-18 (se quita un intento, no se añade). Se retoma en la fase 3 como condición previa del paso 4 (esconder comida). El trabajo queda en la rama conducta/consolidacion (8243a7b5, sin fusionar), con su diseño, su aparato validado y el control nuevo de la selección. Las semillas 5120–5129 siguen reservadas y sin gastar para cuando se retome.

### Fase 2b · El contexto y la generalización entre clases (inducción)

Pospuesta (decisión del autor, 20/12/2026): para la anticipación y los mundos solo hace falta en la regla condicional (la igualación demorada y MemoryS7). Se hará antes del paso 5 de la fase 3 o junto a él.

Entre las fases 2 y 3 ([`propuestas/razonamiento_generalidad_biblioteca.md`](propuestas/razonamiento_generalidad_biblioteca.md)):
1. **Valor dependiente del contexto:** R11 aprende por contexto, no solo por `(verbo, clase)`. Prueba: renovación ABA (Bouton, 2004, con dos contextos distinguibles por mundo) y recuperación de la cámara en dos mundos con una señal de fase en el aparato (nueva versión del instrumento, revalidando R0–R2).
2. **Generalización por equivalencia adquirida:** dos clases con las mismas consecuencias pasan a tratarse como parecidas (Honey y Hall, 1989), empezando por la pregunta de lo apagado (E3). Diseño completo de cuatro clases (A, B → X; C, D → Y; después A → Z y comparar B frente a D) y regresión de que lo generalizado es más débil y R2 lo corrige.

### Fase 3 · La anticipación (dimensión proactiva)

#### Orden de los pasos y resultados esperados (20/12/2026)

| Paso | Qué | Prueba | Resultado esperado en los mundos |
|---|---|---|---|
| 1 | Probar lo nuevo cuando falta algo, y buscar cuando no hay nada con valor a la vista (F2-15; B11, la dopamina que modula la exploración) | La pradera: vida de al menos 600 pasos, sin manual y con manual | La pradera, mejora. KeyCorridor, probable mejora (pagó cada aumento de exploración). Crafter, con los dos signos posibles (ver la nota) |
| 2 | Predecir el efecto de una acción antes de probarla (F1) | Medios y fines; aprendizaje latente | MiniGrid (subobjetivos) |
| 3 | Imaginar lo que falta y planificar (idea e; R8: «no sé cómo» frente a «no sé dónde») | BlockedUnlockPickup, UnlockPickup y ObstructedMaze-1Dl | MiniGrid; ajedrez (prever) |
| 4 | Actuar ahora para una necesidad futura | Esconder comida en la pradera (Raby y otros, 2007) | La pradera; Crafter (los zombis) |
| 5 | La regla condicional (con la fase 2b o después) | La igualación demorada y MemoryS7 | MemoryS7 |

Notas:
- Son resultados esperados, no puertas. Las puertas se fijan en el diseño de cada paso, cuando toque.
- El paso 1 tiene dos caras, con una firma y una ablación para cada una: (i) probar lo nuevo cuando falta algo (neofilia frente a neofobia bajo privación), que resuelve a la vez F1-8 y los restos vistos en F2-14 y en la pradera con manual; (ii) buscar cuando no hay nada con valor a la vista, con una búsqueda que se amplía cuanto mayor es la necesidad, en lugar de quedarse quieta (en la pradera, el 62 % de las acciones eran «no hacer nada»). Así, si mejora la pradera, se sabrá por qué.
- Crafter en el paso 1, con los dos signos y su mecanismo, escrito antes de medir: mejora si la búsqueda solo se activa con la necesidad; empeora si sustituye a quedarse en un sitio seguro (más encuentros con zombis y más tiempo lejos del agua).
- Dependencia del paso 4: esconder comida necesita memoria duradera (los arrendajos recuperan lo escondido horas después; en IdA un recuerdo no consolidado caduca a los 150 latidos). Si la consolidación se aparca en la fase 2, la memoria duradera pasa a ser condición previa del paso 4 de la fase 3, retomando F2-18 entonces con lo aprendido.

Predecir el efecto de una acción antes de probarla (F1), imaginar lo que debería aparecer para alcanzar una meta (idea e), y planificar distinguiendo «no sé cómo» de «no sé dónde» (R8; aquí vuelve M). La abducción (diagnosticar por qué falla una meta, suponer qué falta y ponerlo a prueba; Blaisdell y otros, 2006) se declara como objetivo de fondo unido a R8, sin instrumento añadido. La inferencia transitiva queda como mucho informativa y con control de transferencia de valor. La deuda de R3/R4 en la cámara (`F1-12`) sigue aquí. La dopamina que module la exploración y la consolidación (B11) entra aquí, porque es la señal que necesitan. Si el paso 1b (R11) usa el error de predicción, adelanta esa parte de B11 a la fase 1; se decide en el diseño del paso 1b. Ideas de diseño que alimentan esta fase (VISION, sección 8, ideas h y j): los modos de pensamiento elegidos por la Regulación, con el reposo despierto para reflexionar e imaginar; y lo lento a lo largo de varios latidos, interrumpible. Pruebas: medios y fines, y aprendizaje latente; y, en la pradera, **esconder comida cuando está saciado** como prueba de la anticipación (actuar ahora para una necesidad futura; Raby, Alexis, Dickinson y Clayton, 2007, *Nature*, 445(7130), 919–921). KeyCorridorS3R2, la tarea que pagó cada aumento de exploración, es su control natural. Aquí entran también la igualación demorada y MemoryS7 como puerta, con MemoryS13Random reservada para el cierre: la regla condicional es la ocasión que modula una relación, es decir, la dependencia del contexto ([`propuestas/razonamiento_generalidad_biblioteca.md`](propuestas/razonamiento_generalidad_biblioteca.md)).

### Fase 4 · Individuos y linajes distintos

La identidad crece en cada fase (5.0, punto 4). Esta fase fija los **criterios** para decir que dos individuos son distintos: que aprendan cosas distintas del mismo mundo y que sus linajes diverjan (la variación entre individuos mayor que la de uno mismo a lo largo del tiempo; VISION, sección 7.7).

### Después: los informantes

Generalizar T: toda fuente (el manual, otros individuos, el humano y, más adelante, un LLM local como Componente lento) es un informante con una fiabilidad que se aprende (R5 deja de ser una regla fija; vigilancia epistémica, Sperber y otros, 2010). Aquí se decide si R3 se extiende al manual. Es la entrada natural de las ideas e, f y j de VISION y del mundo de conocimiento. Entra aquí la **inferencia transitiva en su versión social** (arrendajos piñoneros, Paz-y-Miño y otros, 2004). La **biblioteca externa (LLM)** se rige por estas reglas ([`propuestas/razonamiento_generalidad_biblioteca.md`](propuestas/razonamiento_generalidad_biblioteca.md)): dos medidas siempre separadas (autonomía frente a extendida); IdA decide y pone a prueba, el LLM solo propone; caché en la clave de la regla d para reproducibilidad; latencia fijada en latidos lógicos; dial de símbolos opacos frente a nombres con significado; y viabilidad local sin GPU comprobada antes de fijar fechas.

## 6. Los mundos y su papel

- **MiniGrid:** laboratorio principal, y la base para construir las pruebas animales.
- **Crafter:** control de que nada se rompe, en el cierre de cada fase. No se persigue su Score.
- **Snake:** tiempo real (T1), cuando el cuerpo continuo lo pida.
- **Mundos nuevos:** solo cuando una regla o una fase lo necesite (por ejemplo, un mundo de informantes en la fase posterior a la 4).
- **Componentes de mundo:** permitidos por D21 cuando un caso real lo pida, insertados con un ancla y una comprobación automática (VISION, sección 8, idea l).

## 7. Fuera del medio plazo

- Mejorar la Score de Crafter o de MiniGrid por sí misma.
- Integrar un LLM antes de que exista el mecanismo de informantes.
- El cuerpo continuo y el robot (siguen en el horizonte de VISION).
- Una refactorización general del Core antes de empezar (se mueve al tocar, 5.0).

## 8. Dentro de esta parada, antes de la fase 1

1. Aprobar esta hoja.
2. Escribir en [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) el **modelo ligero de puertas** acordado el 7/12 (hoy solo está en los encargos) y el **criterio de las pruebas animales** (sección 4).
3. Añadir a VISION, sección 8, las ideas g–l de la conversación de diseño del 8/12.
4. La limpieza de la documentación y la guía de entrada.

**Plazo:** unos dos días; lo que no quepa, a [`PENDIENTES.md`](PENDIENTES.md).

## 9. Decisiones del autor

1. **¿Las pruebas animales como prueba dirigida de cada mecanismo**, con su criterio de tres partes y los bancos como control de fase (sección 4)? Recomendación: sí.
2. **¿El orden de las fases** (conocimiento → memoria → anticipación → individuos y linajes)? Con la identidad transversal (punto 5), el orden ya no la retrasa. Recomendación: sí.
3. **¿R1–R10 como dirección del diseño**, que pasa a ser no negociable regla a regla cuando el código la cumple y su prueba lo demuestra (sección 3.2)? Recomendación: sí.
4. **¿Revisar los mecanismos E y F apagados con pruebas animales antes de escribir nada nuevo** (5.0, punto 1)? Recomendación: sí.
5. **¿La identidad como requisito de cada mecanismo nuevo**, con la sensibilidad al arquetipo medida en cada cierre de fase (5.0, punto 4)? Recomendación: sí.
6. **¿Las ideas de diseño del 8/12 en VISION**, como ideas g–l de la sección 8, con referencia desde esta hoja? Recomendación: sí.
7. **R11 (ley del efecto) y el paso 1b, con el nuevo orden de la fase 1** (laboratorio → juicio del efecto → ley del efecto → extinción → herencia → olvido → cierre). **Aprobado por el autor (9/12/2026).**

## 10. Material de entrada

[`ARQUITECTURA_ACTUAL.md`](ARQUITECTURA_ACTUAL.md), [`DIAG_HERENCIA_MINIGRID.md`](historico/DIAG_HERENCIA_MINIGRID.md), [`PASO_LINAJE.md`](historico/PASO_LINAJE.md), [`PASO_TESTIMONIO_META.md`](historico/PASO_TESTIMONIO_META.md), `PASO_M2.md` (rama `conducta/meta-m2`), `PASO_L2B.md` (rama `conducta/linaje-l2b`), `PASO_L2C.md` (rama `conducta/linaje-l2c`), [`CIERRE_G5.md`](historico/CIERRE_G5.md), [`LINAJE_RESULTADOS.md`](historico/LINAJE_RESULTADOS.md), la entrada B16 de [`PENDIENTES.md`](PENDIENTES.md), y el patrón de KeyCorridorS3R2 con manual, que pagó cada aumento de exploración (pasos 4, 4b, M6c y M).

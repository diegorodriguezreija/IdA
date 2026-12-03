# IdA en MiniGrid: diseño de arquitectura

1/12/2026 · Diego Rodríguez Reija (autor) · arquitecto: Claude

> Copia en el repositorio del documento de diseño aprobado por el autor (1/12/2026). Los dos diagramas del original se transcriben aquí como texto.

**Propuesta:** el siguiente mundo de IdA será MiniGrid, con un cuerpo orientado nuevo y sin tocar nada general. Después vendrá un laboratorio de conducta animal construido dentro de MiniGrid y, al final, el robot sobre una Raspberry Pi.

## 1. Introducción

IdA es un ser digital de inspiración biológica: un núcleo general (Core, S1 supervivencia, S2 valor, S3 verdad) que vive en mundos distintos a través de un cuerpo. Su objetivo no es una puntuación, sino una inteligencia natural de base capaz de enfrentarse a mundos que no conoce.

Crafter queda cerrado como escaparate y banco de regresión. Tras limpiar las fugas de percepción, IdA saca un 17–18 % sin entrenamiento, y un 15–16 % sin ninguna pieza escrita para Crafter; M7 dará la cifra publicable. Las constantes de O22 señalan tres carencias que Crafter no deja ver bien:

- **S2 no se adapta:** su error de valoración crece a lo largo de la vida.
- **S3 casi no razona:** apenas hay planes que fallen, hipótesis que se refuten o modelo que acierte.
- **El cuello de botella es la atención,** no el tiempo: el Core usa el 0,45 % de su plazo y agota la amplitud en el 40 % de los latidos.

Este documento describe qué se quiere hacer y por qué, analiza qué reutiliza IdA y qué le falta, y diseña a alto nivel los pasos para empezar. No contiene código.

## 2. Motivación: por qué MiniGrid primero

MiniGrid va primero porque da a la vez tres cosas que IdA necesita: un cuerpo parecido al del robot, tareas que exigen razonar a S3 y una comparación externa limpia.

**1. El cuerpo se parece al de un coche.** En Crafter, IdA se mueve directamente en cuatro direcciones y ve un recuadro centrado en ella. En MiniGrid gira a izquierda o derecha y avanza hacia donde mira; ve un cono de 7×7 casillas delante y no ve a través de paredes ni puertas cerradas. Así funciona un vehículo con sensores frontales. El cuerpo orientado que se construya aquí es el antecesor directo de `ida/cuerpos/robot/`.

**2. Las tareas son experimentos de conducta animal.** Lo que en IA se llaman benchmarks son, mirados con ojos de neurociencia, los laberintos y cajas problema de toda la vida:

| Tarea de MiniGrid | Experimento animal que reproduce | Sistema que pone a prueba |
| --- | --- | --- |
| Empty, FourRooms, MultiRoom | Rata en un laberinto; mapas cognitivos (Tolman, 1948) | Cuerpo y memoria espacial |
| DoorKey, Unlock, KeyCorridor | Caja problema: encadenar actos para llegar a la recompensa (Thorndike) | S3: requisitos y planes |
| Memory | Emparejamiento demorado con la muestra (*delayed match-to-sample*), clásico en primates | Memoria de trabajo |
| LavaGap, DistShift | Evitar un lugar peligroso; generalizar a un recorrido nuevo | S1 y transferencia |
| Dynamic-Obstacles | Esquivar a un depredador que se mueve | S1: reflejos y amenaza |

**3. La comparación es limpia.** En Crafter, los agentes de aprendizaje por refuerzo ven píxeles e IdA ve la escena simbólica, así que la comparación tiene un asterisco. En MiniGrid, la observación estándar ya es simbólica: IdA recibe exactamente lo mismo que los agentes de RL. La única diferencia que se declara es el manual (conocimiento externo).

**4. Expone a S3.** En Crafter, S3 apenas falla ni refuta nada. Las cadenas de llaves y puertas le obligan a planificar, y las constantes de O22 lo medirán.

**5. Prepara A y el robot.** MiniGrid deja crear entornos propios en Python. El laboratorio de conducta animal (batería y base de carga, comida que madura, parches que se agotan, reglas que se invierten) se construirá dentro de MiniGrid con el mismo adaptador y el mismo cuerpo.

## 3. Qué es MiniGrid

MiniGrid es una colección de mundos de cuadrícula de la Farama Foundation, con la API de Gymnasium, muy usada en aprendizaje por refuerzo. BabyAI, integrada en la misma librería, añade misiones en lenguaje («ve a la bola roja»). Cada entorno se puede ajustar en tamaño y dificultad. Versión instalada: minigrid 3.3.0 con gymnasium 1.4.0.

| Aspecto | Cómo es |
| --- | --- |
| Observación | `image`: 7×7×3 egocéntrica, en la dirección en la que mira; cada casilla = (tipo de objeto, color, estado de la puerta: abierta, cerrada o con llave). `direction`: rumbo (0–3). `mission`: frase de la misión |
| Lo que no da | La posición absoluta del agente |
| Acciones | girar a la izquierda, girar a la derecha, avanzar, coger, soltar, activar (abrir una puerta), terminar |
| Recompensa | Al tener éxito, 1 − 0,9 · (pasos / máximo de pasos); si falla, 0. Dynamic-Obstacles da −1 al chocar |
| Fin del episodio | Llegar a la meta, pisar lava, chocar, acertar o fallar la elección (Memory), o agotar el tiempo |
| Objetos | pared, puerta, llave, bola, caja, meta, lava, con seis colores |

**Cómo se mide en la literatura:** la tasa de éxito y la recompensa media por entorno, y la eficiencia de muestra (cuántos pasos de entrenamiento necesita un agente de RL para resolverlo). IdA no entrena, así que su dato natural es la tasa de éxito y la recompensa desde el primer episodio, frente a lo que el RL necesita para llegar ahí.

Fuentes: [DoorKey](https://minigrid.farama.org/environments/minigrid/DoorKeyEnv/) (observación, acciones, recompensa), [Memory](https://minigrid.farama.org/environments/minigrid/MemoryEnv/), [DistShift](https://minigrid.farama.org/environments/minigrid/DistShiftEnv/), [Dynamic Obstacles](https://minigrid.farama.org/environments/minigrid/DynamicObstaclesEnv/), [lista de entornos](https://minigrid.farama.org/environments/minigrid/), [BabyAI](https://arxiv.org/pdf/1810.08272).

## 4. Análisis: qué tiene IdA y qué le falta

Casi todo lo necesario existe ya. Faltan cuatro cosas: el adaptador del mundo, una forma de moverse girando, la integración de la trayectoria y un motivo para buscar la meta.

### Lo que se reutiliza

| Pieza | Estado | Nota |
| --- | --- | --- |
| Núcleo (Core, S1–S3, Onda, Tribunal, memoria) | Cambios generales, con auditoría (D20) | Se corrige de forma general cuando MiniGrid revela una carencia; cada cambio pasa la auditoría de generalidad (D20) |
| Cuerpo `Cuadricula` | Se reutiliza | Ya declara «cuadrícula 2D con orientación»: posición, rumbo, distancia Manhattan, mapa local y ruta |
| Percepción general (Saliencia, Valoracion, Amenaza) | Sin cambios | Llaves, puertas y lava se valoran por lo que dice el manual y lo que se aprende |
| Planificador de requisitos de S3 | Sin cambios | «Para abrir la puerta amarilla hace falta la llave amarilla» es un requisito como los de Crafter |
| Manual estricto con citas | Mismo formato | Hechos sacados de la documentación de MiniGrid, cada uno con su cita |
| Constantes de O22, protocolo de D17, Vivero y Laboratorio | Se reutilizan | La medición y la observación ya son generales |

### Lo que falta

1. **Adaptador `ida/mundos/minigrid/`.** Traduce la observación egocéntrica a piezas de exterocepción y los verbos de IdA a acciones de MiniGrid. Aquí vive todo lo propio del mundo, y el trinquete de piezas de mundo empieza en 0.
2. **Locomoción por giro.** Hoy el motor de `Cuadricula` mueve en una dirección. En MiniGrid, ir a una casilla es girar las veces necesarias y avanzar: hasta tres primitivas por intención. Es una variante del motor, no un cuerpo nuevo.
3. **Integración de la trayectoria.** MiniGrid no da la posición absoluta. Igual que hace un animal con sus células de lugar y de rejilla (O'Keefe; Moser), y un robot con su odometría, el cuerpo calcula dónde está sumando sus propios movimientos y comprobándolo con lo que ve. Es lo que más acerca este paso al robot.
4. **Un motivo para buscar la meta.** En MiniGrid no hay hambre ni sed. Como una rata en un laberinto, la meta es comida y el mundo declara una necesidad que crece con el tiempo. Encaja con la recompensa del propio MiniGrid, que baja con cada paso.

### Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Escribir estrategias propias de MiniGrid para resolver tareas | Trinquete de piezas de mundo en 0 y las tres preguntas de D18. Una pieza propia solo entra si se declara y se mide su aporte |
| Que haga falta tocar lo general | Se permite solo si revela un acoplamiento a Crafter. Se documenta, y en Crafter debe dar equivalencia OK o cumplir D17 |
| La trayectoria integrada se desvía | Se corrige con lo que ve (paredes y objetos conocidos). Se mide el error de posición como constante del cuerpo |
| Misiones en lenguaje (BabyAI) | Fuera de la primera fase. Las tareas elegidas tienen misión fija |
| Instalar `minigrid` | Instalado por el autor (3.3.0, gymnasium 1.4.0); se fija en `pyproject.toml` como dependencia opcional |

## 5. Diseño de alto nivel

El mundo entrega lo que ve tal como lo ve, el cuerpo sabe moverse y dónde está, y el núcleo no se entera de que ha cambiado de mundo.

**Arquitectura** (diagrama del original, en texto): MiniGrid (vista 7×7 frontal, rumbo y misión, 7 acciones) ⇄ Adaptador (lo que ve, tal cual; verbos a acciones; manual con citas) ⇄ Cuerpo Cuadricula (girar y avanzar; integra su trayectoria; cono de visión) ⇄ Núcleo de IdA (Core, S1, S2, S3; sin cambios; la meta es comida). Del adaptador sale aparte el diagnóstico y la medición (posición real, recompensa, causa del fin; éxito, pasos y constantes de O22), que el organismo nunca lee.

### 5.1 Adaptador `ida/mundos/minigrid/`

- **Observar:** convierte cada casilla visible de la imagen 7×7 en una pieza de exterocepción con su clase («llave», «puerta», «lava»…), su color como rasgo y el estado de la puerta. La posición va relativa al cuerpo; el cuerpo la pasa a su marco propio. No ordena, no recorta y no valora nada (B5 y B12).
- **Propiocepción:** el rumbo (`direction`), lo que lleva en la mano y el resultado del último movimiento (si avanzó o chocó). Nunca la posición absoluta.
- **Ejecutar:** de verbos de IdA (MOVER, COGER, SOLTAR, USAR) a acciones de MiniGrid, a través del motor del cuerpo.
- **Manual estricto:** hechos de la documentación de MiniGrid con su cita (la llave abre la puerta de su color; la lava termina el episodio; la meta es el cuadrado verde).
- **Diagnóstico, solo para medir:** posición real, recompensa, causa del fin. El organismo no lo lee (como `causa_diagnostico` y la Reward de Crafter).
- **Piezas propias de MiniGrid:** ninguna al empezar. Trinquete en 0.

### 5.2 Cuerpo: `Cuadricula` con locomoción por giro e integración de trayectoria

- **Locomoción por giro:** un parámetro del cuerpo dice cómo se mueve. En Crafter, la locomoción es directa; en MiniGrid, girar y avanzar. El motor traduce «ir a esa casilla» a los giros necesarios y un avance. Crafter debe dar equivalencia OK.
- **Integración de trayectoria:** el cuerpo lleva su posición en un marco propio (el origen es donde nació), sumando cada avance que tuvo éxito. Cuando ve paredes u objetos ya conocidos, corrige la deriva. En MiniGrid el error debería ser cero; la pieza existe para el robot, donde no lo será.
- **Ver por delante:** el cuerpo declara qué casillas percibe (el cono frontal y no lo que tapan las paredes). Así la memoria no da por vacío lo que no ha visto.

### 5.3 Motivación: la meta es comida

- El mundo declara una necesidad (alimentación) que baja con cada paso y llega a cero cuando se agotaría el tiempo del episodio, y el manual declara la meta como NUTRITIVO. Llegar a la meta la sacia. Así, S1 busca la meta como una rata busca la comida del laberinto, sin ninguna estrategia nueva.
- La recompensa numérica de MiniGrid no entra en el organismo: es solo diagnóstico.
- El resto de objetos (llave, puerta, caja) no valen nada por sí mismos. Su valor lo da S3 al encadenar requisitos hacia la meta.
- Lava y obstáculos móviles: el manual declara la lava PELIGROSA; los obstáculos los aprende `Amenaza` al chocar.
- Otras motivaciones (curiosidad, novedad) ya existen en el núcleo y se podrán reforzar después.

### 5.4 Medición

- **Banco de tareas por niveles** (sección 6), con semillas de desarrollo, validación y reservadas, como en Crafter.
- **Por tarea:** tasa de éxito, recompensa media de MiniGrid, pasos medios y las constantes de O22.
- **Dos configuraciones:** con manual (declarado, como en Crafter) y sin manual (solo experiencia).
- **Referencias:** el azar; un planificador con vista completa (techo); y lo que la literatura de RL necesita para llegar a esa tasa de éxito.
- **Auditoría de generalidad:** líneas cambiadas fuera de `ida/mundos/minigrid/` y `ida/cuerpos/`, y piezas propias del mundo. Es el número que demuestra que la separación es real.
- **Protocolo:** [`PROTOCOLO_MINIGRID.md`](PROTOCOLO_MINIGRID.md) (paso 2 de la hoja de ruta, aprobado por el autor el 3/12/2026). Manda sobre esta sección en semillas, tareas reservadas y métodos.

## 6. Pasos

Siete fases, de G0 a G6, en unas dos semanas. Cada fase es una rama con su informe y no pasa a main sin cumplir su puerta y sin autorización del autor.

| Fase | Contenido | Agente · tiempo | Puerta para pasar a la siguiente |
| --- | --- | --- | --- |
| G0 · Diseño y decisiones | Este documento; instalar y fijar minigrid | Autor y arquitecto · medio día | Documento aprobado; minigrid instalado (hecho, 1/12/2026) |
| G1 · Adaptador y navegación | Adaptador, manual y locomoción por giro; Empty, FourRooms | Opus diseña, Flash cablea · 1–2 días | Navegación resuelta; Crafter: equivalencia OK |
| G2 · Integración de trayectoria | El cuerpo calcula dónde está sin posición absoluta | Opus · 1 día | Error de posición medido; mismos éxitos que en G1 |
| G3 · Objetos y planes de S3 | DoorKey, Unlock, UnlockPickup, KeyCorridor | Opus · 2–3 días | Sin piezas de MiniGrid; fallos de S3 diagnosticados |
| G4 · Peligro y memoria | LavaGap, DistShift, Dynamic-Obstacles, Memory | Opus · 2 días | Tasas y causas de fallo; cambios generales justificados |
| G5 · Medición publicable y revisión independiente | Protocolo previo, semillas reservadas, auditoría de generalidad | Flash mide, Opus sin contexto revisa · 1–2 días | Protocolo aprobado antes de medir; revisión superada |
| G6 · Diseño del laboratorio animal (A) | Batería y base, maduración, parches, inversión de reglas | Arquitecto · medio día | Aprobado por el autor: se abre la fase A |

G2 va aparte de G1 para no mezclar dos cambios: primero se comprueba la navegación con la posición real (solo para depurar) y después se le quita.

**Banco de tareas por niveles**, de menos a más exigente:

| Nivel | Tareas | Qué exige | Fase |
| --- | --- | --- | --- |
| 1 · Navegación | Empty, FourRooms, MultiRoom | Explorar, mapa y ruta | G1–G2 |
| 2 · Objetos | DoorKey, Unlock, UnlockPickup, KeyCorridor | Encadenar requisitos (S3) | G3 |
| 3 · Peligro | LavaGap, DistShift, Dynamic-Obstacles | Evitar y esquivar (S1), transferir | G4 |
| 4 · Memoria | Memory | Recordar una muestra y elegir después | G4 |
| 5 · Difícil | ObstructedMaze, BlockedUnlockPickup, LockedRoom | Planes largos con obstáculos | Medición en G5 |

El nivel 5 se mide sin trabajar específicamente para él: dice cuánto generaliza lo hecho en los niveles 1 a 4.

## 7. Después de MiniGrid: el laboratorio animal y el robot

Cada paso deja hecha una pieza del siguiente: el cuerpo orientado y la integración de trayectoria de MiniGrid los usará el robot; la batería y la base de carga del laboratorio, también.

| Etapa | Qué añade | Qué pone a prueba | Pieza que hereda el robot |
| --- | --- | --- | --- |
| B · MiniGrid estándar | Cuerpo orientado, integración de trayectoria | Planificación (S3), memoria de trabajo, peligro | Locomoción por giro, odometría corregida por la vista |
| A · Laboratorio animal (entornos propios en MiniGrid) | Batería que se gasta y base de carga; comida que madura; parches que se agotan; estaciones que invierten las reglas | Adaptación (B11c), memoria de qué, dónde y cuándo, forrajeo desde un lugar central, aprendizaje de inversión | Homeostasis de la batería, volver a la base |
| Gemelo digital | Una habitación real (por ejemplo, el salón con la base) modelada como entorno | Transferencia de simulación a realidad | El mapa de la casa |
| Robot | Raspberry Pi sobre un chasis móvil, `ida/cuerpos/robot/` | El mundo físico: ruido, tiempo real, reflejos por debajo de la cognición | — |

En A, la medida no será una puntuación inventada, sino la comparación con animales en los mismos experimentos: curvas de aprendizaje de inversión, tiempo de abandono de un parche (teorema del valor marginal, Charnov, 1976), recuperación de lo escondido (Clayton y Dickinson, 1998). Se diseñará en un documento propio al cerrar B.

## 8. Decisiones del autor

Tomadas por el autor el 1/12/2026.

1. **Banco de tareas:** los cinco niveles de la sección 6.
2. **Manual:** permitido y declarado, como en Crafter, y además una medición sin manual, para saber cuánto saca IdA solo de la experiencia.
3. **Motivación:** la meta como comida. El mundo declara una necesidad de alimentación que baja con cada paso y llega a cero cuando se agotaría el tiempo del episodio; llegar a la meta la sacia. La recompensa numérica de MiniGrid no entra en el organismo: es solo diagnóstico. Otras motivaciones (curiosidad, novedad) ya existen en el núcleo y se podrán reforzar después.
4. **BabyAI (lenguaje):** después de la fase B, como paso propio.
5. **Versión de `minigrid`:** la última estable (3.3.0, con gymnasium 1.4.0), fijada en `pyproject.toml` como dependencia opcional. Instalada por el autor el 1/12/2026.

**Abierto para G4:** en Memory, un animal aprende la regla («elige lo igual a la muestra») a lo largo de muchos ensayos. Además de la medición de individuos recién nacidos, habrá que medir a un mismo individuo a lo largo de varios episodios, con herencia, para ver su curva de aprendizaje.

## 9. G3: objetos y planes de S3 (aprobado por el autor (2/12/2026))

**La misión como señal.** El objetivo cambia por episodio y lo dice `obs["mission"]`, que reciben todos los agentes. El adaptador reconoce las plantillas fijas de las misiones (hechos «mision» del manual, con la cita literal de su *Mission Space*: «get to the green goal square», «reach the goal», «use the key to open the door and then get to the goal», «open the door», «pick up the {color} box», «pick up the {color} {obj_type}») y declara el objetivo del episodio (verbo, clase, color). Es conocimiento de MiniGrid que vive en el adaptador. Cumplirlo, juzgado con el estado del mundo y no con la recompensa, sacia el hambre, como llegar a la meta en G1 (referente: en los experimentos con animales, una señal indica qué respuesta da comida). Con manual, la plantilla entra como meta del episodio con `necesidad` «hambre», precedida de los pasos que nombra la documentación con cita literal (USAR puerta: DoorKey por su misión; UnlockPickup y KeyCorridor por su *Description*, «behind a locked door»). Sin manual, la señal no tiene significado para el organismo. No se interpreta lenguaje libre: una misión sin plantilla queda en el diagnóstico y el episodio cuenta como fallo.

**N02 (la llave abre la puerta de su color).** No hay cita literal en las páginas de DoorKey, Unlock, UnlockPickup ni KeyCorridor (comprobado en sus docstrings de minigrid 3.3.0 y en minigrid.farama.org); solo está en el código (`Door.toggle`). No se declara: queda para la experiencia. En estas cuatro tareas hay una sola llave, del color de la única puerta cerrada con llave, así que no se pone a prueba. Tampoco hay cita de que solo se lleve un objeto a la vez (la documentación da «drop» por «Unused»): no se declara, y S3 no lo aprende (ver abajo).

**Otros cambios del mundo y del cuerpo.** ESPERAR gasta un paso del entorno con «done» (la acción que no hace nada en estas tareas), para que el tiempo y el hambre corran aunque no se actúe. Percepción activa del cuerpo cuadrícula: las casillas vecinas fuera de la vista (salvo las recordadas como pared) son lugares «por ver», para girarse a mirar; al nacer, 28 de 50 episodios de DoorKey-5x5 y los 50 de KeyCorridorS3R1 no ven ningún lugar libre.

**Resultado** (`evaluar_minigrid.py --nivel 2 --episodios 50 --semilla 31 --plazo-logico 40`; `datos/evaluacion/minigrid/g3_final_*_31.json`; 0 latidos cortados):

| Tarea | Con manual | Sin manual | Azar |
| --- | --- | --- | --- |
| DoorKey-5x5 | 86 % [73,8; 93,0] | 0 % | 6 % |
| DoorKey-6x6 | 94 % [83,8; 97,9] | 0 % | 8 % |
| DoorKey-8x8 | 92 % [81,2; 96,8] | 0 % | 6 % |
| Unlock | 100 % [92,9; 100] | 0 % | 6 % |
| UnlockPickup | 0 % | 0 % | 0 % |
| KeyCorridorS3R1 | 0 % | 0 % | 4 % |
| KeyCorridorS3R2 | 0 % | 0 % | 0 % |

Criterio de G3 (DoorKey-5x5 y 6x6 ≥ 80 % con manual) cumplido. Sin manual no hay metas: la señal no significa nada para un recién nacido (la medición con herencia es de G5). Fallos con manual, diagnosticados: DoorKey (14 de 150), nace sin lugares y el plan exige también llegar a la puerta, cuya ruta no conoce (el planificador solo da un primer paso si todas las carencias tienen plan); UnlockPickup (50), coge la llave y abre la puerta pero no suelta la llave para coger la caja (S3 no aprende precondiciones negativas); KeyCorridor (100), R01 («USAR puerta requiere llave») vale para toda puerta, así que nadie prueba a abrir las puertas sin llave que rodean la sala de salida.

## 10. G3-c: puerta cerrada y puerta cerrada con llave (aprobado por el autor, 3/12/2026)

**Decisión.** MiniGrid entrega el estado de cada puerta en la observación (`STATE`: 0 abierta, 1 cerrada, 2 cerrada con llave) y la cerrada con llave se ve distinta. El mundo la entrega tal como se ve: es otra **clase percibida**, «puerta_con_llave», como «planta» y «planta_madura» en Crafter (B12, D4). La abierta y la cerrada siguen siendo «puerta», con su estado en `datos["estado"]`; al abrirla con la llave pasa a verse como «puerta». No es un rasgo de la misma clase porque los rasgos son un vocabulario cerrado de valores en [0, 1] (`ida/nucleo/vocabulario.py`): un rasgo nuevo exigiría tocar la base, y la memoria, los requisitos y las metas se guardan por clase. Es lo que menos cambia: una constante y dos funciones en el adaptador (`clase_vista`, `clase_de_objeto`), seis valores del manual y la etiqueta web de la clase.

**Cita.** El requisito de la llave (R01) se aplica solo a «puerta_con_llave», con su cita de siempre: «a key that the agent must pick up in order to unlock a door» (DoorKey, *Description*). *Unlock* solo se dice de una puerta cerrada con llave. La distinción entre las dos clases se apoya en «`STATE` refers to the door state with 0=open, 1=closed and 2=locked» (*Observation Encoding* de cada tarea). Las misiones que nombran la puerta (M03 a M06) la señalan como «puerta_con_llave», cada una con la cita literal que dice que está cerrada con llave (`cita_con_llave`): DoorKey, «must pick up in order to unlock a door»; Unlock, «The agent has to open a locked door.»; UnlockPickup y KeyCorridor, «behind a locked door». Lo verifica `tests/test_minigrid.py`. **De la puerta cerrada sin llave no se declara nada:** ninguna página de estas tareas dice cómo se abre. De `toggle` solo dicen «Toggle/activate an object», y KeyCorridor lo da por «Unused». Que se abre sin requisitos solo está en el código (`Door.toggle`, `minigrid/core/world_object.py:184-193`). Queda para la experiencia (nota N04 del manual).

**Diagnóstico** (10 episodios, semilla 31, plazo lógico 40, tope de 5 latidos por paso, con manual, sin herencia; `evaluar_minigrid.evaluar_entorno` con dos hitos más; 0 latidos cortados; 3/12/2026; antes = `main` 5808b1b):

| Tarea | Éxito antes → después | Qué cambia |
| --- | --- | --- |
| Empty-5x5, 8x8, 16x16, FourRooms | 10, 10, 10, 4 → iguales | Nada: los 40 episodios, idénticos |
| DoorKey-5x5, 6x6, Unlock | 10, 10, 10 → iguales | Nada: idénticos |
| DoorKey-8x8 | 8 → 8 | 2 episodios distintos, los dos éxitos más cortos (70 → 28 y 75 → 43 pasos); pasos medios 164,2 → 156,8 |
| UnlockPickup | 0 → 0 | Los 10 episodios distintos; mismo fallo: coge la llave y abre la puerta en los 10, termina con la llave en la mano y no suelta nunca (soltar = 0); intentos de coger 204 → 274 |
| KeyCorridorS3R1 | 0 → 0 | Nada: idénticos; 1 casilla visitada, 0 activaciones |
| KeyCorridorS3R2 | 0 → 0 | Nada: idénticos; 3 casillas visitadas, 0 activaciones |

**Fallos que aparecen.** UnlockPickup: «no suelta lo que lleva» (G3-a), como se esperaba. KeyCorridor: **el fallo no es G3-a ni R01**. Ya sin requisito sobre la puerta normal, nada propone USAR sobre ella. En S3R1 los 10 episodios nacen en una casilla rodeada de paredes, la puerta con llave y una puerta normal; en S3R2, en un pasillo de 3 casillas con puertas a los lados. PerseguirMetas no tiene plan: la bola y la llave no se ven, y `_resolver` devuelve None si alguna carencia no tiene plan (`ida/s3/reaccionar/estrategias/perseguir_metas.py:246-250`). Su balbuceo motor solo prueba COGER sobre lo que tiene delante (`perseguir_metas.py:450-464`). La exploración (S2) solo mueve a lugares transitables, y una puerta cerrada no lo es. En S3R1, 1876 de 2153 latidos acaban «sin candidatos». Que el cuerpo pruebe a USAR una puerta normal exige un cambio de la base (balbuceo motor con USAR, o planes parciales, G3-b): fuera de G3-c, que no toca la base.

## 11. G3-a: aprender de los fracasos, lo que estorba (aprobado por el autor, 3/12/2026)

**El fallo.** UnlockPickup, 10 de 10 (sección 10): coge la llave, abre la puerta y después intenta coger la caja una y otra vez con la llave en la mano, sin soltarla (274 intentos de coger, 0 de soltar en 10 episodios). S3 recordaba los intentos fallidos (`Requisitos.intentos`), pero solo inducía por diferencia lo que hace falta llevar (requisitos de inventario tras un éxito), no lo que estorba. COGER caja no tiene ningún éxito con el que comparar: la diferencia está entre verbos de la misma clase de acción.

**Diseño (cambio de la base en S3, uno solo).**

- **Contraste (inhibición condicionada).** Tras un fallo de (verbo, objetivo), si hay al menos `FALLOS_BLOQUEO` (3) fallos sin causa conocida (que el requisito conocido no explica) y el verbo ha tenido algún éxito sobre cualquier objetivo, cada objeto que se llevaba en todos esos fallos y en ningún éxito del verbo pasa a estorbar a la acción (`Requisitos.estorbos`, `Requisitos._contrastar`, `ida/s3/interpretar/requisito.py:230`). Un éxito del verbo llevándolo lo descarta para ese verbo (`requisito.py:296`). En UnlockPickup: COGER llave funcionó con las manos vacías; COGER caja falla 3 veces llevando la llave → la llave estorba a COGER caja.
- **Plan.** En `PerseguirMetas._resolver`, si se lleva algo que estorba a la acción y el mundo admite SOLTAR, el primer paso es soltarlo (`perseguir_metas.py:233`); `_soltar` (`perseguir_metas.py:280`) suelta delante si ahí no hay ninguna cosa percibida y, si la hay (la caja), se mueve antes a un lugar contiguo sin peligro, el más nuevo (el patrón de «no sirve delante» de USAR). Después la caja se coge con el plan de siempre. Sin SOLTAR (Crafter), el plan no cambia: lo que estorba se aprende pero no se usa, y el coste de los fallos sigue en `tasa_estimada`.
- **Requisitos del encargo.** General: no nombra nada de ningún mundo; usa el inventario de la propiocepción («yo») y los verbos que el mundo admite (`ctx.verbos`). Se aprende de la experiencia propia: el manual no lo declara. D18: modifica la sección «requisitos» y el planificador existentes; ningún Componente, estrategia ni parámetro nuevo (reutiliza `FALLOS_BLOQUEO` = 3, el umbral de fallos seguidos que ya bloquea una acción: los mismos fallos que bastan para dejar de intentar bastan para buscar su causa).
- **Biología.** Inhibición condicionada: cuando lo esperado no llega, se aprende lo que lo impide (Rescorla, 1969; Rescorla y Wagner, 1972). El contraste entre las veces que una acción funcionó y las que falla es el que hace el modelo en la inducción por diferencia que ya existía (5.2 a), ahora en la dirección contraria: lo que solo está en los fallos.
- **Relación con `s3.refutadas`.** No la activa. `s3.refutadas` cuenta proposiciones (clase, relación: nutre, hace daño, sirve) en estado refutada (`ida/telemetria/constantes.py:277`), y hoy solo se refuta «nutre» al COMER sin efecto (`ida/nucleo/memoria/proposiciones.py:266-276`). Lo que estorba vive en la sección «requisitos», que no son proposiciones. Es el análogo en los requisitos de la refutación: una expectativa de éxito que no llega y se explica por un inhibidor. Medido: `s3.refutadas` = 0 y `s3.demostradas` = 0 antes y después en las 11 tareas.
- **Ideas de VISION.md, sección 8.** a) Sirve a la dimensión activa (recuerda los fracasos y los contrasta) y a la proactiva solo en parte: el plan da el paso que quita el estorbo, pero no hay una predicción explícita del fracaso que luego se compare. e) Una solución más completa sería predecir: imaginar el efecto de COGER (el inventario después) y ver que con la mano llena no cabe, comparando después con lo que aparece; eso pide un modelo directo del efecto (F1 apagado) y una capacidad del cuerpo («un objeto en la mano») que MiniGrid no declara (sección 9, «no hay cita de que solo se lleve un objeto a la vez»). El contraste no necesita ni lo uno ni lo otro, y no limita el inhibidor a la mano llena: vale para cualquier objeto que estorbe. Queda como mejora posible de la dimensión proactiva, no como requisito de G3-a.

**Diagnóstico** (`evaluar_minigrid.evaluar_entorno`, 10 episodios, semilla 31, plazo lógico 40, tope de 5 latidos por paso, con manual, sin herencia, con constantes de O22; 0 latidos cortados; 3/12/2026; antes = `main` 19c1e16, después = `ebd7bf8`):

| Tarea | Éxito antes → después | Qué cambia |
| --- | --- | --- |
| Empty-5x5, 8x8, 16x16, FourRooms | 10, 10, 10, 4 → iguales | Nada: los 40 episodios, idénticos |
| DoorKey-5x5, 6x6, 8x8, Unlock | 10, 10, 8, 10 → iguales | Nada: los 40 episodios, idénticos |
| UnlockPickup | 0 → 10 | Pasos medios 288,0 → 28,3; latidos medios 187,6 → 18,3; causas: tiempo 10 → objetivo 10 |
| KeyCorridorS3R1, S3R2 | 0 → 0 | Nada: idénticos (el bloqueo es otro, G3-b) |

**UnlockPickup en detalle.** En los 10 episodios: coge la llave (primera llave en la mano entre los pasos 3 y 13), abre la puerta (pasos 9 a 20), intenta coger la caja 3 veces con la llave, aprende que la llave estorba, se aparta de la caja a una casilla contigua (con la caja delante no suelta), suelta la llave (soltar = 1 en los 10), vuelve y coge la caja (lo llevado al final: la caja, 10 de 10). Coger: 5 por episodio (1 llave, 3 fallos, 1 caja), 50 en total frente a 274 antes; soltar: 10 frente a 0. `s3.acierto_requisitos` 5,7 % → 20,0 % (media por episodio).

**Crafter, mínimo, archivos y ajedrez.** `herramientas/equivalencia.py`: EQUIVALENCIA: OK (Crafter 31, 32, 31h y 31h legado idénticos; mínimo, archivos y ajedrez OK). Sin cambio de conducta: no hace falta D17 ni benchmark. Crafter no admite SOLTAR, así que el plan no cambia; no se ha medido si llega a aprender algún estorbo (no verificado).

## 12. G3-b: explorar manipulando y planes parciales (aprobado por el autor, 3/12/2026)

**El fallo.** KeyCorridor, 20 de 20 (sección 10): en S3R1 se nace en una casilla entre paredes, la puerta con llave y una puerta normal. Nadie propone abrir la puerta normal: `PerseguirMetas` no tiene plan (la bola y la llave no se ven), su balbuceo motor solo probaba COGER sobre lo de delante y solo en la vía «progresar» (que MiniGrid no declara), y la exploración no cruza una puerta cerrada. 1876 de 2153 latidos acababan «sin candidatos».

**Corrección del mundo (sin tocar la base, commit `f135dc7`).** Al probar el diseño apareció otro fallo, del adaptador: la percepción activa ofrecía como lugar «por ver» cualquier casilla vecina fuera de la vista salvo una pared recordada; con una puerta cerrada a la espalda y otra delante, el cuerpo se giraba de una a otra sin fin. El adaptador recuerda ahora las casillas vistas por última vez ocupadas por algo que no se puede coger (no transitable y fuera de `INVENTARIO`) y no las ofrece (`ida/mundos/minigrid/adaptador.py:343` y `:350`). Diagnóstico: los 110 episodios idénticos a `main` salvo 3 de KeyCorridorS3R1 (0/10 igual).

**Cambio 1: explorar manipulando (S3, commit `6a4468c`).**

- **Dueño: `PerseguirMetas` (S3 · Reaccionar), con el aprendizaje en la sección «requisitos» (S3 · Interpretar).** El balbuceo motor ya vivía ahí (5.2 c) y S3 es quien aprende el efecto de USAR y COGER. Se valoró S2 (`Explorar`, la curiosidad): su impulso sale de la novedad de lugares y objetos, y los objetos no tienen novedad (`Valoracion` solo la da a los lugares), así que habría hecho falta tocar también S1 y el impulso de S2, y la curiosidad de S2 corre a menudo en Crafter. La conducta que falta es la del animal hambriento encerrado que manipula lo que le rodea hasta dar con lo que abre (Thorndike, 1898): exploración al servicio de una necesidad sin plan, que es la vía de G3 de `PerseguirMetas`.
- **Qué prueba.** Una de `VERBOS_PROBAR` = (COGER, USAR), las acciones cuyo efecto aprende la sección «requisitos», si el mundo las admite y si el cuerpo tiene un acto propio para ella sobre una cosa (`Motor.actua_sobre_cosa`, `ida/nucleo/mundo.py:118`, «sí» por defecto; cuerpo cuadrícula, `ida/cuerpos/cuadricula/motor.py:148`: con giro, los verbos con primitiva declarada; directa, los que se hacen con [do], porque USAR es una receta). Lo que una cosa permite hacer depende del cuerpo (Gibson, 1979).
- **Dónde.** En la vía «progresar», solo lo de delante (como antes). Al servicio de una necesidad sin plan (`_probar_por`, `perseguir_metas.py:144`), `PerseguirMetas` pasa a ser elegible y prueba sobre las cosas al alcance, la de delante primero (`_probar`, `perseguir_metas.py:499`).
- **Freno.** La frecuencia de siempre (`CADA_EXPLORACION` = 5 latidos) y lo aprendido: cada (verbo, clase) se prueba una vez en la vida. Si tuvo efecto queda un requisito; si no, un intento; en los dos casos ya no se prueba.
- **Aprender el efecto.** Antes, una acción con éxito que no cambiaba el inventario se guardaba como intento fallido: abrir una puerta con la llave subía lo que pide USAR a «2 llaves» y la meta «abrir la puerta» nunca se daba por cumplida. Ahora `Requisito._cambio` (`ida/s3/interpretar/requisito.py:473`) compara lo que se percibe en el sitio de la cosa antes y después (`firmas`, `requisito.py:392`): si cambió (la puerta se abre y deja paso), es un éxito con efecto, para el requisito y para la meta. Solo USAR y COGER, y solo con el sitio a la vista.

**Cambio 2: planes parciales (S3, commit `ec738ab`).** `_resolver` devolvía None si alguna carencia no tenía plan. Ahora, si lo que falta llevar tiene plan y solo algún sitio no lo tiene, el primer paso es el de lo que se lleva, y el sitio suma el coste de buscarlo (`Escala.coste_sin_productor`) y queda para la exploración (`perseguir_metas.py:286`). Si lo que falta llevar no tiene plan, ningún paso, como antes: ir antes al sitio obligaría a volver.

**Diagnóstico** (`evaluar_minigrid.evaluar_entorno`, 10 episodios, semilla 31, plazo lógico 40, tope de 5 latidos por paso, con manual, sin herencia; 0 latidos cortados; 3/12/2026; antes = `main` 78a2ad6):

| Tarea | `main` | Mundo | Cambio 1 | Cambio 2 | Pasos medios (main → cambio 2) |
| --- | --- | --- | --- | --- | --- |
| Empty-5x5 | 10 | 10 | 10 | 10 | 9,5 → 9,5 |
| Empty-8x8 | 10 | 10 | 10 | 10 | 25,6 → 29,0 |
| Empty-16x16 | 10 | 10 | 10 | 10 | 270,1 → 172,0 |
| FourRooms | 4 | 4 | 3 | 3 | 72,2 → 75,3 |
| DoorKey-5x5 | 10 | 10 | 10 | 10 | 20,2 → 19,6 |
| DoorKey-6x6 | 10 | 10 | 10 | 10 | 25,7 → 26,5 |
| DoorKey-8x8 | 8 | 8 | 8 | 10 | 156,8 → 45,5 |
| Unlock | 10 | 10 | 10 | 10 | 12,5 → 12,3 |
| UnlockPickup | 10 | 10 | 10 | 10 | 28,3 → 27,7 |
| KeyCorridorS3R1 | 0 | 0 | 10 | 10 | 270,0 → 46,8 |
| KeyCorridorS3R2 | 0 | 0 | 0 | 0 | 270,0 → 270,0 |

En G1, el cambio 1 cambia las trayectorias (sin plan para la meta, prueba una vez COGER y USAR sobre la pared); el cambio 2 deja G1 idéntico. `s3.acierto_requisitos` (media por episodio): DoorKey-8x8 50 → 100 %, UnlockPickup 20 → 40 %, KeyCorridorS3R1 sin dato → 50 % (abrir la puerta con llave ya es un acierto); `s3.refutadas` y `s3.demostradas`, 0 en todo.

**KeyCorridor en detalle.** S3R1, con el cambio 1, en los 10 episodios: prueba coger y usar la pared, coger la puerta y usar la puerta (la abre), ve la llave, la coge, abre la puerta con llave, ve la bola, falla 3 veces al cogerla con la llave en la mano, aprende que la llave estorba (G3-a), la suelta y coge la bola (abre alguna puerta 10/10, coge la llave 10/10, abre la de la llave 10/10, suelta 10/10). S3R2, 0/10: nace en un pasillo de 3 casillas con puertas a los lados; abre alguna puerta en 2 de 10, no coge la llave en ninguno. El balbuceo propone, pero pierde en el Tribunal frente al último recurso de S1 («seguir en movimiento»), que va y viene por el pasillo: en calma la puntuación es la confianza (0,5 las dos) y la estrategia en curso suma el plus de continuidad (hasta 0,1). Experimento temporal, no incluido (semilla 31, episodios 1 a 6): con confianza 0,6 en el balbuceo por necesidad, 5 de 6 éxitos si además lo que tuvo efecto se prueba en cada cosa nueva de su clase, 3 de 6 sin eso. Resolverlo es un tercer cambio de la base (el arbitraje entre un último recurso de un sistema y una opción real de otro; `VISION.md`, idea f), fuera de este encargo.

**Crafter, mínimo, archivos y ajedrez.** Tras cada cambio, `herramientas/equivalencia.py`: EQUIVALENCIA: OK (Crafter 31, 32, 31h y 31h legado idénticos; mínimo, archivos y ajedrez OK). Sin D17 ni benchmark. En Crafter, USAR solo es una receta, así que el cuerpo no tiene acto de USAR sobre una cosa y el balbuceo no lo prueba; ninguna meta de Crafter declara la necesidad que sacia (`tests/test_minigrid.py`, `test_en_crafter_perseguir_metas_no_sirve_al_hambre_ni_a_la_sed`), así que la vía nueva no se usa; y en 10 000 pasos (semilla 31) no se propone ningún plan parcial (7807 propuestas de `PerseguirMetas`, 0 parciales). Comprobado también, con el código final, que el balbuceo de Crafter propone lo mismo que el anterior en 3000 latidos (semilla 31, 618 llamadas; semilla 32, 160; 0 diferencias).

**Medición final de G3** (`evaluar_minigrid.py --nivel 2|1 --episodios 50 --semilla 31 --plazo-logico 40`, tope normal de 20 latidos por paso, sin herencia; `datos/evaluacion/minigrid/g3b_final_*_31.json`; 0 latidos cortados en todo; 3/12/2026). «G3» es la medición final de la sección 9 (`g3_final_*_31.json`, antes de G3-c, G3-a y G3-b):

| Tarea | Con manual (G3 → G3-b) | Sin manual | Azar |
| --- | --- | --- | --- |
| DoorKey-5x5 | 86 % → 100 % [92,9; 100] | 0 % → 0 % | 6 % |
| DoorKey-6x6 | 94 % → 100 % [92,9; 100] | 0 % → 0 % | 8 % |
| DoorKey-8x8 | 92 % → 100 % [92,9; 100] | 0 % → 0 % | 6 % |
| Unlock | 100 % → 100 % [92,9; 100] | 0 % → 0 % | 6 % |
| UnlockPickup | 0 % → 100 % [92,9; 100] | 0 % → 0 % | 0 % |
| KeyCorridorS3R1 | 0 % → 100 % [92,9; 100] | 0 % → 0 % | 4 % |
| KeyCorridorS3R2 | 0 % → 2 % [0,4; 10,5] | 0 % → 0 % | 0 % |
| Empty-5x5 | 100 % → 100 % | 100 % → 100 % | 56 % |
| Empty-8x8 | 100 % → 100 % | 100 % → 100 % | 40 % |
| Empty-16x16 | 100 % → 100 % | 68 % → 68 % | 12 % |
| FourRooms | 50 % → 54 % [40,4; 67,0] | 24 % → 24 % | 2 % |

Pasos medios en los éxitos con manual: DoorKey-5x5 19,9; 6x6 24,8; 8x8 42,6; Unlock 12,5; UnlockPickup 28,1; KeyCorridorS3R1 47,3; S3R2 194 (1 éxito). El azar es el mismo que en G3 (no depende del organismo). Sin manual siguen en 0 todas las tareas de G3: la misión no significa nada para un recién nacido (la medición con herencia es de G5). Fallo que queda: KeyCorridorS3R2 (49 de 50), el arbitraje descrito arriba.

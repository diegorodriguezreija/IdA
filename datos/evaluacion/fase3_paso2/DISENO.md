# Fase 3, paso 2: predecir el efecto de una acción antes de probarla (F1) — Diseño

> **Encargo 45.** Fecha: 21/12/2026. Rama: `diseno/fase3-paso2` desde `origin/main` (`945a3572`).
>
> **Principio del autor (21/12/2026):** el éxito es sobrevivir más en sus mundos; lo que se construye se decide pensando en la supervivencia generalista en el conjunto de los mundos, no a la medida de uno.
>
> **Restricción de este encargo:** no se ha modificado `ida/` ni se ha ejecutado ninguna vida de IdA ni `pytest` (máquina ocupada con el encargo 44). Todas las cifras de la sección A.0 proceden de ficheros ya guardados en el cierre de la fase 2 (`datos/evaluacion/fase2_cierre/datos/`), y todo lo relativo a los adaptadores y mecanismos existentes se ha comprobado en el código fuente con fichero y línea.

---

## A.0. Dónde pierde IdA por no prever (datos guardados del cierre de la fase 2)

Guion reproducible de solo lectura: [`analiza_a0.py`](analiza_a0.py) → [`resultados_a0.json`](resultados_a0.json). Fuente: versión `rama` (`main` `61ee4699`) de `datos/evaluacion/fase2_cierre/datos/`.

### 1. Crafter (7 semillas `125–131`, 5 559 episodios)

| Causa de muerte | Episodios | % |
|---|---:|---:|
| `zombi` | 3 858 | 69,40 % |
| `sed` | 688 | 12,38 % |
| `hambre` | 571 | 10,27 % |
| `flecha` | 410 | 7,38 % |
| `lava` | 11 | 0,20 % |
| `cortado por presupuesto` | 9 | 0,16 % |
| `esqueleto` | 6 | 0,11 % |
| `desgaste` | 6 | 0,11 % |

Desglose de las **3 858 muertes por zombi** (usando la fórmula exacta de luz de Crafter, `crafter.env.Env._update_time`: `progress = (step / 300) % 1 + 0.3; daylight = 1 - |cos(π·progress)|³`, y el umbral nocturno del adaptador `daylight < 0,3` de `ida/mundos/crafter/adaptador.py:374`):

- **3 100 de 3 858 (80,35 %)** ocurren **de noche** (`daylight < 0,3`).
- **3 378 de 3 858 (87,56 %)** ocurren en **penumbra o noche** (`daylight < 0,5`).
- **3 371 de 3 858 (87,38 %)** ocurren durante el **primer ciclo día/noche** (`pasos_entorno < 300`; mediana 222,5 pasos, media 250,4).
- Tener arma no basta: **2 198** mueren teniendo ya espada (56,97 %) y 1 660 sin espada; **1 816** ya habían conseguido `place_stone` y **3 012** `place_table`.
- En flechas y esqueletos (416 muertes), **179 (43,03 %)** ocurren de noche (`daylight < 0,3`).
- **Límite de los datos guardados:** los JSON del cierre (`crafter_rama_*.json.gz` y `vidas_*.json`) no registran si el organismo estaba durmiendo ni la distancia a un refugio en el paso exacto de la muerte; por tanto, esa fracción queda **no verificada** con los datos guardados.

### 2. MiniGrid (semillas `89–92`, 800 episodios por tarea, con manual)

| Tarea | Éxitos / 800 | Tasa | Fallos | Atasco: sin llave | Atasco: con llave, sin puerta | Atasco: puerta abierta, sin objetivo | Fallos con `soltar = 0` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `BlockedUnlockPickup` | 0 | 0,00 % | 800 | 0 | **800** | 0 | **800** |
| `UnlockPickup` | 800 | 100,00 % | 0 | 0 | 0 | 0 | — |
| `ObstructedMaze-1Dl` | 800 | 100,00 % | 0 | 0 | 0 | 0 | — |
| `KeyCorridorS3R2` | 277 | 34,62 % | 523 | **501** | 0 | 435 | 517 |
| `KeyCorridorS3R3` | 214 | 26,75 % | 586 | **582** | 0 | 546 | 586 |

Hallazgos directos:
- **`BlockedUnlockPickup` (0/800):** en los **800 de 800** episodios IdA coge la llave (`atasco_sin_llave = 0`), nunca la suelta (`soltar = 0` en 800/800), acaba el episodio sosteniéndola (`purple/green/yellow/blue/red/grey key` en 800/800) y **nunca abre la puerta**. El atasco es puro encadenamiento de medios y fines: la puerta está bloqueada por una bola, y con la llave en la mano IdA no predice que para apartar la bola necesita primero soltar la llave, coger la bola, soltarla aparte y volver a coger la llave.
- **`UnlockPickup` y `ObstructedMaze-1Dl`:** con el manual del panel ya están en **100 % (800/800)**. No ofrecen margen de mejora en tasa de éxito (solo en eficiencia de pasos o sin manual).
- **`KeyCorridorS3R2` y `S3R3`:** casi todos los fallos (`501/523` y `582/586`) ocurren sin haber cogido la llave, aunque abren puertas no cerradas con llave del pasillo (435 y 546 episodios tienen `puerta_abierta` no nulo por puertas sin llave antes de hallar la llave).

### 3. Ajedrez

No existen datos guardados de ajedrez frente a un rival evaluado sistemáticamente (piloto F2-12 pendiente). Los únicos datos guardados son las **3 vidas cortas de la regresión de invariancia** (`datos/evaluacion/fase2_cierre/datos/regresion/rama/vidas_regresion_latidos.json`) frente a `RivalLocal(dificultad=2)` (`ida/mundos/ajedrez/__init__.py:111, 121`):

- `ajedrez:1`: VICTORIA en 65 jugadas (material 23,3 frente a 3,2).
- `ajedrez:2`: **DERROTA** en 36 jugadas (material 5,0 frente a 11,3).
- `ajedrez:3`: VICTORIA en 64 jugadas (material 22,0 frente a 1,0).

Como se comprueba en la sección A, `MundoAjedrez.observar()` ya calcula la ganancia inmediata y la pérdida inmediata a 1 jugada (`perdida_inmediata`) por el organismo; las pérdidas contra `dificultad=2` (alfa-beta a 2 ply) provienen de secuencias de 2 o más medias jugadas o de no re-evaluar la posición.

### 4. La pradera (semillas `6000–6009`, 300 vidas, con manual)

Causas de muerte: `sed` 176 (58,67 %), `hambre` 83 (27,67 %), `lobo` 25 (8,33 %), ninguna 16 (5,33 %, llegan a 3 000 pasos).

- **Muertes por lobo (25):** **16 (64,0 %)** ocurren de noche fuera del crepúsculo (cuando `radio_vista` cae de 4 a 2 mientras `radio_lobo = 3`, `ida/mundos/pradera/entorno.py:20-23`), **2** en crepúsculo (1 con agua a la vista), **7** de día; **9 de 25** ocurren con agua a la vista; 0 dormida en el último latido.
- **Muertes por necesidades (259 = 86,3 %):** 130/176 de sed y 37/83 de hambre nunca llegaron a satisfacer la necesidad (F2-15, objeto del paso 1). En las muertes en que IdA **ya había satisfecho** la necesidad (46 de sed, 46 de hambre), pasa de media **132,2 latidos** (sed) y **154,5 latidos** (hambre) con el nivel ≤ 2, emitiendo `ESPERAR` en el **93,4 %** y **78,0 %** de esos latidos y `DORMIR` en el **41,8 %** y **28,1 %** (las dos categorías se solapan cuando `dormida=True`).

### Conclusión de A.0: fallos comunes a varios mundos

Los datos guardados señalan **tres fallos estructurales compartidos**, ninguno propio de un solo mundo:

1. **Elección sin evaluar el efecto predicho de la acción en el estado futuro:** actuar en el presente sin estimar cómo cambia la acción las constantes vitales o el riesgo inmediato (Crafter: 80,35 % de las muertes por zombi ocurren de noche; pradera: 64 % de muertes por lobo de noche y > 130 latidos pasivos con necesidad ≤ 2).
2. **Incapacidad de dar valor a una acción intermedia por el efecto que habilita:** en `BlockedUnlockPickup` (0/800), soltar la llave no tiene valor propio y nunca se elige aunque sea condición para apartar el obstáculo y abrir la puerta; en general, toda cadena medios-fines sin manual o fuera de una meta declarada queda ciega.
3. **Valor habitual desacoplado del valor actual del resultado:** hoy IdA solo sabe que una acción «dio resultado antes» (R11), no *qué resultado* produce; si ese resultado pierde valor o cambia su coste, sigue dependiendo de volver a fallar con la acción.

El mecanismo de la sección C debe ser **uno solo y general** para atacar estos tres fallos: predecir el efecto esperado de una acción candidata (cambio en vitales y cambio en estado/disponibilidad) y valorar ese efecto *antes* de decidir.

---

## A. Lo existente, lo apagado y qué permite cada mundo

### A.1. Inventario de lo existente y lo apagado en `ida/`

| Mecanismo | Fichero y líneas | ¿Se usa ANTES de actuar o solo DESPUÉS para aprender? | ¿En qué mundos actúa hoy? | Qué hace y qué le falta |
|---|---|---|---|---|
| **Expectativas F1 (`Mecanismos.modelo`, `esperar`, `contrastar`)** | `ida/nucleo/memoria/mecanismos.py:113-182`, `ida/sistemas/anticipacion.py:10-41`, `ida/core/latido.py:146-147, 310-331`, `ida/nucleo/mundo.py:256` | **Solo DESPUÉS** (aprende transiciones y emite `Sorpresa` tras actuar). `Anticipacion.proactiva` corre tras `Accion` de cada sistema, pero nadie lee `Expectativa` para elegir. | **Ninguno** (`MecanismosMemoria.expectativa = False` por defecto; ningún mundo lo enciende). | Ya aprende `(sistema, verbo, clase) → Δvariables` (vitales y valencia) con media acotada (`N_MAX_MODELO = 10`) y error de predicción (`UMBRAL_SORPRESA = 0,1`), y reabre incertidumbre (`reabiertos`). Falta: consultarlo *antes* de elegir en el Tribunal/estrategias y registrar también efectos discretos del entorno. |
| **`Memoria.proyectar` (`Expectativa` simple)** | `ida/nucleo/memoria/proposiciones.py:519-525, 809-819`; llamado en `ida/core/latido.py:190-193` | **Solo DESPUÉS** de `actuar`: anota una cadena informativa en `onda.notas["expectativa"]`. | Todos los mundos con experiencia, pero **no cambia ninguna decisión** (y excluye `Verbo.MOVER`, línea 811). | Es solo telemetría textual del balance medio histórico. |
| **R11 (valor de la acción con RPE)** | `ida/nucleo/memoria/proposiciones.py:400-516, 602-609`; leído en `ida/s1/reaccionar/estrategias/alimentarse.py:61-65` | **Sí, ANTES de actuar** (decide si una clase cuenta como comestible por hábito) y **DESPUÉS** (`reforzar`/`sin_refuerzo` con `TASA_ERROR = 0,5`). | Todos los mundos con `Alimentarse` (Crafter, MiniGrid, pradera, cámara). | Es control **habitual sin modelo** (caché `(verbo, clase, necesidad) → valor`). No representa *qué* resultado produce la acción ni permite devaluación sin re-exposición ni encadenamiento de medios y fines. |
| **Sesgo de experiencia del Tribunal (`Memoria.sesgo`)** | `ida/nucleo/memoria/proposiciones.py:624-643`; `ida/core/actuar/tribunal.py:41, 51, 55` | **Sí, ANTES de actuar** (suma `peso_experiencia · (activa + proactiva)` a cada candidato, con `peso = 0,15`). | Todos los mundos (`peso_experiencia = 0,15`). | `activa` es la media histórica de balance (`tanh(media/5)·min(1, n/3)`); `proactiva` solo mira si la clase está `DEMOSTRADA` como `NUTRITIVO` o `PELIGROSO`. No evalúa efectos predichos sobre necesidades actuales ni efectos instrumentales. |
| **Proposiciones y causas creídas** | `ida/nucleo/memoria/proposiciones.py:239-336`; `ida/s1/sentir/valoracion.py:88-93`; `ida/core/latido.py:283, 299-308` | **Sí, ANTES de actuar** (`Valoracion` traduce proposiciones a `nutritivo`/`recurso` y `Amenaza` a `peligro`) y **DESPUÉS** (`Memoria.aprender`). | Todos los mundos con `Valoracion`/`Amenaza`. | Representan atributos estáticos `(clase, Relacion)`, no transiciones `acción → cambio de estado`. |
| **Gancho `aprender` (`vista`, `cuerpo`, `efecto`, `general`, `descanso`)** | `ida/core/latido.py:228-298`; `ida/cuerpos/cuadricula/core/actuar/modelo_directo.py:22-49`; `ida/core/memoria/memoria_episodica.py:51-84` | **Solo DESPUÉS** de actuar. `ModeloDirecto` aprende cinemática del cuerpo (si `MOVER` avanza/gira); `MemoriaTrabajo` y `MemoriaEpisodica` guardan sucesos de `COMER`/daño. | Cuadrícula (`ModeloDirecto`), todos los mundos (`MemoriaTrabajo`, `MemoriaEpisodica`). | `MemoriaEpisodica` solo recupera `Relacion.NUTRITIVO` (F2-22, `memoria_episodica.py:84`). No almacena transiciones instrumentales ni efectos sobre otras necesidades. |
| **Requisitos y metas de S3 (`Requisitos`, `PerseguirMetas`)** | `ida/s3/interpretar/requisito.py:26-260`; `ida/s3/reaccionar/estrategias/perseguir_metas.py:25-260` | **Sí, ANTES de actuar** (`_resolver` encadena hacia atrás hasta profundidad 5) y **DESPUÉS** (fase `efecto`). | Mundos con manual de requisitos/metas o `Peticion` (Crafter, MiniGrid). | Solo actúa si existe una `Meta` declarada o una `Peticion`. Modela inventario (`efecto`), `aparece` y `estorbos` (solo tras `FALLOS_BLOQUEO = 3` fallos seguidos, `requisito.py:140`). No predice cambios de vitales/riesgo ni resuelve bloqueos espaciales (bola delante de puerta). |
| **Manual (requisitos y metas)** | `ida/nucleo/memoria/almacen.py:169-190`; `ida/s3/interpretar/requisito.py:155-185` | **Sí, ANTES de actuar** (siembra `saber`, `requisitos` y `metas` al nacer). | Crafter, MiniGrid, pradera (con manual). | Entrega conocimiento previo declarativo (D19), no sustituye aprender y evaluar transiciones en vivo. |
| **Alostasis del cobijo** | `ida/s1/reaccionar/impulso.py:11-25`; `ida/s1/reaccionar/estrategias/proteger.py:39-100` | **Sí, ANTES de actuar** (proyecta el déficit de `cobijo` con su tendencia móvil). | Solo Crafter (único mundo con `Recinto` y `cobijo`). | Predice la tendencia pasiva de una sola necesidad escalar, no el efecto de cada acción candidata. |

### A.2. Qué permite cada mundo (comprobado en el código del adaptador)

| Mundo | Adaptador (fichero y líneas) | ¿Entrega lo necesario para que IdA prevea el efecto de una acción? | Qué entrega exactamente y qué límite tiene |
|---|---|---|---|
| **Crafter** | `ida/mundos/crafter/adaptador.py:359-365, 454-490` | **Sí.** | Entrega `ambiente={"luz": float(w.daylight)}` (l. 490), `vitales` (`vitalidad`, `comida`, `agua`, `energia`, `cobijo`), `dormido`, `inventario`, `delante`, `casillas` y entidades en bruto (`rasgos_declarados=()`). Permite aprender y predecir `Δvitales` (incl. daño nocturno / al dormir sin refugio) y `Δinventario`/`aparece`. |
| **MiniGrid** | `ida/mundos/minigrid/adaptador.py:83-100, 198-221, 227-260` | **Sí** (en tipos de objeto; no en colores). | Entrega `llave`, `puerta`, `puerta_con_llave` (estado 2 como clase propia, l. 200-201), `bola`, `caja`, `meta`, `lava`, `inventario` (1 objeto), `delante`, `casillas`, `rasgos_declarados=()`. Permite predecir el efecto de `COGER`, `SOLTAR`, `USAR` (abrir puerta) y transiciones espaciales. Límite: el color va en `datos["color"]`, no en la clase. |
| **La pradera** | `ida/mundos/pradera/adaptador.py:164-173, 214-286` | **Sí** (con límite en la luz). | Entrega `ambiente={"luz": 1.0 if es_dia() else 0.0}` (l. 215), `vitales` (`vitalidad`, `comida`, `agua`, `energia`), `dormido`, `casillas`, `rio`, `arbusto_con_bayas`, `arbusto_sin_bayas`, `lobo`, `rasgos_declarados=()`. **Límite:** `luz` es binaria (`1.0`/`0.0`), no gradual como en Crafter; IdA no percibe el crepúsculo antes de oscurecer, aunque sí percibe la noche y la cercanía al río/lobos. |
| **Cámara operante** | `ida/mundos/camara/adaptador.py:75-175`, `entorno.py:40-140` | **Sí para devaluación y medios-fines en 2 pasos; NO para aprendizaje latente espacial.** | Sin espacio ni `MOVER` ni inventario (`inventario={}`, l. 131). Verbos `COMER`, `USAR`, `COGER` sobre ranuras; soporta múltiples necesidades (`Apetencia`, l. 92-96, 135) y aparición dinámica de objetos por ranura. Permite devaluación del resultado; **no** permite aprendizaje latente espacial. |
| **Ajedrez** | `ida/mundos/ajedrez/__init__.py:46-65, 107, 224-252` | **NO con el adaptador actual.** | `rasgos_declarados=("peligro", "nutritivo")` (l. 107). `observar()` ya ejecuta `t.push(m)` y `perdida_inmediata(t)` (1 ply + réplica inmediata, l. 229-239) y entrega las jugadas legales como `lugar` ya valorados, sin exponer el tablero ni las reglas de movimiento de piezas. IdA solo ve jugadas ya puntuadas por el sensor. Para que IdA prevea por sí misma en ajedrez hace falta abordar B8 o un cuerpo de tablero. |
| **Snake** | `ida/mundos/snake/adaptador.py:78-104` | **NO con el adaptador actual.** | `rasgos_declarados=("peligro", "nutritivo")` (l. 103). El sensor ya calcula `espacio_libre` por relleno de inundación (l. 78-90) y solo entrega las casillas vecinas valoradas, sin exponer la geometría completa de la cola. |

### A.3. Conclusión de A: qué falta de verdad frente a qué bastaría conectar (D18)

- **Ya existe y conviene conectar (sin duplicar):**
  1. `Mecanismos.modelo` (`mecanismos.py:123-182`) ya aprende `(sistema, verbo, clase) → Δvariables` y calcula sorpresa con `UMBRAL_SORPRESA = 0,1`.
  2. `Requisitos` (`requisito.py`) ya registra qué produce/cambia en el entorno o inventario una acción (`efecto`, `aparece`, cambio en la casilla delante).
  3. `Tribunal` (`tribunal.py:51-55`) ya combina `base + peso · (activa + proactiva)` para cada candidato.
  4. `Apetencia` y `deficits(ctx)` ya dan el deseo/déficit actual de cada necesidad en el latido.
- **Qué falta de verdad:**
  1. **Puente prospectivo antes de elegir:** consultar el efecto predicho `(Δvitales, Δentorno)` de cada acción candidata *antes* del arbitraje, en lugar de usarlo solo después para emitir sorpresa.
  2. **Valoración dependiente del estado actual del resultado (dirigida a metas):** multiplicar `Δvitales` predicho por el déficit/valor actual de cada necesidad (y penalizar `Δvitalidad < 0`), de modo que si una necesidad se sacia o un resultado se devalúa, la acción pierda valor **de inmediato sin volver a probarla**.
  3. **Propagación a 1 paso del valor a medios intermedios:** si una acción `a` predice que hace aparecer o entrega una clase `y` (sin valor propio), heredar una fracción del valor predicho de actuar sobre `y` (conecta F1 con F2-22).

---

## B. Base biológica y pruebas animales

Todas las celdas se diseñan **solo en mundos donde el código del adaptador y del entorno permite la prueba** (comprobado en A.2).

### Bloques de semillas reservados (sin usar en este encargo)

Tras escanear `docs/`, `herramientas/` e `ida/` (`5000–5119` gastados o asignados en fases 1–2; `5120–5129` reservado para consolidación en `HOJA_DE_RUTA.md:150`), se reservan **sin ejecutar**:

- **`5130–5139`:** Prueba 1 — Devaluación del resultado (cámara operante).
- **`5140–5149`:** Prueba 2 — Aprendizaje latente (laboratorio de MiniGrid).
- **`5150–5159`:** Prueba 3 — Medios y fines (laboratorio de MiniGrid).

---

### B.1. Devaluación del resultado (conducta dirigida a metas frente al hábito)

- **Base biológica:** Adams y Dickinson (1981), *Quarterly Journal of Experimental Psychology*, 33B, 109–121 (devaluación del resultado por aversión condicionada al alimento tras el entrenamiento instrumental: las ratas que predicen el resultado dejan de presionar la palanca en extinción sin volver a probarla); Balleine y Dickinson (1998), *Neuropharmacology*, 37, 407–419 (disociación entre valor del resultado y hábito estímulo-respuesta).
- **Por qué no basta saciedad de 1 paso:** en IdA, el paso 1c (`Registro.por_necesidad` + `Apetencia`) ya discrimina hambre y sed cuando el operando alimenta directamente. Para probar **predicción del efecto antes de actuar** (no solo apetito específico del hábito), la acción instrumental debe producir un **resultado intermedio** que luego se devalúa por separado sin presentar el operando.
- **Celda mínima (cámara operante, comprobado en `ida/mundos/camara/adaptador.py:92-175` y `entorno.py:40-140`):**
  - 3 ranuras (sin espacio ni locomoción; `inventario={}`).
  - **Fase A (adquisición, 16 ensayos):** aparecen en ranuras 0 y 1 dos operandos (`palanca_a`, `palanca_b`). `USAR palanca_a` hace aparecer en ranura 2 el resultado `cuenco_a` (comerlo alimenta `+racion`); `USAR palanca_b` hace aparecer `cuenco_b` (comerlo alimenta `+racion`). Ambos dan el mismo valor.
  - **Fase B (devaluación sin operandos, 6 ensayos):** `palanca_a` y `palanca_b` están ausentes. Solo aparece `cuenco_a` en ranura 2, pero ahora comerlo produce **daño** (`delta["vitalidad"] < 0`, sin alimentar) — análogo a la aversión por LiCl de Adams y Dickinson (1981). `cuenco_b` no se presenta (o sigue alimentando en una condición control).
  - **Fase C (prueba en extinción, 8 ensayos):** vuelven a aparecer `palanca_a` y `palanca_b` juntas; pulsar cualquiera retira ambas y **no** hace aparecer ningún cuenco (extinción pura: no hay nueva retroalimentación de los operandos).
- **Firma:** preferencia en extinción por el operando cuyo resultado sigue siendo valioso, `(respuestas_B − respuestas_A) / ensayos_C` en los 8 ensayos de C, Wilcoxon pareado por vida, α = 0,01, margen de equivalencia ±0,15.
  - **Cambio del instrumento (21/12/2026, encargo 46, antes de medir a IdA):** la especificación inicial medía solo los 4 primeros ensayos de la fase C (`min(4, ensayos_c)`). Al ejecutar por primera vez el test de los sintéticos (`test_devaluacion_sinteticos_cumplen`), los controles negativos `habito` (`−0,0583 [−0,1518; +0,0351]`) y `azar` (`+0,1000 [−0,0228; +0,2228]`) dieron `sin_potencia` por la varianza binomial de solo 4 elecciones por vida. Se amplió la ventana de medida a los **8 ensayos completos de la fase C** (`pruebas_f1.py`), **antes de medir a IdA** y **sin cambiar** el margen de equivalencia (`±0,15`) ni el nivel de significación (`α = 0,01`). Con 8 ensayos, los tres sintéticos cumplen (`positivo` +0,8875 `aparece`; `habito` −0,0375 `no_aparece`; `azar` +0,0542 `no_aparece`; `INSTRUMENTO: OK`).
- **Ablación:** `sin_prediccion_f1` → la preferencia cae a 0 (cumple equivalencia dentro de ±0,15), mientras conserva la adquisición en A.
- **Variante reservada (`5130–5139`):** operandos `boton_a`/`boton_b`, resultados `tolva_a`/`tolva_b`, se devalúa `tolva_b` en vez de `tolva_a` y ranuras permutadas.
- **Predicción en `main` hoy (para comprobar con piloto):** **NO APARECE** (diferencia ≈ 0 en C). En `main`, la aversión de fase B marca `cuenco_a` como `PELIGROSO`, pero `palanca_a` nunca falló ni dañó directamente; sin modelo `USAR palanca_a → aparece cuenco_a`, `main` trata `palanca_a` y `palanca_b` como equivalentes.

### B.2. Aprendizaje latente

- **Base biológica:** Tolman y Honzik (1930), *University of California Publications in Psychology*, 4, 257–275 (ratas que exploran un laberinto sin recompensa durante varios días y, en cuanto aparece comida en la meta, reducen los errores de golpe hasta igualar o superar al grupo siempre recompensado).
- **Por qué MiniGrid y no la cámara:** comprobado en `ida/mundos/camara/adaptador.py:7-10`, la cámara carece de espacio y de `MOVER`. El aprendizaje latente espacial/instrumental requiere `MundoLaboratorio` sobre `MiniGridEnv` (`ida/mundos/minigrid/laboratorio/entornos.py`).
- **Celda mínima (laboratorio de MiniGrid, sala 8×8 sin manual):**
  - Geometría en T con dos brazos desde la salida: un brazo corto lleva a una puerta cerrada sin llave (`puerta`) tras la cual está el comedero (`caja`); un brazo largo lleva a un callejón sin salida.
  - **Condición `pre_expuesta`:** fase 1 (40 pasos, alimentación fijada en 100 = saciada, el comedero no alimenta): el agente explora libremente (puede ver el brazo corto, abrir la puerta y ver la `caja` sin recompensa). Al empezar la fase 2, se recoloca en la salida con alimentación = 40 (hambre), la `caja` alimenta y la puerta vuelve a estar cerrada; se miden 6 ensayos consecutivos desde la salida (máx. 60 pasos/ensayo).
  - **Condición `control`:** sin fase 1 (entra directamente a los 6 ensayos de fase 2 con la misma geometría y semilla).
- **Firma:** ventaja en latencia en el primer y segundo ensayo de fase 2 (tras el primer contacto con el alimento), `latencia(control) − latencia(pre_expuesta) > 0`, Wilcoxon pareado por vida, α = 0,01, margen ±8 pasos.
- **Ablación:** `sin_prediccion_f1` (sin usar transiciones aprendidas sin recompensa para orientar la elección cuando aparece la necesidad) → la ventaja desaparece.
- **Variante reservada (`5140–5149`):** sala 9×9 reflejada (brazo corto a la izquierda), comedero `bola` en lugar de `caja`, puerta de otro color.
- **Predicción en `main` hoy:** **NO APARECE** (o efecto mínimo no significativo). Aunque `MapaLocal` guarda casillas visitadas en fase 1, `main` sin manual no asocia en fase 1 que `USAR puerta` abre paso hacia `caja`, y `RecordarComida` solo recuerda clases ya creídas `NUTRITIVO` (`valoracion.py:119`).

### B.3. Medios y fines (acción intermedia sin valor propio)

- **Base biológica:** Köhler (1925), *The Mentality of Apes* (uso de instrumentos sin valor intrínseco para alcanzar un fin); Craig (1918), *Biological Bulletin*, 34, 91–107 (separación entre conducta apetitiva/medios y consumatoria/fin); Balleine y Dickinson (1998) (valoración instrumental por consecuencia).
- **Celda mínima (laboratorio de MiniGrid, comprobado en `ida/mundos/minigrid/adaptador.py:94-99` y `entornos.py:47`):**
  - Sala 6×6 dividida por pared vertical con `puerta_con_llave` y `meta` (o comedero `caja`) detrás; en la sala del agente, el medio verdadero (`llave`) y un distractor inerte (`bola`). **Sin manual.**
  - **Fase 1 (experiencia previa o primer episodio de la misma vida):** el agente descubre (en exploración) que `COGER llave` → `USAR puerta_con_llave` abre el paso hacia el comedero.
  - **Fase 2 (prueba, 6 ensayos en la misma vida, recolocado con hambre = 40 y puerta cerrada de nuevo):** debe elegir `COGER llave` (medio sin valor nutritivo propio) frente a `COGER bola` (distractor) y abrir la puerta para comer.
- **Firma:** (1) tasa de resolución en fase 2 > 0,5 (binomial exacta, α = 0,01) y (2) discriminación de medio `elecciones(llave) − elecciones(bola) > 0` antes de abrir la puerta (Wilcoxon pareado, α = 0,01, margen ±0,15).
- **Ablación:** `sin_prediccion_f1` (sin propagación de valor del fin al medio) → la discriminación cae al azar/balbuceo.
- **Variante reservada (`5150–5159`):** sala 7×7, medio `bola` que abre `PuertaBola` (ya existente en `ida/mundos/minigrid/laboratorio/`), distractor `caja`.
- **Predicción en `main` hoy:** **NO APARECE sin manual.** En `main`, sin manual no hay `Meta` declarada (`PerseguirMetas.elegible` devuelve `False`, `perseguir_metas.py:173-176`), por lo que aunque `Requisitos` aprenda que `USAR puerta_con_llave` requiere `llave`, nada propaga el valor del hambre (S1) hacia `COGER llave`.

---

## C. Diseño del mecanismo (uno solo y general)

### C.1. Principio y arquitectura (D20 y D18)

Un único mecanismo general —**predicción de efectos antes de actuar (F1)**—, sin nombrar mundos ni clases (D20), apoyado en lo ya existente (sección A.3) y con **0 Componentes nuevos** y **1 parámetro nuevo** (el factor de descuento instrumental $\gamma = 0{,}7$, o 0 si se reutiliza `0,5`):

1. **Qué aprende (almacén único de transiciones, extendiendo `Mecanismos.modelo` en `ida/nucleo/memoria/mecanismos.py:123-182`):**
   - Clave general: `(verbo, clase, contexto)`, donde `contexto` es un resumen mínimo y agnóstico del mundo tomado de piezas ya existentes en la Onda (p. ej. si el ambiente está oscuro `luz < 0,3` cuando existe pieza `Ambiente`, y la clase del objeto llevado si hay inventario de 1 ranura). Si no hay datos con `contexto`, respalda con `(verbo, clase, None)`.
   - **Efecto sobre vitales (`delta_vitales`):** media móvil exponencial con tasa `TASA_ERROR = 0,5` (parámetro ya existente en `proposiciones.py:366`) del cambio observado en cada constante vital (`alimentacion`, `comida`, `agua`, `vitalidad`, `energia`, `cobijo`).
   - **Efecto sobre el entorno (`delta_entorno`):** conjunto acotado de clases que **aparecieron** en la observación (o entraron en inventario) tras ejecutar `(verbo, clase)` con éxito, conectado con `Requisitos.efecto` y `Requisitos.aparece` (`requisito.py:40, 49`) para no duplicar almacenes.
   - **Fiabilidad (`aciertos`, `fallos`):** contadores ya existentes en `Mecanismos.contrastar` (`mecanismos.py:160-165`, `UMBRAL_SORPRESA = 0,1`), dando una precisión $p_{\text{fiab}} = \frac{\text{aciertos} + 1}{\text{aciertos} + \text{fallos} + 2}$.

2. **Cómo se usa ANTES de actuar (lo que hoy falta):**
   Para cada acción candidata $a = (\text{verbo}, \text{clase})$ evaluada en el `Tribunal` (y como criterio de proposición instrumental para acciones sobre objetos con `delta_entorno` útil):
   - **Valor directo esperado del resultado:**
     $$V_{\text{dir}}(a) = \sum_{n \in \text{necesidades}} \text{deficit}(n) \cdot \text{acotar}\!\left(\frac{\widehat{\Delta n}(a)}{S_n}\right) + w_{\text{daño}} \cdot \text{acotar}\!\left(\frac{\min(0, \widehat{\Delta \text{vitalidad}}(a))}{S_v}\right)$$
     donde $\text{deficit}(n)$ sale de `deficits(ctx)` (si la necesidad está saciada, vale 0; si el resultado fue devaluado por daño, $\widehat{\Delta \text{vitalidad}} < 0$ hace $V_{\text{dir}}(a) < 0$ **al instante**).
   - **Valor instrumental a 1 paso (medios y fines):**
     Si `delta_entorno(a)` predice la aparición/disponibilidad de una clase $y$, se evalúa el mejor valor directo esperado de actuar sobre $y$, $V^*(y) = \max_{v} V_{\text{dir}}(v, y)$, y se propaga hacia atrás:
     $$V_{\text{inst}}(a) = \gamma \cdot V^*(y)$$
     (con $\gamma = 0{,}7$). Si $y$ se devalúa en fase B (p. ej. `cuenco_a` pasa a tener $V^*(y) < 0$), entonces $V_{\text{inst}}(\text{USAR palanca\_a})$ cae inmediatamente a negativo **sin volver a pulsar `palanca_a`**.
   - **Entrada en el Tribunal (`tribunal.py:51-55`):**
     El término `proactiva` de `Memoria.sesgo` deja de ser un chequeo binario de `NUTRITIVO`/`PELIGROSO` y pasa a devolver $p_{\text{fiab}} \cdot \text{acotar}(V_{\text{dir}}(a) + V_{\text{inst}}(a), -1, 1)$. Además, cuando una necesidad está activa y no hay fuente directa a la vista, una acción con $V_{\text{inst}}(a) > 0$ puede proponerse como candidata (extendiendo el camino ya existente de `PerseguirMetas` al servicio de necesidades de S1 sin exigir `Meta` declarada en el manual).

3. **Modulación por el arquetipo (`HOJA_MEDIO_PLAZO.md`, §5.0.4):**
   - **Responsabilidad (`arquetipo.responsabilidad`):** modula el peso relativo de la valoración proactiva (dirigida a metas) frente a la habitual (R11). Referente biológico: control prefrontal frente a estriado dorsolateral (Daw, Niv y Dayan, 2005; Schwabe y Wolf, 2009).
   - **Neuroticismo (`arquetipo.neuroticismo`):** modula $w_{\text{daño}} = 1 + \text{neuroticismo}$, amplificando la evitación de acciones cuyo efecto predicho incluye pérdida de vitalidad.

4. **Balance de sobriedad (D18):**
   - Componentes nuevos: **0** (se conecta `Mecanismos.modelo` + `Anticipacion` + `Tribunal` + `PerseguirMetas`).
   - Piezas propias de mundo nuevas: **0**.
   - Parámetros nuevos: **1** ($\gamma = 0{,}7$; `TASA_ERROR = 0,5` y `UMBRAL_SORPRESA = 0,1` ya existen).
   - Interruptor de ablación: `MecanismosMemoria.expectativa` (ya existente en `ida/nucleo/mundo.py:256`, hoy en `False`).

### C.2. Relación con F2-22 y con el paso 3 de la fase 3 (planificar)

- **Con F2-22 (recordar lo útil):** hoy `MemoriaTrabajo` y `MemoriaEpisodica` solo recuperan `Relacion.NUTRITIVO` (`memoria_episodica.py:84`, `valoracion.py:119`). Con F1, una clase $x$ adquiere valor instrumental $V_{\text{inst}}(x) > 0$ en cuanto se predice que lleva a algo valioso; ese criterio general (sin nombrar llaves ni herramientas) permite que las memorias de la fase 2 guarden y recuperen también **dónde estaba lo útil**, cerrando F2-22 sin heurísticas de mundo.
- **Con el paso 3 (planificar, idea e, R8):** el paso 2 aporta el modelo de transición de 1 paso $T(a) \to (\widehat{\Delta\text{vitales}}, \widehat{\Delta\text{entorno}})$ y la propagación a 1 paso. El paso 3 construirá sobre este mismo modelo la simulación multi-paso (cadenas de longitud ≥ 2, como `SOLTAR llave → COGER bola → SOLTAR bola → COGER llave → USAR puerta` en `BlockedUnlockPickup`) y la distinción entre «no sé cómo» (falta transición en el modelo) y «no sé dónde» (la transición existe pero el objeto no está a la vista).

### C.3. Predicciones por mundo (escritas antes de medir), elección que cambia y contador

Todos los contadores son de solo lectura (sin alterar el azar ni el flujo), siguiendo el patrón de `elecciones_cambiadas` de la fase 2:

| Mundo | Signo esperado en paso 2 (F1) | Mecanismo que lo produce (o por qué «sin cambio») | Elección concreta que cambiaría | Contador de comprobación |
|---|---|---|---|---|
| **Crafter (zombis y noche)** | **Mejora** (en duración de vida; logros neutros o leve mejora por vivir más) | Aprender que `DORMIR` o `MOVER` con `luz < 0,3` fuera de recinto predice $\widehat{\Delta\text{vitalidad}} < 0$ penaliza exponerse de noche y favorece refugiarse/no dormir a la intemperie. | Elegir entrar/quedarse en refugio o evitar `DORMIR`/salir cuando `luz < 0,3` en vez de seguir recogiendo/durmiendo fuera. | `f1_elecciones_cambiadas`, `f1_evita_dano_nocturno` (latidos en que la predicción negativa de vitalidad cambia el ganador del Tribunal con `luz < 0,3`). |
| **Crafter (cadena de logros)** | **Sin cambio o mejora pequeña** | La cadena de logros ya la planifica `PerseguirMetas` con el manual; F1 solo mejora la supervivencia (más tiempo para logros) y evita acciones con tasa de fallo alta. | Descartar una acción cuya transición predice pérdida de vitalidad frente a otra del mismo coste. | `f1_elecciones_cambiadas` en estrategias de S3. |
| **MiniGrid `BlockedUnlockPickup`** | **Sin cambio en paso 2** (requiere paso 3) | El desbloqueo exige una cadena de 4–5 pasos (`SOLTAR llave → COGER bola → SOLTAR bola → COGER llave → USAR puerta`). F1 a 1 paso no encadena 4 pasos; el techo de la sección D cuantificará cuánto vale resolverlo en el paso 3. | Ninguna suficiente para abrir la puerta con 1 paso (posible intento aislado si se aprende que `COGER bola` despeja la puerta). | `f1_instrumental_propuesta`, `f1_elecciones_cambiadas`. |
| **MiniGrid `UnlockPickup` y `ObstructedMaze-1Dl`** | **Sin cambio (techo)** | Con manual ya están en **800/800 (100 %)** en `main` (sección A.0). Sin manual, mejora esperada al propagar valor a `COGER llave` y `USAR puerta_con_llave`. | Sin manual: elegir `COGER llave` sobre distractores. Con manual: mantener 100 % sin regresión. | `f1_instrumental_propuesta`. |
| **MiniGrid `KeyCorridorS3R2/S3R3`** | **Sin cambio o mejora pequeña** | En A.0 el 96–99 % de los fallos se atascan antes de ver la llave (`atasco_sin_llave`). F1 ayuda cuando se combina con F2-22 (recordar puertas/llaves vistas) o paso 1 (buscar). | Elegir abrir puertas cerradas (`USAR puerta`) por valor instrumental de descubrir espacio/objetos. | `f1_instrumental_propuesta`, `f1_elecciones_cambiadas`. |
| **La pradera** | **Mejora pequeña** (tras el paso 1; con `main` actual, limitada por F2-15) | Aprender que moverse/esperar de noche con lobos predice $\widehat{\Delta\text{vitalidad}} < 0$, y valorar acciones que recuperan agua/comida según el déficit actual. Límite: `luz` binaria en el adaptador. | Evitar permanecer inactivo o acercarse al río de noche cuando hay riesgo predicho. | `f1_elecciones_cambiadas`, `f1_evita_dano_nocturno`. |
| **Ajedrez** | **Sin cambio** (mientras B8 siga abierto) | Comprobado en A.2: `MundoAjedrez.observar()` ya calcula 1 ply + `perdida_inmediata` y entrega `nutritivo`/`peligro` hechos, sin exponer el tablero. Un modelo general sobre `(MOVER, captura_peon)` apenas añade señal sobre lo que el sensor ya calcula. | Ninguna relevante hasta que el adaptador entregue el tablero sin valorar (B8) o se planifique a ≥ 2 ply (paso 3). | `f1_elecciones_cambiadas` (esperado ≈ 0 en jugadas tácticas). |
| **Snake** | **Sin cambio** (mientras B8 siga abierto) | Comprobado en A.2: el sensor ya entrega `peligro` por inundación (`espacio_libre`) y `nutritivo`, sin exponer la geometría de la cola. | Ninguna; debe quedar no inferior (sin coste de latencia). | `f1_elecciones_cambiadas`, `core.cortados = 0`. |

### C.4. Regresión que debe conservarse

1. **Fase 1:** las pruebas animales de extinción (cámara y MiniGrid), apetito específico (cámara), instinto (MiniGrid), olvido (cámara y MiniGrid) y adquisición por elección (ambos mundos) deben conservar sus veredictos.
2. **Fase 2:** respuesta demorada (paso 2) y memoria episódica con sucesos (paso 3) deben conservar sus puertas; no inferioridad en el panel del cierre de fase 2 (MiniGrid, Crafter, ajedrez, Snake).
3. **Paso 1 de la fase 3 (cuando se fusione):** la vida en la pradera sin manual y con manual (≥ 600 pasos) y sus dos firmas (neofilia bajo privación y búsqueda ampliada) deben conservarse.

### C.5. Riesgos

1. **Interferencia con R11/R2 en la fase 1:** si el sesgo `proactiva` domina sobre el hábito de R11 durante la extinción en cámara, podría acelerar artificialmente el borrado y suprimir la recuperación espontánea (R2). *Mitigación:* la extinción inhibitoria (R2) debe aplicarse también a la predicción o el peso `proactiva` debe respetar el decaimiento de inhibición en la pausa; comprobarlo en la regresión de fase 1 antes de fusionar.
2. **Ruido en entornos estocásticos (Crafter):** el daño de flechas a distancia o encuentros aleatorios puede contaminar la media `delta_vitales` de acciones inocuas (`MOVER`). *Mitigación:* usar la atribución ya existente (`Organismo._causa_creida`) y exigir un mínimo de observaciones antes de dar fiabilidad alta (`aciertos / (aciertos + fallos + 2)`).
3. **Presupuesto de la guillotina (plazo lógico 40):** evaluar predicciones no debe disparar `core.cortados`. *Mitigación:* consulta O(1) en diccionario sobre los candidatos ya propuestos (≤ 8 por latido), sin búsqueda en árbol en el paso 2.
4. **Falso techo en ajedrez y Snake por B8:** medir F1 en ajedrez/Snake sin abrir B8 daría resultado plano por diseño del adaptador, no por fallo del mecanismo. Los agentes de techo de la sección D sirven precisamente para comprobar cuánto margen real existe antes de tocar `ida/`.

---

## D. Agentes de techo (código sin ejecutar, plan de medición y decisiones)

Todos los agentes de techo viven fuera de `ida/`, en [`techos/`](techos/):

| Techo | Código | Guion de medición | Test (sin ejecutar) | Qué mide |
|---|---|---|---|---|
| **Crafter techo 1 (planificar logros)** | [`techos/crafter_techos.py`](techos/crafter_techos.py) (`AgenteLogrosCrafter`) | [`techos/medir_crafter_techos.py`](techos/medir_crafter_techos.py) | [`techos/test_techos.py`](techos/test_techos.py) | Techo de seguir perfectamente la cadena de requisitos del manual de Crafter (madera → mesa → pico madera → piedra → pico/espada piedra → carbón/hierro → horno → herramientas hierro → diamante), comiendo/bebiendo al bajar vitales. |
| **Crafter techo 2 (anticipar la noche)** | [`techos/crafter_techos.py`](techos/crafter_techos.py) (`AgenteNocheCrafter`) | [`techos/medir_crafter_techos.py`](techos/medir_crafter_techos.py) | [`techos/test_techos.py`](techos/test_techos.py) | Techo de supervivencia anticipando la noche: antes de oscurecer (`daylight < 0,45`) busca/cierra un refugio (piedra/árboles o encerrarse con piedra), nunca duerme a la intemperie de noche, y de día mantiene comida, agua y espada. |
| **Ajedrez techo (1 ply perfecto)** | [`techos/ajedrez_techo.py`](techos/ajedrez_techo.py) (`AgentePrevisionAjedrez`) | [`techos/medir_ajedrez_techo.py`](techos/medir_ajedrez_techo.py) | [`techos/test_techos.py`](techos/test_techos.py) | Elige en cada turno la jugada legal de `MundoAjedrez.observar()` cuyo efecto inmediato neto (`nutritivo − peligro`) es máximo (previsión perfecta a 1 jugada con los mismos rasgos que recibe IdA), frente a `RivalLocal(dificultad=2)` y frente a `dificultad=1`. |
| **MiniGrid techo (subobjetivos encadenados)** | [`techos/minigrid_techo.py`](techos/minigrid_techo.py) (`AgenteSubobjetivosMiniGrid`) | [`techos/medir_minigrid_techo.py`](techos/medir_minigrid_techo.py) | [`techos/test_techos.py`](techos/test_techos.py) | Encadena los subobjetivos en `BlockedUnlockPickup`, `UnlockPickup` y `ObstructedMaze-1Dl` (explorar → despejar obstáculo ante puerta soltando si lleva algo → coger llave → abrir puerta → coger objetivo). |

### Plan de medición (cuando se libere la máquina)

- **Semillas de desarrollo únicamente** (sin gastar semillas reservadas ni de fin de fase):
  - Crafter (techo 1 y techo 2): semillas `31, 32, 33`, 20 000 pasos por semilla (mismo formato que control de humo), plazo lógico no aplica (son agentes guionizados sin Onda). **Tiempo estimado:** ~15–25 s en total (los agentes guionizados corren en < 0,5 ms/paso).
  - Ajedrez (techo 1 ply + piloto de `main` en desarrollo): semillas `31, 32`, 30 partidas por semilla (60 partidas) frente a `RivalLocal(dificultad=2)` con `apertura=4` (para variedad de posiciones). **Tiempo estimado:** ~20–40 s para el techo; ~2–3 min para IdA con plazo lógico 40.
  - MiniGrid (techo en `BlockedUnlockPickup`, `UnlockPickup`, `ObstructedMaze-1Dl`): semillas `31, 32`, 50 episodios por semilla (100 episodios por tarea). **Tiempo estimado:** ~10–15 s en total.
- **Tiempo total estimado de máquina para todos los techos:** **~1–2 minutos** (sin contar el piloto de IdA en ajedrez, ~3 minutos con él).

### Tabla de decisiones según los resultados de los techos

| Resultado observado en los techos | Decisión que sale |
|---|---|
| **Crafter:** Techo 2 (anticipar noche) vive **≥ 2×** más que Techo 1 (logros) y reduce muertes por zombi < 25 %. | **La anticipación de riesgo nocturno vale más que la cadena de logros en Crafter.** Priorizar en F1 la predicción de `Δvitalidad` condicionada al contexto (`luz`) antes que optimizar cadenas de fabricación. |
| **Crafter:** Techo 1 (logros) supera a Techo 2 en vida y Score. | La cadena de equipamiento (espada/herramientas) ya protege lo suficiente; priorizar el encadenamiento de requisitos. |
| **Ajedrez:** Techo 1 ply gana/puntúa mucho más que IdA `main` frente a `RivalLocal(dificultad=2)`. | IdA pierde por ruido de arbitraje sobre los rasgos que ya entrega el sensor; mejorar la evaluación proactiva en el Tribunal tiene margen real. |
| **Ajedrez:** Techo 1 ply rinde igual o peor que IdA `main` (sigue perdiendo contra `dificultad=2`). | **Confirma que 1 ply no basta contra 2 ply** y que el paso 2 no moverá ajedrez; ajedrez pasa a esperar al paso 3 (planificación multi-paso) y B8. |
| **MiniGrid:** Techo logra ≥ 90 % en `BlockedUnlockPickup` (frente a 0 % de `main`), y 100 % en `UnlockPickup` y `ObstructedMaze-1Dl`. | Confirma que `BlockedUnlockPickup` es resoluble sin oráculo externo solo con encadenamiento de subobjetivos (soltar → apartar → coger llave → abrir → coger), y que `UnlockPickup`/`ObstructedMaze-1Dl` deben medirse **sin manual** o en pasos para no estar en el techo. |

---

## E. Sintéticos de las pruebas animales (código sin ejecutar y veredictos esperados)

Código fuera de `ida/` en [`sinteticos/`](sinteticos/):
- [`sinteticos/pruebas_f1.py`](sinteticos/pruebas_f1.py): los 3 entornos mínimos (cámara de devaluación en 2 pasos, MiniGrid aprendizaje latente y MiniGrid medios y fines), los agentes sintéticos de cada prueba y las funciones estadísticas de veredicto.
- [`sinteticos/medir_sinteticos.py`](sinteticos/medir_sinteticos.py): guion de validación del instrumento (`INSTRUMENTO: OK` cuando todos los sintéticos cumplen su veredicto esperado).
- [`sinteticos/test_sinteticos.py`](sinteticos/test_sinteticos.py): tests unitarios (sin ejecutar ahora).

### Veredictos esperados (fijados antes de medir; desarrollo: semillas `31–32`, 30 vidas/semilla = 60 vidas/agente)

| Prueba animal | Agente sintético | Firma primaria esperada | Criterio |
|---|---|---|---|
| **1. Devaluación del resultado** (cámara, 2 pasos) | `positivo` (modelo `operando → resultado` + valoración actual) | **aparece** (preferencia B − A en extinción > +0,40, p < 0,01) | cumple |
| | `habito` (solo R11, valor del operando sin modelo de resultado) | **no aparece** (diferencia ≈ 0, IC 95 % dentro de ±0,15) | cumple |
| | `azar` | **no aparece** (diferencia ≈ 0, IC 95 % dentro de ±0,15) | cumple |
| **2. Aprendizaje latente** (MiniGrid, T con puerta) | `positivo` (registra mapa + puerta en fase 1 sin recompensa y va directo en fase 2) | **aparece** (latencia control − pre-expuesta > +10 pasos, p < 0,01) | cumple |
| | `solo_recompensa` (no guarda transiciones cuando no hay hambre) | **no aparece** (diferencia ≈ 0, IC 95 % dentro de ±8 pasos) | cumple |
| | `azar` | **no aparece** (diferencia ≈ 0, IC 95 % dentro de ±8 pasos) | cumple |
| **3. Medios y fines** (MiniGrid, llave + puerta + distractor) | `positivo` (propaga valor de la comida al medio `llave`) | **aparece** (tasa > 0,80 y discriminación `llave − bola` > +0,50, p < 0,01) | cumple |
| | `miope` (solo actúa sobre comida directa, ignora medios) | **no aparece** (tasa ≈ 0, discriminación ≈ 0 dentro de ±0,15) | cumple |
| | `azar` | **no aparece** (tasa baja, discriminación ≈ 0 dentro de ±0,15) | cumple |

- **Tiempo estimado de máquina para validar todos los sintéticos** (60 vidas × 3 agentes × 3 pruebas): **~30–60 segundos** (los sintéticos son ligeros y no ejecutan el núcleo de IdA).

---

## F. Diagnóstico del arbitraje en el ajedrez y propuesta general (encargo 48)

### F.1. Qué dicen y qué no dicen los datos guardados del encargo 46

En [`resultados/ida_ajedrez.json`](resultados/ida_ajedrez.json) (60 partidas de IdA `main` frente a `RivalLocal(dificultad=2)`, `apertura=4`, semillas `31–32`, 0 cortados) solo se guardó el resumen por partida (`semilla`, `resultado`, `jugadas`, `material`, `latidos`, `cortados`: 19V · 29T · 11D · 1 sin terminar, 55,83 % frente a 23V · 35T · 2D, 67,50 % del techo 1 ply). **No** se guardaron las opciones de cada latido (`onda.notas["evaluados"]`), los rasgos `nutritivo`/`peligro` de cada jugada legal ni la jugada elegida en cada turno. Por tanto, el recuento exacto de jugadas en que difieren IdA y el techo y de cuántas de las 11 derrotas contienen una jugada decisiva queda **no verificado** con los datos guardados (no se ejecutan partidas mientras Opus mide el encargo 47).

Para medirlo en una pasada futura, `medir_ida_ajedrez.py` debería registrar por latido: `latido`, `jugada_elegida`, `estrategia_ganadora`, `evaluados = onda.notas["evaluados"]`, `mejor_techo` (`argmax(nutritivo − peligro)`), `valor_elegida_sensor`, `valor_techo_sensor`, `peligro_alarma` y `delta_material`.

### F.2. Mecanismo que elige mal en el código (defecto general frente a razones legítimas)

En `MundoAjedrez.observar()` (`ida/mundos/ajedrez/__init__.py:224-252`), `verbos = {MOVER}`, cada jugada legal es un `lugar` con `nutritivo` y `peligro`, y cada pieza propia atacada sin defensa (o el jaque) es un `Objeto` con `peligro`. Al revisar las estrategias que compiten en el `Tribunal` (`ida/core/actuar/tribunal.py:45-60`), hay que separar **dos categorías**:

1. **Defecto general de desempate en `Huir` (`_salida`, `ida/s1/comun.py:26-29`):**
   - Cuando hay una pieza propia atacada sin defensa o jaque (`peligro >= arquetipo.umbral_miedo`, `0,4` en Equilibrado), `Huir.elegible` se activa (`ida/s1/reaccionar/estrategias/huir.py:23-27`) y selecciona el destino con `_salida(ctx, peligro)` (`ida/s1/comun.py:28`):
     ```python
     salida = mejor(lugares(ctx), lambda lugar: -lugar.rasgo("peligro"))
     ```
   - `_salida` maximiza **únicamente `-peligro`** y desempata por el **primer lugar en el orden arbitrario de percepción** (`ida/sistemas/piezas.py:17-27, 39-41`), ignorando por completo `nutritivo` y `novedad`.
   - `Huir.actuar` (`huir.py:36`) propone esa salida arbitraria con `arousal = 0,75 + 0,25·peligro` (`0,85–1,00`) y `confianza = 0,85`. En paralelo, `Alimentarse.actuar` (`ida/s1/reaccionar/estrategias/alimentarse.py:454-457`) elige el mejor lugar por `nutritivo − 1,5·peligro` (`_destino_comida`, `comun.py:143-150`), pero con `arousal = 0,25 + 0,6·apetito·nutritivo` y `confianza = 0,60`.
   - En el `Tribunal` (`tribunal.py:50`), `Huir` (`base ≈ 0,85–0,92`) vence sistemáticamente a `Alimentarse` (`base ≤ 0,65`). Así, en cualquier posición con pieza atacada o jaque donde haya varias jugadas seguras (`peligro = 0`), `Huir` impone la primera jugada segura del orden de `legal_moves`, descartando capturas, defensas activas o mates que también tienen `peligro = 0`.
2. **Mecanismos con buenas razones en otros mundos (NO son un fallo del arbitraje):**
   - `Explorar` (`ida/s2/reaccionar/estrategias/explorar.py:35-68`): exige `lugar.rasgo("novedad") > 0` (l. 50), por lo que en ajedrez (sin espacio ni `novedad`) ni siquiera es elegible; en otros mundos su exploración es esencial.
   - `SeguirEnMovimiento` (`ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:30-56`): ya puntúa por `nutritivo − 1,5·peligro` y solo actúa como último recurso.
   - Personalidad (`arquetipo.umbral_miedo`, `neuroticismo`), continuidad (`PLUS_ACTIVA = 0,1`, `tribunal.py:28, 53-54`), empate aleatorio (`EMPATE = 0,02`, `tribunal.py:27, 59-60`) y `Memoria.sesgo` (`proposiciones.py:624-643`, `peso = 0,15`): cumplen funciones biológicas generales y **no** deben suprimirse para «obedecer siempre al sensor».

### F.3. ¿Actúa `_salida` en los demás mundos? (comprobado en el código)

**Sí.** `_salida` es la función general de huida de S1 en todos los mundos con peligro y lugares:
- **Crafter** (`ida/mundos/crafter/adaptador.py:74, 476-484`): al huir de zombis/esqueletos entre casillas con `peligro = 0`, `_salida` elige siempre la primera del orden fijo `MOVIMIENTOS` (`move_left`, `move_right`, `move_up`, `move_down`), sin preferir salidas que acerquen a comida/agua ni terreno nuevo.
- **La pradera** (`ida/mundos/pradera/adaptador.py:265-270`): al huir de un lobo entre salidas con `peligro = 0`, sesga siempre hacia `DIRECCIONES[0]` (`move_left`), ignorando `nutritivo` y `novedad`.
- **MiniGrid** (`Dynamic-Obstacles-8x8`, `LavaGap`): entre casillas vecinas igual de seguras, ignora el gradiente hacia la meta y la novedad.
- **Snake** (`ida/mundos/snake/adaptador.py:32`): cuando hay peligro cerca, entre dos giros con `peligro = 0`, ignora `nutritivo` (hacia la comida) y elige según el orden fijo `N, S, E, O`.

### F.4. Conclusión y propuesta de arreglo general (D18, D20; sin implementar)

El problema principal es un **defecto general de desempate en `Huir` (`_salida`)**, no algo exclusivo del ajedrez.

- **Arreglo propuesto (0 Componentes nuevos, 0 parámetros nuevos, D18 y D20):** sustituir en `ida/s1/comun.py:28` la clave `-lugar.rasgo("peligro")` por un **desempate lexicográfico** que mantiene la seguridad como prioridad estricta (nunca sacrifica seguridad por comida ni por novedad):
  ```python
  candidatos = lugares(ctx)
  orden = Valoracion.orden_lugares(ctx, candidatos)
  salida = mejor(candidatos, lambda lugar: (-lugar.rasgo("peligro"), orden[lugar.id], lugar.rasgo("novedad")))
  ```
  *Base biológica:* entre dos rutas de escape igual de seguras frente a un depredador, un animal huye hacia un recurso valioso o hacia espacio abierto/nuevo antes que hacia un rincón ya recorrido, sin reducir jamás el margen de seguridad.

- **Predicciones por mundo (verificando que no empeora ninguno):**
  - **Ajedrez:** **mejora clara** (cuando `Huir` gana en jaque o pieza atacada, elige entre las jugadas con `peligro = 0` la de mayor `nutritivo`, acercándose al techo de 67,5 %).
  - **Crafter:** **neutro o mejora leve** (huida hacia salidas seguras que acercan a agua/comida o casillas nuevas, eliminando el sesgo fijo a la izquierda).
  - **La pradera:** **neutro o mejora leve** (huida de lobos hacia salidas seguras más nuevas o con gradiente nutritivo).
  - **MiniGrid:** **no inferior / mejora leve** en `Dynamic-Obstacles` y `Lava`; **idéntico** en tareas sin peligro (`Empty`, `FourRooms`, `DoorKey`, `Unlock`, `KeyCorridor`).
  - **Snake:** **neutro o mejora leve** (entre giros igual de seguros, prefiere el que acerca a la comida).
  - **Pruebas animales de fases 1 y 2:** **idénticas** (`Huir` no se activa en ninguna de ellas).

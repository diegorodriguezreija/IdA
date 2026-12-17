# Fase 2, paso 0b, implementación (parte 1): el aparato de la respuesta demorada

> **Nota del 17/12/2026 (encargo 23):** este documento se fusionó sobre `main` `bee7898` en la rama `mundo/respuesta-demorada-sobre-main`. Sus citas «fichero:línea» son del árbol en que se escribió (`9c0e1c6`). Desde entonces han cambiado `ida/s1/reaccionar/estrategias/alimentarse.py`, `ida/sistemas/piezas.py`: para leer esas citas, `git show 9c0e1c6:<fichero>`. El texto no se ha reescrito.

> Encargo 14 del 15/12/2026. Rama `mundo/respuesta-demorada`, desde `origin/main` (`db8e8d1`). Diseño v2 (`463eb2e`), aprobado con las condiciones 0a–0h (`66638e9`). Es un instrumento: sin cambio de conducta de IdA. Implementación: Opus. **Resultado: el aparato pasa sus puertas (R0, R1 y R2), pero la parte 3 se PARA en B1.** IdA de `main` anula más del 20 % de los ensayos en todas las celdas de los dos mundos, y en el laboratorio omite más del 40 % en 5 de las 6 celdas. El aparato no es utilizable tal cual por IdA: decide el autor. B2 (M_A y M_O) no se ha calculado. Sin merge. **Ajuste de encaje (§8, decisión del autor):** el piloto elige una alimentación de 20, pero p90 > D_L en los dos mundos: PARADA en el tope, sin ventanas nuevas ni puntos 3 y 4.

## 0. Commits

| Commit | Qué |
|---|---|
| `66638e9` | Parte 0: condiciones 0a–0h en `DISENO.md` (antes del código) |
| `2c780e4` | Parte 1: el aparato en los dos mundos, las medidas, los sintéticos en el aparato, el lanzador y los tests |
| `cf292dd` | Parte 2: R0, R1 y R2 (resultados y guiones), y los filtros de réplicas del resumen |
| (este) | Parte 3: B1 e informe |

PR: https://github.com/diegorodriguezreija/IdA/compare/main...mundo/respuesta-demorada

## 1. Condiciones aplicadas (0a–0h)

| Condición | Cómo queda en el código |
|---|---|
| 0a, ventanas | Muestra y respuesta de `12k + 8` pasos en el laboratorio y `4k + 4` en la cámara (`ventana` en las especificaciones; `Protocolo.ventana`). En el laboratorio se cuentan desde que el agente queda en el inicio mirando al norte. Cotas por vida: 3096 y 1144 pasos, que son las de 0a (3040 y 1088) más un paso por cada transición aplazada (desviación 2). |
| 0b, rachas censuradas | `censurada` por ensayo (m ≥ 1, sin error y m < k). `cuenta_para_hito` es falso por encima del 10 % de censuradas o del 20 % de anulados (`rd_resumen`). |
| 0c, riesgo 2 | Ya escrito en el diseño. |
| 0d, `ruido_cap2` y `ruido_cap4` | Están entre los sintéticos del aparato (`laboratorio_sinteticos_rd.CapacidadRuido`, con criterio «cercania» en el laboratorio y «orden» en la cámara). |
| 0e, orden de las elecciones | `primera_eleccion_cebada` y `posicion_primer_acierto` por carga (`rd_resumen`). Datos de B1 en la sección 5. |
| 0f, M_A y M_O | Procedimiento en `rd_margen_tasas`, con test. **No se ha calculado:** B1 cumple la condición de parada. |
| 0g, 0h | Ya escritos en el diseño. Las semillas 5090–5109 van en las especificaciones como variante reservada y no se han usado. `laboratorio.validar_semilla` y `laboratorio_rd.validar_semilla` las rechazan fuera de su prueba (test). |

## 2. Parte 1: el aparato

| Pieza | Fichero |
|---|---|
| Protocolo común (fases, mazos, horario, hambre fijada, ración, registro de §2.1) | `ida/mundos/respuesta_demorada.py` |
| Laboratorio: semidiamante de 11 × 7, vista 9, traslado pasivo | `ida/mundos/minigrid/laboratorio/respuesta_demorada.py`; ganchos en `adaptador.py` (`_comedero_a_la_vista`, `ejecutar_primitivas`); registro del id en `entornos.py` |
| Cámara: 9 ranuras | `ida/mundos/camara/respuesta_demorada.py`; selección en `MundoCamara.__init__`; `CuerpoCamara.ubicacion_de` → `camara_ranura_<r>` |
| Especificaciones | `ida/mundos/{minigrid/laboratorio,camara}/pruebas/respuesta_demorada.json` |
| Medidas de §3.2 | `herramientas/laboratorio_estadistica.py`: `rd_k`, `rd_kr`, `rd_vida`, `rd_resumen` y `rd_margen_tasas`, todas nuevas (las existentes no cambian) |
| Sintéticos en el aparato (solo leen la Observación) | `herramientas/laboratorio_sinteticos_rd.py` |
| Lanzador y resumen | `herramientas/laboratorio_rd.py`; `datos/evaluacion/fase2_paso0b/parte1/lanzar_rd.py` |
| Tests | `tests/test_respuesta_demorada.py` (27) |

Registro por ensayo:
- celda (k y d), `cebadas`, `previas`;
- `recogidas`, con posición, latencia e instante;
- `anulado`, `dur_muestra` y `fin_muestra`;
- `fijacion_ensayo` y `fijacion_respuesta`, con la alimentación antes y después;
- `elecciones`, `m`, `H`, `R`, `errores`, `censurada` y `omision`;
- `demora_efectiva` por posición y `demora_real`;
- `valor_W`, que lo escribe el lanzador de IdA en el primer latido tras abrirse la respuesta;
- en el laboratorio, además: `traslado_muestra`, `traslado_respuesta`, `w_a_la_vista_muestra`, `w_a_la_vista_respuesta`, `acceso_muestra`, `acceso_respuesta`, `aristas_nuevas`, `aristas_no_contiguas_nuevas` y `correcciones`.

Comprobaciones antes del commit de la parte 1: pytest completo, 2317 tests en verde; `ruff check ida tests` y `mypy ida` en verde.

## 3. Parte 2: puertas del instrumento

### R0, opción apagada

| Comprobación | Resultado |
|---|---|
| Registros por vida de todas las pruebas animales de la fase 1, en los dos mundos (MiniGrid: extinción, extinción con elección, olvido e instinto; cámara: además, apetito específico), IdA con y sin asistir, todos los sintéticos y `referencia_azar`, semillas 31 y 32, plazo lógico 40, con los legados del instinto. Dos worktrees: `origin/main` `db8e8d1` y la rama `2c780e4`. 108 órdenes por árbol con 3 procesos. | **13 260 / 13 260 vidas idénticas** (hash SHA-256 de los ensayos y de la vida entera, sin metadatos ni `t_segundos`) en 104 ficheros. Ningún fichero está solo en un árbol. 0 latidos cortados en los dos. `parte1/r0_comparacion.json.gz` |
| Órdenes que no existen | 4 de 108 por árbol (extinción con elección y asistida, semillas 31 y 32, en los dos mundos) terminan con `KeyError: 'asistida'` en los dos árboles, como en E2 del paso 0. |
| `INSTRUMENTO` (`laboratorio.py resumen`, datos de la rama) | **OK** en 9 de 10: extinción, olvido e instinto de MiniGrid, y extinción, extinción con elección, apetito específico, olvido e instinto de la cámara. **NO VALE** en la extinción con elección de MiniGrid, con el mismo resultado sobre los datos y el código de `main`. Es la excepción ya autorizada en el paso 0d (`22972ef`): la recuperación del laboratorio con elección no está validada, y `positivo` da recuperación «sin potencia». D4 del 0d tampoco la contaba entre sus 7 pruebas. |
| `herramientas/equivalencia.py` (en la rama) | **EQUIVALENCIA: OK** (31, 32, 31h y 31h legado idénticos; minimo, archivos, crafter, ajedrez y snake OK). `parte1/r0_equivalencia.txt` |

Nota de método: el resumen de MiniGrid espera ficheros sin el prefijo del mundo (`MUNDOS_LAB["minigrid"][2] = ""`). Los ficheros `minigrid_*` del lanzador se copiaron sin prefijo a una carpeta aparte para resumirlos.

### R1, laboratorio con la opción encendida y una vida de IdA (semilla 31, vida 1, plazo 40)

| Medida | Valor |
|---|---|
| Ventanas de muestra con todas sus W a la vista al abrirse (inicio, rumbo norte) | 32 de 32 |
| Ventanas de respuesta con las 9 W a la vista al abrirse | 5 de 5 |
| Aristas del mapa de lugares / no contiguas | 40 / **0** |
| Correcciones de odometría | **0** |
| Error de posición al final | 0 |
| Latidos cortados | 0 (1315 latidos, 1362 pasos) |

Además, el test `test_traslado_pasivo_contiguo_y_odometria_exacta` recorre 12 ensayos con un agente que se aleja del inicio: cada observación difiere de la anterior en una casilla como mucho, y el error de posición es 0 en cada paso. `parte1/r1_resultado.json`, `parte1/r1_vida_ida.json.gz`.

### R2, sintéticos de §3.1 y de 0d como conductas inyectadas en el aparato real

- **Diseño:**
  - 120 vidas por réplica (semillas 31 y 32, 60 vidas cada una).
  - Semilla de la réplica r: `Azar(Azar(s).derivar(1000000 + r).semilla)`. Fijada en las especificaciones antes de medir.
  - El sintético usa la derivación 7 de la vida y la base pareada (`sin_memoria`) la 8, con la misma semilla del aparato: mismo horario y mismas posiciones.
- **Cámara:** 20 réplicas. Criterio: tasa a ±10 puntos de §3.3.
- **Laboratorio:** 5 réplicas (réplicas 0 a 4), por decisión del autor sobre el coste. Criterio: veredicto esperado en al menos 4 de 5 (desviación 4). Entran exactamente las réplicas 0 a 4 (`--replicas 5`). Ningún fichero quedó medido y sin usar.
- 0 latidos cortados. `parte1/resumen_r2_camara.json`, `parte1/resumen_r2_minigrid.json`, `parte1/r2_lanzador.log`.

Fracción de réplicas con cada veredicto, en K_R (cámara, 20 réplicas / laboratorio, 5 réplicas):

| Sintético | (b) pasa | (c) aparece | (c) no aparece | PI aparece | (a) aparece | Especificación (`esperado`, §3.3): (b) / (c) |
|---|---|---|---|---|---|---|
| sin_memoria | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0 / no 1,00 |
| busqueda | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0 / no 1,00 |
| busqueda_rotatoria | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0 / no 1,00 |
| un_lugar | 0,00 / 0,00 | 1,00 / 1,00 | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 0 / ap 1,00 |
| interferencia | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | **1,00 / 1,00** | 0,00 / 0,00 | 0 / no 1,00; PI ap 1,00 |
| perfecta | 1,00 / 1,00 | 0,00 / 0,00 | **1,00 / 1,00** | 0,00 / 0,00 | 1,00 / 1,00 | 1 / no 1,00 |
| perfecta_lapsos | 1,00 / 1,00 | 0,00 / 0,00 | **1,00 / 1,00** | 0,00 / 0,00 | 1,00 / 1,00 | 1 / no 0,99 |
| decaimiento | 1,00 / 1,00 | 0,00 / 0,00 | **1,00 / 1,00** | 1,00 / 1,00 | 1,00 / 1,00 | 1 / no 1,00; PI ap 1,00 |
| capacidad_2 | **1,00 / 1,00** | **1,00 / 1,00** | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 1 / ap 1,00 |
| capacidad_4 | **1,00 / 1,00** | **1,00 / 1,00** | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 1 / ap 1,00 |
| motiv_nulo | **0,00 / 0,00** | 0,00 / 0,00 | **1,00 / 1,00** | 0,00 / 0,00 | 0,00 / 0,00 | 0 / no 1,00 |
| motiv_cap2 | 1,00 / 1,00 | 1,00 / 1,00 | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 1 / ap 1,00 |
| motiv_cap4 | 1,00 / 1,00 | 1,00 / 1,00 | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 1 / ap 1,00 |
| ruido_cap2 | 0,25 / 0,60 | 1,00 / 1,00 | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | — (simulación: 0,38 en la cámara y 0,39 en el laboratorio) / ap 1,00; no es puerta |
| ruido_cap4 | 1,00 / 1,00 | 1,00 / 1,00 | 0,00 / 0,00 | 0,00 / 0,00 | 1,00 / 1,00 | 1 / ap 1,00 |

**Puertas de R2** (las del encargo):
- nulos (sin_memoria, busqueda, busqueda_rotatoria, interferencia y motiv_nulo): (b) no pasa y (c) no aparece;
- positivos de capacidad (capacidad_2, capacidad_4, motiv_cap2 y motiv_cap4): (b) pasa y (c) aparece;
- memoria perfecta, con y sin lapsos: (c) no aparece;
- decaimiento: (c) no aparece;
- nulo motivacional: no aparece en K_R.

**Todas cumplen en los dos mundos (R2: CUMPLE).** `ruido_cap2` en (b) no es puerta y se informa: 0,25 en la cámara (simulación 0,38) y 0,60 en el laboratorio (simulación 0,39); con 5 réplicas, esta última tasa tiene poca resolución.

Pytest completo tras R2: 2317 tests en verde; ruff y mypy en verde.

## 4. Parte 3: línea base de IdA de `main` (B1) y PARADA

- **Condiciones:** IdA de `main` (la rama no cambia su conducta: R0 da 13 260/13 260 vidas idénticas) en el aparato de la rama `cf292dd`, con la opción encendida.
- **Datos:** semillas 31 y 32, 60 vidas cada una, 120 por mundo, plazo lógico 40, y la base pareada (`sin_memoria`, derivación 8). 0 latidos cortados.
- **Tiempo de máquina:** 0,8 s por vida en la cámara y 5,7 s en el laboratorio.

### B1. Anulaciones, omisiones y rachas censuradas por celda (la puerta de parada)

| Celda (k, D) | Cámara: anulados | Cámara: omisiones | Cámara: censuradas | Laboratorio: anulados | Laboratorio: omisiones | Laboratorio: censuradas |
|---|---|---|---|---|---|---|
| (1, 0) | **0,502** | 0,222 | 0,000 | **0,644** | **1,000** | — |
| (1, 4) | **0,471** | 0,236 | 0,000 | **0,673** | **1,000** | — |
| (1, D_L) | **0,477** | 0,112 | 0,000 | **0,640** | **0,994** | 0,000 |
| (2, 4) | **0,448** | 0,185 | 0,000 | **0,925** | **1,000** | — |
| (4, 4) | **0,410** | 0,110 | 0,008 | **0,971** | **0,429** | 0,125 |
| (6, 4) | **0,360** | 0,026 | 0,007 | **0,954** | 0,227 | 0,235 |

Hay 480 ensayos por celda. Las omisiones se cuentan sobre los ensayos no anulados y las censuradas sobre los válidos. «—» indica que no hay ensayos válidos.

**Condición de parada del encargo:** más del 20 % de anulados o más del 40 % de omisiones en alguna celda.
- **Cámara:** anulados > 20 % en las 6 celdas.
- **Laboratorio:** anulados > 20 % en las 6 celdas, y omisiones > 40 % en 5 de las 6.
- **PARADA:** el aparato no es utilizable tal cual por IdA y decide el autor. **No se ha calculado B2 (M_A y M_O).**

### B1. Medidas de §3.2 (informativas: ninguna celda cuenta para el hito)

| Medida | Cámara | Laboratorio |
|---|---|---|
| Vidas sin datos por celda en K_R (1,0 · 1,4 · 1,D_L · 2,4 · 4,4 · 6,4) | 20 · 13 · 8 · 16 · 8 · 4 | 120 · 120 · 119 · 120 · 112 · 105 |
| K_R medio, K_R,med | **0,06** | sin datos (ninguna vida con las tres celdas de D = 4 válidas) |
| K_R por celda (1,0 · 1,4 · 1,D_L · 2,4 · 4,4 · 6,4) | −0,04 · 0,01 · −0,03 · −0,04 · 0,11 · 0,00 | — · — · −0,13 · — · −0,35 · −0,04 |
| (a) frente a la base (n vidas) | −0,04, IC [−0,10; 0,02] (100), no aparece | sin datos (0) |
| (b) ΔK_R frente a la base (n vidas) | +0,08 (92), no pasa | sin datos (0) |
| C_carga / C_demora / (c) | −0,021 no ap. / −0,040 no ap. / **no aparece** | sin datos / sin potencia |
| K secundaria, (c) | sin potencia | sin potencia |
| PI | +0,037, aparece | −0,056, sin potencia |
| Regla de la demora efectiva | interpretable (9,07 ≤ 24 + 0,27) | no interpretable (69,1 > 48 + 5,0) |
| Valor de W al abrir la respuesta (n respuestas) | 0,48 (1032) | 0,87 (573) |
| Demora efectiva, cargas 1 · 2 · 4 · 6 (D = 4) | 5,3 · 6,1 · 8,3 · 9,7 | — · — · 54,8 · 75,8 |
| Duración de la muestra, cargas 1 · 2 · 4 · 6 | 1,4 · 2,8 · 5,7 · 9,5 | 5,2 · 15,6 · 49,6 · 69,5 |

**Comparación con la predicción de §1.7** (K_R ≈ 0 frente a `sin_memoria`, como mucho ≈ 1, siempre por debajo de U = 1,25):
- **Cámara:** se cumple. K_R,med es 0,06; (b) no pasa, con ΔK_R = +0,08; (c) no aparece.
- **Laboratorio:** no se puede comparar, porque casi no hay ensayos válidos.
- K_R no queda por encima del nulo en ninguna carga. No hay nada que explicar desde el código en ese sentido.

**Orden de las elecciones (0e)**, en los ensayos válidos (cámara / laboratorio):

| Carga | 1.ª elección en una posición cebada | Posición del primer acierto (media) | Azar: k/9 |
|---|---|---|---|
| 1 | 0,086 / 0,0 (n = 1) | 1,0 / — | 0,111 |
| 2 | 0,194 / — | 1,51 / — | 0,222 |
| 4 | 0,472 / 0,25 | 1,48 / 2,0 | 0,444 |
| 6 | 0,662 / 0,647 | 1,29 / 1,33 | 0,667 |

- **Elecciones por carga en la cámara** (distribución de m): carga 1, m = 1 en 603; carga 2, m = 2 en 214 de 216; carga 4, m = 4 en 113 de 252; carga 6, m = 6 en 128 de 299.
- **Acierto según el orden de recogida, carga 6:** cámara 0,91 · 0,75 · 0,60 · 0,41 · 0,15 · 0,01; laboratorio (17 ensayos) 0,47 · 0,24 · 0,47 · 0,47 · 0,24 · 0,41, de la 1.ª recogida a la 6.ª.
  - En la cámara, la pendiente es compatible con elegir en el mismo orden en que se recoge: `mejor` es un `max`, y en un empate gana la primera pieza (`ida/sistemas/piezas.py:30-32`).
  - **No verificado con una traza:** que esa sea la causa.

**Valor de W a lo largo de la vida:** la media al abrir cada respuesta es 0,48 en la cámara y 0,87 en el laboratorio (tabla de arriba). Al final de la vida está en cada fila (`valor_W_final`, en los datos de B1).

### Por qué `main` no completa la muestra (lectura del código y de los datos; la causa no está verificada con una traza)

- **Qué hace IdA.**
  - **Cámara:** el 87 % de los latidos son ESPERAR y el 12,6 %, COMER cuenco. En los ensayos anulados recoge, de media, el 1,9 % de las W. En los 8 previos recoge el 83 %.
  - **Laboratorio:** el 98 % de los latidos son MOVER suelo y el 1,5 %, COMER caja. La latencia mediana de una recogida es de 41 pasos (p90 64), cuando las ventanas son de 20 (k = 1) a 80 (k = 6) pasos. En los previos recoge el 28 %.
- **Hambre fijada.** El aparato fija la alimentación en 50 al empezar cada ensayo y cada respuesta (diseño §2.1, precedente `nivel_D` = 50). Eso da `Soma.hambre()` = (70 − 50)/70 = 0,29 (`ida/nucleo/soma.py:45-47`).
- **Arousal de comer.** Las propuestas de comer y de acercarse a la comida de `Alimentarse` llevan un arousal que crece con el apetito o la urgencia: 0,35 + 0,6·apetito para COMER y 0,25 + 0,6·apetito·nutritivo para MOVER (`ida/s1/reaccionar/estrategias/alimentarse.py:276-303, 349-357`).
- **Hipótesis (no verificada):** con hambre 0,29, esas propuestas pierden a menudo en el Tribunal frente a esperar (cámara) o explorar (laboratorio).
  - En la cámara, además, el valor de W cae a 0,48 de media. Es compatible con la devaluación tras los errores (`proposiciones.py:758-762`; §1.7).
- **Laboratorio:** la ventana de muestra concede 12 pasos por W más 8 (0a). IdA tarda una mediana de 41 pasos por recogida.
- No se ha tocado nada para que pase. Opciones para el autor, sin medir: hambre fijada más alta (menos alimentación); ventanas más largas; posiciones más cerca en el laboratorio; o aceptar el aparato solo en la cámara con otro umbral de anulación. **Cada una es una decisión de diseño del autor.**

## 5. Desviaciones

1. **Traslado pasivo contiguo** (nota del implementador en 0bis). La reubicación de §2.2 se hace casilla a casilla, una por Actuación, por el interior. Durante el traslado la Actuación se sustituye por esperar y cada casilla se suma a la odometría. Así no hay aristas no contiguas (R1). Los traslados suman pasos a la demora real: con D = 0 en el laboratorio, la demora real es de 4 a 6 pasos.
2. **Ninguna fijación del hambre en el paso de una comida.**
   - Si empezar un ensayo o abrir la respuesta, que fijan la alimentación en 50, coincidieran con el paso de un COMER que alimentó, el efecto percibido de ese COMER sería la fijación y no la ración. Pasa con la k-ésima elección, que cierra el ensayo, y con la última recogida, que con D = 0 y sin traslado abre la respuesta. Con carga 6 y cinco aciertos, ese efecto sería una bajada.
   - Esas transiciones esperan al paso siguiente (fase `cierre`).
   - Consecuencias:
     - en la cámara, la celda (1, 0) tiene una demora real de 1 paso;
     - las cotas por vida suben a 3096 (laboratorio) y 1144 (cámara).
3. **Lanzador propio** (`laboratorio_rd.py`) en lugar de una prueba más en `laboratorio.py`. Los tests existentes comparan `bloques_reservados()` con diccionarios exactos (`tests/test_camara.py:264`, `tests/test_laboratorio_animal.py:214`), y añadir la prueba los habría cambiado. Las semillas 5090–5109 quedan protegidas en `laboratorio.validar_semilla` (función nueva `bloques_reservados_rd`).
4. **R2 en el laboratorio con 5 réplicas** (decisión del autor, tomada por coste antes de ver los resultados del laboratorio). Criterio: el veredicto esperado de §3.3 en al menos 4 de 5 réplicas. La cámara mantiene sus 20 réplicas y su criterio. «La validación en el mundo comprueba que el aparato implementa el modelo de ensayo; la potencia la dan las simulaciones de §3.3».
   - Ejecución:
     - Se paró primero el lanzador y después las órdenes en curso.
     - Se conservaron los 23 ficheros completos del laboratorio, todos de la réplica 0, y los 640 de la cámara.
     - Se relanzaron solo las réplicas 0 a 4.
5. **Contador del protocolo `pasos`, no `t`.** El test D8 (`tests/test_criterios.py`) trata cualquier atributo `.t` de un fichero con clases como lectura del reloj del mundo. Se renombró el contador; el test no se tocó.
6. **Regla de interpretación de (c).** Se aplica tal cual, con la latencia de la 1.ª elección con carga 1 contada desde que se abre la respuesta. En el laboratorio, la demora efectiva de (1, D_L) incluye además el traslado. Se informa aparte (`dem_ef_1_DL_informacion`).
7. **Directorio de trabajo.** Durante R0, el directorio `F:\code\IdA` pasó a la rama `docs/punto-control-15-12`, con un commit `794ce79` que no es de este encargo.
   - Este encargo siguió en el worktree `F:\code\tmp\fase2_paso0b\wt_trabajo`, en la rama `mundo/respuesta-demorada`, sin tocar ese directorio.
   - R0 corrió en worktrees fijados a `db8e8d1` y `2c780e4`.

## 6. Auditorías

- **D20, generalidad.** `git diff --stat db8e8d1 -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3` está vacío: el framework base no se ha tocado. Los cambios están en `ida/mundos/` (los dos mundos y el protocolo común), en las herramientas del laboratorio y en los tests.
- **D18, sobriedad.**
  - Componentes, estrategias y parámetros de IdA: 0 antes y 0 después.
  - Piezas propias de los mundos: sin cambios (`tests/test_trinquete_mundos.py` en verde).
  - Parámetros nuevos, solo del instrumento y en sus especificaciones: ventanas, demora larga, intervalos, previos, bloques, ración, gasto, nivel fijado, cota de traslado y vista.
- **Conducta de IdA:** sin cambios (R0 y `EQUIVALENCIA: OK`).
- **Semillas:** solo 31 y 32 y sus derivaciones. No se ha usado ninguna semilla reservada ni de fin de fase.

## 7. Datos

- **En el repositorio:** `datos/evaluacion/fase2_paso0b/parte1/`, con R0, R1, los resúmenes de R2 y de B1, y los guiones.
- **En la carpeta temporal:** `F:\code\tmp\fase2_paso0b\`, con `r0/datos_main`, `r0/datos_rama`, `r2/` (800 ficheros), `b1/` (8 ficheros) y los worktrees.

| Medición | Órdenes | Tiempo de máquina |
|---|---|---|
| R0 (dos árboles) | 2 × 108 | unos 63 min por árbol, 3 procesos |
| R2 cámara | 640 | unos 6 min |
| R2 laboratorio | 160 de 60 vidas (unos 87 s cada una) | relanzamiento de 13:30 a 14:35 (65 min) más el lanzamiento cancelado, 3 procesos |
| B1 | 8 | de 14:43 a 14:50 (IdA: 46 s por cada 60 vidas en la cámara y unos 345 s en el laboratorio) |

## 8. Ajuste de encaje (decisión del autor del 15/12/2026): PARADA en el tope de p90

> Reglas: `DISENO.md`, sección «Ajuste de encaje (15/12/2026)» (`7de217d`), escritas antes de medir. Corrección de la definición de la latencia (`eb31282`), también antes de medir. Código del piloto: `f2954fa`. **Resultado:**
> - El nivel elegido es una alimentación de **20**, el único que cumple el 80 % en los dos mundos.
> - Con ese nivel, **p90 > D_L en los dos mundos** (laboratorio 73 > 48; cámara, p90 infinito con un 15,4 % de anulados), así que se **PARA** en el punto 2d, sin fijar ventanas.
> - No se han hecho los puntos 3 (sintéticos), 4 (B1 de nuevo) ni B2. Las especificaciones no cambian.
> - Decide el autor.

### 8.1 Commits

| Commit | Qué |
|---|---|
| `7de217d` | La sección «Ajuste de encaje (15/12/2026)» en `DISENO.md`, antes de medir |
| `eb31282` | Corrección antes de medir: la latencia de recogida cuenta el paso del COMER (campo `latencia` + 1) |
| `f2954fa` | El piloto en `herramientas/laboratorio_rd.py` (`--piloto NIVEL` y la orden `piloto`) y sus tests |
| (este) | Datos del piloto, diagnóstico e informe |

**Corrección de la latencia.**
- Una prueba de funcionamiento del código, con 2 vidas por mundo que no cuentan en ningún resultado, mostró que el campo `latencia` empieza en 0.
- Una ventana de v pasos admite las recogidas con `latencia` ≤ v − 1. Por eso la latencia que se compara con D_L y con la ventana es `latencia` + 1.
- Sin la corrección, p90 podría salir 0 en la cámara, y la ventana k × 0 + 4 no dejaría recoger 6 W.

### 8.2 El piloto

**Órdenes:**
- Ejecución: `laboratorio_rd.py ejecutar --mundo {camara,minigrid} --agente ida --semilla {31,32} --vidas 30 --plazo-logico 40 --piloto {50,35,20}`.
- Resumen: `laboratorio_rd.py piloto --datos <carpeta>`.

**Condiciones:**
- IdA de `main`, que la rama no cambia (R0), sobre el árbol `f2954fa` limpio.
- Solo los 8 ensayos previos, con una ventana de muestra de 2 × D_L (96 pasos en el laboratorio y 48 en la cámara).
- 60 vidas y 480 ensayos previos por nivel y mundo, con 0 latidos cortados en las 12 órdenes.

**Fecha y tiempo:** 15/12/2026, de 20:42 a 20:45. Cada nivel tardó unos 50 s, con 3 procesos.

**Recogida por nivel.** La latencia está en pasos (campo + 1), la proporción es la de previos recogidos con latencia ≤ D_L, y el criterio pide al menos 0,80 en los dos mundos. La columna p90 lleva primero el valor con los anulados como infinito (la regla fijada) y, entre paréntesis, el valor solo con las recogidas.

| Mundo (D_L) | Alimentación | Proporción ≤ D_L | Anulados | Latencia p25 · mediana · p75 · máx. | p90 (solo recogidas) | ≥ 0,80 |
|---|---|---|---|---|---|---|
| Cámara (24) | 50 | 0,860 | 67 (14,0 %) | 1 · 1 · 1 · 2 | ∞ (1) | sí |
| Cámara (24) | 35 | 0,860 | 67 (14,0 %) | 1 · 1 · 1 · 2 | ∞ (1) | sí |
| Cámara (24) | 20 | 0,846 | 74 (15,4 %) | 1 · 1 · 1 · 1 | ∞ (1) | sí |
| Laboratorio (48) | 50 | 0,713 | 64 (13,3 %) | 8 · 41 · 44 · 96 | ∞ (65) | no |
| Laboratorio (48) | 35 | 0,731 | 52 (10,8 %) | 10 · 42 · 45 · 96 | ∞ (67) | no |
| Laboratorio (48) | 20 | 0,815 | 29 (6,0 %) | 11 · 42 · 44 · 96 | **73** (54) | sí |

**Regla aplicada:**
- **2b.** El nivel menos privado que cumple en los dos mundos es **20**: el 50 y el 35 no llegan al 80 % en el laboratorio.
- **2d.**
  - Con el nivel 20, p90 vale 73 en el laboratorio, por encima de D_L = 48. En la cámara es infinito, porque los anulados (15,4 %) superan el 10 %; contando solo las recogidas sería 1.
  - El tope p90 ≤ D_L no se cumple: **PARAR**.
  - En el laboratorio la parada no depende de cómo se traten los anulados: contando solo las recogidas, p90 = 54 > 48. En la cámara sí depende.
  - Como la regla pide el mismo nivel para los dos mundos, la parada se mantiene con cualquiera de las dos lecturas.
- No se fijan ventanas. Las especificaciones `respuesta_demorada.json` no cambian (iteración 1).

### 8.3 Diagnóstico (2c)

**Estrategias y primitivas ganadoras** en los latidos de la muestra de los previos. Son los latidos con la W presente antes de recogerla. El latido de la recogida casi nunca entra, porque el aparato cierra la muestra en ese mismo paso.

| Mundo | Alimentación | Latidos | Estrategia ganadora | Primitiva |
|---|---|---|---|---|
| Cámara | 50 | 3222 | sin candidatos 97,6 % · perseguir_metas 2,4 % | ESPERAR 97,6 % · COGER 1,2 % · USAR 1,2 % |
| Cámara | 35 | 3225 | sin candidatos 97,6 % · perseguir_metas 2,4 % | ESPERAR 97,6 % · COGER 1,3 % · USAR 1,2 % |
| Cámara | 20 | 3552 | sin candidatos 100 % | ESPERAR 100 % |
| Laboratorio | 50 | 19 145 | alimentarse 52,6 % · seguir_en_movimiento 33,3 % · explorar 12,6 % · perseguir_metas 1,5 % | MOVER 98,9 % · COGER 0,6 % · COMER 0,3 % · USAR 0,2 % |
| Laboratorio | 35 | 18 502 | alimentarse 51,1 % · seguir_en_movimiento 32,1 % · explorar 14,0 % · perseguir_metas 1,7 % · recordar_comida 1,2 % | MOVER 98,8 % · COGER 0,6 % · COMER 0,3 % · USAR 0,2 % |
| Laboratorio | 20 | 17 001 | alimentarse 57,0 % · seguir_en_movimiento 41,9 % · recordar_comida 1,0 % | MOVER 99,95 % · COMER 0,05 % |

**Cámara: dónde caen los anulados** (`encaje/diagnostico_piloto.json`).

| Alimentación | Anulados por ensayo previo (1.º … 8.º) | Latidos de muestra en los anulados |
|---|---|---|
| 50 | 0 · 30 · 19 · 12 · 4 · 2 · 0 · 0 | 3216 (48 por anulado): ESPERAR 3145, COGER 34, USAR 37 |
| 20 | 0 · 30 · 24 · 13 · 5 · 2 · 0 · 0 | 3552 (48 por anulado): ESPERAR 3552 |

- Cuando la cámara recoge, lo hace en el primer paso: la latencia es 1 en los tres niveles.
- Los anulados se concentran en los ensayos 2 a 5. En cada uno, los 48 pasos de la ventana son latidos sin ninguna propuesta en el Tribunal («sin candidatos»).
- Con más hambre hay más anulados, no menos: 67 con la alimentación en 50 y 74 en 20.

**Laboratorio: la latencia por posición cebada.** Todas las posiciones están a distancia de Manhattan 4 del inicio. Las posiciones 0, 4 y 8 quedan en línea recta desde él (oeste, norte y este); las demás, en diagonal (`ida/mundos/minigrid/laboratorio/respuesta_demorada.py:57`).

| Alimentación | p0 | p1 | p2 | p3 | p4 | p5 | p6 | p7 | p8 |
|---|---|---|---|---|---|---|---|---|---|
| 50: mediana (anulados) | 5 (3) | 42 (7) | 42 (3) | 48 (18) | 4 (3) | 43 (15) | 42 (6) | 42 (5) | 7 (4) |
| 20: mediana (anulados) | 5 (0) | 42 (4) | 42 (3) | 44 (9) | 4 (0) | 44 (6) | 43 (4) | 42 (3) | 5 (0) |

- Las tres posiciones en línea recta se recogen en una mediana de 4 a 7 pasos. Las seis diagonales, en 42 a 48, en los tres niveles.
- Bajar la alimentación de 50 a 20 reduce los anulados (de 64 a 29), pero no cambia la mediana de las diagonales.

**Lectura (de los datos; la causa no se ha verificado con una traza ni en el código del Tribunal):**
- **Laboratorio.** La latencia larga depende de la posición y no del hambre. Encaja más con un problema de navegación hacia las posiciones diagonales que con la falta de motivación: alimentarse gana más de la mitad de los latidos en los tres niveles.
- **Cámara.** Los anulados no responden al hambre. Son ensayos en los que, durante toda la ventana, ninguna estrategia propone nada, sobre todo en los primeros ensayos tras la primera recogida.
- No se ha cambiado nada para que pase. Según la decisión del autor, no hay más iteraciones de encaje. Las salidas que nombra el autor son posiciones más cercanas en el laboratorio, o juzgar el hito solo en la cámara como limitación escrita. Esta segunda no resolvería el tope de la cámara con la regla de p90 fijada.

### 8.4 Datos

- **En el repositorio**, en `datos/evaluacion/fase2_paso0b/encaje/`:
  - `resumen_piloto.json`, la salida de la orden `piloto`;
  - `diagnostico_piloto.py` y `diagnostico_piloto.json`, con los anulados por ensayo, la latencia por posición y p90 con y sin anulados;
  - `piloto_lanzador.log`;
  - `piloto/`, con los 12 ficheros del piloto (150 KB).
- **Comprobaciones antes del push:**
  - pytest completo: 2321 passed, 1 warning, en 303 s;
  - `ruff check ida tests`: «All checks passed!»;
  - `mypy ida`: «Success: no issues found in 201 source files».
- **D20:** `git diff --stat origin/main -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3` sale vacío.
- **D18:** 0 Componentes, 0 estrategias, 0 piezas y 0 parámetros de IdA nuevos. Solo son nuevos los parámetros del piloto, que es instrumento: los niveles, el criterio del 80 % y c.

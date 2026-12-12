# Paso 5b: F1-8, el primer contacto frente a la curiosidad

Rama `conducta/f1-8-primer-contacto`, desde `origin/main` en `1f4a64b`. Medido el 12/12/2026 (19:35–21:59 CET) en worktrees independientes (rama `18b6f03`, main `1f4a64b`, referencia de fase `5048a0e`), plazo lógico 40, arquetipo Equilibrado, como máximo 3 procesos. **0 latidos cortados en todas las ejecuciones.** Lanzador y scripts en `scripts/`.

## 1. Diagnóstico (tarea 1, antes de cambiar nada)

DoorKey-5x5 sin manual, semillas 31 y 32, 200 episodios por semilla. El script `scripts/diag_f18.py` envuelve `Organismo.vivir` del evaluador del árbol medido (solo lee la Onda y el soma). Datos en `diagnostico/`.

### 1a. Atribución

| | `5048a0e` | main `1f4a64b` | main sin primer contacto |
|---|---|---|---|
| Éxito 31 / 32 | 134 / 139 | 102 / 104 | 152 / 156 |
| Éxito conjunto | **68,2 %** (273/400) | **51,5 %** (206/400) | **77,0 %** (308/400) |
| Episodios en que coge la llave | 400 | 389 | 400 |
| Paso mediano de la primera llave | 72 | 72 | 72 |
| Actuaciones de «probar» antes de la llave | 0 (no existe) | **145** en 115 episodios (227 latidos; propuesto en 310 latidos) | 0 |
| Actuaciones de «probar» después de la llave | 0 | 516 | 0 |
| Alimentación al probar, antes de la llave (mediana [mín; máx]) | — | 67,2 [58,8; 69,2] | — |
| `Soma.hambre()` al probar, antes de la llave | — | **0,040** [0,011; 0,160] | — |
| `Soma.hambre()` al probar, después de la llave | — | 0,063 [0,000; 0,646] | — |
| Qué prueba antes de la llave | — | llave 68, puerta con llave 55, pared 22 | — |
| Qué prueba después | — | puerta con llave 281, puerta 106, pared 97, meta 32 | — |
| Éxito si prueba algo antes de la llave | — | **7/115** | — |
| Éxito si no | — | 199/285 | — |

- En MiniGrid la alimentación es `100 · (1 − paso / max_pasos)` (`ida/mundos/minigrid/adaptador.py:343`); con 250 pasos, `Soma.hambre() > 0` desde el paso 75. El primer contacto se activa justo al cruzar ese umbral, con el hambre en su mínimo (mediana 0,040). En ese momento compite con el balbuceo que coge la llave y, con ella en la mano, intenta «comerse» la puerta cerrada en lugar de abrirla.
- El momento de coger la llave no cambia entre versiones (paso mediano 72; la alimentación mediana al cogerla es 71,0–71,2).

### 1b. Ablación diagnóstica

Con `Alimentarse.PRIMER_CONTACTO = False`, la tasa sube a **77,0 %** (76,0 y 78,0): por encima del 70,1 % de la referencia del cierre. **El mecanismo se confirma**; se sigue con la tarea 2.

## 2. La regla

`ida/s1/reaccionar/estrategias/alimentarse.py`: `Alimentarse._prob_probar` (líneas 151–161 en `18b6f03`), documentada en el docstring de la clase (párrafo «Paso 5b») y con la bandera de ablación `INCENTIVO` (línea 96).

- **Qué hace.** La probabilidad de probar una cosa nueva en un encuentro (el primer contacto) se multiplica por la urgencia `u` de la necesidad a la que sirve: `Soma.hambre()`, o la intensidad del impulso cuando el organismo distingue necesidades. Queda `u · p`, con `p` la de 3c-b (1 sin fuente conocida; `max(0,1; 1 − u(1+d)/2)` con fuente conocida). El sorteo sigue siendo uno por encuentro (`_sorteo`).
- **Justificación biológica.** La fuerza de una respuesta apetitiva es el producto del impulso por lo aprendido (D × H; Hull, C. L., 1943, *Principles of Behavior*, Appleton-Century). El valor de incentivo de lo que podría ser comida depende del estado fisiológico (Toates, F., 1986, *Motivational Systems*, Cambridge University Press; Berridge, K. C., 2004, «Motivation concepts in behavioral neuroscience», *Physiology & Behavior* 81, 179–209). El hambre aumenta la disposición a probar alimentos nuevos (Pliner, P., Eng, A. y Krishnan, K., 1995, «The effects of fear and hunger on responses to novel foods», *Appetite* 25, 77–87). La manipulación y la exploración de objetos no necesitan privación (Harlow, H. F., 1950, *J. Comp. Physiol. Psychol.* 43, 289–294; Berlyne, D. E., 1960, *Conflict, Arousal and Curiosity*): con la necesidad apenas activa dominan ellas. *No verificado en esta sesión contra las fuentes originales; son referencias de manual.*
- **Generalidad.** La regla no nombra mundos, clases ni tareas: usa la urgencia que ya usa la estrategia.
- **Parámetros nuevos:** ninguno numérico. Una bandera de ablación booleana (`INCENTIVO`). Ningún rasgo del arquetipo la modula.
- **D18 (sobriedad):** se modifica una estrategia existente. Componentes: 0 → 0 nuevos. Piezas propias de un mundo: sin cambio. Parámetros numéricos: 0 nuevos. `doc-repositorio/componentes.toml` no cambia.
- **Mecanismos apagados (5.0):** ninguno de los bloques E y F de `mecanismos.py` gradúa el primer contacto con la urgencia.
- **D20 (auditoría de generalidad):** el cambio toca `ida/s1/` (base, con el permiso del encargo). `git diff --stat origin/main -- ida/` da un solo fichero, `alimentarse.py`. `tests/test_pureza.py` pasa sin cambios. No hay umbrales afinados para un mundo: el factor es la urgencia, y vale lo mismo en Crafter, en la cámara y en MiniGrid.
- **Desarrollo (31–32, 200 episodios, `desarrollo/`):** 71,0 % y 69,0 % (conjunto **70,0 %**). Actuaciones de probar antes de la llave: 145 → 48. La mediana de `Soma.hambre()` cuando ocurren sube de 0,040 a 0,143.

## 3. Validación (puertas fijadas en el encargo antes de medir)

Semillas 61–62: comprobado antes de medir que no aparecen en ninguna cabecera de MiniGrid de `datos/` (2637 JSON leídos; las 8 apariciones de 61–62 son Crafter, el control de la fase B) ni en ninguna rama remota.

| Puerta | Valor | Umbral | Veredicto |
|---|---|---|---|
| P1. DoorKey-5x5 sin manual, 61–62, 200 ep/semilla | **65,2 %** (135/200 = 67,5 %; 126/200 = 63,0 %). Main: 50,0 % (101 y 99) | ≥ 65 % | **CUMPLE** (margen 0,2 pp) |
| P2. Lo mismo con `INCENTIVO = False` | **50,0 %** (101 y 99; idéntico a main episodio a episodio en el recuento) | ≤ 58 % | **CUMPLE** |
| P3. Humo MiniGrid, niveles 1–3, 50 ep, con y sin manual, 31 y 32 | peor diferencia −4,0 pp (31) y −2,0 pp (32). DoorKey-8x8 sin manual −2 / 0; Unlock +6 / +2 | ninguna < −20 pp; 8x8 y Unlock, información salvo < −20 | **CUMPLE** |
| P4. Crafter sin herencia, 31–33, 20 000 pasos | Score 19,86 → 19,36 (97,5 %), 24,75 → 24,82 (100,3 %), 19,92 → 19,70 (98,9 %); ningún logro de main con ≥ 3 episodios desaparece | ≥ 80 % por semilla; ningún logro perdido | **CUMPLE** con la lectura del paso 4 (ver nota) |
| P5. 6 pruebas animales, firmas y ablaciones, 31–32 | `INSTRUMENTO: OK` en las 6, 0 cortados; firmas de IdA con el mismo veredicto en las 6. **Una ablación cambia:** laboratorio, extinción, `sin_r11`: adquisición 0,0167 «no aparece» en main → **0,0625 «aparece»** (p 0,0039, dentro del margen 0,15) en la rama | todas las firmas y ablaciones como en main | **NO CUMPLE** (lectura estricta) |
| P6. pytest completo antes del último push | ver sección 7 | verde | ver sección 7 |

**Nota sobre P4.** El encargo dice «ningún logro de main con ≥ 3 episodios perdidos». Con la lectura del humo del paso 4 (un logro que main consigue en ≥ 3 episodios no puede desaparecer en la rama), no desaparece ninguno. Con la lectura literal (ningún logro pierde ≥ 3 episodios), lo pierden dos: `collect_iron` en la 31 (6/69 → 3/73) y `collect_coal` en la 32 (21/69 → 18/69). Lo decide el director.

**P4 con herencia (información):** 11,32 → 7,50 (66,3 %), 11,50 → 11,71 (101,8 %), 6,84 → 9,94 (145,3 %); ningún logro desaparece.

### P5 en detalle: la extinción, main frente a la rama (31–32, 60 vidas)

IdA de main (`extincion_main/`) reproduce exactamente las cifras del cierre de la fase 1 (0,6333 y 0,3583 en el laboratorio).

| Mundo, agente | Adquisición main → rama | Extinción main → rama | Recuperación (L−C · N−SE) main → rama |
|---|---|---|---|
| Laboratorio, IdA | 0,633 → **0,288** (aparece → aparece) | 0,358 → **0,192** (aparece → aparece) | 0,039 · 0,006 → 0,011 · 0,003 (no → no) |
| Laboratorio, `sin_r11` | 0,017 → **0,063** (**no → aparece**) | 0 → 0 (no → no) | no → no |
| Laboratorio, `sin_r2` | 0,633 → 0,288 (sí → sí) | 0,713 → 0,300 (sí → sí) | no → no |
| Laboratorio, `sin_primer_contacto` | −0,021 → −0,021 (no → no) | no → no | no → no |
| Cámara, IdA | disc 1,000 · sub 0,275 → disc 0,717 · sub 0,475 (sí → sí) | 0,713 → 0,763 (sí → sí) | 0,356 · 0,424 → 0,211 · 0,260 (sí → sí) |
| Cámara, `sin_r11` | disc 0 · sub −0,25 → disc 0,046 · sub −0,063 (no → no) | no → no | no → no |
| Cámara, `sin_r2` | sí → sí | 0,942 → 0,975 (sí → sí) | no → no |
| Cámara, `sin_primer_contacto` | no → no | no → no | no → no |

Las otras pruebas (veredictos iguales a los del cierre):

- **Apetito específico (cámara):** preferencias +0,975 / +0,973, aparece; `sin_apetito_especifico`: −0,979 en sed, no aparece.
- **Instinto (laboratorio):** ventaja 202,7 [175,6; 229,7], práctica 57/60, flexibilidad 41 frente a 20: aparece. `sin_herencia` y `sin_previo` no.
- **Olvido (laboratorio):** 0,209, ahorro 0,861: aparece; `sin_r10`: olvido −0,011, no aparece.
- **Olvido (cámara):** 0,467, ahorro 3,83: aparece; `sin_r10`: olvido 0,000, no aparece.

**Interpretado (no comprobado con una ablación propia):** en las pruebas de laboratorio el hambre es moderada. Con la regla, el primer contacto con el comedero se sortea con probabilidad `u` y la adquisición es más lenta, lo que coincide con que la adquisición y la extinción de IdA bajen a la mitad en el laboratorio. No he diagnosticado por qué `sin_r11` da ahora una adquisición pequeña pero significativa.

## 4. Tareas sin manual: main frente a la rama

Humo (50 episodios por semilla):

| Tarea | Semilla 31 (main → rama, pp) | Semilla 32 |
|---|---|---|
| DoorKey-5x5 | 54 → 74 (+20) | 54 → 76 (+22) |
| DoorKey-6x6 | 86 → 90 (+4) | 84 → 82 (−2) |
| DoorKey-8x8 | 92 → 90 (−2) | 94 → 94 (0) |
| Unlock | 46 → 52 (+6) | 50 → 52 (+2) |
| FourRooms | 54 → 62 (+8) | 48 → 50 (+2) |
| Dynamic-Obstacles-8x8 | 94 → 94 (0) | 90 → 90 (0) |
| Empty-5x5, 8x8, 16x16 | 100 → 100 | 100 → 100 |
| UnlockPickup, KeyCorridorS3R1/R2, LavaGapS7, DistShift1/2 | 0 → 0 | 0 → 0 |

DoorKey-5x5, 200 episodios: 31–32 (desarrollo) 51,5 → 70,0 %; 61–62 (validación) 50,0 → 65,2 %. Con manual, solo dos tareas cambian: FourRooms (74 → 72; 78 → 80) y KeyCorridorS3R2 (42 → 38; 36 → 36).

## 5. Linaje (tarea 4)

Rama `herramientas/linaje-bloque` (`8978331`), sin medir:

- `evaluar_minigrid.py` registra el bloque reservado `linaje_3110` (3110–3119), que solo se abre con `--semilla-reservada linaje_3110`.
- `resumen_linaje.py` recibe el bloque (`--bloque 3100|3110`) y el commit medido (`--commit`).

Tareas no vistas propuestas para `PROTOCOLO_LINAJE` (no escritas en el protocolo). Las cuatro están registradas en minigrid 3.3.0 y no aparecen en ninguna rama remota (`git grep` en las refs de `origin`; control: LavaCrossingS9N1 aparece en 216). Su misión, «avoid the lava and get to the green goal square», casa con la plantilla de lava del manual.

1. **MiniGrid-LavaCrossingS11N5-v0** (11×11, 5 ríos de lava, 484 pasos). Recomendada: transferencia lejana de «la lava es peligrosa» a un trazado más denso y grande. Riesgo: éxito cercano a 0 sin manual, con lo que E quedaría sin potencia; L (muertes por lava) sería el contraste útil.
2. **MiniGrid-LavaCrossingS9N3-v0** (9×9, 3 ríos, 324 pasos). Transferencia cercana: el mismo tamaño que S9N2 (vista en 3100–3109) con más lava.
3. **MiniGrid-LavaGapS6-v0** (6×6). La más cercana a lo visto (LavaGapS7). Solo informa de la generalización de tamaño.

Descartada: SimpleCrossing (sin lava). Su misión, «find the opening and get to the green goal square», no casa con ninguna plantilla del manual, así que todo episodio contaría como fallo (`adaptador.py`, docstring, líneas 56–65).

## 6. Desviaciones

- P2 se midió con el script de diagnóstico (que llama a `evaluar_minigrid.evaluar_entorno` del árbol de la rama con `INCENTIVO = False`), no con el evaluador directamente, porque este no tiene opción de ablación.
- Para resumir la extinción de main se copiaron a `extincion_main_resumen/` los ficheros de los sintéticos medidos en la rama: los sintéticos no pasan por `Alimentarse` y el resumen los necesita para el criterio del instrumento.
- El instinto usa los legados con contraste del paso 3 (`fase1_paso3/iteracion4/lab_legados/`), como el paso 4 y el cierre.
- P5 no cumple con la lectura estricta. El encargo solo prevé otra iteración si falla P1, así que no he cambiado la regla después de medir.

## 7. Tests

pytest completo sobre `18b6f03`, antes de las mediciones: 2237 pasan, 1 omitido. El resultado final, antes del push, está en el mensaje de entrega.

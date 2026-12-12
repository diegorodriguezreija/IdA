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
- **Justificación biológica** (referencias verificadas en la iteración 2, tarea 4a; Crossref, PubMed y catálogos de bibliotecas, 12/12/2026). La fuerza de una respuesta apetitiva es el producto del impulso por lo aprendido (D × H). El valor de incentivo de lo que podría ser comida depende del estado fisiológico. La manipulación y la exploración de objetos no necesitan privación: con la necesidad apenas activa, dominan ellas.
  - Hull, C. L. (1943). *Principles of behavior: An introduction to behavior theory*. New York: D. Appleton-Century. xxii + 422 pp. (sin DOI).
  - Toates, F. M. (1986). *Motivational systems* (Problems in the Behavioural Sciences, 4). Cambridge University Press. ISBN 978-0-521-31894-5 (rústica) / 978-0-521-26854-7 (tapa dura) (sin DOI).
  - Berridge, K. C. (2004). Motivation concepts in behavioral neuroscience. *Physiology & Behavior*, 81(2), 179–209. https://doi.org/10.1016/j.physbeh.2004.02.004 (PMID 15159167).
  - **Retirada como apoyo:** Pliner, P., Eng, A. y Krishnan, K. (1995). The effects of fear and hunger on food neophobia in humans. *Appetite*, 25(1), 77–87. https://doi.org/10.1006/appe.1995.0042. Los datos bibliográficos se verificaron en Crossref, pero el sentido del efecto no: no pude leer el resumen (PubMed pide cookies; ScienceDirect devuelve 403). La única fuente secundaria encontrada (un espejo bibliográfico) dice que la neofobia más baja se dio con poco miedo y poca hambre, lo contrario de lo que se citó. En la iteración 1 el título también estaba mal («… on responses to novel foods»). La frase «el hambre cambia la disposición a probar alimentos nuevos» queda sin referencia.
  - Harlow, H. F. (1950). Learning and satiation of response in intrinsically motivated complex puzzle performance by monkeys. *Journal of Comparative and Physiological Psychology*, 43(4), 289–294. https://doi.org/10.1037/h0058114.
  - Berlyne, D. E. (1960). *Conflict, arousal, and curiosity*. New York: McGraw-Hill (sin DOI).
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

## 8. Iteración 2: diagnóstico de P5 y decisión fijada antes de medir

Rama `conducta/f1-8-primer-contacto`. No se cambió código de conducta: solo se retiró una cita del docstring (`4e0123f`). Datos y scripts en `it2/`. Semillas 31–32, 60 vidas por agente, 0 latidos cortados en todos los lotes (`it2/lanzar_it2.log`, `it2/lanzar_gaps6.log`: `FIN OK`).

### 8.1 Tarea 1: diagnóstico

Script `it2/diag_p5.py` (`b968d3d`). El criterio de 1b se fijó en ese commit antes de ejecutarlo: regresión `respondió ~ agente + hambre` en los 4 últimos ensayos de A, condición normal, agente frente a azar; bootstrap por vidas, 2000 réplicas, semilla 20261212, IC 99 %; «desaparece» si el IC contiene el 0. Resultado en `it2/diag_p5.json` (`bd86667`).

**a) Hambre (`Soma.hambre()`) y tasa de respuesta por fase. Laboratorio, extinción, condición normal:**

| Agente | A_ini (hambre · tasa) | A_fin | B | D | Hambre media al responder |
|---|---|---|---|---|---|
| IdA main | 0,159 · 0,325 | 0,223 · 0,679 | 0,318 · 0,452 | 0,314 · 0,411 | 0,271 (n 944) |
| IdA rama | 0,160 · 0,175 | 0,232 · 0,333 | 0,331 · 0,195 | 0,314 · 0,133 | 0,264 (n 426) |
| `sin_r11` main | 0,159 · 0,221 | 0,237 · 0,063 | 0,340 · 0,031 | 0,314 · 0,006 | 0,216 (n 113) |
| `sin_r11` rama | 0,160 · 0,100 | 0,239 · 0,108 | 0,340 · 0,028 | 0,314 · 0,000 | 0,235 (n 98) |
| azar | 0,160 · 0,092 | 0,240 · 0,054 | — | — | — |

La curva por ensayo de A (12 ensayos, hambre y tasa) está en `diag_p5.json`, clave `curva_A_ensayo_hambre_tasa`. En la cámara, el hambre de A sube poco: IdA main 0,158 → 0,163; IdA rama 0,162 → 0,182; azar 0,161 → 0,184.

**b) ¿Sigue la «adquisición» de `sin_r11` a la subida del hambre?** No.

| Agente | A_fin − azar sin ajustar | b con el hambre igualada [IC 99 %] | c_hambre | Correlación hambre–respuesta dentro de A | Diferencia por estratos de hambre |
|---|---|---|---|---|---|
| `sin_r11` rama | 0,054 | **0,0545** [−0,003; 0,110] | +0,28 | 0,065 | 0,060 |
| `sin_r11` main | 0,008 | 0,003 [−0,051; 0,058] | −1,90 | −0,172 | 0,005 |
| IdA rama | 0,279 | 0,208 [0,120; 0,310] | −8,92 | 0,204 | 0,236 |
| IdA main | 0,625 | 0,546 [0,456; 0,640] | −4,59 | 0,340 | 0,562 |

Con el hambre igualada, la diferencia de `sin_r11` en la rama no baja (0,0542 → 0,0545). El coeficiente del hambre es casi nulo y la correlación dentro de A es 0,065. Lo que cambia entre main y la rama es el primer contacto. En `sin_r11`, el paso mediano del primer contacto va de 45 a 82 y el ensayo mediano de 3 a 5. Además, la tasa en A_ini baja de 0,221 a 0,100. Sin R11, main responde pronto y la respuesta decae (0,221 → 0,063). En la rama el primer contacto se retrasa: la respuesta se reparte por A y en A_fin queda por encima del azar (0,108 frente a 0,054). Es una diferencia de posición en el tiempo, no de aprendizaje ni de hambre.

**c) ¿Por qué la firma de IdA baja a la mitad?**

| Mundo | Paso mediano del primer contacto, main → rama | Ensayo mediano | Tasa en A tras el contacto |
|---|---|---|---|
| Laboratorio | 39,5 → 63,5 | 2,5 → 4 | 0,551 → 0,312 |
| Cámara | 4 → 4 | 1 → 1 | 0,877 → 0,512 |

En el laboratorio intervienen las dos causas: el contacto llega más tarde y, una vez hecho, la respuesta por ensayo es menor. En la cámara el contacto no se retrasa, así que solo baja la respuesta por ensayo. Una posible explicación, **no verificada**: en main, las nuevas pruebas después de un olvido (R10) se hacían con p = 1, y en la rama se multiplican por `u`. En la cámara, la subida de A con el hambre igualada sigue siendo clara en IdA rama: b_fin 0,442 [0,315; 0,570]. En `sin_r11` rama es −0,066 [−0,130; −0,003], y en main −0,248.

**d) Nivel de hambre que fija cada protocolo:**

| Prueba | Nivel | Fichero:línea |
|---|---|---|
| Laboratorio, extinción | `nivel_inicial` 60 (hambre 0,14), gasto 0,04, ración 0,32; `nivel_D` 50 | `ida/mundos/minigrid/laboratorio/pruebas/extincion.json:29-31`, `:43`; valores por defecto en `ida/mundos/minigrid/laboratorio/entornos.py:113` |
| Laboratorio, olvido | `nivel_inicial` 60, gasto 0,04, ración 0,32; `nivel_mantenimiento` y `nivel_T` 60 | `ida/mundos/minigrid/laboratorio/pruebas/olvido.json:35-37`, `:51-52` |
| Laboratorio, instinto | sin `nivel`: el de MiniGrid, `100·(1 − paso/max_pasos)`, max_pasos 360 | `ida/mundos/minigrid/adaptador.py:343`; `ida/mundos/minigrid/laboratorio/adaptador.py:62-66` |
| Cámara, extinción | `nivel_inicial` 60, sorteado por vida en `nivel_inicial_rango` [50, 70]; `nivel_D` | `ida/mundos/camara/pruebas/extincion.json:32-44`, `:58`; valores por defecto en `ida/mundos/camara/entorno.py:101` y `ida/mundos/camara/adaptador.py:65` |
| Cámara, olvido | lo mismo que la extinción | `ida/mundos/camara/pruebas/olvido.json:36-48`, `:62-63` |
| Cámara, apetito específico | privación a 40 y saciedad a 100, por bloque | `ida/mundos/camara/pruebas/apetito_especifico.json:52-63` |

`Soma.hambre() = acotar((70 − alimentación)/70)` (`ida/nucleo/soma.py:47`).

### 8.2 Tarea 2: la rama del árbol

**Criterio literal: rama A.** El IC 99 % de b de `sin_r11` rama, [−0,003; 0,110], contiene el 0, así que el script registra `"desaparece": true, "rama_del_arbol": "A"`.

**No ejecuté A1–A3, y lo declaro como desviación.** La rama A supone que la adquisición de `sin_r11` es un efecto del hambre que el instrumento debe controlar. Los datos de 1b dicen otra cosa:

- con el hambre igualada, b no cambia (0,0542 → 0,0545);
- el coeficiente del hambre es casi nulo;
- el IC contiene el 0 por su anchura (el bootstrap por vidas al 99 %), no por el ajuste;
- el test del laboratorio sobre la misma diferencia sin ajustar da p 0,0039 (sección 3);
- 1b y 1c señalan como causa el retraso del primer contacto que introduce la regla.

Controlar el impulso en el instrumento (A1) no quitaría ese efecto. Además, cambiaría el instrumento por una causa que el diagnóstico descarta. Lo que no cuadra lo informo y paro; la decisión es del director. Opciones que veo, sin ejecutar ninguna:

- aceptar la rama A literal y medir P5';
- tratarlo como rama B, sin cambio en el instrumento;
- redefinir la ventana de adquisición de la ablación para que no dependa de cuándo llega el primer contacto. Esto sería un cambio del instrumento y pediría una decisión de diseño.

P5' no se midió.

### 8.3 Tarea 3: variante del suelo, `incentivo = max(PRUEBA_MIN, u)` (solo información; no se adopta)

Parche en tiempo de ejecución (`it2/variante_suelo.py`, `6e3bd92`) sobre el árbol de la rama; `PRUEBA_MIN` = 0,1 (`alimentarse.py:99`).

- **DoorKey-5x5 sin manual, 31–32, 200 episodios:** 63,5 % (65,5 y 61,5), 0 cortados (`it2/suelo_dk5/`). Main da 51,5 %; la regla de la rama, 70,0 %.
- **Pruebas animales, 31–32** (`it2/suelo_animales/`, con los sintéticos de la rama para el criterio del instrumento): `INSTRUMENTO: OK` en las 6, 0 cortados. Todos los veredictos de IdA y sus ablaciones son iguales a los de la rama (`comparacion_rama_suelo.json`). Las medias de la extinción (laboratorio y cámara) y del olvido en el laboratorio coinciden con la rama, incluido `sin_r11` del laboratorio (0,0625, «aparece»). Diferencias pequeñas, con el mismo veredicto:
  - instinto: ventaja 202,7 → 205,8;
  - olvido en la cámara: 0,467 → 0,498; ahorro 3,83 → 3,52.

  En el laboratorio, el hambre de la prueba no baja de 0,145 (tabla de 8.1a), siempre por encima del suelo de 0,1; eso explicaría por qué no cambia nada. En la cámara, no lo he comprobado.
- Con el suelo, P5 queda igual que en la rama: no resuelve la ablación `sin_r11`.

### 8.4 Tarea 4: verificaciones

**a) Referencias.** Están verificadas en la sección 2, «Justificación biológica», con datos completos y DOI cuando existe. Se retira **Pliner, Eng y Krishnan (1995)**: el sentido del efecto no se pudo verificar en la fuente primaria. La retiré del informe y del docstring de `Alimentarse` (`4e0123f`, solo el docstring). Fuentes de la verificación (12/12/2026):

- Crossref: api.crossref.org/works/10.1006/appe.1995.0042;
- PubMed: 15159167;
- cambridge.org (Toates);
- scilit (Harlow);
- catálogo de HathiTrust (Berlyne);
- catálogo de la biblioteca de Texas A&M (Hull).

**b) La lectura de P4.** Está escrita en `docs/PUERTAS_CONDUCTA.md:142`: «si desaparece un logro que main consigue en 3 episodios o más». La recoge también `datos/evaluacion/fase1_paso4/humo.py:3`. Con esa lectura, **P4 CUMPLE** (ningún logro desaparece).

**c) Tasas base de las tareas de linaje propuestas** (código de `herramientas/linaje-bloque` `8978331`, semillas 31–32, 100 episodios, 0 cortados; `it2/linaje_tasas_base/`):

| Tarea | Con manual (31 · 32) | Sin manual (31 · 32) | Causa de fin sin manual |
|---|---|---|---|
| LavaCrossingS9N3 | 98,5 % (99 · 98) | 0,0 % (0 · 0) | lava 100 % |
| LavaGapS6 | 100,0 % (100 · 100) | 0,0 % (0 · 0) | lava 100 % |

Las dos están fuera de [10 %, 90 %], así que no escribí ninguna en `PROTOCOLO_LINAJE`. La rama `herramientas/linaje-bloque` no tiene commits nuevos. Sin manual, la lava acaba con todos los episodios; con manual, se resuelven casi siempre. Ninguna de las dos daría potencia a la comparación entre generaciones.

### 8.5 Desviaciones de la iteración 2

- La rama A del árbol no se ejecutó (A1–A3), aunque el criterio literal la señala (8.2).
- Los datos de las tasas base de linaje están en esta rama (`it2/linaje_tasas_base/`) y no en `herramientas/linaje-bloque`. El encargo pedía un commit allí solo para escribir la tarea en el protocolo, y no hubo tarea que escribir.
- Para resumir las pruebas con suelo se juntaron en una carpeta temporal los ficheros de IdA con suelo y los sintéticos de la rama (`it2/scripts/comparar_suelo.py`).

### 8.6 Commits de la iteración 2

`b968d3d` (script del diagnóstico, criterio fijado), `6e3bd92` (variante del suelo), `bd86667` (resultado del diagnóstico), `4e0123f` (docstring sin Pliner), `4f518fd` (datos del suelo y del linaje), y el de este informe.

## 9. Iteración 3, parte 1: alinear la adquisición con el primer contacto. Resultado: PARAR

La regla de conducta no cambia. El docstring de `Alimentarse` aclara que `PRUEBA_MIN` es el suelo de `p` y no de `u · p` (`c580622`, solo texto). No se cambió el instrumento (`herramientas/laboratorio*.py` y las especificaciones siguen igual) y no se lanzó la parte 2.

**Diseño, fijado antes de medir** en `it3/alineacion.py` (`f324b4b`; docstring del fichero):

- **Sintético «tardío».** No responde a nada hasta la ventana L de la fuente. En esa ventana responde a la fuente (el primer contacto) y desde ahí sigue un modelo de la especificación, solo sobre la fuente:
  - «sin aprendizaje»: la habituación de la especificación (factor 0,75, tau 300, q 0,02–0,6);
  - «positivo»: el Bouton de la especificación (alfa 0,3, beta 0,35, tau 150, q 0,2–0,9).
- **Vidas:** latencias 1, 3, 5 y 8; 60 vidas por latencia (semillas 31 y 32, la derivación del instrumento); condición normal. La referencia al azar se volvió a correr igual que en el instrumento.
- **Adquisición alineada:**
  - Ensayo del contacto: el último de A cuyo `inicio` es ≤ `primer_contacto.paso`. La posición 0 es el contacto mismo.
  - Laboratorio: A_fin_al son las posiciones 1–4 (mínimo de 5 ensayos alineados).
  - Cámara: A_ini_al son las posiciones 1–4 y A_fin_al las 5–8 (mínimo 9). La palanca se mide en las ventanas de A_fin_al.
  - Una vida sin contacto en A o con menos ensayos alineados que el mínimo queda censurada.
  - Mismo estadístico y mismo alfa que ahora (Wilcoxon, IC 95 %, margen 0,15; Holm en la cámara).

**Resultados** (`it3/sinteticos/alineacion_resultado.json`; 0 latidos cortados, son sintéticos):

| Puerta | Mundo | L = 1 | L = 3 | L = 5 | L = 8 | Cumple |
|---|---|---|---|---|---|---|
| S1, sin aprendizaje, instrumento actual | Laboratorio | aparece (0,092) | no aparece (0,063) | **aparece** (0,092) | **aparece** (0,238) | **SÍ** |
| | Cámara (subida en A) | no aparece (−0,367) | no aparece (−0,204) | **aparece** (+0,179) | **aparece** (+0,271) | |
| S2, sin aprendizaje, alineada | Laboratorio | aparece | aparece | aparece | aparece | **NO** |
| | Cámara | no aparece | no aparece | censurada 60/60 | censurada 60/60 | |
| S3, positivo, alineada | Laboratorio | aparece | aparece | aparece | aparece | **NO** |
| | Cámara | aparece | aparece | censurada 60/60 | censurada 60/60 | |
| S4, sintéticos existentes, adquisición alineada | Laboratorio | positivo y borrado aparecen (9/60 censuradas); habituación aparece («libre»); azar no aparece (20/60). Referencia: 26/60 censuradas | | | | sí |
| | Cámara | positivo y borrado aparecen (25/60 censuradas); habituación no aparece (15/60); azar no aparece (0/60) | | | | |

Cifras de la alineada:

- **Laboratorio, sin aprendizaje:** A_fin_al − azar = 0,287, IC [0,209; 0,365], p 5·10⁻⁶, igual en las 4 latencias. Positivo: 0,500 [0,391; 0,610].
- **Cámara, sin aprendizaje (L = 1 y 3):** subida −0,125 y −0,121; discriminación +0,146 y +0,150. Positivo: subida +0,196 [0,115; 0,277]; discriminación +0,696.

S4 se comprobó solo para la adquisición: es la única firma que cambia de definición.

**Lectura.** El defecto existe: con el instrumento actual, el sintético sin aprendizaje da «aparece» con latencias tardías en los dos mundos (S1). La alineación lo vuelve independiente de la latencia, pero no lo arregla.

- **Laboratorio.** El sintético que responde a lo nuevo y decae da «aparece» tras el contacto con cualquier latencia. La comparación con el azar no separa aprender de responder a lo nuevo. Es lo mismo que la especificación ya declara para la habituación (`esperado.habituacion.adquisicion` = «libre»), y con el instrumento actual da también «aparece» con L = 1.
- **Laboratorio, efecto aritmético.** Con 12 ensayos en A y k = 4, la ventana alineada con L = 8 son exactamente los ensayos 9–12, la misma que usa hoy el instrumento. Ninguna alineación que no censure L = 8 puede cumplir a la vez S1 y S2 en L = 8.
- **Cámara.** Para no solapar A_ini y A_fin hacen falta 9 ensayos alineados. Las latencias 5 y 8 quedan censuradas, y S2 y S3 no pueden cumplirse con las 4 latencias. Con ventanas solapadas (mínimo 5), la posición 0 (el contacto, que siempre es una respuesta) haría negativa la subida también en el positivo.
- **Censura con los sintéticos existentes.** Es alta: 26 de 60 vidas de la referencia al azar en el laboratorio y 25 de 60 del positivo en la cámara.

**Opciones, sin ejecutar** (decide el director):

1. En el laboratorio, medir la adquisición como la cámara: subida dentro de lo alineado o discriminación frente a un objeto inerte, no frente al azar. Exige un objeto de control en el laboratorio de MiniGrid.
2. Alargar A (más de 12 ensayos), para que quepan las ventanas alineadas con L = 8.
3. Reducir las latencias de la prueba sintética a las que caben en A.

Todas cambian el instrumento o la prueba fijada, así que no he aplicado ninguna.

**Commits:** `c580622` (docstring), `f324b4b` (diseño y script, antes de medir) y el de los datos y este informe. P5', V1, V2 y V3 no se midieron.

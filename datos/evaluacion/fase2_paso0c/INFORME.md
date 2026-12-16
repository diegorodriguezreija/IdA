# Fase 2, paso 0c: el empate de la navegación con el mapa cambiante (informe)

> Encargo del 16/12/2026. Rama `conducta/navegacion-empate`, desde `origin/main` (`893589d`). Worktrees propios: `F:\code\tmp\fase2_paso0c\wt_rama` (rama) y `F:\code\tmp\fase2_paso0c\wt_main` (`main`). Solo semillas de desarrollo: MiniGrid y laboratorio 31–32, Crafter 31–33. Fecha de todas las mediciones: 16/12/2026. Sin merge.

## 0. Resumen

| Puerta | Resultado |
|---|---|
| N1. Idéntico donde no se entra en el modo cambiante | **CUMPLE** |
| N2. Dynamic-Obstacles-8x8: eficiencia (mediana ≤ 12) | **NO CUMPLE: 18 → 16** |
| N2. Éxito no inferior y choques ≤ +5 pp | Cumple (+0,25 pp; choques −0,25 pp, límite superior +0,80) |
| N3. MiniGrid, ninguna tarea INFERIOR | Cumple (medida antes de conocer N2; ver §3) |
| N4. Crafter | No aplica (Crafter no entra en el modo cambiante, 0d) |
| N5. Extinción con elección | **No se juzga:** el paso se para en N2. Hay datos, solo como información (§5) |

**El paso se para en N2.** La persistencia elimina la mayor parte de los vaivenes de la aproximación (media por aproximación fuera del eje: 8,02 → 1,82; máximo 65 → 12), pero la mediana de pasos solo baja de 18 a 16. El encargo pide parar y explicarlo antes de implementar otra cosa: §6. No se ha implementado nada más.

## 1. Diseño

`DISENO.md`, subido antes del código (`2ac8f70`). En corto:
- **0a.** El modo cambiante solo gira por G4a: los choques de Dynamic-Obstacles ocurrían al girar y avanzar a ciegas en una Actuación (`docs/historico/PASO_G4A.md:12`, `18`). Se conserva: `motor.py:153-159` no se toca.
- **0b.** Persistencia: `Cuerpo.paso_que_persiste(ctx)` (None por defecto); `Cuadricula` devuelve el objetivo de la `Accion` MOVER previa solo con locomoción por giro, el mapa cambiante y la casilla aún contigua; `lugares(ctx)` lo pone el primero, así que gana los empates y pierde en cuanto otro lugar lo supera. Ablación: `Cuadricula.PERSISTIR_PASO = False`.
- **0c.** La marca `MapaCuadricula.dinamico` es permanente durante la vida (`memoria.py:27`; solo se escribe en `mapa_local.py:79`). Posible defecto, no tratado aquí.
- **0d.** Entran en el modo: `Dynamic-Obstacles-8x8` (92 % de las vidas) y la extinción, la extinción con elección y el olvido del laboratorio de MiniGrid (todas las vidas). No entran: las otras 14 tareas de MiniGrid, el instinto de MiniGrid y la cámara entera. Crafter: la marca salta en 6 de 39 vidas, pero con locomoción directa hay 0 Actuaciones de solo giro.

## 2. Parte 1: el arreglo

Commit `620a308`. Ficheros:
- `ida/nucleo/mundo.py`: `Cuerpo.paso_que_persiste` (6 líneas, devuelve None).
- `ida/cuerpos/cuadricula/__init__.py`: `Cuadricula.PERSISTIR_PASO` y `Cuadricula.paso_que_persiste`.
- `ida/sistemas/piezas.py`: `lugares(ctx)` ordena primero el lugar que persiste (orden estable).
- `tests/test_navegacion_empate.py` (6 tests): el caso de 0b §2b (dos lugares a 0,487, el orden cambia con el rumbo). Con la ablación, 8 latidos de solo giro alternando derecha e izquierda; con el arreglo, `["right"]` y luego `["forward"]`. Además: sin mapa cambiante nada cambia (`["right", "forward"]`); ningún latido junta giro y avance; cede cuando otro lugar vale más; solo con locomoción por giro, casilla contigua y verbo MOVER.
- La cita de línea de `Necesidad.deficit` pasa de `mundo.py:223` a `229` en `tests/test_t5b.py`, `ida/telemetria/web/lab/biologia.js` y `docs/DISENO_OBSERVABILIDAD.md`: el método nuevo la desplaza. El test comprueba lo mismo.

**Verificación (antes del commit):** `pytest` completo, 2305 pasados y 1 fallo, el de la cita (`test_t5b.py::test_las_citas…`: `mundo.py:223` ya no era `def deficit`); tras corregir la cita, los tests afectados en verde (292 pasados: `test_t5b`, `test_navegacion_empate`, `test_g4a_peligro`, `test_pureza`, `test_mapa_componentes`, `test_trinquete_mundos`). `ruff check ida tests`: sin errores. `mypy ida`: sin errores en 198 ficheros. La verificación final está en §8.

## 3. Parte 2: puertas

Todas las órdenes con plazo lógico 40 y **0 latidos cortados** (comprobado en cada registro y en cada resumen). Como mucho 3 procesos. Datos en `F:\code\tmp\fase2_paso0c\d`, copiados en esta carpeta (`main/`, `rama/`, `n5/`). Órdenes: `ord_*.txt` con `lote.sh` y `traza.sh`.

### N1. Idéntico donde no se entra: CUMPLE

- `herramientas/equivalencia.py` en la rama: `31`, `32`, `31h` y `31h legado` **IDÉNTICO**; `minimo`, `archivos`, `crafter`, `ajedrez` y `snake` **OK**; **`EQUIVALENCIA: OK`** (`rama/equivalencia.txt`).
- MiniGrid, las 14 tareas que no entran, con y sin manual, semillas 31 y 32 (8 ficheros, 50 episodios por tarea y fichero): **IDÉNTICO** por tarea con `compara_identico.py` (todos los campos, por episodio incluidos, salvo tiempos y metadatos). La única tarea distinta en esos ficheros es Dynamic-Obstacles-8x8.
- Pruebas animales que no entran, semillas 31 y 32: **IDÉNTICO** en todas las condiciones de la cámara (extinción; extinción con elección, `ida` y `sin_r11`; apetito específico; olvido; instinto; legados) y en el instinto y los legados de MiniGrid.

### N2. Dynamic-Obstacles-8x8: NO CUMPLE (eficiencia)

Semillas 31 y 32, 200 episodios por semilla (400 pares).

**Eficiencia** (`traza_minigrid.py`, el trazador de 0b sin más cambio que elegir el árbol; `analiza_n2.py`; `rama/n2_eficiencia.json`). Aproximaciones a la meta con ruta mínima conocida:

| Eje | Versión | Aproximaciones (llegan) | Pasos: mediana de 0b · estadística · p75 | Ruta mínima, mediana | Con vaivenes | Vaivenes por aproximación: media · mediana · máximo |
|---|---|---|---|---|---|---|
| Fuera del eje | `main` | 250 (249) | 18 · 18 · 27 | 9 | 240 | 8,02 · 5 · 65 |
| Fuera del eje | rama | 250 (250) | **16** · 16 · 22 | 9 | 176 | 1,82 · 1 · 12 |
| En el eje | `main` | 124 (124) | 7 · 7 · 9 | 5 | 60 | 1,13 · 0 · 9 |
| En el eje | rama | 124 (124) | 7 · 7 · 11 | 5 | 36 | 0,56 · 0 · 8 |

- **Puerta: mediana ≤ 12. Rama: 16. NO CUMPLE.**
- La referencia de `main` con 400 episodios es 18, no 20: el 20 de 0b salió de 18 aproximaciones en 30 episodios.
- Exceso total sobre la ruta mínima, fuera del eje: 3460 pasos en `main`, 2345 en la rama (−32 %).
- Las causas de fin del trazador casan con `evaluar_minigrid.py`: `main`, 377 metas y 23 «otra»; rama, 378 y 22.

**Éxito y choques** (`evaluar_minigrid.py`; `pareada_desarrollo.py`, §7; `rama/n2_pareada.json`):

| Manual | Éxito `main` → rama | b · c | Diferencia [IC 95 % Newcombe] | Veredicto | Choques `main` → rama | Diferencia [IC 95 %] |
|---|---|---|---|---|---|---|
| Con (decide) | 94,2 % → 94,5 % | 1 · 0 | +0,25 pp [−0,80; +1,37] | NO INFERIOR | 5,8 % → 5,5 % | −0,25 pp [−1,37; +0,80]: **≤ +5, cumple** |
| Sin (información) | 94,2 % → 93,8 % | 1 · 3 | −0,50 pp [−1,92; +0,82] | NO INFERIOR | 5,8 % → 6,2 % | +0,50 pp [−0,82; +1,92] |

**Actuaciones de solo giro** (sonda, N3: 100 vidas por condición): con manual, 1254 → 914; sin manual, 1450 → 1318.

### N3. MiniGrid, control de humo

Medida con los mismos datos que N1, antes de conocer el resultado de N2 (desviación de orden, §7). 15 tareas, con y sin manual, semillas 31 y 32, 50 episodios por semilla (100 pares por tarea y condición; `rama/n3_pareada.json`):
- Las 14 tareas que no entran en el modo: idénticas (b = c = 0).
- Dynamic-Obstacles-8x8 con manual: 92 % → 92 %, b = c = 0, NO INFERIOR.
- Dynamic-Obstacles-8x8 sin manual: 92 % → 90 %, b = 0, c = 2, McNemar p = 0,50, −2,00 pp [−6,78; +2,18], **NO CONCLUYENTE** con 100 pares. En N2, con 400 pares, sale NO INFERIOR (−0,50 pp [−1,92; +0,82]).
- **Ninguna tarea INFERIOR.** Solo Dynamic-Obstacles-8x8 entra en el modo cambiante.

### N4. Crafter

No aplica: 0d muestra que Crafter no entra en el modo cambiante (0 Actuaciones de solo giro, locomoción directa), y el arreglo exige locomoción por giro. La equivalencia de N1 es de Crafter y sale idéntica.

## 4. Vaivenes antes y después (información)

En las aproximaciones de Dynamic-Obstacles (N2), las aproximaciones fuera del eje con vaivenes bajan de 240 a 176 de 250, y los vaivenes, de 1979 a 454.

En la vida entera (semilla 31, 50 episodios con manual; `vaivenes_por_motivo.py`, solo lectura), los vaivenes, por el par de motivos de los dos latidos:

| | `main` | rama |
|---|---|---|
| Vaivenes | 281 | 129 |
| Con el mismo motivo en los dos latidos | 168 | 98 |
| · curiosidad y curiosidad | 133 | 78 |
| · acercarse a la comida y acercarse a la comida | 22 | 17 |
| Con motivos distintos (cambia la estrategia ganadora) | 113 | 31 |

## 5. N5: no se juzga; datos como información

La extinción con elección de los dos mundos corrió en el lote de N1, antes de conocer el fallo de N2. No decide nada, porque el paso se para en N2; se informa porque el laboratorio de MiniGrid sí entra en el modo cambiante. `laboratorio.py resumen --prueba extincion --eleccion`, 60 vidas por agente (`n5/`):

| Mundo · agente | Adquisición `main` → rama | Extinción `main` → rama | Recuperación `main` → rama |
|---|---|---|---|
| MiniGrid · `ida` | aparece +0,5542 [0,4605; 0,6479] → aparece **+0,9167** [0,8427; 0,9906] | aparece +0,3708 → aparece +0,4000 | sin potencia → **aparece** |
| MiniGrid · `sin_r11` | no aparece −0,0417 → no aparece −0,0500 | no aparece +0,0333 → +0,0333 | no aparece → no aparece |
| Cámara · `ida` y `sin_r11` | idénticos (no entra en el modo) | idénticos | idénticos |

- En MiniGrid cambia un veredicto: la recuperación de `ida`, que en la fase 1 era solo información en ese mundo (`datos/evaluacion/fase1_paso0d/INFORME.md`, §3.1).
- Actuaciones de solo giro en la elección de MiniGrid (sonda): `ida`, 120 475 → 105 419; `sin_r11`, 111 759 → 111 424.
- No se ha diagnosticado por qué sube la adquisición. **No verificado:** que sea porque llega antes a la W en los ensayos en diagonal.

## 6. Por qué la persistencia no basta (sin implementar nada)

Lo que se ve en los datos:
1. **Los vaivenes que quedan son sobre todo de la curiosidad consigo misma:** 78 de 129 en la vida entera. La curiosidad va primero hacia la frontera de lo visto (`explorar.py:44-47`). Ese paso lo da `ir_a_la_frontera` (`ida/cuerpos/cuadricula/mapa.py:67-107`), una búsqueda en anchura sobre el mapa recordado, que **no pasa por `lugares(ctx)`**, y la persistencia no la alcanza. **Hipótesis no verificada latido a latido:** al girar se ven casillas nuevas y se mueven los obstáculos, la frontera más cercana cambia y el primer paso de la ruta cambia de lado.
2. **Cambios de estrategia entre latidos:** 31 vaivenes con motivos distintos. No son empates de una elección: los resuelve el Tribunal, y mantener el paso contra su decisión sería saltarse el arbitraje (no negociable 4).
3. **Exceso sin vaivenes:** en la rama, 74 aproximaciones fuera del eje sin ningún vaivén tienen una mediana de exceso de 4 pasos (en `main` eran 10, con mediana 1). Una cota gruesa, restando un paso por vaivén, da una mediana de 15 en la rama (12 en `main`). Quitar los vaivenes que quedan no bastaría para llegar a 12. **No atribuido:** qué parte son rodeos legítimos por los obstáculos móviles y qué parte es conducta.
4. **El umbral:** se fijó desde el 20 de 0b (30 episodios). Con 400 episodios, `main` da 18 y la ruta mínima tiene mediana 9.

**Opciones para decidir (el agente no ha implementado ninguna):**
- (a) Llevar la misma persistencia al paso hacia la frontera (`ir_a_la_frontera`): que, en el modo cambiante, se mantenga el destino de la frontera elegido mientras siga siendo frontera y alcanzable. Ataca el punto 1. Sigue sin tocar la prudencia.
- (b) Tratar la marca permanente (0c): si el mapa deja de cambiar, salir del modo de solo giro. No ayuda en Dynamic-Obstacles (el mapa cambia siempre), pero sí en el laboratorio.
- (c) Revisar la puerta: la cifra de `main` con 400 episodios es 18, y la cota del punto 3 sugiere que ≤ 12 no se alcanza solo quitando vaivenes. Lo decide el autor.
- (d) Aceptar la mejora parcial como resultado negativo de la puerta y archivar la rama.

## 7. Desviaciones

- **Orden de las puertas:** N3 y los datos de N5 se midieron en el mismo lote que N1, antes de N2, para no repetir ejecuciones. Ningún código cambió después de los datos. N5 no se juzga.
- **`resumen_minigrid.py pareada` rechaza las semillas de desarrollo** (guarda del protocolo: «la semilla 31 no es de validación»). No se tocó. `pareada_desarrollo.py` importa sus mismas funciones (`agrupar`, `emparejar`, `newcombe_pareadas`, `mcnemar_exacto`, `veredicto_pareado`, margen −5 pp) sin esa comprobación.
- **`.gitignore`:** la carpeta `datos/evaluacion/fase2_paso0c/` se añade a la lista blanca, como las de los pasos anteriores (commit del diseño).
- **La cita de línea en `test_t5b.py`** se actualizó (223 → 229). No cambia lo que el test comprueba.
- **La sonda** (`sonda_cambiante.py`) envuelve tres funciones para contar; comprobado que no cambia la vida (Dynamic-Obstacles, 31, 50 episodios, con y sin sonda: IDÉNTICO). Las ejecuciones de MiniGrid y del laboratorio de N1, N3 y N5 corrieron con la sonda, en los dos árboles.
- **N2 sin manual:** se midió como información (fijado así en el diseño).

## 8. Auditorías, commits y PR

**D20 (generalidad):** se toca la base en dos sitios.
- `ida/nucleo/mundo.py`: un método de la interfaz `Cuerpo`, que por defecto devuelve None.
- `ida/sistemas/piezas.py`: el orden de `lugares`.

Ninguno nombra un mundo ni una clase de mundo. La condición del modo la pone el cuerpo cuadrícula (`ida/cuerpos/`), con su locomoción y su mapa. `tests/test_pureza.py`, `test_mapa_componentes.py` y `test_trinquete_mundos.py`, en verde. Comprobado `git diff --stat 893589d -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3`: solo `ida/nucleo/mundo.py` y `ida/sistemas/piezas.py`.

**D18 (antes → después):** Componentes 0 → 0; estrategias 0 → 0; piezas propias de mundo 0 → 0. Nuevo: 1 parámetro de clase (`Cuadricula.PERSISTIR_PASO`, de ablación) y 1 método de interfaz con valor por defecto. Rasgo del arquetipo que lo modula: ninguno.

**Antes de escribir algo nuevo:** los bloques E y F de `mecanismos.py` no tienen persistencia de la elección (DISENO, 0b).

**Commits:**
- `2ac8f70`: diseño, sonda y `.gitignore`.
- `620a308`: el arreglo y su test.
- El commit de este informe y los datos.

**Verificación final antes del push:** `pytest` completo: **2306 pasados**, 0 fallos (300 s); `ruff check ida tests`: sin errores; `mypy ida`: sin errores en 198 ficheros.

**PR:** https://github.com/diegorodriguezreija/IdA/pull/new/conducta/navegacion-empate (rama subida; sin merge).

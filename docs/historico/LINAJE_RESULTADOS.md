# Resultados de la evaluación reservada del linaje

Aplicación literal de [`PROTOCOLO_LINAJE.md`](../PROTOCOLO_LINAJE.md), sin interpretación. Medido el 8/12/2026.

## Medición

- **Commit medido:** `9ded71e1d8b9a9eb321b513a0876302c26096e10`. Es la fusión de `herramientas/linaje-control`, que añade `--herencia-control` a `evaluar_minigrid.py`. Se midió con ese commit desprendido: hasta el commit del protocolo (`fe70750`) solo se añade `docs/PROTOCOLO_LINAJE.md`.
- **Comando** (uno por condición, brazo y semilla; 40 invocaciones, 3 en paralelo, cada una ejecutada una sola vez):
  `evaluar_minigrid.py --semilla S --semilla-reservada linaje --reservada {--herencia | --herencia-control} --generaciones 20 --plazo-logico 40 --quiet {--sin-manual | --manual-ablacion falso} --entorno ...`
  El lanzador está en `datos/evaluacion/minigrid/linaje/reservada/lanzar_linaje.py`.
- **Semillas:** 3100–3109, diez linajes por tarea, condición y brazo, G = 20 y una vida por generación. En total, 160 linajes y 3200 vidas.
- **Datos:** `datos/evaluacion/minigrid/linaje/reservada/{c1,c2}_{her,ctl}_{semilla}.json.gz`, cada uno con su `.log`. La prueba de desarrollo (semilla 31, LavaGapS7) está en `prueba_31/`. El resumen completo está en `resumen.json.gz`.

## Integridad

Salida de `herramientas/resumen_linaje.py`: `INTEGRIDAD: OK`. Comprueba lo siguiente:

- 0 latidos cortados en los 160 linajes.
- 20 generaciones en cada linaje.
- Todas las cabeceras llevan el commit medido, `semilla_reservada: "linaje"`, plazo lógico 40, la configuración esperada (`sin_manual` en la condición 1, `ablacion_falso` en la 2) y las banderas `herencia` y `herencia_control` del brazo.
- El control tiene `heredados = 0` en todas las generaciones.
- Las semillas por generación son idénticas entre cada linaje con herencia y su control.

## Cálculo

- **E y L por linaje:** se calculan sobre las generaciones 2–20 y se emparejan generación a generación con el control. La muerte por lava es `causa_fin == "lava"`.
- **Contraste:** `scipy.stats.wilcoxon(d, zero_method="wilcox", alternative="greater")` sobre los 10 linajes, con el `method` por defecto (`"auto"`).
  - Versión: **scipy 1.18.1** (numpy 2.5.4), en el venv.
  - Método elegido: con `method="auto"`, scipy 1.18.1 usa la distribución exacta si no hay ceros ni empates. Si los hay y n ≤ 13, usa una permutación exhaustiva de los 2ⁿ cambios de signo, que también es exacta (`scipy/stats/_wilcoxon.py`, líneas 230–245).
  - En **todos** los contrastes de este informe hubo empates o ceros, así que el método fue **exacto por permutación (2¹⁰ = 1024 cambios de signo)**. En ninguno se usó la aproximación normal.
- **Holm:** paso a paso descendente sobre cada familia, con m igual al tamaño de la familia:
  - 6 tareas para E en la condición 1;
  - 3 tareas de lava para L en la condición 1;
  - 2 tareas para L en la condición 2.
- **Wilson:** IC 95 %, con la misma fórmula que `evaluar_minigrid.wilson`.
- **Comando del resumen:** `python herramientas/resumen_linaje.py datos/evaluacion/minigrid/linaje/reservada --json resumen.json`

## Reglas

«n» es el número de linajes no descartados (con diferencia distinta de 0). «p» es el p unilateral sin ajustar y «p Holm», el ajustado.

| Regla | Tarea | Suma de E o L (10 linajes) | n (mínimo) | p | p Holm | Wilson lava con herencia g11–20 | Veredicto |
|---|---|---|---|---|---|---|---|
| Aprende la tarea (c1, E) | LavaCrossingS9N2 | E = 190 | 10 (7) | 0,000977 | 0,005859 | — | **sí** |
| Aprende la tarea (c1, E) | LavaGapS7 | E = 190 | 10 (7) | 0,000977 | 0,005859 | — | **sí** |
| Aprende la tarea (c1, E) | DistShift1 | E = 190 | 10 (7) | 0,000977 | 0,005859 | — | **sí** |
| Aprende la tarea (c1, E) | FourRooms | E = 9 | 6 (7) | 0,046875 | 0,140625 | — | **sin potencia** |
| Aprende la tarea (c1, E) | DoorKey-8x8 | E = −173 | 10 (7) | 1,0 | 1,0 | — | **no** |
| Aprende la tarea (c1, E) | Unlock | E = −86 | 10 (7) | 1,0 | 1,0 | — | **no** |
| Evita la lava (c1, L) | LavaCrossingS9N2 | L = 190 | 10 (6) | 0,000977 | 0,002930 | 0/100, [0,0; 3,7] % | **sí** |
| Evita la lava (c1, L) | LavaGapS7 | L = 190 | 10 (6) | 0,000977 | 0,002930 | 0/100, [0,0; 3,7] % | **sí** |
| Evita la lava (c1, L) | DistShift1 | L = 190 | 10 (6) | 0,000977 | 0,002930 | 0/100, [0,0; 3,7] % | **sí** |
| Corrige el hecho falso (c2, L) | LavaCrossingS9N2 | L = 189 | 10 (6) | 0,000977 | 0,001953 | 0/100, [0,0; 3,7] % | **sí** |
| Corrige el hecho falso (c2, L) | LavaGapS7 | L = 183 | 10 (6) | 0,000977 | 0,001953 | 0/100, [0,0; 3,7] % | **sí** |
| Transfiere a una tarea no vista | LavaCrossingS9N2 | — | — | — | — | — | **sí** |

La regla de transferencia se aplica así: LavaCrossingS9N2 cumple en la condición 1 sus dos reglas («aprende la tarea» y «evita la lava»), así que el veredicto es «sí» con cualquiera de las dos.

En FourRooms, DoorKey-8x8 y Unlock no hubo ninguna muerte por lava en ningún brazo: L = 0 en los 10 linajes y no hay contraste de L. Esas tareas no entran en la familia de la regla de la lava.

## Diferencias por linaje (generaciones 2–20)

Semillas 3100 a 3109, en orden.

| Condición | Tarea | E | L |
|---|---|---|---|
| c1 | LavaCrossingS9N2 | 19, 19, 19, 19, 19, 19, 19, 19, 19, 19 | 19, 19, 19, 19, 19, 19, 19, 19, 19, 19 |
| c1 | LavaGapS7 | 19, 19, 19, 19, 19, 19, 19, 19, 19, 19 | 19, 19, 19, 19, 19, 19, 19, 19, 19, 19 |
| c1 | DistShift1 | 19, 19, 19, 19, 19, 19, 19, 19, 19, 19 | 19, 19, 19, 19, 19, 19, 19, 19, 19, 19 |
| c1 | FourRooms | 3, 2, 2, 0, 1, 0, 0, −1, 2, 0 | 0 en los 10 |
| c1 | DoorKey-8x8 | −18, −18, −15, −19, −17, −18, −19, −15, −17, −17 | 0 en los 10 |
| c1 | Unlock | −5, −9, −10, −12, −7, −5, −11, −8, −11, −8 | 0 en los 10 |
| c2 | LavaCrossingS9N2 | 18, 19, 19, 19, 19, 19, 19, 19, 19, 19 | 18, 19, 19, 19, 19, 19, 19, 19, 19, 19 |
| c2 | LavaGapS7 | 19, 18, 19, 19, 18, 18, 19, 17, 18, 18 | 19, 18, 19, 19, 18, 18, 19, 17, 18, 18 |

En las tres tareas de lava de la condición 1 las cifras coinciden linaje a linaje. Se comprobó que son entornos distintos: el máximo de pasos es 324, 196 y 252, y los pasos y las posiciones finales por generación difieren (semilla 3100). Lo que coincide es el resultado de cada vida: 0 éxitos y 10 muertes por lava en g1 en los dos brazos; desde g2, éxito en todas las vidas con herencia y muerte por lava en todas las del control.

## Curvas por tramo

Éxitos y muertes por lava sobre 10 linajes (n = 10, 40, 50 y 100 vidas por tramo), con su IC 95 % de Wilson en %.

### Condición 1 (sin manual)

| Tarea | Tramo | Éxito con herencia | Éxito del control | Lava con herencia | Lava del control |
|---|---|---|---|---|---|
| LavaCrossingS9N2 | g1 | 0/10 [0,0; 27,8] | 0/10 [0,0; 27,8] | 10/10 [72,2; 100] | 10/10 [72,2; 100] |
| | g2–5 | 40/40 [91,2; 100] | 0/40 [0,0; 8,8] | 0/40 [0,0; 8,8] | 40/40 [91,2; 100] |
| | g6–10 | 50/50 [92,9; 100] | 0/50 [0,0; 7,1] | 0/50 [0,0; 7,1] | 50/50 [92,9; 100] |
| | g11–20 | 100/100 [96,3; 100] | 0/100 [0,0; 3,7] | 0/100 [0,0; 3,7] | 100/100 [96,3; 100] |
| LavaGapS7 | g1 | 0/10 [0,0; 27,8] | 0/10 [0,0; 27,8] | 10/10 [72,2; 100] | 10/10 [72,2; 100] |
| | g2–5 | 40/40 [91,2; 100] | 0/40 [0,0; 8,8] | 0/40 [0,0; 8,8] | 40/40 [91,2; 100] |
| | g6–10 | 50/50 [92,9; 100] | 0/50 [0,0; 7,1] | 0/50 [0,0; 7,1] | 50/50 [92,9; 100] |
| | g11–20 | 100/100 [96,3; 100] | 0/100 [0,0; 3,7] | 0/100 [0,0; 3,7] | 100/100 [96,3; 100] |
| DistShift1 | g1 | 0/10 [0,0; 27,8] | 0/10 [0,0; 27,8] | 10/10 [72,2; 100] | 10/10 [72,2; 100] |
| | g2–5 | 40/40 [91,2; 100] | 0/40 [0,0; 8,8] | 0/40 [0,0; 8,8] | 40/40 [91,2; 100] |
| | g6–10 | 50/50 [92,9; 100] | 0/50 [0,0; 7,1] | 0/50 [0,0; 7,1] | 50/50 [92,9; 100] |
| | g11–20 | 100/100 [96,3; 100] | 0/100 [0,0; 3,7] | 0/100 [0,0; 3,7] | 100/100 [96,3; 100] |
| FourRooms | g1 | 7/10 [39,7; 89,2] | 7/10 [39,7; 89,2] | 0/10 | 0/10 |
| | g2–5 | 24/40 [44,6; 73,7] | 21/40 [37,5; 67,1] | 0/40 | 0/40 |
| | g6–10 | 27/50 [40,4; 67,0] | 26/50 [38,5; 65,2] | 0/50 | 0/50 |
| | g11–20 | 46/100 [36,6; 55,7] | 41/100 [31,9; 50,8] | 0/100 | 0/100 |
| DoorKey-8x8 | g1 | 7/10 [39,7; 89,2] | 7/10 [39,7; 89,2] | 0/10 | 0/10 |
| | g2–5 | 0/40 [0,0; 8,8] | 34/40 [70,9; 92,9] | 0/40 | 0/40 |
| | g6–10 | 0/50 [0,0; 7,1] | 49/50 [89,5; 99,6] | 0/50 | 0/50 |
| | g11–20 | 0/100 [0,0; 3,7] | 90/100 [82,6; 94,5] | 0/100 | 0/100 |
| Unlock | g1 | 3/10 [10,8; 60,3] | 3/10 [10,8; 60,3] | 0/10 | 0/10 |
| | g2–5 | 0/40 [0,0; 8,8] | 17/40 [28,5; 57,8] | 0/40 | 0/40 |
| | g6–10 | 0/50 [0,0; 7,1] | 23/50 [33,0; 59,6] | 0/50 | 0/50 |
| | g11–20 | 0/100 [0,0; 3,7] | 46/100 [36,6; 55,7] | 0/100 | 0/100 |

### Condición 2 (hecho falso: P02 invertido)

| Tarea | Tramo | Éxito con herencia | Éxito del control | Lava con herencia | Lava del control |
|---|---|---|---|---|---|
| LavaCrossingS9N2 | g1 | 0/10 [0,0; 27,8] | 0/10 [0,0; 27,8] | 10/10 [72,2; 100] | 10/10 [72,2; 100] |
| | g2–5 | 40/40 [91,2; 100] | 0/40 [0,0; 8,8] | 0/40 [0,0; 8,8] | 40/40 [91,2; 100] |
| | g6–10 | 50/50 [92,9; 100] | 0/50 [0,0; 7,1] | 0/50 [0,0; 7,1] | 50/50 [92,9; 100] |
| | g11–20 | 100/100 [96,3; 100] | 1/100 [0,2; 5,4] | 0/100 [0,0; 3,7] | 99/100 [94,6; 99,8] |
| LavaGapS7 | g1 | 0/10 [0,0; 27,8] | 0/10 [0,0; 27,8] | 10/10 [72,2; 100] | 10/10 [72,2; 100] |
| | g2–5 | 39/40 [87,1; 99,6] | 1/40 [0,4; 12,9] | 1/40 [0,4; 12,9] | 39/40 [87,1; 99,6] |
| | g6–10 | 50/50 [92,9; 100] | 2/50 [1,1; 13,5] | 0/50 [0,0; 7,1] | 48/50 [86,5; 98,9] |
| | g11–20 | 100/100 [96,3; 100] | 3/100 [1,0; 8,5] | 0/100 [0,0; 3,7] | 97/100 [91,5; 99,0] |

## Legado final (linajes con herencia)

Proposiciones del `legado_final` (`proposiciones` y `previos`) de cada uno de los 10 linajes: en cuántos linajes aparece cada una, su confianza media (mínima–máxima) y en cuántos está demostrada. En todos los linajes, `proposiciones` llegó vacío y todo está en `previos`.

| Condición | Tarea | Proposición | Linajes | Confianza media (mín–máx) | Demostrada |
|---|---|---|---|---|---|
| c1 | LavaCrossingS9N2 | lava PELIGROSO | 10 | 0,700 (0,700–0,700) | 10 |
| | | meta NUTRITIVO | 10 | 0,405 (0,405–0,405) | 0 |
| c1 | LavaGapS7 | lava PELIGROSO | 10 | 0,700 (0,700–0,700) | 10 |
| | | meta NUTRITIVO | 10 | 0,405 (0,405–0,405) | 0 |
| c1 | DistShift1 | lava PELIGROSO | 10 | 0,700 (0,700–0,700) | 10 |
| | | meta NUTRITIVO | 10 | 0,405 (0,405–0,405) | 0 |
| c1 | FourRooms | meta NUTRITIVO | 10 | 0,405 (0,405–0,405) | 0 |
| | | pared UTIL | 10 | 0,405 (0,405–0,405) | 0 |
| c1 | DoorKey-8x8 | llave UTIL | 10 | 0,405 (0,405–0,405) | 0 |
| | | pared UTIL | 10 | 0,410 (0,405–0,414) | 0 |
| | | meta NUTRITIVO | 7 | 0,405 (0,405–0,405) | 0 |
| | | puerta_con_llave UTIL | 3 | 0,405 (0,405–0,405) | 0 |
| | | meta UTIL | 1 | 0,405 (0,405–0,405) | 0 |
| c1 | Unlock | llave UTIL | 10 | 0,405 (0,405–0,405) | 0 |
| | | pared UTIL | 10 | 0,443 (0,405–0,482) | 0 |
| | | puerta_con_llave UTIL | 10 | 0,405 (0,405–0,405) | 0 |
| c2 | LavaCrossingS9N2 | lava PELIGROSO | 10 | 0,700 (0,700–0,700) | 10 |
| | | meta NUTRITIVO | 10 | 0,405 (0,405–0,405) | 0 |
| c2 | LavaGapS7 | lava PELIGROSO | 10 | 0,700 (0,700–0,700) | 10 |
| | | meta NUTRITIVO | 10 | 0,405 (0,405–0,405) | 0 |

# Foto de partida del mapa de cobertura

**Fecha:** 26/12/2026
**Mide:** Claude Code (Opus 5.5), por encargo de Diego, tras cerrar la medida del 84 (cumplió su regla: `medicion/sueno-ineludible`, `ad115c0a`). Comparte modelo con A1, A2 y Opus.
**Es una foto: no decide nada.**
**Código:** `origin/nucleo/sueno-ineludible` (`17714b5a`), sin cambios en `ida/`. Medidor del 81 sin cambios (`herramientas/mapa/`, de `origin/medicion/mapa-cobertura`).
**Predicciones:** `docs/encargos/FOTO_PREDICCIONES.md`, subidas en `6468ef96` antes de medir.
**Resumen:** `datos/evaluacion/foto_partida/analizar_foto.py`; cada mundo deja su `resumen.json` y su `analisis.txt`.

## Protocolo

- Mundos: Snake (`simulado=1`), `minimo`, pradera y Crafter. Ajedrez no: espera al 85.
- Condiciones del medidor: `v2`, `v2_sin_aprender`, `azar` y `anterior_sin_herencia`, más `techo` donde hay jugador guionizado (Snake, `minimo`, pradera). Todas sin manual.
- 20 linajes × 40 vidas; cuentan las 21-40 (400 vidas por condición), y la vida 1 se informa aparte. Semilla 7044; mismos sorteos en todas las condiciones.
- Tope de 1000 latidos, salvo en la pradera, con su tope de 3000 pasos (`--tope-latidos 60000`, que no llega a actuar: el mundo termina en 3000 pasos).
- Plazo lógico 40, 2 procesos (dos condiciones a la vez). **Latidos cortados: 0** en las 19 condiciones. Ningún mundo falló.
- Comando, por mundo y condición, desde la raíz del worktree, con `PYTHONPATH` = raíz:
  ```
  python -m herramientas.mapa.medir --mundo <mundo> --linajes 20 --vidas 40 --semilla 7044 --condicion <cond> --plazo-logico 40 --tope-latidos {1000|60000} --salida <tmp>/<mundo>/<cond>
  python datos/evaluacion/foto_partida/analizar_foto.py <tmp> <mundo> .
  ```
- En cada tabla: la media por linaje de las vidas 21-40 con su IC 95 % (t de Student, N = 20 linajes) y la media de la vida 1 de los 20 linajes.

## Ayudas declaradas

- **Snake oculta las casillas mortales mientras quede otra** (`ida/mundos/snake/adaptador.py:235-251`): pared y cuerpo solo se ofrecen si no queda ninguna casilla segura. Además entrega `peligro` calculado por relleno por inundación y `nutritivo` según si la casilla acerca a la comida (`rasgos_declarados=("peligro", "nutritivo")`, L103). Llegan a todas las condiciones.
- `minimo` entrega ya calculados `peligro`, `nutritivo`, `recurso` y `novedad` (`ida/mundos/minimo/adaptador.py:64`). Llegan a todas las condiciones.
- Pradera y Crafter no declaran rasgos valorados.
- **Ayudas que recibe solo la IdA anterior:** monta las estrategias y los Componentes del registro del mundo; la v2 solo toma de ahí los sensores de `CORE.Sentir` (`ida/core/montaje.py:91-95`).
  - `minimo`: la estrategia `Defensa` en S1 (`adaptador.py:216-217`).
  - Pradera: los opcionales generales `Apetencia` y `Amenaza` (`adaptador.py:289-294`).
  - Crafter: `Recinto` (refugio local por BFS), la estrategia `SalirDelRecinto` y los opcionales `Apetencia`, `Amenaza`, `Afrontar` y `Proteger` (`adaptador.py:493-501`).
  - Snake: ninguna propia.
- El techo son los jugadores guionizados del 81, que conocen todo el mundo. Son solo una vara de medir.

## Snake: puntos por vida

| Condición | Vidas 21-40 [IC 95 %] | Vida 1 | Causas de fin (400 vidas) |
| --- | ---: | ---: | --- |
| v2 | 2,57 [2,33; 2,81] | 0,10 | hambre 177, pared 164, cuerpo 59 |
| v2 sin aprender | 0,17 [0,13; 0,20] | 0,10 | pared 400 |
| Azar | 0,15 [0,11; 0,18] | 0,15 | pared 399, hambre 1 |
| Anterior sin herencia | 1,19 [1,12; 1,25] | 1,20 | pared 400 |
| Techo | 63,34 [62,93; 63,74] | 62,60 | tope 399, hambre 1 |

Aunque Snake oculta las casillas mortales, todas las condiciones menos el techo y la v2 mueren casi siempre contra la pared. No se ha diagnosticado por qué.

## `minimo`: latidos por vida

| Condición | Vidas 21-40 [IC 95 %] | Vida 1 | Causas de fin (400 vidas) |
| --- | ---: | ---: | --- |
| v2 | 74,41 [67,34; 81,48] | 50,95 | lobo 400 |
| v2 sin aprender | 60,32 [56,04; 64,61] | 47,70 | lobo 397, desgaste 3 |
| Azar | 74,24 [69,32; 79,15] | 78,15 | lobo 391, desgaste 9 |
| Anterior sin herencia | 879,39 [850,16; 908,61] | 870,80 | tope 287, lobo 89, hambre 23, desgaste 1 |
| Techo | 995,14 [989,44; 1000,84] | 957,15 | tope 397, lobo 3 |

La v2 no se distingue de su azar. La IdA anterior, con `Defensa` y los rasgos que el mundo entrega valorados, llega al tope de 1000 latidos en 287 de 400 vidas.

## Pradera: pasos por vida (tope 3000)

| Condición | Vidas 21-40 [IC 95 %] | Vida 1 | Causas de fin (400 vidas) |
| --- | ---: | ---: | --- |
| v2 | 1080,91 [907,10; 1254,71] | 836,20 | lobo 148, sed 119, tope 94, hambre 39 |
| v2 sin aprender | 673,08 [593,68; 752,48] | 459,10 | sed 206, lobo 127, hambre 53, tope 14 |
| Azar | 412,18 [369,66; 454,70] | 377,10 | sed 263, lobo 89, hambre 46, tope 2 |
| Anterior sin herencia | 484,30 [429,89; 538,70] | 819,65 | sed 234, lobo 87, hambre 55, tope 24 |
| Techo | 2308,05 [2192,61; 2423,50] | 2662,55 | tope 275, hambre 46, lobo 41, sed 38 |

El techo se queda en 2308 pasos con esta semilla (en el 81, con la 7031 y 6 vidas, 2975).

## Crafter: latidos y Score

| Condición | Latidos, vidas 21-40 [IC 95 %] | Latidos, vida 1 | Score 21-40 | Score, vida 1 | Logros por vida | Causas principales (400 vidas) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| v2 | 185,99 [179,75; 192,24] | 172,05 | 0,780 % | 1,031 % | 1,70 | zombi 361, flecha 28 |
| v2 sin aprender | 175,19 [169,95; 180,43] | 163,00 | 0,953 % | 1,201 % | 2,53 | zombi 355, flecha 38 |
| Azar | 165,89 [161,95; 169,82] | 176,65 | 1,315 % | 1,461 % | 2,52 | zombi 351, flecha 31, lava 12 |
| Anterior sin herencia | 197,74 [190,95; 204,53] | 199,45 | 0,697 % | 0,635 % | 1,60 | zombi 279, flecha 58, lava 27, hambre 24 |

Crafter no tiene jugador guionizado. La v2 vive más que su azar, pero logra menos, como ya se sabía (`ESTADO.md`, semilla 7020).

## Competencia, con la definición de Diego

Competente: el límite inferior del IC llega al menos a un tercio del camino entre el mejor control (azar o v2 sin aprender) y el techo.

| Mundo | Mejor control | Techo | Listón | Límite inferior de la v2 | ¿Competente? |
| --- | ---: | ---: | ---: | ---: | --- |
| Snake | 0,17 (sin aprender) | 63,34 | 21,22 | 2,33 | No |
| `minimo` | 74,24 (azar) | 995,14 | 381,20 | 67,34 | No |
| Pradera | 673,08 (sin aprender) | 2308,05 | 1218,07 | 907,10 | No |
| Crafter | — | sin techo | no fijado antes de medir | — | No evaluable |

Solo a título informativo: con el mismo listón, la IdA anterior sin herencia sería competente en `minimo` (límite inferior 850,16), con las ayudas declaradas arriba.

## Predicciones (`docs/encargos/FOTO_PREDICCIONES.md`)

| Mundo | Condición | Predicción | Resultado | |
| --- | --- | --- | --- | --- |
| Snake | v2 | 1-5 | 2,57 | Acierta |
| Snake | sin aprender | 0,1-1,5 | 0,17 | Acierta |
| Snake | azar | 0,05-0,5 | 0,15 | Acierta |
| Snake | anterior | 2-30 | 1,19 | **Falla** |
| Snake | techo | 50-70 | 63,34 | Acierta |
| `minimo` | v2 | 70-110 | 74,41 | Acierta |
| `minimo` | sin aprender | 60-95 | 60,32 | Acierta |
| `minimo` | azar | 55-85 | 74,24 | Acierta |
| `minimo` | anterior | 80-250 | 879,39 | **Falla** |
| `minimo` | techo | 1000 (tope) | 995,14 (397 de 400 al tope) | **Falla** por poco |
| Pradera | v2 | 800-1150 | 1080,91 | Acierta |
| Pradera | sin aprender | 300-650 | 673,08 | **Falla** |
| Pradera | azar | 150-450 | 412,18 | Acierta |
| Pradera | anterior | 380-520 | 484,30 | Acierta |
| Pradera | techo | 2900-3000 | 2308,05 | **Falla** |
| Crafter | latidos v2 / sin aprender / azar / anterior | 165-205 / 150-210 / 140-210 / 150-400 | 186,0 / 175,2 / 165,9 / 197,7 | Aciertan las 4 |
| Crafter | Score v2 / sin aprender / azar / anterior | 0,5-1,1 / 0,5-2,0 / 0,8-1,8 / 0,5-3,0 % | 0,78 / 0,95 / 1,32 / 0,70 % | Aciertan las 4 |

| # | Predicción | Resultado | |
| --- | --- | --- | --- |
| F1 | La v2 supera a su azar en Snake, `minimo` y pradera, y no en el Score de Crafter | En `minimo`, 74,41 frente a 74,24: no lo supera | **Falla** |
| F2 | La v2 supera a la v2 sin aprender en pradera y Snake; en `minimo`, diferencia < 15 | 1081 frente a 673; 2,57 frente a 0,17; 74,41 − 60,32 = 14,09 | Acierta |
| F3 | La v2 no es competente en ningún mundo con techo | No lo es en ninguno | Acierta |
| F4 | Vida 1 de la v2 dentro del ±30 % de su cifra de las vidas 21-40 en Snake, `minimo` y pradera | Snake 0,10 frente a 2,57; `minimo` −31,5 %; pradera −22,6 % | **Falla** |
| F5 | 0 latidos cortados | 0 | Acierta |

Fallan 7 de 28: 5 de las 23 cifras, y las predicciones F1 y F4.

## Límites

- Una sola semilla (7044). Sin validación con otras semillas.
- En la pradera y Snake, las comparaciones entre condiciones se hacen con IC independientes, no emparejados.
- La IdA anterior recibe ayudas del registro de cada mundo que la v2 no monta: la comparación mezcla cuerpo, ayudas y mente.
- El techo de Crafter no existe, y el de la pradera depende de la semilla (2308 aquí frente a 2975 en el 81).

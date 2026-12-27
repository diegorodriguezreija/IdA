# Linajes largos · Informe: ¿el linaje sigue mejorando o se estanca?

**Respuesta corta:** en KeyCorridorS4R3 el linaje sigue mejorando claramente después de la vida 50: el éxito pasa de 21,5 % (vidas 31-50) a 63,6 % (vidas 101-150), con 18 de 20 linajes que suben. En Snake se estanca (20 de 20 linajes). En la pradera, la media sube +164 pasos, pero el IC [−7; +335] incluye el 0 y solo 2 linajes suben. En Crafter se estanca: +4,0 latidos [−8,2; +16,1] y los mismos logros por vida (1,667 en las dos ventanas), con 10 de 12 linajes estancados.

**Fecha:** 27/12/2026 (noche del 26 al 27).
**Quién:** Claude Code (Opus 5.5), por encargo de Diego. Comparte modelo con A1, A2 y Opus.
**Rama:** `medicion/linajes-largos`.
**Predicciones:** `docs/encargos/LARGOS_PREDICCIONES.md` (`8aadfb8b`), subidas antes de medir.

## Protocolo

- **Código:** `origin/nucleo/sueno-ineludible` tal como está (`5b5897d6`), sin tocar `ida/`.
- **Medidor:** el del 81 (`herramientas/mapa/`), con una sola adición: cada 10 vidas guarda el tamaño de lo heredado, que es el número de pesos de `valor_actos`, el mayor peso en valor absoluto y la suma de los recuentos de novedad.
- **KeyCorridorS4R3:** por el camino del arnés (`crear_mundo` con `contrato=2` y sin manual), con `datos/evaluacion/linajes_largos/medir_minigrid_largo.py`.
- **Condiciones:** `v2` y `v2_sin_aprender`, las dos con herencia. Mismos sorteos.
- **Sorteos y plazo:** semilla 7063, plazo lógico 40. **0 latidos cortados en todas las vidas de todos los mundos.**
- **Ejecución:** dos procesos a la vez (las dos condiciones de un mundo).
- **Análisis:** `analizar_largos.py`, fijado antes de medir.
  - Diferencia «50 últimas − vidas 31-50», emparejada por linaje, con IC 95 % t.
  - Cada linaje **sube** si el IC normal de su diferencia queda por encima de 0, **empeora** si queda por debajo y, si no, **se estanca**.
- **Datos:** cada mundo en `datos/evaluacion/linajes_largos/<mundo>/`, con su `resumen.txt` (texto y JSON).

| Mundo | Linajes × vidas | Tope | Inicio | Fin |
| --- | --- | --- | --- | --- |
| Snake (simulado) | 20 × 200 | 1000 latidos | 01:43 | 01:55 |
| Pradera | 20 × 150 | 3000 pasos | 01:55 | 03:45 |
| KeyCorridorS4R3 | 20 × 150 | el de la tarea: 480 pasos; en la v2, 1793 de 3000 vidas acaban por tiempo | 03:45 | 04:03 |
| Crafter | 12 × 120 | 1000 latidos | 04:03 | 04:58 |

Todos empezaron antes de las 8:30.

## Resultado por mundo: vidas 31-50 frente a las 50 últimas

| Mundo | Condición | Vidas 31-50 | 50 últimas | Diferencia [IC 95 %] | Suben / se estancan / empeoran |
| --- | --- | ---: | ---: | --- | --- |
| Snake (puntos) | v2 | 2,15 | 2,28 | +0,13 [−0,10; +0,35] | 0 / 20 / 0 |
| | sin aprender | 0,18 | 0,14 | −0,05 [−0,10; +0,00] | 0 / 19 / 1 |
| Pradera (pasos) | v2 | 1057,0 | 1220,9 | +163,9 [−7,4; +335,1] | 2 / 17 / 1 |
| | sin aprender | 628,6 | 640,0 | +11,4 [−61,7; +84,5] | 0 / 20 / 0 |
| KeyCorridorS4R3 (éxito, %) | v2 | 21,5 | 63,6 | **+42,1 [+36,5; +47,7]** | **18** / 2 / 0 |
| | sin aprender | 6,8 | 6,4 | −0,4 [−3,4; +2,7] | 2 / 18 / 0 |
| Crafter (latidos) | v2 | 184,9 | 188,9 | +4,0 [−8,2; +16,1] | 2 / 10 / 0 |
| | sin aprender | 167,4 | 174,6 | +7,2 [+4,0; +10,5] | 0 / 12 / 0 |
| Crafter (logros por vida) | v2 | 1,667 | 1,667 | +0,000 [−0,165; +0,165] | 1 / 10 / 1 |
| | sin aprender | 2,467 | 2,540 | +0,073 [−0,041; +0,187] | 0 / 12 / 0 |

**Cómo leer la columna «sin aprender».** Las vidas de un linaje se juegan en mapas distintos (los sorteos dependen del número de vida), así que las dos ventanas no tienen la misma dificultad. En Crafter, sin aprender (0 pesos) también sube +7,2 latidos con IC por encima de 0 (12 linajes), sin aprender nada. La subida de la v2 (+4,0) no la supera. En KeyCorridorS4R3, en cambio, sin aprender no se mueve (−0,4) y la v2 sube +42.

## Media cada 10 vidas (condición v2; entre corchetes, el IC 95 %)

**Snake (puntos):** 1,85 · 2,40 · 2,58 · 2,08 · 2,22 · 2,10 · 2,39 · 2,27 · 2,08 · 2,27 · 2,37 · 2,25 · 2,25 · 1,87 · 1,96 · 2,48 · 2,27 · 2,24 · 2,45 · 1,96.
- Sube en las 30 primeras vidas y desde ahí oscila entre 1,87 y 2,48.
- Sin aprender, entre 0,10 y 0,23.

**Pradera (pasos):** 1098 · 1209 · 1163 · 974 · 1140 · 1153 · 1131 · 1119 · 1136 · 1149 · 1205 · 1134 · 1107 · 1334 [1138; 1530] · 1324 [1131; 1517].
- Entre 974 y 1205 hasta la vida 130. Los dos últimos bloques suben a unos 1330.
- Con 150 vidas no se puede decir si es el comienzo de una mejora o una fluctuación.
- Sin aprender, entre 547 y 671.

**KeyCorridorS4R3 (éxito, %):** 9,0 · 10,5 · 15,0 · 21,0 · 22,0 · 33,5 · 33,5 · 41,0 · 42,5 · 57,5 · 56,0 · 58,5 · 68,5 · 63,5 · 71,5 [65,6; 77,4].
- Sube casi sin parar en todo el linaje y en la vida 150 aún no se ve el techo.
- Sin aprender, entre 4,5 y 10,0.

**Crafter (latidos):** 171,9 · 181,3 · 188,8 · 184,7 · 185,0 · 185,8 · 185,2 · 189,5 · 184,5 · 190,6 · 190,3 · 189,4 [179,5; 199,3].
- Logros por vida: 2,18 · 1,78 · 1,78 · 1,62 · 1,72 · 1,68 · 1,62 · 1,74 · 1,77 · 1,57 · 1,59 · 1,66.
- Los latidos suben en las 30 primeras vidas y después se quedan entre 184 y 191.
- Los logros bajan en las 10 primeras vidas y después se quedan entre 1,57 y 1,77.
- Sin aprender: entre 165,5 y 181,3 latidos, y entre 2,34 y 2,69 logros por vida. En todos los bloques consigue más logros que la v2.

## Tamaño de lo heredado (v2; media de los linajes, al acabar las vidas 10, 50, 100 y la última)

| Mundo | Número de pesos | Mayor peso en valor absoluto | Suma de recuentos de novedad |
| --- | --- | --- | --- |
| Snake | 33 · 42 · 44 · 47 | 0,116 · 0,156 · 0,212 · 0,272 | 1932 · 11741 · 24764 · 52105 |
| Pradera | 140 · 156 · 170 · 179 | 0,291 · 0,353 · 0,387 · 0,402 | 8155 · 41498 · 83878 · 129422 |
| KeyCorridorS4R3 | 171 · 193 · 194 · 195 | 0,029 · 0,092 · 0,202 · 0,275 | 2674 · 13225 · 24792 · 33731 |
| Crafter (vidas 10, 50, 100, 120) | 915 · 1157 · 1207 · 1222 | 0,026 · 0,043 · 0,061 · 0,070 | 1525 · 8599 · 17690 · 21349 |

- **Sin aprender:** 0 pesos y 0 recuentos en todos los mundos.
- **Suma de recuentos de novedad:**
  - En Snake y en la pradera crece casi en línea recta, unos 2600 y unos 8600 por cada 10 vidas.
  - En KeyCorridorS4R3 crece cada vez más despacio: de 2700 a 1700 por cada 10 vidas, a medida que tiene éxito antes y las vidas se acortan.
- **Mayor peso:** nunca pasa de 0,41, lejos del tope de 2,0; en Crafter se queda en 0,07.
- **KeyCorridorS4R3:** el número de pesos se estabiliza hacia la vida 70, pero los pesos siguen creciendo. Su mejora coincide con el crecimiento del mayor peso, de 0,03 a 0,28. Esto no prueba que una cosa cause la otra.

## Predicciones

| # | Predicción | Resultado | |
| --- | --- | --- | --- |
| L1 | Snake v2, diferencia entre 0 y +2 | +0,13 | Acierta |
| L2 | Snake v2, linajes 3-10 / 8-16 / 0-4 | 0 / 20 / 0 | **Falla** (ninguno sube) |
| L3 | Snake sin aprender, ±0,1 y ninguno sube | −0,05; ninguno sube | Acierta |
| L4 | Pradera v2, vidas 31-50, 950-1200 | 1057 | Acierta |
| L5 | Pradera v2, diferencia −150..+200, IC incluye el 0 | +164 [−7; +335] | Acierta |
| L6 | Pradera v2, 12 o más se estancan | 17 | Acierta |
| L7 | Pradera sin aprender, ±80 | +11 | Acierta |
| L8 | KeyCorridorS4R3 v2, vidas 31-50, 10-40 % | 21,5 % | Acierta |
| L9 | KeyCorridorS4R3 v2, diferencia −15..+10, IC incluye el 0 | +42,1 [+36,5; +47,7] | **Falla** |
| L10 | KeyCorridorS4R3 sin aprender, ±8 | −0,4 | Acierta |
| L11 | Crafter v2, latidos, −10..+15 | +4,0 [−8,2; +16,1] | Acierta |
| L12 | Crafter v2, logros por vida, −0,4..+0,1 | +0,000 | Acierta |
| L13 | Suma de recuentos de novedad, casi en línea recta | En línea recta en Snake, la pradera y Crafter (unos 1800 cada 10 vidas); en KeyCorridorS4R3 se frena | Acierta en parte |
| L14 | Número de pesos: deprisa al principio, luego se frena | Se frena en KeyCorridorS4R3, Crafter y Snake; en la pradera sigue creciendo unos 2-4 cada 10 vidas | Acierta en parte |
| L15 | Mayor peso al tope (2,0) antes de la vida 50 en al menos dos mundos | Como mucho 0,40, en la pradera | **Falla** |
| L16 | Sin aprender, 0 | 0 | Acierta |
| L17 | Ningún mundo mejora de forma demostrable después de la vida 50 | KeyCorridorS4R3 mejora +42 puntos | **Falla** |

Fallan 4 de 17 (L2, L9, L15 y L17), aciertan en parte 2 (L13 y L14) y aciertan las otras 11.

## Límites

- Una sola semilla (7063), sin validación.
- La clasificación de cada linaje usa un IC normal sobre sus vidas, como se fijó antes de medir. En KeyCorridorS4R3 la métrica es binaria y en la pradera hay un tope de 3000 pasos.
- No se comparó con un linaje sin herencia. «Mejora» se refiere al mismo linaje a lo largo de las vidas, comparado con la condición sin aprender.
- El encargo no pide explicar por qué KeyCorridorS4R3 sigue mejorando y los otros no; no se ha diagnosticado.

# Encargo 84 · Informe de la medida: el cuerpo agotado se duerme

**Fecha:** 26/12/2026
**Mide:** Claude Code (Opus 5.5), en sustitución de Neon. Comparte modelo con A1, A2 y Opus: que coincida con ellos no es una confirmación independiente.
**Código medido:** `origin/nucleo/sueno-ineludible` en `17714b5a`. La rama de medida, `medicion/sueno-ineludible`, no cambia nada en `ida/` (`git diff 17714b5a -- ida` vacío).
**Predicciones:** `docs/encargos/84_PREDICCIONES.md`, subidas en `905007f6` antes de medir.
**Guiones:** `datos/evaluacion/sueno_84/medir_84_pradera.py` (derivado de `sueno_82/medir_82.py`), `herramientas/mapa/medir.py` (traído de `origin/medicion/mapa-cobertura`, con la condición `v2_sin_ineludible`, la huella del mapa y los contadores de sueño añadidos en esta rama) y `datos/evaluacion/sueno_84/analizar_mapa_84.py`.

## Veredicto

**Se queda.** Se aplica la regla del encargo tal como está escrita:

| Condición de la regla | Resultado | ¿Cumple? |
| --- | --- | --- |
| Pradera: con − sin, positiva, con el IC 95 % por encima de 0 | +338,4 [+197,3; +479,5] pasos | Sí |
| `minimo`: los latidos no empeoran más de un 10 % | +0,00 (vidas idénticas) | Sí |
| Crafter: los latidos no empeoran más de un 10 % | +5,6 [−0,3; +11,4] (+3,1 %) | Sí |

## Protocolo

- Condiciones: **con reflejo** (`nucleo="v2"`, `nucleo_sin=()`) y **sin reflejo** (`nucleo_sin=("ineludible",)`). En la pradera, también la **IdA anterior sin herencia** (`nucleo="actual"`, cada vida sin legado).
- Mismos sorteos en todas las condiciones: `Azar(7039).derivar(10000 * linaje + vida)`. Sin manual, plazo lógico 40, 2 procesos como mucho.
- `contrato=2`: ni la pradera ni `minimo` ni Crafter tienen esa opción (solo la tienen MiniGrid y MiniHack). No se aplica.
- Tamaños: pradera 40 × 50 (cuentan 31-50), tope de 3000 pasos (60 000 latidos); `minimo` 20 × 60 (cuentan 41-60); Crafter 16 × 40 (cuentan 21-40). En `minimo` y Crafter, tope de 1000 latidos por vida, el defecto del medidor del 81 (el encargo no fija otro).
- **Mismos mapas:** comprobado antes de medir con 1 linaje × 2 vidas, y después en todas las vidas medidas. La huella del mundo recién reiniciado coincide vida a vida entre condiciones en los tres mundos.
- **Latidos cortados: 0** en todas las vidas de las 7 condiciones.
- Comandos (desde la raíz del worktree, `PYTHONPATH` = raíz y Python del `.venv` de la copia principal):
  ```
  python datos/evaluacion/sueno_84/medir_84_pradera.py --trabajador {con_reflejo|sin_reflejo|anterior_sh} . <tmp>/pradera/<cond>.json
  python datos/evaluacion/sueno_84/medir_84_pradera.py --analizar <tmp>/pradera .
  python -m herramientas.mapa.medir --mundo {crafter|minimo} --linajes {16|20} --vidas {40|60} --semilla 7039 --condicion {v2|v2_sin_ineludible} --plazo-logico 40 --tope-latidos 1000 --salida <tmp>/<mundo>_<con|sin>
  python datos/evaluacion/sueno_84/analizar_mapa_84.py <mundo> <tmp>/<mundo>_con <tmp>/<mundo>_sin <ini> <fin> .
  ```
- Tiempos: pradera 2141 s (con reflejo), 1372 s (sin reflejo), 1180 s (anterior); Crafter unos 1470 s por condición; `minimo` unos 60 s por condición.

## Pradera (40 linajes × 50 vidas, vidas 31-50: 800 vidas por condición)

| | Con reflejo | Sin reflejo | IdA anterior sin herencia |
| --- | ---: | ---: | ---: |
| Pasos medios [IC 95 %] | **1050,1** [959,7; 1140,4] | 711,6 [574,7; 848,6] | 442,2 [398,6; 485,9] |
| Primera vida (40 vidas) | 789,0 [490,8; 1087,2] | 715,2 [458,6; 971,8] | 573,1 [328,0; 818,3] |
| Vidas al tope (3000 pasos) | 183 | 100 | 37 |
| Linajes por debajo de 400 | 0 / 40 | 18 / 40 | 17 / 40 |
| Muertes por agotamiento | 0 | 149 | 0 |
| Muertes por lobo | 295 | 250 | 153 |
| Muertes por sed | 274 | 260 | 490 |
| Muertes por hambre | 48 | 41 | 120 |
| Tiempo durmiendo, según el mundo / según el Core | 22,46 % / 22,44 % | 19,21 % / 19,19 % | 21,13 % / 12,33 % |
| Mordiscos recibidos con el cuerpo dormido | 137 | 78 | 23 |
| Muertes por lobo con el cuerpo dormido | 81 | 44 | 15 |
| Veces que el Core pide el sueño ineludible / veces que se le obedece | 12 / 12 | 13 357 / 0 | 0 / 0 |

Diferencias emparejadas por linaje (IC 95 % t de Student, N = 40):

| Comparación | Vidas 31-50 | Primera vida |
| --- | --- | --- |
| Con reflejo − sin reflejo | **+338,4 [+197,3; +479,5]** | +73,8 [−26,7; +174,2] |
| Con reflejo − IdA anterior sin herencia | **+607,8 [+509,1; +706,5]** | +215,8 [−180,3; +612,0] |
| Sin reflejo − IdA anterior sin herencia | +269,4 [+128,5; +410,4] | +142,1 [−217,1; +501,2] |

Observaciones:

- Con el reflejo desaparecen las muertes por agotamiento (149 → 0) y los linajes por debajo de 400 (18 → 0). El Core apenas tiene que pedir el sueño ineludible (12 veces en 800 vidas, frente a 13 357 cuando no se le obedece): el linaje acaba durmiendo antes de llegar al límite.
- **Coste del reflejo:** obliga a dormirse también con un lobo cerca. Los mordiscos con el cuerpo dormido pasan de 78 a 137, y las muertes por lobo con el cuerpo dormido, de 44 a 81. Las muertes por lobo en total suben de 250 a 295. El balance neto sigue siendo +338 pasos.
- En la IdA anterior, el mundo marca dormido el 21,1 % del tiempo y el Core el 12,3 %: es el defecto ya documentado en el 78 y el 82 (el Core despierta antes que el mundo), que el 82 solo arregló en la v2.
- Las muertes por lobo con el cuerpo dormido se cuentan como muertes por lobo con el mundo dormido en el latido anterior; el mordisco despierta al cuerpo en el mismo paso (`ida/mundos/pradera/entorno.py:736-745`).

**Cifra del hito 2:** con la semilla 7039, la v2 con el reflejo vive 1050 pasos de media en las vidas 31-50, y la IdA anterior sin herencia 442: **+608 [509; 706]**. Sustituye a «888 frente a 441», que incluía los errores del sueño arreglados en el 82. La IdA anterior conserva su defecto del despertar.

## Crafter (16 linajes × 40 vidas, vidas 21-40: 320 vidas por condición)

| | Con reflejo | Sin reflejo |
| --- | ---: | ---: |
| Latidos medios [IC 95 %] | 188,14 [179,75; 196,54] | 182,58 [176,00; 189,16] |
| Primera vida | 172,75 | 172,75 (idéntica) |
| Logros por vida | 1,666 | 1,594 |
| Score de las vidas 21-40 | 0,679 % | 0,647 % |
| Tiempo durmiendo (Core) | 2,82 % | 1,38 % |
| Peticiones del sueño ineludible / obedecidas | 26 / 26 | 569 / 0 |
| Muertes con el cuerpo dormido | 16 | 5 |
| Causas: zombi / flecha / sed / hambre / lava / esqueleto / vivas al tope | 263 / 36 / 7 / 6 / 2 / 2 / 4 | 264 / 39 / 5 / 4 / 4 / 2 / 2 |

- Con − sin: latidos **+5,56 [−0,29; +11,42]** (+3,05 %); logros por vida +0,072 [−0,031; +0,174]. No empeora.
- Las muertes con el cuerpo dormido suben de 5 a 16 (de 320 vidas). La causa que da el diagnóstico de Crafter sigue siendo casi siempre el zombi.

## `minimo` (20 linajes × 60 vidas, vidas 41-60: 400 vidas por condición)

| | Con reflejo | Sin reflejo |
| --- | ---: | ---: |
| Latidos medios [IC 95 %] | 87,13 [78,45; 95,81] | 87,13 [78,45; 95,81] |
| Primera vida | 57,00 | 57,00 |
| Tiempo durmiendo (Core) | 1,19 % | 1,19 % |
| Peticiones del sueño ineludible | 0 | 0 |
| Muertes con el cuerpo dormido | 69 | 69 |
| Causas | lobo 400 | lobo 400 |

Las dos condiciones dan vidas idénticas: los JSON solo difieren en el nombre de la condición. En `minimo` las vidas son cortas (87 latidos) y la energía o el descanso nunca llegan a 5, así que el reflejo no actúa.

## Predicciones (`docs/encargos/84_PREDICCIONES.md`)

| # | Predicción | Resultado | |
| --- | --- | --- | --- |
| P1 | Pradera sin reflejo, 500-750 | 711,6 | Acierta |
| P2 | Pradera con reflejo, 850-1250 | 1050,1 | Acierta |
| P3 | Con − sin, +250 a +550, IC > 0 | +338,4 [+197,3; +479,5] | Acierta |
| P4 | Agotamiento: sin 120-260; con 0-10 | 149; 0 | Acierta |
| P5 | Linajes < 400: sin 14-26; con 2-10 | 18; **0** | **Falla** (con reflejo, por debajo del intervalo) |
| P6 | Tiempo durmiendo, +1 a +6 puntos | +3,25 | Acierta |
| P7 | Más muertes por lobo con el cuerpo dormido con el reflejo | 44 → 81 | Acierta |
| P8 | Suben las muertes por lobo y por sed | lobo 250 → 295; sed 260 → 274 | Acierta |
| P9 | Primera vida, −100 a +250, IC incluye 0 | +73,8 [−26,7; +174,2] | Acierta |
| P10 | IdA anterior sin herencia, 300-600 | 442,2 | Acierta |
| P11 | Con − anterior, +350 a +850, IC > 0 | +607,8 [+509,1; +706,5] | Acierta |
| P12 | `minimo`, cambio < 3 %, casi sin peticiones | 0 %, 0 peticiones | Acierta |
| P13 | Crafter, cambio < 5 % | +3,05 % | Acierta |
| P14 | Se queda | Se queda | Acierta |

Falla 1 de 14: P5.

## Auditoría de sobriedad (D18) y generalidad (D20)

- **Lo medido** (commit `21381def` de Opus) toca la base: `ida/core/actuar/tribunal_v2.py`, `ida/core/latido.py` e `ida/nucleo/mundo.py`. No nombra ningún mundo: el tribunal lee el campo `"ineludible"` de la carga, no el motivo, y no repite el umbral.
- **D18, antes → después:** Componentes montados sin cambios; estrategias sin cambios; piezas propias de los mundos sin cambios; parámetros nuevos 0; un nombre de ablación nuevo («ineludible») en `ABLACIONES_V2`.
- **Esta rama** no cambia `ida/`. Añade, solo para medir: el guion de la pradera, el análisis de `minimo` y Crafter, el medidor del 81 con la condición `v2_sin_ineludible`, la huella del mapa y los contadores de sueño, y la excepción `!datos/evaluacion/sueno_84/` en `.gitignore`.

## Límites

- Una sola semilla (7039), reservada para el 84. Las cifras no se han validado con otras semillas (regla 16).
- La comparación con la IdA anterior es sin herencia para la anterior y con herencia para la v2, como pide el encargo. La IdA anterior monta estrategias y Componentes del registro del mundo que la v2 no monta.
- Los contadores de sueño y de mordiscos son del guion de medida, no del arnés. Se comprobaron en el montaje del test de Opus (`PasilloSueñoControlado`, energía 4): con reflejo, petición y obediencia; sin él, petición sin obediencia.

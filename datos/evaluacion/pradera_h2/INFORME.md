# Pradera 1 · Protocolo hito 2 (semilla 44, 40 linajes)

- **Fecha:** 2026-12-25 (Windows, `procesos=1`, duración total 2 h 20 min 52 s).
- **Alcance:** medición exploratoria fuera del arnés; **no gasta vuelta y no es un veredicto**.
- **Protocolo:** Pradera 1, 40 linajes × 50 vidas (cuentan `31–50`, 800 vidas por condición), sin manual (`manual=False`), `contrato=2`, plazo lógico `40`, **0 latidos cortados** en las 6000 vidas, **semilla 44** (sin usar antes, idéntica en las tres condiciones).
- **Código:** `nucleo/v2-h2` en `a6da3bb0` (en Pradera 1 es idéntico a `cc8b3d89`). Rama de medición: `medicion/pradera-h2-s44`.
- **Comando:** `..\IdA\.venv\Scripts\python.exe -u -m herramientas.pradera_h2` (en `wt-pradera-h2`).
- **Predicciones previas:** [PREDICCIONES.md](PREDICCIONES.md) (commit `c1e72310`, subido antes de medir).
- **Datos brutos:** [resultados_s44.jsonl](resultados_s44.jsonl).

## Verificación de mismo mundo y mismos sorteos

Las tres condiciones (`v2`, `actual_con`, `actual_sin`) registraron la misma huella SHA-256 sobre las 2000 vidas (`40×50`, incluyendo índice de linaje, vida, semilla de vida, nacimiento, número de arbustos y posiciones iniciales de los lobos):

- `613b16d1ac6484819148c0b8c3707f3cf0d764813e65f3ce9e260dc356ecbd2c` (idéntica en las 3 condiciones, 0 latidos cortados).
- En la vida 1 (antes de cualquier herencia), `actual_con` y `actual_sin` obtienen exactamente la misma media: `344,4` pasos.

## Resultados (vidas 31–50, 40 linajes, 800 vidas por condición)

| Condición | Media [IC 95 %] | Mediana | Linajes < 400 | Vidas que beben | Vidas al tope (3000) | Vida 1 | Vidas 11–20 | Tiempo |
| --- | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: |
| `v2` (`a6da3bb0`) | **888,1** [749,0; 1027,2] | 940,1 | 10/40 | 496/800 (62,0 %) | 146/800 (18,2 %) | 464,1 | 717,0 | 3054,6 s |
| `actual` sin herencia | **441,1** [395,6; 486,6] | 445,6 | 18/40 | 293/800 (36,6 %) | 35/800 (4,4 %) | 344,4 | 518,3 | 2540,5 s |
| `actual` con herencia | **359,2** [307,7; 410,7] | 282,7 | 30/40 | 233/800 (29,1 %) | 16/800 (2,0 %) | 344,4 | 504,5 | 2855,1 s |

### Causas de fin en las vidas 31–50 (800 vidas por condición)

| Condición | Sed | Lobo | Hambre | Agotamiento | Vivo (tope 3000) | Muertes necesidad / 1000 pasos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `v2` (`a6da3bb0`) | 245 (30,6 %) | 265 (33,1 %) | 45 (5,6 %) | 99 (12,4 %) | 146 (18,2 %) | 0,5475 |
| `actual` sin herencia | 493 (61,6 %) | 153 (19,1 %) | 119 (14,9 %) | 0 (0,0 %) | 35 (4,4 %) | 1,7344 |
| `actual` con herencia | 545 (68,1 %) | 144 (18,0 %) | 95 (11,9 %) | 0 (0,0 %) | 16 (2,0 %) | 2,2272 |

## Comparación emparejada (40 linajes) y criterio previo

- **Mejor IdA actual:** `actual` sin herencia (`441,1` pasos frente a `359,2` con herencia; diferencia emparejada `actual_con − actual_sin = −81,9 [−138,9; −24,8]` pasos).
- **`v2 − actual_sin` (mejor actual):** **`+447,0 [+300,8; +593,2]` pasos**.
- **`v2 − actual_con` (información):** `+528,9 [+385,1; +672,7]` pasos.
- **Criterio fijado antes (`LI del IC 95 % > −100` pasos):** **CUMPLE** (`+300,8 > −100`, margen de `+400,8` pasos sobre el límite inferior).

## Contraste con las predicciones previas

| Magnitud | Predicción (`c1e72310`) | Observado (s44) |
| --- | --- | --- |
| `v2` media / mediana / `<400` / beben / tope | 850 / 860 / 6/40 / 58 % / 12 % | 888,1 / 940,1 / 10/40 / 62,0 % / 18,2 % |
| `actual_sin` media / mediana / `<400` / beben / tope | 490 / 450 / 18/40 / 45 % / 2 % | 441,1 / 445,6 / 18/40 / 36,6 % / 4,4 % |
| `actual_con` media / mediana / `<400` / beben / tope | 460 / 380 / 22/40 / 40 % / 2 % | 359,2 / 282,7 / 30/40 / 29,1 % / 2,0 % |
| Mejor actual | `actual_sin` | `actual_sin` |
| `v2 − mejor actual` | +360 [+220; +500] | +447,0 [+300,8; +593,2] |
| Criterio `LI > −100` | Cumple | Cumple (`+300,8`) |

Las medias de `actual` (sobre todo `actual_con`, `359,2` frente a `460` previstos) quedaron por debajo de la predicción, y `v2` mostró algo más de cola baja (`10/40` linajes `< 400` frente a `6/40`) y más vidas al tope (`18,2 %` frente a `12 %`), ampliando la ventaja de `v2` sobre la mejor actual a `+447,0` pasos.

# Predicciones previas · Encargo 75 · Qué combinación va al hito 2 (con correcciones de A2)

Fijadas y subidas **antes de ejecutar cualquier medición** con la semilla 41 (24 linajes, núcleo v2, `contrato=2`, sin manual, plazo lógico 40, 0 latidos cortados).

**Nota sobre sesgo de selección:** elegir la mejor de varias combinaciones infla a la ganadora; esperamos que la medida formal dé menos.

## Hipótesis mecanísticas

1. **Interacción `FW` (familiaridad heredada + trazas cortadas de Watkins):** en el encargo 73, `W` sola cortaba ~69–72 % de las actualizaciones TD porque la novedad reiniciada cada vida (`CURIOSIDAD=0,5`) desviaba con frecuencia al organismo del acto de mayor Q, frenando las cadenas largas (`UnlockPickup 41–60` y `DoorKey → UnlockPickup`). Al combinar `F` y `W` (`FW`), la familiaridad heredada apaga la novedad de los actos ya repetidos, por lo que `W` cortará trazas con menor frecuencia (~25–45 % frente a ~70 %) y conservará las trazas en secuencias aprendidas, manteniendo el corte ante desvíos exploratorios en la pradera. Predigo que **`FW` conserva la mejora de `W` en Pradera 1 (~920 pasos), recupera `UnlockPickup 41–60` y `DoorKey → UnlockPickup`, y mejora `Room-Monster-15x15`**.
2. **Defensa innata `B` (`RB`, `FB`, `WB`, `FWB`, `XB`):** en `Room-Monster-15x15`, `tocar:monstruo` recibe `-miedo·dano` de S1, lo que desalienta golpear de forma sostenida a un monstruo contiguo. Sumar `+0,25` a `tocar:<clase>` cuando `ATACAR` existe, el agente es contiguo y `dano > 0` supera esa penalización y genera rachas de golpes hasta abatir al monstruo. Como `Peligro` sigue aprendiendo y heredando `dano` en `XB` (`nucleo_sin=("aprender",)` solo bloquea los pesos `Q`), `B` se disparará con frecuencia en `XB` (varias veces por vida, no cerca de 0) y elevará tanto `RB`/`FB`/`WB`/`FWB` como el suelo `XB` (~+9 puntos sobre `X`).
3. **Diagnóstico de A2 en `Room-Monster-15x15` (`81–100`):** en `R`, la mayoría de los golpes serán sueltos (rachas de longitud 1 en >75 % de las rachas, media ~1,2 golpes, ≤25 % acaban con el agente desaparecido). En `FB`, las rachas se alargarán con claridad (media ~3,0 golpes, rachas de longitud 1 <45 %, y ~55–70 % acaban con el agente desaparecido).
4. **LavaGapS7 (`81–100`):** en el encargo 71, `R` alcanzó 100 % y las variaciones de curiosidad/trazas no la degradaron; predigo que `R`, `F`, `W` y `FW` superan con holgura la puerta del 90 % (~98–100 %).

## Predicciones en cifras (24 linajes, semilla 41)

Formato: `media esperada (dif. vs R)` y `hundidos / 24` (`≤ 25 %` éxito; `< 400` pasos en Pradera 1). En Pradera 1, UnlockPickup, DoorKey → UnlockPickup y LavaGapS7, `B` no actúa: `RB = R`, `FB = F`, `WB = W` y `FWB = FW`.

### Room-Monster-15x15 (100 vidas)

| Ventana | R | F | W | FW | RB | FB | WB | FWB | X | XB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `41–60` (%) | 60 · 1/24 | 71 (+11) · 0/24 | 64 (+4) · 1/24 | 73 (+13) · 0/24 | 69 (+9) · 0/24 | 78 (+18) · 0/24 | 72 (+12) · 0/24 | 80 (+20) · 0/24 | 49 (−11) · 2/24 | 58 (−2) · 1/24 |
| `81–100` (%) | 58 · 1/24 | 72 (+14) · 0/24 | 64 (+6) · 1/24 | 75 (+17) · 0/24 | 68 (+10) · 0/24 | 80 (+22) · 0/24 | 73 (+15) · 0/24 | 82 (+24) · 0/24 | 49 (−9) · 2/24 | 58 (0) · 1/24 |

- **Disparos de `B` por vida en `81–100`:** entre 3 y 12 disparos/vida en `XB`, `RB`, `FB`, `WB` y `FWB` (no cerca de 0 en `XB`, por lo que la comparación contra `XB` será válida).

### Pradera 1, UnlockPickup, DoorKey-8x8 → UnlockPickup y LavaGapS7

| Tarea (ventana) | R (= RB) | F (= FB) | W (= WB) | FW (= FWB) |
| --- | ---: | ---: | ---: | ---: |
| Pradera 1 (`31–50`, pasos) | 600 · 11/24 | 580 (−20) · 12/24 | 960 (+360) · 4/24 | 920 (+320) · 5/24 |
| UnlockPickup (`41–60`, %) | 60 · 3/24 | 80 (+20) · 0/24 | 46 (−14) · 7/24 | 76 (+16) · 1/24 |
| UnlockPickup (`81–100`, %) | 73 · 1/24 | 83 (+10) · 1/24 | 85 (+12) · 1/24 | 88 (+15) · 0/24 |
| DoorKey-8x8 → UnlockPickup (`1–20`, %) | 23 · 14/24 | 45 (+22) · 4/24 | 19 (−4) · 19/24 | 38 (+15) · 6/24 |
| DoorKey-8x8 → UnlockPickup (`41–60`, %) | 50 · 10/24 | 80 (+30) · 0/24 | 28 (−22) · 15/24 | 74 (+24) · 2/24 |
| LavaGapS7 (`81–100`, %) | 100 · 0/24 | 100 (0) · 0/24 | 99 (−1) · 0/24 | 100 (0) · 0/24 |

## Combinación predicha por la regla

1. **Descarte (>5 pp o >100 pasos por debajo de R):** se descartan `W` y `WB` (por caídas en `UnlockPickup 41–60` y `DoorKey → UnlockPickup`). Quedan `F`, `RB`, `FW`, `FB`, `FWB`.
2. **Puertas de Room-Monster (`81–100`: ≥ 70 % y diferencia de medias ≥ +15 sobre `X`/`XB`) y LavaGapS7 (≥ 90 %):** `RB` queda por debajo de +15 sobre `XB` (y cerca de 70 %); pasan `F`, `FW`, `FB`, `FWB`.
3. **Pradera 1 y desempate:** `FW` y `FWB` (~920 pasos) superan a `F` y `FB` (~580 pasos) por > 100 pasos y empatan entre sí; por menos piezas (2 frente a 3), **sale elegida `FW`**. (Si `FW` no alcanzase el 70 % o +15 sobre `X` en Room-Monster, saldría `FWB`.)

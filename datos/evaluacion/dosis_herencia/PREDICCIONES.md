# Predicciones previas · Encargo 73 · ¿Dosis de curiosidad, herencia o estabilidad?

Fijadas y subidas **antes de ejecutar cualquier medición** con la semilla 39 (24 linajes, núcleo v2, `contrato=2`, sin manual, plazo lógico 40, 0 latidos cortados).

## Hipótesis mecanísticas

1. **Familiaridad heredada (F) vs. media curiosidad (C):** en R (`CURIOSIDAD=0,5`), `veces` se reinicia a 0 en cada vida, por lo que actos ya muy probados por el linaje recuperan +0,25 de novedad en cada vida nueva (8,3 unidades de `TEMPERATURA=0,03`). Reducir `CURIOSIDAD` a 0,25 (C) alivia esa interferencia en tareas con pocos actos útiles y un objetivo claro (UnlockPickup), pero también recorta a la mitad la novedad de actos nunca probados (como `comer:rio` en Pradera 1 o clases nuevas al cambiar de mundo). Heredar `veces` (F) mantiene +0,25 en lo nunca probado y hunde a casi 0 la novedad de lo ya repetido por el linaje. Predigo que **F iguala o supera ligeramente a C en UnlockPickup y supera a C (con IC 95 % > 0) en Pradera 1** (donde mantener novedad alta en lo no probado favorece descubrir el agua) y en el arranque (`1–20`) de `Room-Monster → KeyRoom-S5` (donde `llave` y `puerta` son nuevas).
2. **Trazas cortadas de Watkins (W):** en R, los desvíos exploratorios provocados por la novedad propagan su error TD hacia atrás sobre actos anteriores de mayor Q. Cortar la traza al elegir un acto que no es el de mayor Q evita esa contaminación, pero mientras la novedad domina el inicio de cada vida también acorta las trazas y puede frenar algo la asignación de crédito en cadenas largas (`41–60` de UnlockPickup). Predigo que **W reduce ligeramente los linajes hundidos en UnlockPickup (`81–100`) con efecto pequeño o neutro en la media**, y no empeora de forma clara las demás tareas (salvo quizá una ligera lentitud en `41–60` o Pradera 1).
3. **Sin herencia (N):** sin legado, cada vida parte de cero. En **UnlockPickup** (cadena de varios pasos en episodios cortos) el éxito se desploma al nivel de primeras vidas (~10 %). En **Room-Monster-15x15** (donde el aprendizaje intra-vida y la evitación inmediata ya resolvían ~60 % en vidas 1–20 del encargo 71), N quedará muy cerca de R (ligeramente por debajo). En **Pradera 1**, la herencia en R es bimodal (linajes que aprenden a beber superan 800–1200 pasos; otros quedan atrapados por debajo de 350); sin herencia, N perderá los linajes largos pero evitará quedar atrapado en pesos malos, resultando en una **media inferior a R** (~450 frente a ~630 pasos), es decir, heredar en conjunto sí ayuda en la pradera aunque produzca más linajes hundidos por peso negativo heredado.

## Predicciones en cifras (24 linajes, semilla 39)

Formato: `media esperada (dif. vs R)` y `linajes hundidos esperados / 24` (≤ 25 % éxito; < 400 pasos en Pradera 1).

| Tarea (ventana) | R (ref.) | F (fam. heredada) | C (CURIOSIDAD=0,25) | W (Watkins) | N (sin herencia) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pradera 1 (`31–50`, pasos) | 630 · 9/24 | 780 (+150) · 5/24 | 480 (−150) · 13/24 | 590 (−40) · 10/24 | 450 (−180) · 10/24 |
| Pradera 1 (`31–50`, frac. beben) | 0,50 | 0,68 | 0,36 | 0,46 | 0,38 |
| UnlockPickup (`41–60`, %) | 68 · 3/24 | 84 (+16) · 1/24 | 82 (+14) · 1/24 | 64 (−4) · 3/24 | 10 (−58) · 23/24 |
| UnlockPickup (`81–100`, %) | 80 · 2/24 | 94 (+14) · 0/24 | 93 (+13) · 0/24 | 83 (+3) · 1/24 | 10 (−70) · 23/24 |
| Room-Monster-15x15 (`41–60`, %) | 63 · 1/24 | 68 (+5) · 0/24 | 67 (+4) · 0/24 | 64 (+1) · 1/24 | 59 (−4) · 1/24 |
| Room-Monster → KeyRoom-S5 (`1–20`, %) | 62 · 2/24 | 76 (+14) · 0/24 | 65 (+3) · 1/24 | 65 (+3) · 1/24 | — |
| Room-Monster → KeyRoom-S5 (`41–60`, %) | 95 · 0/24 | 97 (+2) · 0/24 | 96 (+1) · 0/24 | 95 (0) · 0/24 | — |
| DoorKey-8x8 → UnlockPickup (`1–20`, %) | 20 · 15/24 | 32 (+12) · 11/24 | 28 (+8) · 12/24 | 24 (+4) · 14/24 | — |
| DoorKey-8x8 → UnlockPickup (`41–60`, %) | 50 · 8/24 | 74 (+24) · 3/24 | 70 (+20) · 4/24 | 60 (+10) · 5/24 | — |

## Respuesta predicha a las cuatro lecturas del encargo

- **F vs. C:** en UnlockPickup (`81–100`), F y C quedarán a menos de 5 puntos entre sí (IC 95 % de F − C incluirá el 0); pero en **Pradera 1** y en **`Room-Monster → KeyRoom-S5` (`1–20`)**, **F superará a C con el IC 95 % por encima de 0**, mostrando que heredar la familiaridad aporta sobre bajar la dosis global de curiosidad.
- **W (trazas cortadas):** efecto más modesto que F y C; reducirá ligeramente los linajes hundidos en UnlockPickup (sobre todo en transferencia `DoorKey-8x8 → UnlockPickup` y en `81–100`) sin empeorar las demás tareas, pero **no** explicará por sí sola la ganancia de C/F.
- **N vs. R en Pradera 1:** **N quedará por debajo de R** (~−180 pasos), por lo que en la pradera heredar sí ayuda en promedio aunque genere varianza entre linajes.

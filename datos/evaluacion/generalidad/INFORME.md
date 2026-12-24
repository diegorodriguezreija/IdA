# Informe · Encargo 71 · Pruebas de generalidad del núcleo v2

- **Fecha:** 2026-12-23 / 2026-12-24 · **Rama:** `medicion/generalidad` (sobre `origin/nucleo/v2-h2`, `dbe7bb32`)
- **Configuración:** núcleo v2, `contrato=2`, sin manual, plazo lógico 40, **0 latidos cortados** en las 155 condiciones medidas (14 764 s en total, 3 procesos en WSL). Semilla **37**, 10 linajes. Tareas: UnlockPickup, KeyRoom-S5, Room-Monster-15x15, LavaGapS7 y FourRooms (100 vidas, cuentan 81–100; % éxito) y Pradera 1 (50 vidas, cuentan 31–50; pasos).
- **Comando:** `~/ida-venv/bin/python -u -m herramientas.generalidad --salida ../tmp/generalidad_71/resultados.jsonl --legados ../tmp/generalidad_71/legados --procesos 3`
- **Datos:** [`datos/evaluacion/generalidad/resultados.jsonl`](resultados.jsonl). No se recortó ninguna constante ni ningún par de transferencia (duración total ~4,1 h < 8 h).

## 1. Nombres cambiados

Test de identidad (`tests/test_generalidad.py`): con cada clase sustituida por sí misma, las vidas salen idénticas acto a acto en MiniGrid, MiniHack y Pradera 1. Con nombres aleatorios (`k01`, `k02`…, fijos por linaje y distintos entre linajes), ningún IC 95 % excluye el cero; LavaGapS7 y FourRooms salen **idénticas** a la referencia.

| Tarea | Referencia | Nombres cambiados | Dif. emparejada [IC 95 %] | Linajes ≤ 25 % (ref / nom) |
| --- | ---: | ---: | ---: | :---: |
| UnlockPickup | 79,5 | 77,5 | −2,0 [−19,5; +15,5] | 0 / 0 |
| KeyRoom-S5 | 96,0 | 95,5 | −0,5 [−6,7; +5,7] | 0 / 0 |
| Room-Monster-15x15 | 58,5 | 64,0 | +5,5 [−5,9; +16,9] | 0 / 0 |
| LavaGapS7 | 100,0 | 100,0 | 0,0 [+0,0; +0,0] (idéntica) | 0 / 0 |
| FourRooms | 90,5 | 90,5 | 0,0 [+0,0; +0,0] (idéntica) | 0 / 0 |
| Pradera 1 | 641 | 542 | −98 [−499; +302] | — |

## 2. De un mundo a otro (60 vidas en A → 60 vidas en B vs B de cero)

Todos los pares comparten al menos una clase percibida. `LavaGapS7 → FourRooms` sale **idéntica** a empezar de cero en ambas ventanas. En `Room-Monster-15x15 → KeyRoom-S5`, el legado estorba al principio (−27,0 [−38,6; −15,4] en 1–20), pero en 41–60 ya no difiere de cero (−0,5 [−6,0; +5,0]). En los demás pares el IC 95 % incluye el cero.

| A → B | Clases comunes | Vidas 1–20: B tras A vs cero (dif. [IC 95 %]) | Vidas 41–60: B tras A vs cero (dif. [IC 95 %]) | Linajes ≤ 25 % (41–60, tras A / cero) |
| --- | --- | ---: | ---: | :---: |
| DoorKey-8x8 → UnlockPickup | `llave`, `puerta`, `puerta_con_llave` | 18,0 vs 19,0 (−1,0 [−14,9; +12,9]) | 48,0 vs 69,0 (−21,0 [−48,7; +6,7]) | 4 / 1 |
| UnlockPickup → DoorKey-8x8 | `llave`, `puerta`, `puerta_con_llave` | 98,0 vs 100,0 (−2,0 [−6,5; +2,5]) | 99,0 vs 99,5 (−0,5 [−3,1; +2,1]) | 0 / 0 |
| LavaGapS7 → FourRooms | `meta` | 89,0 vs 89,0 (0,0 [+0,0; +0,0], idéntica) | 92,0 vs 92,0 (0,0 [+0,0; +0,0], idéntica) | 0 / 0 |
| KeyRoom-S5 → Room-Monster-15x15 | `escalera`, `escalera_arriba` | 66,5 vs 63,0 (+3,5 [−3,3; +10,3]) | 66,5 vs 64,5 (+2,0 [−8,7; +12,7]) | 0 / 0 |
| DoorKey-8x8 → KeyRoom-S5 | `llave`, `puerta` | 74,5 vs 88,0 (−13,5 [−30,7; +3,7]) | 98,0 vs 96,5 (+1,5 [−3,0; +6,0]) | 0 / 0 |
| Room-Monster-15x15 → KeyRoom-S5 | `escalera`, `escalera_arriba` | 61,0 vs 88,0 (−27,0 [−38,6; −15,4]) | 96,0 vs 96,5 (−0,5 [−6,0; +5,0]) | 0 / 0 |

## 3. Constantes, una a una (dif. emparejada frente a la referencia [IC 95 %])

Criterio de **se hunde**: caída ≥ 25 puntos (o ≥ 40 % en Pradera 1, es decir ≤ −256 pasos respecto a 641) con IC 95 % que excluye el cero. «No se hunde» significa que no se detecta una caída de esa magnitud, no que la pieza sea robusta. Sobre 136 comparaciones cabe esperar en torno a un falso «se hunde».

| Constante (valor) | UnlockPickup | KeyRoom-S5 | Room-Monster-15x15 | LavaGapS7 | FourRooms | Pradera 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `DANO_EVITAR` menos (0,25) | no aplica | no aplica | +2,5 [−9,1; +14,1] | idéntica (0,0) | no aplica | idéntica (0) |
| `DANO_EVITAR` más (0,75) | no aplica | no aplica | idéntica (0,0) | idéntica (0,0) | no aplica | idéntica (0) |
| `APRIETA` menos (0,25)\* | +6,0 [−9,2; +21,2] | +1,5 [−3,0; +6,0] | +5,0 [−8,6; +18,6] | idéntica (0,0) | idéntica (0,0) | +315 [+9; +622] |
| `APRIETA` más (0,75)\* | −3,0 [−14,3; +8,3] | −1,0 [−5,7; +3,7] | +1,5 [−17,2; +20,2] | idéntica (0,0) | idéntica (0,0) | −202 [−480; +76] |
| `CANSANCIO` menos (0,075) | +15,0 [+2,6; +27,4] | −1,5 [−3,9; +0,9] | +4,5 [−9,7; +18,7] | idéntica (0,0) | idéntica (0,0) | +273 [−36; +581] |
| `CANSANCIO` más (0,225) | −11,5 [−25,5; +2,5] | −1,5 [−4,9; +1,9] | +9,5 [−1,6; +20,6] | idéntica (0,0) | idéntica (0,0) | −56 [−423; +311] |
| `OLVIDO_CANSANCIO` menos (0,85) | +9,5 [−4,1; +23,1] | +1,0 [−3,1; +5,1] | +4,5 [−5,3; +14,3] | idéntica (0,0) | idéntica (0,0) | +12 [−419; +444] |
| `OLVIDO_CANSANCIO` más (0,95) | **se hunde** −25,0 [−41,7; −8,3] | −3,0 [−7,2; +1,2] | +7,5 [−4,2; +19,2] | idéntica (0,0) | idéntica (0,0) | −195 [−477; +86] |
| `RECORRER_NUEVO` menos (0,4) | −23,5 [−47,6; +0,6] | −8,0 [−11,5; −4,5] | +7,0 [−1,3; +15,3] | −0,5 [−1,6; +0,6] | **se hunde** −27,0 [−36,0; −18,0] | +82 [−242; +406] |
| `RECORRER_NUEVO` más (1,0) | +2,0 [−10,3; +14,3] | +2,5 [−0,0; +5,0] | +0,5 [−10,5; +11,5] | idéntica (0,0) | +6,5 [+2,7; +10,3] | −228 [−430; −26] |
| `CURIOSIDAD` menos (0,25) | +15,5 [+4,1; +26,9] | +2,5 [−0,5; +5,5] | +8,5 [−3,9; +20,9] | idéntica (0,0) | idéntica (0,0) | −192 [−514; +131] |
| `CURIOSIDAD` más (0,75) | **se hunde** −28,0 [−44,6; −11,4] | −5,0 [−9,5; −0,5] | −3,5 [−26,2; +19,2] | idéntica (0,0) | idéntica (0,0) | −190 [−476; +96] |
| `ESFUERZO` menos (0,005 / 0,0025) | −9,0 [−32,9; +14,9] | −3,5 [−9,1; +2,1] | −13,0 [−32,5; +6,5] | idéntica (0,0) | idéntica (0,0) | no aplica |
| `ESFUERZO` más (0,015 / 0,0075) | −5,5 [−22,1; +11,1] | +0,5 [−3,4; +4,4] | +7,0 [−3,3; +17,3] | idéntica (0,0) | idéntica (0,0) | no aplica |
| `TEMPERATURA` menos (0,015) | −12,5 [−33,0; +8,0] | +0,5 [−3,4; +4,4] | +4,5 [−8,7; +17,7] | idéntica (0,0) | idéntica (0,0) | −113 [−328; +102] |
| `TEMPERATURA` más (0,045) | −13,5 [−22,4; −4,6] | −5,0 [−9,8; −0,2] | +1,5 [−13,2; +16,2] | idéntica (0,0) | idéntica (0,0) | +54 [−336; +444] |
| `ALFA` menos (0,075) | −7,0 [−17,6; +3,6] | −1,0 [−8,5; +6,5] | +6,5 [−1,9; +14,9] | idéntica (0,0) | idéntica (0,0) | **se hunde** −291 [−486; −95] |
| `ALFA` más (0,225) | −10,5 [−37,3; +16,3] | −3,5 [−7,3; +0,3] | +4,5 [−9,6; +18,6] | idéntica (0,0) | idéntica (0,0) | −60 [−355; +235] |
| `TOPE` menos (1) | idéntica (0,0) | idéntica (0,0) | idéntica (0,0) | idéntica (0,0) | idéntica (0,0) | −3 [−11; +4] |
| `TOPE` más (3) | idéntica (0,0) | idéntica (0,0) | idéntica (0,0) | idéntica (0,0) | idéntica (0,0) | idéntica (0) |
| `LAMBDA` menos (0,4) | +4,0 [−7,3; +15,3] | −1,0 [−4,7; +2,7] | −2,5 [−9,5; +4,5] | idéntica (0,0) | idéntica (0,0) | +21 [−315; +357] |
| `LAMBDA` más (1,0) | **se hunde** −62,5 [−88,7; −36,3] | −22,5 [−42,3; −2,7] | +7,5 [−7,0; +22,0] | idéntica (0,0) | idéntica (0,0) | **se hunde** −382 [−647; −116] |
| `GAMMA` menos (0,955) | +13,0 [−1,8; +27,8] | 0,0 [−5,6; +5,6] | +12,0 [+2,4; +21,6] | idéntica (0,0) | idéntica (0,0) | +207 [−67; +481] |
| `GAMMA` más (0,985) | **se hunde** −70,5 [−85,1; −55,9] | −15,0 [−31,3; +1,3] | −10,0 [−28,5; +8,5] | idéntica (0,0) | idéntica (0,0) | **se hunde** −373 [−639; −108] |

\* *Nota de A2 sobre `APRIETA` fuera de la pradera:* allí el hambre empieza justo en el corte (déficit 0,5). Con 0,5 el rasgo aparece tras el primer paso; con 0,25 está siempre; con 0,75, desde la mitad del episodio. Que no cambie nada puede deberse a que el rasgo `siento:hambre` no aporta información en esas tareas, no a que el valor sea robusto.

## Qué se hunde, qué no y dudas

- **Se hunden (8 de 136 comparaciones):**
  - **Con patrón claro en varias tareas:** `LAMBDA=1,0` (UnlockPickup −62,5, 7/10 linajes ≤ 25 %; Pradera 1 −382 pasos, −60 %; además KeyRoom-S5 cae −22,5) y `GAMMA=0,985` (UnlockPickup −70,5, 9/10 linajes ≤ 25 %; Pradera 1 −373 pasos, −58 %). Al acercarse ambos a 1, la traza `GAMMA·LAMBDA` apenas decae y el aprendizaje TD(λ) se desestabiliza.
  - **En una sola tarea:** `CURIOSIDAD=0,75` en UnlockPickup (−28,0, 2/10 ≤ 25 %), `OLVIDO_CANSANCIO=0,95` en UnlockPickup (−25,0 exactos, 1/10 ≤ 25 %), `RECORRER_NUEVO=0,4` en FourRooms (−27,0, 0/10 ≤ 25 %; además UnlockPickup −23,5 y KeyRoom-S5 −8,0) y `ALFA=0,075` en Pradera 1 (−291 pasos, −45 %). Aunque con 136 comparaciones cabe un falso positivo aislado, `CURIOSIDAD=0,75` y `RECORRER_NUEVO=0,4` muestran también caídas en KeyRoom-S5.
- **No se hunden en ninguna tarea:** `DANO_EVITAR`, `APRIETA`, `CANSANCIO`, `ESFUERZO`, `TEMPERATURA` y `TOPE` (ni las reducciones de `OLVIDO_CANSANCIO`, `CURIOSIDAD`, `LAMBDA` y `GAMMA`, ni las subidas de `RECORRER_NUEVO` y `ALFA`).
- **Variantes por encima de la referencia (solo anotadas, no se adopta ni se propone ningún valor):** `APRIETA=0,25` en Pradera 1 (+315 [+9; +622]), `CANSANCIO=0,075` en UnlockPickup (+15,0 [+2,6; +27,4]), `CURIOSIDAD=0,25` en UnlockPickup (+15,5 [+4,1; +26,9]), `RECORRER_NUEVO=1,0` en FourRooms (+6,5 [+2,7; +10,3], pero −228 [−430; −26] en Pradera 1) y `GAMMA=0,955` en Room-Monster-15x15 (+12,0 [+2,4; +21,6]).
- **Cifras idénticas y dudas:**
  1. `TOPE` (1 y 3) sale idéntico a la referencia en todas las tareas (salvo −3 pasos en Pradera 1 con `TOPE=1`): en estos rangos de vidas, los pesos `Q` casi nunca alcanzan ±1.
  2. `DANO_EVITAR` (0,25 y 0,75) sale idéntico en LavaGapS7 y Pradera 1 (y en Room-Monster con 0,75): la lava mata en un paso (`d=1,0`, por encima de los tres umbrales) y en Pradera 1 el único peligro externo son los lobos (agentes, cuya evitación usa `d > 0`, no `DANO_EVITAR`). Solo actúa sobre clases inmóviles con daño parcial.
  3. `LavaGapS7` y `FourRooms` salen idénticas a la referencia en todo el barrido salvo `RECORRER_NUEVO`: son tareas donde los parámetros de valoración y TD apenas cambian la política frente a recorrer lo no pisado y evitar la lava.
  4. En transferencia, `DoorKey-8x8 → UnlockPickup` deja 4/10 linajes ≤ 25 % en 41–60 (frente a 1/10 de cero, −21,0 [−48,7; +6,7]): conviene vigilar si los pesos heredados de `llave`/`puerta`/`puerta_con_llave` interfieren cuando cambia el objetivo final.

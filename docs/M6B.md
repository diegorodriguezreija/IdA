# M6b: balbuceo de curiosidad (rama `conducta/m6b`)

Encargo del 5/12/2026 (decisión del autor y de los arquitectos: M6 es resultado negativo; `conducta/m6` se conserva).
M6b se construye sobre `conducta/m6`. Este documento recoge la iteración en desarrollo (parte B), la comprobación previa
(parte C) y las reglas de la puerta (parte D), escritas y subidas **antes** de medir con las semillas 45 y 46.

## Piezas

| Pieza | Estado en M6b |
|---|---|
| M6-1 (`Memoria.incertidumbre`) | Se queda |
| M6-1b (incertidumbre con lo que se lleva) | Se queda; ahora actúa (el balbuceo de curiosidad la consulta sin metas) |
| M6-2 (`Soma.curiosidad`) | Se queda, pero **solo escala la fuerza de las pruebas** (arousal 0,3 × curiosidad); el impulso de exploración vuelve a ser el del 4c (apertura × novedad) |
| M6-2b, M6-2c | Se quedan |
| M6-3 | Sigue fuera |
| B1, iteración 1 (5d8b609) | `PerseguirMetas` sirve al impulso de exploración con el balbuceo de curiosidad, sin metas, en calma, sobre lo de delante |
| B1, iteración 2 (5bc2a75) | La intención «saber» cuenta también lo que no se sabe usar de las cosas a la vista; el balbuceo de curiosidad sirve a «saber»; la prueba es un acto que dura (elegir cada `CADA_EXPLORACION` latidos, ir hacia la cosa y probar) |
| B4 | Sin cambios: la causa del coste del 4c (parte A, `docs/DIAGNOSTICO_COSTE_CRAFTER.md` en `diag/coste-crafter`) no tiene un arreglo general claro |

Ningún Componente, estrategia ni parámetro nuevos (D18): se modifican `PerseguirMetas` (S3), `Intencion` (S3) y
`Impulso` (S2, vuelve al 4c); dos funciones nuevas en `ida/s3/interpretar/requisito.py` (`a_la_vista`, `por_probar`).

## Parte B: iteración en desarrollo

MiniGrid sin manual, nivel 2, semillas 31 y 32, 50 episodios por tarea (`herramientas/cadena_minigrid.py`, plazo lógico
40). Columnas: episodios (de 50) en que coge la llave, USA una puerta cerrada con llave llevando la llave, la abre y llega
a la meta. Antes de M6b (4c y M6), 0 de 50 en todas.

### Iteración 1 (5d8b609)

| Tarea | Semilla | Coge la llave | USAR puerta con la llave | Puerta abierta | Meta | Pruebas del balbuceo (por episodio) | Las 3 más frecuentes |
|---|---|---|---|---|---|---|---|
| DoorKey-5x5 | 31 | 31 | 0 | 0 | 0 | 2.8 | COGER pared 39, COGER llave 31, USAR pared 31 |
| DoorKey-6x6 | 31 | 32 | 0 | 0 | 0 | 5.1 | COGER pared 63, COGER vacio 58, USAR pared 55 |
| DoorKey-8x8 | 31 | 32 | 1 | 1 | 1 | 5.5 | COGER vacio 70, USAR vacio 65, COGER pared 59 |
| Unlock | 31 | 19 | 1 | 1 | 1 | 4.4 | COGER vacio 62, USAR vacio 51, COGER pared 47 |
| UnlockPickup | 31 | 15 | 0 | 0 | 0 | 4.3 | COGER vacio 56, COGER pared 53, USAR vacio 51 |
| KeyCorridorS3R1 | 31 | 0 | 0 | 0 | 0 | 0.0 |  |
| KeyCorridorS3R2 | 31 | 0 | 0 | 0 | 0 | 3.8 | COGER vacio 49, COGER pared 49, USAR vacio 46 |
| DoorKey-5x5 | 32 | 28 | 0 | 0 | 0 | 2.3 | COGER pared 32, COGER llave 28, USAR pared 24 |
| DoorKey-6x6 | 32 | 29 | 0 | 0 | 0 | 4.9 | COGER pared 57, COGER vacio 54, USAR pared 50 |
| DoorKey-8x8 | 32 | 26 | 0 | 0 | 0 | 5.2 | COGER vacio 68, USAR vacio 64, COGER pared 56 |
| Unlock | 32 | 19 | 0 | 0 | 0 | 4.4 | COGER vacio 61, COGER pared 52, USAR vacio 50 |
| UnlockPickup | 32 | 16 | 0 | 0 | 0 | 4.2 | COGER vacio 54, COGER pared 48, USAR vacio 47 |
| KeyCorridorS3R1 | 32 | 0 | 0 | 0 | 0 | 0.0 |  |
| KeyCorridorS3R2 | 32 | 0 | 0 | 0 | 0 | 3.7 | COGER pared 49, COGER vacio 47, USAR pared 45 |

La cadena se rompe en dos sitios. Sin novedad a la vista, el impulso de exploración vale 0 y no hay ninguna estrategia
activa: en DoorKey-5x5 (semilla 31, episodio 1), 245 latidos «sin candidatos» con la llave delante. Con la llave en la
mano, la puerta no llega a estar delante en un latido múltiplo de `CADA_EXPLORACION`, y la puerta cerrada ya está
«probada» como casilla (bloquea el paso), así que ni la frontera ni la prueba del 4b llevan a ella.

### Iteración 2 (5bc2a75)

| Tarea | Semilla | Coge la llave | USAR puerta con la llave | Puerta abierta | Meta | Pruebas del balbuceo (por episodio) | Las 3 más frecuentes |
|---|---|---|---|---|---|---|---|
| DoorKey-5x5 | 31 | 50 | 34 | 34 | 34 | 7.8 | COGER pared 101, USAR pared 85, COGER llave 50 |
| DoorKey-6x6 | 31 | 49 | 44 | 44 | 44 | 9.9 | MOVER suelo 103, COGER pared 80, USAR pared 79 |
| DoorKey-8x8 | 31 | 50 | 41 | 41 | 41 | 14.4 | MOVER suelo 271, COGER pared 89, USAR pared 86 |
| Unlock | 31 | 49 | 23 | 23 | 23 | 11.5 | MOVER suelo 161, COGER pared 101, USAR pared 99 |
| UnlockPickup | 31 | 49 | 19 | 19 | 0 | 12.5 | MOVER suelo 193, COGER pared 111, USAR pared 88 |
| KeyCorridorS3R1 | 31 | 50 | 34 | 34 | 0 | 13.3 | COGER pared 104, COGER puerta 101, USAR pared 95 |
| KeyCorridorS3R2 | 31 | 12 | 1 | 1 | 0 | 10.0 | MOVER suelo 124, COGER puerta 66, COGER pared 62 |
| DoorKey-5x5 | 32 | 50 | 32 | 32 | 32 | 7.7 | COGER pared 95, USAR pared 84, COGER llave 50 |
| DoorKey-6x6 | 32 | 49 | 41 | 41 | 41 | 9.1 | MOVER suelo 87, COGER pared 74, USAR pared 73 |
| DoorKey-8x8 | 32 | 50 | 38 | 38 | 38 | 14.5 | MOVER suelo 275, COGER pared 91, COGER vacio 89 |
| Unlock | 32 | 49 | 26 | 26 | 26 | 11.5 | MOVER suelo 156, COGER pared 108, USAR pared 99 |
| UnlockPickup | 32 | 48 | 23 | 23 | 0 | 13.2 | MOVER suelo 214, COGER pared 109, USAR pared 97 |
| KeyCorridorS3R1 | 32 | 50 | 37 | 37 | 0 | 13.6 | COGER puerta 109, COGER pared 103, USAR pared 95 |
| KeyCorridorS3R2 | 32 | 7 | 1 | 1 | 0 | 8.8 | MOVER suelo 104, USAR pared 57, COGER pared 56 |

La cadena aparece en DoorKey (de 32 a 44 de 50) y en Unlock (23 y 26). En UnlockPickup y KeyCorridorS3R1 abre la puerta
(de 19 a 37 de 50), pero la tarea pide coger otro objeto llevando la llave: haría falta soltarla, y que la llave estorba
solo se aprende tras `FALLOS_BLOQUEO` fallos, mientras que el balbuceo prueba cada (verbo, clase, lo que se lleva) una sola
vez. En KeyCorridorS3R2 encuentra la llave en 7 y 12 episodios. No se itera más: la cadena aparece (B5), y probar
«con las manos vacías» soltando lo que se lleva podría soltar la llave antes de abrir la puerta en DoorKey.

### Crafter 31 frente a `main` (`p3b_31`), 100 000 pasos, sin herencia

| Versión | Score | Δ frente a `main` (pp) | IC 95 % pareado | Logros con IC que excluye el 0 |
|---|---|---|---|---|
| Iteración 1 | 21,03 | −0,41 | [−2,22; 1,47] | ninguno |
| Iteración 2 | 21,89 | +0,48 | [−1,41; 2,36] | ninguno |

## Parte C: comprobación previa (código de la iteración 2, 5bc2a75)

- **C1.** Hay éxitos sin manual en el nivel 2 en desarrollo (tabla de la iteración 2). Pasa.
- **C2.** Crafter 31 y 32 frente a `main` (`p3b_31`, `main_7e52808_32`), 690 episodios pareados: Score −0,09 pp, IC 95 %
  [−1,43; 1,13] (límite: baja de más de 0,5 pp). Logros vigilados con McNemar exacta y Holm entre los 22 (mismas
  funciones que `resumen_evaluacion.py --d17-conducta`, que exige 3 semillas): ninguno con p de Holm < 0,05. Pasa. Aviso:
  los cuatro vigilados bajan con p sin corregir < 0,05, en la dirección del fallo de M6:

| Logro | solo rama | solo main | p | p de Holm |
|---|---|---|---|---|
| make_wood_sword | 90 | 131 | 0.0070 | 0.1539 |
| make_wood_pickaxe | 76 | 106 | 0.0313 | 0.6573 |
| place_plant | 103 | 135 | 0.0443 | 0.8853 |
| collect_sapling | 101 | 132 | 0.0491 | 0.9336 |
| collect_wood | 29 | 47 | 0.0505 | 0.9336 |

- **C3.** Barrido de hambre (`herramientas/barrido_hambre.py`, semillas 1–50) frente a `main`: mínimo, de 4 a 6 muertes
  por hambre (+2; McNemar p = 0,625); archivos, de 12 a 12. Límite: 4 o más. Pasa.

## Parte D: reglas de la puerta (fijadas antes de medir)

Según `docs/PUERTAS_CONDUCTA.md`, apartado 6, con las semillas de validación **45 y 46** en lugar de 43 y 44. Código medido:
el `ida/` de 5bc2a75. Sin mirar episodios de 45 ni 46.

1. **D1, MiniGrid.** Referencias de `main` (`ida/` de 881a677, igual que `main` en cf67421) con 45 y 46: con manual, sin
   manual y azar, niveles 1 y 2, 200 episodios (`ref6_*`). Fase 1 de la rama (`p6_*`), con y sin manual. `resumen_minigrid.py
   pareada --m6` y `muestra`; fase 2 solo para las NO CONCLUYENTE. Puerta: ninguna tarea INFERIOR; NO CONCLUYENTE según el
   coste tolerado; y éxito sin manual por encima del azar en al menos una tarea del nivel 2.
2. **D2, Crafter.** Rama con las semillas 31, 32 y 33 (100 000 pasos, sin herencia, plazo lógico 40); `resumen_evaluacion.py
   --d17-conducta --alcance paso` frente a `p3b_31`, `main_7e52808_32` y `main_881a677_33`. Las mediciones de 31 y 32 de
   la parte C son del mismo código y se reutilizan.
3. Sin segundo intento con estas semillas.

## Parte D: resultados (5/12/2026)

**Resultado negativo: fallan D1 (KeyCorridorS3R2 con manual, INFERIOR) y D2 (D17 de conducta, NO CUMPLE). Sin segundo
intento; no se fusiona.** Código medido: `ida/` de 5bc2a75 (worktree limpio); referencias de `main` con el `ida/` de
881a677. 0 latidos cortados en todas las mediciones. No se miró ningún episodio de 45 ni 46.

### D1, MiniGrid (45 y 46)

Fase 1, 200 episodios por semilla (400 pares), `datos/evaluacion/minigrid/ref6_*` y `p6_*`; tablas en
`datos/evaluacion/minigrid/p6_pareada_fase1.md`.

- **MEJORA** (McNemar p < 0,05): FourRooms con manual, 54,0 → 77,8 % (+23,7 pp [17,9; 29,4]); sin manual, Empty-16x16
  79,5 → 100 % (+20,5 [16,7; 24,7]), FourRooms 18,0 → 52,0 % (+34,0 [28,4; 39,3]), DoorKey-5x5 0 → 67,0 %,
  DoorKey-6x6 0 → 84,8 %, DoorKey-8x8 0 → 89,8 % y Unlock 0 → 45,8 %.
- **NO INFERIOR**: el resto, salvo KeyCorridorS3R2 con manual.
- **NO CONCLUYENTE** en la fase 1: KeyCorridorS3R2 con manual, 37,8 → 32,8 % (−5,0 pp [−10,1; 0,2]); d = 28,0 %; fase 2
  de 800 episodios por semilla (`p6_muestra_fase2.md`, escrita antes de medirla).
- **Fase 2** (1600 pares, `p6_pareada_fase2.md`): KeyCorridorS3R2 con manual, 37,9 → 32,5 % (−5,4 pp [−8,2; −2,6]),
  McNemar p = 0,0002: **INFERIOR**. Una tarea INFERIOR siempre bloquea (no hay coste tolerado).
- **Criterio de M6** (sin manual por encima del azar en el nivel 2): **cumple** en DoorKey-5x5 (67,0 % [62,2; 71,4]
  frente a 7,5 % [5,3; 10,5]), DoorKey-6x6 (84,8 % frente a 4,2 %), DoorKey-8x8 (89,8 % frente a 2,0 %) y Unlock
  (45,8 % frente a 3,8 %); no en UnlockPickup, KeyCorridorS3R1 ni KeyCorridorS3R2 (0/400).

Diagnóstico de KeyCorridorS3R2 con manual (no verificado con datos de desarrollo de esta tarea): con manual hay metas, y
el balbuceo de curiosidad compite con ellas en el Tribunal cuando hay algo que no se sabe usar a la vista (en S3R2, muchas
paredes y puertas); el tope de pasos de la tarea castiga cada latido gastado. En desarrollo, con manual, S3R2 dio 21 y 18
(M6) frente a 22 y 20 (4c) de 50.

### D2, Crafter (D17 de conducta por paso)

`resumen_evaluacion.py --d17-conducta --alcance paso`: `m6b_crafter_it2_31`, `m6b_crafter_it2_32` y `m6b_crafter_33`
frente a `p3b_31`, `main_7e52808_32` y `main_881a677_33` (cf67421); 1035 pares.

| Medida | Valor |
|---|---|
| Score | 20,97 % (rama) frente a 21,53 % (`main`) |
| Δ | −0,57 pp |
| IC 95 % pareado | [−1,65; 0,56] |
| Regla | Δ ≥ −0,3 y límite inferior ≥ −1,5 |
| **Veredicto** | **NO CUMPLE** |

Logros que bajan con p de Holm < 0,05: `make_wood_sword` −6,18 pp [−9,66; −2,80] (p de Holm 0,011) y `place_plant`
−5,60 pp [−9,08; −2,22] (0,045). O22 con IC que excluye el 0: `core.amplitud_agotada` +1,26 % [0,36; 2,08] y
`core.uso_plazo` +0,004 % [0,002; 0,006].

Diagnóstico de los dos logros. En Crafter el balbuceo de curiosidad casi no actúa: en una sonda de 20 000 pasos (semilla
31) gana 33 latidos de 19 392 (0,5 por vida, dos tercios en los 100 primeros), y la intención «saber» la ocupa
`estudiar` en el 96 % de los latidos. La bajada no viene de las pruebas. Atribución en desarrollo (31 y 32, pareada):
4c − `main`, `make_wood_sword` −3,1 pp y `place_plant` −2,7; M6b − 4c, −3,4 y −2,7; M6b − M6 (31–33), −0,6 y +1,1
(Score +0,29 [−0,62; 1,23]). La mitad de la bajada es del 4c (parte A: el cambio de la exploración en los primeros 100
latidos y la divergencia de la vida) y la otra mitad aparece ya con M6, sin que esté aislado qué pieza la causa.

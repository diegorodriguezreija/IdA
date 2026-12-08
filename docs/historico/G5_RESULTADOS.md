# Resultados de G5 (MiniGrid, bloques A y B)

- Commit medido en `main`: `6914c29` (cabecera JSON `87fa485`, con `docs/historico/PROTOCOLO_G5.md` apartado 7 actualizado; `git diff 6914c29 87fa485 -- ida/ herramientas/` vacío).
- Semillas: `3000–3009` (`--semilla-reservada`), 100 episodios por semilla (1000 por tarea y configuración), `--plazo-logico 40`, `--latidos-por-paso 20`, arquetipo `Equilibrado`, sin herencia.
- Integridad: 0 latidos cortados en los 120 ficheros del bloque A y los 60 ficheros del bloque B.
- Exclusiones fijadas en `docs/historico/PROTOCOLO_G5.md` apartado 7: `MemoryS7` y `MemoryS13Random` (nivel 4), bloque C (4.2b) y bloque D (5.1b).
- Cálculo: tasas, Wilson, McNemar exacto y Newcombe 1998a/1998b con `herramientas/resumen_minigrid.py`; ajuste de Holm-Bonferroni sobre 15 tareas y agregación por semilla con Python del entorno virtual.

## Bloque A · Evaluación reservada (`3000–3009`)

### 1. Tasas, dispersión entre semillas, pasos y causa de fin

| Grupo | Tarea | Config. | Éxitos | Tasa [IC 95 % Wilson] | Media ± DT (semillas) | Pasos éxito | Causa fin predominante |
|---|---|---|---:|---:|---:|---:|---|
| Des. N1 | `Empty-5x5` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 7,8 | meta (1000/1000) |
| Des. N1 | `Empty-5x5` | sin_manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 11,0 | meta (1000/1000) |
| Des. N1 | `Empty-5x5` | azar | 389/1000 | 38,9 % [35,9; 42,0] | 38,9 ± 4,7 % | 59,1 | tiempo (611/1000) |
| Des. N1 | `Empty-8x8` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 20,1 | meta (1000/1000) |
| Des. N1 | `Empty-8x8` | sin_manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 17,0 | meta (1000/1000) |
| Des. N1 | `Empty-8x8` | azar | 214/1000 | 21,4 % [19,0; 24,0] | 21,4 ± 3,6 % | 172,0 | tiempo (786/1000) |
| Des. N1 | `Empty-16x16` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 43,0 | meta (1000/1000) |
| Des. N1 | `Empty-16x16` | sin_manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 75,6 | meta (1000/1000) |
| Des. N1 | `Empty-16x16` | azar | 106/1000 | 10,6 % [8,8; 12,7] | 10,6 ± 2,2 % | 711,0 | tiempo (894/1000) |
| Des. N1 | `FourRooms` | manual | 746/1000 | 74,6 % [71,8; 77,2] | 74,6 ± 4,7 % | 44,5 | meta (746/1000); fallo: tiempo (254) |
| Des. N1 | `FourRooms` | sin_manual | 514/1000 | 51,4 % [48,3; 54,5] | 51,4 ± 4,8 % | 34,4 | meta (514/1000); fallo: tiempo (486) |
| Des. N1 | `FourRooms` | azar | 32/1000 | 3,2 % [2,3; 4,5] | 3,2 ± 1,5 % | 41,6 | tiempo (968/1000) |
| Des. N2 | `DoorKey-5x5` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 19,2 | meta (1000/1000) |
| Des. N2 | `DoorKey-5x5` | sin_manual | 705/1000 | 70,5 % [67,6; 73,2] | 70,5 ± 3,3 % | 136,3 | meta (705/1000); fallo: tiempo (295) |
| Des. N2 | `DoorKey-5x5` | azar | 89/1000 | 8,9 % [7,3; 10,8] | 8,9 ± 2,2 % | 168,2 | tiempo (911/1000) |
| Des. N2 | `DoorKey-6x6` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 25,7 | meta (1000/1000) |
| Des. N2 | `DoorKey-6x6` | sin_manual | 846/1000 | 84,6 % [82,2; 86,7] | 84,6 ± 4,7 % | 158,6 | meta (846/1000); fallo: tiempo (154) |
| Des. N2 | `DoorKey-6x6` | azar | 39/1000 | 3,9 % [2,9; 5,3] | 3,9 ± 1,9 % | 255,0 | tiempo (961/1000) |
| Des. N2 | `DoorKey-8x8` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 34,1 | meta (1000/1000) |
| Des. N2 | `DoorKey-8x8` | sin_manual | 885/1000 | 88,5 % [86,4; 90,3] | 88,5 ± 4,8 % | 224,5 | meta (885/1000); fallo: tiempo (115) |
| Des. N2 | `DoorKey-8x8` | azar | 22/1000 | 2,2 % [1,5; 3,3] | 2,2 ± 1,3 % | 415,0 | tiempo (978/1000) |
| Des. N2 | `Unlock` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 12,4 | objetivo (1000/1000) |
| Des. N2 | `Unlock` | sin_manual | 459/1000 | 45,9 % [42,8; 49,0] | 45,9 ± 3,4 % | 157,7 | tiempo (541/1000) |
| Des. N2 | `Unlock` | azar | 47/1000 | 4,7 % [3,6; 6,2] | 4,7 ± 2,8 % | 162,4 | tiempo (953/1000) |
| Des. N2 | `UnlockPickup` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 27,7 | objetivo (1000/1000) |
| Des. N2 | `UnlockPickup` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Des. N2 | `UnlockPickup` | azar | 1/1000 | 0,1 % [0,0; 0,6] | 0,1 ± 0,3 % | 176,0 | tiempo (999/1000) |
| Des. N2 | `KeyCorridorS3R1` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 45,0 | objetivo (1000/1000) |
| Des. N2 | `KeyCorridorS3R1` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Des. N2 | `KeyCorridorS3R1` | azar | 48/1000 | 4,8 % [3,6; 6,3] | 4,8 ± 2,0 % | 219,9 | tiempo (952/1000) |
| Des. N2 | `KeyCorridorS3R2` | manual | 366/1000 | 36,6 % [33,7; 39,6] | 36,6 ± 3,8 % | 179,2 | tiempo (634/1000) |
| Des. N2 | `KeyCorridorS3R2` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Des. N2 | `KeyCorridorS3R2` | azar | 4/1000 | 0,4 % [0,2; 1,0] | 0,4 ± 0,5 % | 222,5 | tiempo (996/1000) |
| Des. N3 | `LavaGapS7` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 24,7 | meta (1000/1000) |
| Des. N3 | `LavaGapS7` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | lava (1000/1000) |
| Des. N3 | `LavaGapS7` | azar | 27/1000 | 2,7 % [1,9; 3,9] | 2,7 ± 1,6 % | 110,6 | lava (844/1000) |
| Des. N3 | `DistShift1` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 25,8 | meta (1000/1000) |
| Des. N3 | `DistShift1` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | lava (1000/1000) |
| Des. N3 | `DistShift1` | azar | 21/1000 | 2,1 % [1,4; 3,2] | 2,1 ± 1,5 % | 165,9 | lava (848/1000) |
| Des. N3 | `DistShift2` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 21,4 | meta (1000/1000) |
| Des. N3 | `DistShift2` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | lava (1000/1000) |
| Des. N3 | `DistShift2` | azar | 29/1000 | 2,9 % [2,0; 4,1] | 2,9 ± 2,5 % | 138,9 | lava (897/1000) |
| Des. N3 | `Dynamic-Obstacles-8x8` | manual | 956/1000 | 95,6 % [94,1; 96,7] | 95,6 ± 2,4 % | 28,2 | meta (956/1000); fallo: otra (44) |
| Des. N3 | `Dynamic-Obstacles-8x8` | sin_manual | 956/1000 | 95,6 % [94,1; 96,7] | 95,6 ± 2,4 % | 37,0 | meta (956/1000); fallo: otra (44) |
| Des. N3 | `Dynamic-Obstacles-8x8` | azar | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | otra (1000/1000) |
| Reservada | `MultiRoom-N2-S4` | manual | 29/1000 | 2,9 % [2,0; 4,1] | 2,9 ± 1,0 % | 32,1 | tiempo (971/1000) |
| Reservada | `MultiRoom-N2-S4` | sin_manual | 71/1000 | 7,1 % [5,7; 8,9] | 7,1 ± 2,8 % | 30,7 | tiempo (929/1000) |
| Reservada | `MultiRoom-N2-S4` | azar | 29/1000 | 2,9 % [2,0; 4,1] | 2,9 ± 1,3 % | 23,2 | tiempo (971/1000) |
| Reservada | `DoorKey-16x16` | manual | 991/1000 | 99,1 % [98,3; 99,5] | 99,1 ± 1,1 % | 95,3 | meta (991/1000); fallo: tiempo (9) |
| Reservada | `DoorKey-16x16` | sin_manual | 938/1000 | 93,8 % [92,1; 95,1] | 93,8 ± 2,3 % | 394,5 | meta (938/1000); fallo: tiempo (62) |
| Reservada | `DoorKey-16x16` | azar | 4/1000 | 0,4 % [0,2; 1,0] | 0,4 ± 0,5 % | 1789,0 | tiempo (996/1000) |
| Reservada | `KeyCorridorS3R3` | manual | 258/1000 | 25,8 % [23,2; 28,6] | 25,8 ± 6,1 % | 153,0 | tiempo (742/1000) |
| Reservada | `KeyCorridorS3R3` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Reservada | `KeyCorridorS3R3` | azar | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Reservada | `LavaCrossingS9N1` | manual | 998/1000 | 99,8 % [99,3; 99,9] | 99,8 ± 0,6 % | 33,8 | meta (998/1000); fallo: tiempo (2) |
| Reservada | `LavaCrossingS9N1` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | lava (1000/1000) |
| Reservada | `LavaCrossingS9N1` | azar | 9/1000 | 0,9 % [0,5; 1,7] | 0,9 ± 0,7 % | 179,3 | lava (826/1000) |
| Reservada | `ObstructedMaze-1Dl` | manual | 1000/1000 | 100,0 % [99,6; 100,0] | 100,0 ± 0,0 % | 27,8 | objetivo (1000/1000) |
| Reservada | `ObstructedMaze-1Dl` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Reservada | `ObstructedMaze-1Dl` | azar | 4/1000 | 0,4 % [0,2; 1,0] | 0,4 ± 0,8 % | 234,5 | tiempo (996/1000) |
| Reservada | `BlockedUnlockPickup` | manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Reservada | `BlockedUnlockPickup` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Reservada | `BlockedUnlockPickup` | azar | 1/1000 | 0,1 % [0,0; 0,6] | 0,1 ± 0,3 % | 518,0 | tiempo (999/1000) |
| Reservada | `LockedRoom` | manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Reservada | `LockedRoom` | sin_manual | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |
| Reservada | `LockedRoom` | azar | 0/1000 | 0,0 % [0,0; 0,4] | 0,0 ± 0,0 % | — | tiempo (1000/1000) |

### 2. Regla 2.4 · Comparación frente al azar y transferencia

Regla 2.4: «por encima del azar» si el límite inferior del IC 95 % de Wilson de IdA supera el límite superior del IC 95 % de Wilson del azar.

| Grupo | Tarea | Azar [IC 95 %] | Manual [IC 95 %] | > azar (manual) | Sin manual [IC 95 %] | > azar (sin manual) | Nota |
|---|---|---:|---:|:---:|---:|:---:|---|
| Des. N1 | `Empty-5x5` | 38,9 % [35,9; 42,0] | 100,0 % [99,6; 100,0] | sí | 100,0 % [99,6; 100,0] | sí |  |
| Des. N1 | `Empty-8x8` | 21,4 % [19,0; 24,0] | 100,0 % [99,6; 100,0] | sí | 100,0 % [99,6; 100,0] | sí |  |
| Des. N1 | `Empty-16x16` | 10,6 % [8,8; 12,7] | 100,0 % [99,6; 100,0] | sí | 100,0 % [99,6; 100,0] | sí |  |
| Des. N1 | `FourRooms` | 3,2 % [2,3; 4,5] | 74,6 % [71,8; 77,2] | sí | 51,4 % [48,3; 54,5] | sí |  |
| Des. N2 | `DoorKey-5x5` | 8,9 % [7,3; 10,8] | 100,0 % [99,6; 100,0] | sí | 70,5 % [67,6; 73,2] | sí |  |
| Des. N2 | `DoorKey-6x6` | 3,9 % [2,9; 5,3] | 100,0 % [99,6; 100,0] | sí | 84,6 % [82,2; 86,7] | sí |  |
| Des. N2 | `DoorKey-8x8` | 2,2 % [1,5; 3,3] | 100,0 % [99,6; 100,0] | sí | 88,5 % [86,4; 90,3] | sí |  |
| Des. N2 | `Unlock` | 4,7 % [3,6; 6,2] | 100,0 % [99,6; 100,0] | sí | 45,9 % [42,8; 49,0] | sí |  |
| Des. N2 | `UnlockPickup` | 0,1 % [0,0; 0,6] | 100,0 % [99,6; 100,0] | sí | 0,0 % [0,0; 0,4] | no |  |
| Des. N2 | `KeyCorridorS3R1` | 4,8 % [3,6; 6,3] | 100,0 % [99,6; 100,0] | sí | 0,0 % [0,0; 0,4] | no |  |
| Des. N2 | `KeyCorridorS3R2` | 0,4 % [0,2; 1,0] | 36,6 % [33,7; 39,6] | sí | 0,0 % [0,0; 0,4] | no |  |
| Des. N3 | `LavaGapS7` | 2,7 % [1,9; 3,9] | 100,0 % [99,6; 100,0] | sí | 0,0 % [0,0; 0,4] | no |  |
| Des. N3 | `DistShift1` | 2,1 % [1,4; 3,2] | 100,0 % [99,6; 100,0] | sí | 0,0 % [0,0; 0,4] | no |  |
| Des. N3 | `DistShift2` | 2,9 % [2,0; 4,1] | 100,0 % [99,6; 100,0] | sí | 0,0 % [0,0; 0,4] | no |  |
| Des. N3 | `Dynamic-Obstacles-8x8` | 0,0 % [0,0; 0,4] | 95,6 % [94,1; 96,7] | sí | 95,6 % [94,1; 96,7] | sí |  |
| Reservada | `MultiRoom-N2-S4` | 2,9 % [2,0; 4,1] | 2,9 % [2,0; 4,1] | no | 7,1 % [5,7; 8,9] | sí |  |
| Reservada | `DoorKey-16x16` | 0,4 % [0,2; 1,0] | 99,1 % [98,3; 99,5] | sí | 93,8 % [92,1; 95,1] | sí | Transfiere (manual) |
| Reservada | `KeyCorridorS3R3` | 0,0 % [0,0; 0,4] | 25,8 % [23,2; 28,6] | sí | 0,0 % [0,0; 0,4] | no | Transfiere (manual) |
| Reservada | `LavaCrossingS9N1` | 0,9 % [0,5; 1,7] | 99,8 % [99,3; 99,9] | sí | 0,0 % [0,0; 0,4] | no | Transfiere (manual) |
| Reservada | `ObstructedMaze-1Dl` | 0,4 % [0,2; 1,0] | 100,0 % [99,6; 100,0] | sí | 0,0 % [0,0; 0,4] | no | Nivel 5 (regla 4.2: misión reconocida (0 misiones no reconocidas con manual)) |
| Reservada | `BlockedUnlockPickup` | 0,1 % [0,0; 0,6] | 0,0 % [0,0; 0,4] | no | 0,0 % [0,0; 0,4] | no | Nivel 5 (regla 4.2: misión reconocida (0 misiones no reconocidas con manual), fallo por tiempo) |
| Reservada | `LockedRoom` | 0,0 % [0,0; 0,4] | 0,0 % [0,0; 0,4] | no | 0,0 % [0,0; 0,4] | no | Nivel 5, M09 (regla 4.3) |

### 3. Regla 2.4 · Comparación frente a la referencia de desarrollo (Newcombe no pareada)

Referencias: niveles 1 y 2 frente a B2 del cierre de fase B (`b2_ef9a_*`, semillas 81–84, 800 episodios); nivel 3 frente a validación de G4a (`g4a_n3_*`, semillas 53–54, 400 episodios). «Caída de generalización» si `Δ < -5,0` pp y el límite superior del IC 95 % < 0.

| Nivel | Tarea | Config. | Ref. | G5 (`3000–3009`) | Δ (pp) | IC 95 % Newcombe | Caída gen. |
|---|---|---|---:|---:|---:|---:|:---:|
| N1 | `Empty-5x5` | manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N1 | `Empty-5x5` | sin_manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N1 | `Empty-8x8` | manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N1 | `Empty-8x8` | sin_manual | 799/800 (99,9 %) | 1000/1000 (100,0 %) | 0,1 | [-0,3; 0,7] | no |
| N1 | `Empty-16x16` | manual | 799/800 (99,9 %) | 1000/1000 (100,0 %) | 0,1 | [-0,3; 0,7] | no |
| N1 | `Empty-16x16` | sin_manual | 655/800 (81,9 %) | 1000/1000 (100,0 %) | 18,1 | [15,6; 20,9] | no |
| N1 | `FourRooms` | manual | 385/800 (48,1 %) | 746/1000 (74,6 %) | 26,5 | [22,0; 30,8] | no |
| N1 | `FourRooms` | sin_manual | 137/800 (17,1 %) | 514/1000 (51,4 %) | 34,3 | [30,1; 38,2] | no |
| N2 | `DoorKey-5x5` | manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N2 | `DoorKey-5x5` | sin_manual | 0/800 (0,0 %) | 705/1000 (70,5 %) | 70,5 | [67,6; 73,2] | no |
| N2 | `DoorKey-6x6` | manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N2 | `DoorKey-6x6` | sin_manual | 0/800 (0,0 %) | 846/1000 (84,6 %) | 84,6 | [82,2; 86,7] | no |
| N2 | `DoorKey-8x8` | manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N2 | `DoorKey-8x8` | sin_manual | 0/800 (0,0 %) | 885/1000 (88,5 %) | 88,5 | [86,3; 90,3] | no |
| N2 | `Unlock` | manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N2 | `Unlock` | sin_manual | 0/800 (0,0 %) | 459/1000 (45,9 %) | 45,9 | [42,8; 49,0] | no |
| N2 | `UnlockPickup` | manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N2 | `UnlockPickup` | sin_manual | 0/800 (0,0 %) | 0/1000 (0,0 %) | 0,0 | [-0,5; 0,4] | no |
| N2 | `KeyCorridorS3R1` | manual | 800/800 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 0,5] | no |
| N2 | `KeyCorridorS3R1` | sin_manual | 0/800 (0,0 %) | 0/1000 (0,0 %) | 0,0 | [-0,5; 0,4] | no |
| N2 | `KeyCorridorS3R2` | manual | 48/800 (6,0 %) | 366/1000 (36,6 %) | 30,6 | [27,1; 34,0] | no |
| N2 | `KeyCorridorS3R2` | sin_manual | 0/800 (0,0 %) | 0/1000 (0,0 %) | 0,0 | [-0,5; 0,4] | no |
| N3 | `LavaGapS7` | manual | 400/400 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 1,0] | no |
| N3 | `LavaGapS7` | sin_manual | 0/400 (0,0 %) | 0/1000 (0,0 %) | 0,0 | [-1,0; 0,4] | no |
| N3 | `DistShift1` | manual | 400/400 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 1,0] | no |
| N3 | `DistShift1` | sin_manual | 0/400 (0,0 %) | 0/1000 (0,0 %) | 0,0 | [-1,0; 0,4] | no |
| N3 | `DistShift2` | manual | 400/400 (100,0 %) | 1000/1000 (100,0 %) | 0,0 | [-0,4; 1,0] | no |
| N3 | `DistShift2` | sin_manual | 0/400 (0,0 %) | 0/1000 (0,0 %) | 0,0 | [-1,0; 0,4] | no |
| N3 | `Dynamic-Obstacles-8x8` | manual | 386/400 (96,5 %) | 956/1000 (95,6 %) | -0,9 | [-2,9; 1,6] | no |
| N3 | `Dynamic-Obstacles-8x8` | sin_manual | 385/400 (96,2 %) | 956/1000 (95,6 %) | -0,7 | [-2,7; 1,9] | no |

## Bloque B · Curva de ablación del manual (`3000–3009`, 15 tareas de desarrollo)

### 1. 100 % frente a 50 % (corte semántico)

Diferencia = 100 % − 50 %. Regla 3.3: «El conocimiento instrumental aporta» si 100 % > 50 % con p de Holm < 0,05.

| Tarea | Cond. A | Cond. B | b (solo A) | c (solo B) | Δ (pp) | IC 95 % Newcombe 1998b | McNemar p | Holm p | Regla 3.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Empty-5x5` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `Empty-8x8` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `Empty-16x16` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `FourRooms` | 746/1000 (74,6 %) | 746/1000 (74,6 %) | 0 | 0 | 0,0 | [-0,3; 0,3] | 1,0000 | 1,0000 | — |
| `DoorKey-5x5` | 1000/1000 (100,0 %) | 585/1000 (58,5 %) | 415 | 0 | 41,5 | [38,5; 44,6] | <0,0001 | <0,0001 | El conocimiento instrumental aporta |
| `DoorKey-6x6` | 1000/1000 (100,0 %) | 553/1000 (55,3 %) | 447 | 0 | 44,7 | [41,6; 47,8] | <0,0001 | <0,0001 | El conocimiento instrumental aporta |
| `DoorKey-8x8` | 1000/1000 (100,0 %) | 452/1000 (45,2 %) | 548 | 0 | 54,8 | [51,7; 57,9] | <0,0001 | <0,0001 | El conocimiento instrumental aporta |
| `Unlock` | 1000/1000 (100,0 %) | 15/1000 (1,5 %) | 985 | 0 | 98,5 | [97,5; 99,1] | <0,0001 | <0,0001 | El conocimiento instrumental aporta |
| `UnlockPickup` | 1000/1000 (100,0 %) | 49/1000 (4,9 %) | 951 | 0 | 95,1 | [93,5; 96,3] | <0,0001 | <0,0001 | El conocimiento instrumental aporta |
| `KeyCorridorS3R1` | 1000/1000 (100,0 %) | 327/1000 (32,7 %) | 673 | 0 | 67,3 | [64,3; 70,1] | <0,0001 | <0,0001 | El conocimiento instrumental aporta |
| `KeyCorridorS3R2` | 366/1000 (36,6 %) | 1/1000 (0,1 %) | 365 | 0 | 36,5 | [33,5; 39,5] | <0,0001 | <0,0001 | El conocimiento instrumental aporta |
| `LavaGapS7` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `DistShift1` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `DistShift2` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `Dynamic-Obstacles-8x8` | 956/1000 (95,6 %) | 956/1000 (95,6 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |

### 2. 50 % frente a 0 % (sin manual)

Diferencia = 50 % − 0 %. Regla 3.3: «La señal de misión y los invariantes aportan» si 50 % > 0 % con p de Holm < 0,05.

| Tarea | Cond. A | Cond. B | b (solo A) | c (solo B) | Δ (pp) | IC 95 % Newcombe 1998b | McNemar p | Holm p | Regla 3.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Empty-5x5` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `Empty-8x8` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `Empty-16x16` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `FourRooms` | 746/1000 (74,6 %) | 514/1000 (51,4 %) | 251 | 19 | 23,2 | [20,3; 26,1] | <0,0001 | <0,0001 | La señal de misión y los invariantes aportan |
| `DoorKey-5x5` | 585/1000 (58,5 %) | 705/1000 (70,5 %) | 133 | 253 | -12,0 | [-15,8; -8,2] | <0,0001 | <0,0001 | — |
| `DoorKey-6x6` | 553/1000 (55,3 %) | 846/1000 (84,6 %) | 65 | 358 | -29,3 | [-32,8; -25,6] | <0,0001 | <0,0001 | — |
| `DoorKey-8x8` | 452/1000 (45,2 %) | 885/1000 (88,5 %) | 27 | 460 | -43,3 | [-46,6; -39,8] | <0,0001 | <0,0001 | — |
| `Unlock` | 15/1000 (1,5 %) | 459/1000 (45,9 %) | 7 | 451 | -44,4 | [-47,5; -41,2] | <0,0001 | <0,0001 | — |
| `UnlockPickup` | 49/1000 (4,9 %) | 0/1000 (0,0 %) | 49 | 0 | 4,9 | [3,7; 6,4] | <0,0001 | <0,0001 | La señal de misión y los invariantes aportan |
| `KeyCorridorS3R1` | 327/1000 (32,7 %) | 0/1000 (0,0 %) | 327 | 0 | 32,7 | [29,8; 35,7] | <0,0001 | <0,0001 | La señal de misión y los invariantes aportan |
| `KeyCorridorS3R2` | 1/1000 (0,1 %) | 0/1000 (0,0 %) | 1 | 0 | 0,1 | [-0,3; 0,6] | 1,0000 | 1,0000 | — |
| `LavaGapS7` | 1000/1000 (100,0 %) | 0/1000 (0,0 %) | 1000 | 0 | 100,0 | [99,5; 100,0] | <0,0001 | <0,0001 | La señal de misión y los invariantes aportan |
| `DistShift1` | 1000/1000 (100,0 %) | 0/1000 (0,0 %) | 1000 | 0 | 100,0 | [99,5; 100,0] | <0,0001 | <0,0001 | La señal de misión y los invariantes aportan |
| `DistShift2` | 1000/1000 (100,0 %) | 0/1000 (0,0 %) | 1000 | 0 | 100,0 | [99,5; 100,0] | <0,0001 | <0,0001 | La señal de misión y los invariantes aportan |
| `Dynamic-Obstacles-8x8` | 956/1000 (95,6 %) | 956/1000 (95,6 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |

### 3. Hecho falso (`P02` invertido) frente a 100 %

Diferencia = falso − 100 %. Regla 3.3: «Un hecho falso perjudica» si falso < 100 % con p de Holm < 0,05.

| Tarea | Cond. A | Cond. B | b (solo A) | c (solo B) | Δ (pp) | IC 95 % Newcombe 1998b | McNemar p | Holm p | Regla 3.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Empty-5x5` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `Empty-8x8` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `Empty-16x16` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `FourRooms` | 746/1000 (74,6 %) | 746/1000 (74,6 %) | 0 | 0 | 0,0 | [-0,3; 0,3] | 1,0000 | 1,0000 | — |
| `DoorKey-5x5` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `DoorKey-6x6` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `DoorKey-8x8` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `Unlock` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `UnlockPickup` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `KeyCorridorS3R1` | 1000/1000 (100,0 %) | 1000/1000 (100,0 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |
| `KeyCorridorS3R2` | 366/1000 (36,6 %) | 366/1000 (36,6 %) | 0 | 0 | 0,0 | [-0,2; 0,2] | 1,0000 | 1,0000 | — |
| `LavaGapS7` | 38/1000 (3,8 %) | 1000/1000 (100,0 %) | 0 | 962 | -96,2 | [-97,2; -94,8] | <0,0001 | <0,0001 | Un hecho falso perjudica |
| `DistShift1` | 1/1000 (0,1 %) | 1000/1000 (100,0 %) | 0 | 999 | -99,9 | [-100,0; -99,3] | <0,0001 | <0,0001 | Un hecho falso perjudica |
| `DistShift2` | 31/1000 (3,1 %) | 1000/1000 (100,0 %) | 0 | 969 | -96,9 | [-97,8; -95,6] | <0,0001 | <0,0001 | Un hecho falso perjudica |
| `Dynamic-Obstacles-8x8` | 956/1000 (95,6 %) | 956/1000 (95,6 %) | 0 | 0 | 0,0 | [-0,4; 0,4] | 1,0000 | 1,0000 | — |

# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 47, 48. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-FourRooms-v0 | 193/400 · 48,2 % [43,4; 53,1] | 317/400 · 79,2 % [75,0; 82,9] | 149 | 25 | 0,0000 | 31,0 | [25,1; 36,5] | MEJORA |
| MiniGrid-DoorKey-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 175/400 · 43,8 % [39,0; 48,6] | 160/400 · 40,0 % [35,3; 44,9] | 67 | 82 | 0,2513 | -3,7 | [-9,7; 2,2] | NO CONCLUYENTE |

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 398/400 · 99,5 % [98,2; 99,9] | 400/400 · 100,0 % [99,0; 100,0] | 2 | 0 | 0,5000 | 0,5 | [-0,5; 1,8] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 334/400 · 83,5 % [79,5; 86,8] | 400/400 · 100,0 % [99,0; 100,0] | 66 | 0 | 0,0000 | 16,5 | [13,1; 20,5] | MEJORA |
| MiniGrid-FourRooms-v0 | 69/400 · 17,2 % [13,9; 21,3] | 232/400 · 58,0 % [53,1; 62,7] | 175 | 12 | 0,0000 | 40,8 | [35,2; 45,9] | MEJORA |
| MiniGrid-DoorKey-5x5-v0 | 0/400 · 0,0 % [0,0; 1,0] | 279/400 · 69,8 % [65,1; 74,0] | 279 | 0 | 0,0000 | 69,8 | [65,0; 74,0] | MEJORA |
| MiniGrid-DoorKey-6x6-v0 | 0/400 · 0,0 % [0,0; 1,0] | 343/400 · 85,8 % [82,0; 88,8] | 343 | 0 | 0,0000 | 85,8 | [81,9; 88,8] | MEJORA |
| MiniGrid-DoorKey-8x8-v0 | 0/400 · 0,0 % [0,0; 1,0] | 361/400 · 90,2 % [86,9; 92,8] | 361 | 0 | 0,0000 | 90,2 | [86,8; 92,8] | MEJORA |
| MiniGrid-Unlock-v0 | 0/400 · 0,0 % [0,0; 1,0] | 169/400 · 42,2 % [37,5; 47,1] | 169 | 0 | 0,0000 | 42,2 | [37,4; 47,1] | MEJORA |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |

## Veredicto de la puerta (con manual)

Sin tarea objetivo: no inferioridad en todas las tareas. **NO CUMPLE** (no concluyente en MiniGrid-KeyCorridorS3R2-v0).

Tareas solo en una de las dos versiones (no se comparan): MiniGrid-DoorKey-5x5-v0 (azar), MiniGrid-DoorKey-6x6-v0 (azar), MiniGrid-DoorKey-8x8-v0 (azar), MiniGrid-Empty-16x16-v0 (azar), MiniGrid-Empty-5x5-v0 (azar), MiniGrid-Empty-8x8-v0 (azar), MiniGrid-FourRooms-v0 (azar), MiniGrid-KeyCorridorS3R1-v0 (azar), MiniGrid-KeyCorridorS3R2-v0 (azar), MiniGrid-Unlock-v0 (azar), MiniGrid-UnlockPickup-v0 (azar)

## Criterio de M6 (versión nueva): sin manual por encima del azar

| Tarea | Sin manual | Azar | Lím. inf. sin manual > lím. sup. azar |
|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 160/400 · 40,0 % [35,3; 44,9] | SÍ |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 83/400 · 20,8 % [17,1; 25,0] | SÍ |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 30/400 · 7,5 % [5,3; 10,5] | SÍ |
| MiniGrid-FourRooms-v0 | 232/400 · 58,0 % [53,1; 62,7] | 17/400 · 4,2 % [2,7; 6,7] | SÍ |
| MiniGrid-DoorKey-5x5-v0 | 279/400 · 69,8 % [65,1; 74,0] | 32/400 · 8,0 % [5,7; 11,1] | SÍ |
| MiniGrid-DoorKey-6x6-v0 | 343/400 · 85,8 % [82,0; 88,8] | 27/400 · 6,8 % [4,7; 9,6] | SÍ |
| MiniGrid-DoorKey-8x8-v0 | 361/400 · 90,2 % [86,9; 92,8] | 14/400 · 3,5 % [2,1; 5,8] | SÍ |
| MiniGrid-Unlock-v0 | 169/400 · 42,2 % [37,5; 47,1] | 17/400 · 4,2 % [2,7; 6,7] | SÍ |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 2/400 · 0,5 % [0,1; 1,8] | NO |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 25/400 · 6,2 % [4,3; 9,1] | NO |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 1/400 · 0,2 % [0,0; 1,4] | NO |

# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 43, 44. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-FourRooms-v0 | 213/400 · 53,2 % [48,4; 58,1] | 330/400 · 82,5 % [78,5; 85,9] | 138 | 21 | 0,0000 | 29,2 | [23,6; 34,6] | MEJORA |
| MiniGrid-DoorKey-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 399/400 · 99,8 % [98,6; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 1 | 0 | 1,0000 | 0,2 | [-0,7; 1,4] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 153/400 · 38,2 % [33,6; 43,1] | 155/400 · 38,8 % [34,1; 43,6] | 57 | 55 | 0,9248 | 0,5 | [-4,7; 5,7] | NO INFERIOR |

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 311/400 · 77,8 % [73,4; 81,6] | 400/400 · 100,0 % [99,0; 100,0] | 89 | 0 | 0,0000 | 22,3 | [18,3; 26,6] | MEJORA |
| MiniGrid-FourRooms-v0 | 81/400 · 20,2 % [16,6; 24,5] | 246/400 · 61,5 % [56,6; 66,1] | 180 | 15 | 0,0000 | 41,2 | [35,5; 46,5] | MEJORA |
| MiniGrid-DoorKey-5x5-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |

## Veredicto de la puerta (con manual)

Sin tarea objetivo: no inferioridad en todas las tareas. **CUMPLE**.

Tareas solo en una de las dos versiones (no se comparan): MiniGrid-DoorKey-5x5-v0 (azar), MiniGrid-DoorKey-6x6-v0 (azar), MiniGrid-DoorKey-8x8-v0 (azar), MiniGrid-Empty-16x16-v0 (azar), MiniGrid-Empty-5x5-v0 (azar), MiniGrid-Empty-8x8-v0 (azar), MiniGrid-FourRooms-v0 (azar), MiniGrid-KeyCorridorS3R1-v0 (azar), MiniGrid-KeyCorridorS3R2-v0 (azar), MiniGrid-Unlock-v0 (azar), MiniGrid-UnlockPickup-v0 (azar)

## Criterio de M6 (versión nueva): sin manual por encima del azar

| Tarea | Sin manual | Azar | Lím. inf. sin manual > lím. sup. azar |
|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 166/400 · 41,5 % [36,8; 46,4] | SÍ |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 71/400 · 17,8 % [14,3; 21,8] | SÍ |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 43/400 · 10,8 % [8,1; 14,2] | SÍ |
| MiniGrid-FourRooms-v0 | 246/400 · 61,5 % [56,6; 66,1] | 17/400 · 4,2 % [2,7; 6,7] | SÍ |
| MiniGrid-DoorKey-5x5-v0 | 0/400 · 0,0 % [0,0; 1,0] | 38/400 · 9,5 % [7,0; 12,8] | NO |
| MiniGrid-DoorKey-6x6-v0 | 0/400 · 0,0 % [0,0; 1,0] | 21/400 · 5,2 % [3,5; 7,9] | NO |
| MiniGrid-DoorKey-8x8-v0 | 0/400 · 0,0 % [0,0; 1,0] | 8/400 · 2,0 % [1,0; 3,9] | NO |
| MiniGrid-Unlock-v0 | 0/400 · 0,0 % [0,0; 1,0] | 20/400 · 5,0 % [3,3; 7,6] | NO |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | NO |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 18/400 · 4,5 % [2,9; 7,0] | NO |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 4/400 · 1,0 % [0,4; 2,5] | NO |

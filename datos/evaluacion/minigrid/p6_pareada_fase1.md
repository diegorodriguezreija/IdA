# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 45, 46. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-FourRooms-v0 | 216/400 · 54,0 % [49,1; 58,8] | 311/400 · 77,8 % [73,4; 81,6] | 128 | 33 | 0,0000 | 23,7 | [17,9; 29,4] | MEJORA |
| MiniGrid-DoorKey-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 399/400 · 99,8 % [98,6; 100,0] | 0 | 1 | 1,0000 | -0,2 | [-1,4; 0,7] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 151/400 · 37,8 % [33,1; 42,6] | 131/400 · 32,8 % [28,3; 37,5] | 46 | 66 | 0,0721 | -5,0 | [-10,1; 0,2] | NO CONCLUYENTE |

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 399/400 · 99,8 % [98,6; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 1 | 0 | 1,0000 | 0,2 | [-0,7; 1,4] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 318/400 · 79,5 % [75,3; 83,2] | 400/400 · 100,0 % [99,0; 100,0] | 82 | 0 | 0,0000 | 20,5 | [16,7; 24,7] | MEJORA |
| MiniGrid-FourRooms-v0 | 72/400 · 18,0 % [14,5; 22,1] | 208/400 · 52,0 % [47,1; 56,9] | 152 | 16 | 0,0000 | 34,0 | [28,4; 39,3] | MEJORA |
| MiniGrid-DoorKey-5x5-v0 | 0/400 · 0,0 % [0,0; 1,0] | 268/400 · 67,0 % [62,2; 71,4] | 268 | 0 | 0,0000 | 67,0 | [62,2; 71,4] | MEJORA |
| MiniGrid-DoorKey-6x6-v0 | 0/400 · 0,0 % [0,0; 1,0] | 339/400 · 84,8 % [80,9; 87,9] | 339 | 0 | 0,0000 | 84,8 | [80,8; 87,9] | MEJORA |
| MiniGrid-DoorKey-8x8-v0 | 0/400 · 0,0 % [0,0; 1,0] | 359/400 · 89,8 % [86,4; 92,4] | 359 | 0 | 0,0000 | 89,8 | [86,3; 92,4] | MEJORA |
| MiniGrid-Unlock-v0 | 0/400 · 0,0 % [0,0; 1,0] | 183/400 · 45,8 % [40,9; 50,6] | 183 | 0 | 0,0000 | 45,8 | [40,8; 50,6] | MEJORA |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |

## Veredicto de la puerta (con manual)

Sin tarea objetivo: no inferioridad en todas las tareas. **NO CUMPLE** (no concluyente en MiniGrid-KeyCorridorS3R2-v0).

Tareas solo en una de las dos versiones (no se comparan): MiniGrid-DoorKey-5x5-v0 (azar), MiniGrid-DoorKey-6x6-v0 (azar), MiniGrid-DoorKey-8x8-v0 (azar), MiniGrid-Empty-16x16-v0 (azar), MiniGrid-Empty-5x5-v0 (azar), MiniGrid-Empty-8x8-v0 (azar), MiniGrid-FourRooms-v0 (azar), MiniGrid-KeyCorridorS3R1-v0 (azar), MiniGrid-KeyCorridorS3R2-v0 (azar), MiniGrid-Unlock-v0 (azar), MiniGrid-UnlockPickup-v0 (azar)

## Criterio de M6 (versión nueva): sin manual por encima del azar

| Tarea | Sin manual | Azar | Lím. inf. sin manual > lím. sup. azar |
|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 144/400 · 36,0 % [31,4; 40,8] | SÍ |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 80/400 · 20,0 % [16,4; 24,2] | SÍ |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 38/400 · 9,5 % [7,0; 12,8] | SÍ |
| MiniGrid-FourRooms-v0 | 208/400 · 52,0 % [47,1; 56,9] | 12/400 · 3,0 % [1,7; 5,2] | SÍ |
| MiniGrid-DoorKey-5x5-v0 | 268/400 · 67,0 % [62,2; 71,4] | 30/400 · 7,5 % [5,3; 10,5] | SÍ |
| MiniGrid-DoorKey-6x6-v0 | 339/400 · 84,8 % [80,9; 87,9] | 17/400 · 4,2 % [2,7; 6,7] | SÍ |
| MiniGrid-DoorKey-8x8-v0 | 359/400 · 89,8 % [86,4; 92,4] | 8/400 · 2,0 % [1,0; 3,9] | SÍ |
| MiniGrid-Unlock-v0 | 183/400 · 45,8 % [40,9; 50,6] | 15/400 · 3,8 % [2,3; 6,1] | SÍ |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | NO |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 21/400 · 5,2 % [3,5; 7,9] | NO |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 3/400 · 0,8 % [0,3; 2,2] | NO |

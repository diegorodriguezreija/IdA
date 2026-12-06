# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 53, 54. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-FourRooms-v0 | 299/400 · 74,8 % [70,3; 78,8] | 299/400 · 74,8 % [70,3; 78,8] | 0 | 0 | 1,0000 | 0,0 | [-0,7; 0,7] | NO INFERIOR |
| MiniGrid-DoorKey-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 159/400 · 39,8 % [35,1; 44,6] | 159/400 · 39,8 % [35,1; 44,6] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-LavaGapS7-v0 | 5/400 · 1,2 % [0,5; 2,9] | 400/400 · 100,0 % [99,0; 100,0] | 395 | 0 | 0,0000 | 98,8 | [96,9; 99,5] | MEJORA |
| MiniGrid-DistShift1-v0 | 4/400 · 1,0 % [0,4; 2,5] | 400/400 · 100,0 % [99,0; 100,0] | 396 | 0 | 0,0000 | 99,0 | [97,2; 99,6] | MEJORA |
| MiniGrid-DistShift2-v0 | 9/400 · 2,2 % [1,2; 4,2] | 400/400 · 100,0 % [99,0; 100,0] | 391 | 0 | 0,0000 | 97,8 | [95,6; 98,8] | MEJORA |
| MiniGrid-Dynamic-Obstacles-8x8-v0 | 90/400 · 22,5 % [18,7; 26,8] | 386/400 · 96,5 % [94,2; 97,9] | 296 | 0 | 0,0000 | 74,0 | [69,3; 78,0] | MEJORA |

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-FourRooms-v0 | 205/400 · 51,2 % [46,4; 56,1] | 205/400 · 51,2 % [46,4; 56,1] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-DoorKey-5x5-v0 | 268/400 · 67,0 % [62,2; 71,4] | 268/400 · 67,0 % [62,2; 71,4] | 0 | 0 | 1,0000 | 0,0 | [-0,6; 0,6] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 355/400 · 88,8 % [85,3; 91,5] | 355/400 · 88,8 % [85,3; 91,5] | 0 | 0 | 1,0000 | 0,0 | [-0,9; 0,9] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 354/400 · 88,5 % [85,0; 91,3] | 354/400 · 88,5 % [85,0; 91,3] | 0 | 0 | 1,0000 | 0,0 | [-0,9; 0,9] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 174/400 · 43,5 % [38,7; 48,4] | 174/400 · 43,5 % [38,7; 48,4] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-LavaGapS7-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DistShift1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DistShift2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Dynamic-Obstacles-8x8-v0 | 106/400 · 26,5 % [22,4; 31,0] | 385/400 · 96,2 % [93,9; 97,7] | 279 | 0 | 0,0000 | 69,8 | [64,9; 73,9] | MEJORA |

## Veredicto de la puerta (con manual)

Sin tarea objetivo: no inferioridad en todas las tareas. **CUMPLE**.

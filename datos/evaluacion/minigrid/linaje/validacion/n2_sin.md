# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 57, 58. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-DoorKey-5x5-v0 | 260/400 · 65,0 % [60,2; 69,5] | 260/400 · 65,0 % [60,2; 69,5] | 0 | 0 | 1,0000 | 0,0 | [-0,6; 0,6] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 350/400 · 87,5 % [83,9; 90,4] | 350/400 · 87,5 % [83,9; 90,4] | 0 | 0 | 1,0000 | 0,0 | [-0,9; 0,9] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 359/400 · 89,8 % [86,4; 92,4] | 359/400 · 89,8 % [86,4; 92,4] | 0 | 0 | 1,0000 | 0,0 | [-0,9; 0,9] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 174/400 · 43,5 % [38,7; 48,4] | 174/400 · 43,5 % [38,7; 48,4] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |

## Veredicto de la puerta (con manual)

**INCOMPLETA:** faltan con manual en las dos versiones: MiniGrid-Empty-5x5-v0, MiniGrid-Empty-8x8-v0, MiniGrid-Empty-16x16-v0, MiniGrid-FourRooms-v0, MiniGrid-DoorKey-5x5-v0, MiniGrid-DoorKey-6x6-v0, MiniGrid-DoorKey-8x8-v0, MiniGrid-Unlock-v0, MiniGrid-UnlockPickup-v0, MiniGrid-KeyCorridorS3R1-v0, MiniGrid-KeyCorridorS3R2-v0, MiniGrid-LavaGapS7-v0, MiniGrid-DistShift1-v0, MiniGrid-DistShift2-v0, MiniGrid-Dynamic-Obstacles-8x8-v0.

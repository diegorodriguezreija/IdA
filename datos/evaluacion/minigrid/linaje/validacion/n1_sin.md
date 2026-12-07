# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 57, 58. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-FourRooms-v0 | 238/400 · 59,5 % [54,6; 64,2] | 238/400 · 59,5 % [54,6; 64,2] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |

## Veredicto de la puerta (con manual)

**INCOMPLETA:** faltan con manual en las dos versiones: MiniGrid-Empty-5x5-v0, MiniGrid-Empty-8x8-v0, MiniGrid-Empty-16x16-v0, MiniGrid-FourRooms-v0, MiniGrid-DoorKey-5x5-v0, MiniGrid-DoorKey-6x6-v0, MiniGrid-DoorKey-8x8-v0, MiniGrid-Unlock-v0, MiniGrid-UnlockPickup-v0, MiniGrid-KeyCorridorS3R1-v0, MiniGrid-KeyCorridorS3R2-v0, MiniGrid-LavaGapS7-v0, MiniGrid-DistShift1-v0, MiniGrid-DistShift2-v0, MiniGrid-Dynamic-Obstacles-8x8-v0.

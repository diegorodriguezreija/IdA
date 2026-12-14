# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 85, 86, 87, 88. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-KeyCorridorS3R2-v0 | 728/2000 · 36,4 % [34,3; 38,5] | 711/2000 · 35,5 % [33,5; 37,7] | 333 | 350 | 0,5404 | -0,9 | [-3,4; 1,7] | NO INFERIOR |

## Veredicto de la puerta (con manual)

**INCOMPLETA:** faltan con manual en las dos versiones: MiniGrid-Empty-5x5-v0, MiniGrid-Empty-8x8-v0, MiniGrid-Empty-16x16-v0, MiniGrid-FourRooms-v0, MiniGrid-DoorKey-5x5-v0, MiniGrid-DoorKey-6x6-v0, MiniGrid-DoorKey-8x8-v0, MiniGrid-Unlock-v0, MiniGrid-UnlockPickup-v0, MiniGrid-KeyCorridorS3R1-v0, MiniGrid-LavaGapS7-v0, MiniGrid-DistShift1-v0, MiniGrid-DistShift2-v0, MiniGrid-Dynamic-Obstacles-8x8-v0.

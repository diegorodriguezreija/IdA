# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 81, 82. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-KeyCorridorS3R2-v0 | 831/2000 · 41,5 % [39,4; 43,7] | 782/2000 · 39,1 % [37,0; 41,3] | 332 | 381 | 0,0722 | -2,4 | [-5,1; 0,2] | NO CONCLUYENTE |

## Veredicto de la puerta (con manual)

**INCOMPLETA:** faltan con manual en las dos versiones: MiniGrid-Empty-5x5-v0, MiniGrid-Empty-8x8-v0, MiniGrid-Empty-16x16-v0, MiniGrid-FourRooms-v0, MiniGrid-DoorKey-5x5-v0, MiniGrid-DoorKey-6x6-v0, MiniGrid-DoorKey-8x8-v0, MiniGrid-Unlock-v0, MiniGrid-UnlockPickup-v0, MiniGrid-KeyCorridorS3R1-v0.

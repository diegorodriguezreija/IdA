# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 41, 42. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 399/400 · 99,8 % [98,6; 100,0] | 0 | 1 | 1,0000 | -0,2 | [-1,4; 0,7] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 333/400 · 83,2 % [79,3; 86,6] | 315/400 · 78,8 % [74,5; 82,5] | 49 | 67 | 0,1141 | -4,5 | [-9,8; 0,8] | NO CONCLUYENTE |
| MiniGrid-FourRooms-v0 | 81/400 · 20,2 % [16,6; 24,5] | 75/400 · 18,8 % [15,2; 22,9] | 53 | 59 | 0,6368 | -1,5 | [-6,7; 3,7] | NO CONCLUYENTE |
| MiniGrid-DoorKey-5x5-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |

## Veredicto de la puerta (con manual)

**INCOMPLETA:** faltan con manual en las dos versiones: MiniGrid-Empty-5x5-v0, MiniGrid-Empty-8x8-v0, MiniGrid-Empty-16x16-v0, MiniGrid-FourRooms-v0, MiniGrid-DoorKey-5x5-v0, MiniGrid-DoorKey-6x6-v0, MiniGrid-DoorKey-8x8-v0, MiniGrid-Unlock-v0, MiniGrid-UnlockPickup-v0, MiniGrid-KeyCorridorS3R1-v0, MiniGrid-KeyCorridorS3R2-v0.

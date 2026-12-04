# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 41, 42. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp.

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 400/400 · 100,0 % [99,0; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 329/400 · 82,2 % [78,2; 85,7] | 333/400 · 83,2 % [79,3; 86,6] | 58 | 54 | 0,7770 | 1,0 | [-4,2; 6,2] | NO INFERIOR |
| MiniGrid-FourRooms-v0 | 85/400 · 21,2 % [17,5; 25,5] | 81/400 · 20,2 % [16,6; 24,5] | 12 | 16 | 0,5716 | -1,0 | [-3,7; 1,7] | NO INFERIOR |
| MiniGrid-DoorKey-5x5-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 0/400 · 0,0 % [0,0; 1,0] | 0/400 · 0,0 % [0,0; 1,0] | 0 | 0 | 1,0000 | 0,0 | [-1,0; 1,0] | NO INFERIOR |

## Veredicto de la puerta (con manual)

**INCOMPLETA:** faltan con manual en las dos versiones: MiniGrid-Empty-5x5-v0, MiniGrid-Empty-8x8-v0, MiniGrid-Empty-16x16-v0, MiniGrid-FourRooms-v0, MiniGrid-DoorKey-5x5-v0, MiniGrid-DoorKey-6x6-v0, MiniGrid-DoorKey-8x8-v0, MiniGrid-Unlock-v0, MiniGrid-UnlockPickup-v0, MiniGrid-KeyCorridorS3R1-v0, MiniGrid-KeyCorridorS3R2-v0.

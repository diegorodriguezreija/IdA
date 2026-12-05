# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 81, 82, 83, 84. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 799/800 · 99,9 % [99,3; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 1 | 0 | 1,0000 | 0,1 | [-0,4; 0,7] | NO INFERIOR |
| MiniGrid-FourRooms-v0 | 385/800 · 48,1 % [44,7; 51,6] | 622/800 · 77,8 % [74,7; 80,5] | 274 | 37 | 0,0000 | 29,6 | [25,7; 33,4] | MEJORA |
| MiniGrid-DoorKey-5x5-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-DoorKey-6x6-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-DoorKey-8x8-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-Unlock-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-UnlockPickup-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 48/800 · 6,0 % [4,6; 7,9] | 331/800 · 41,4 % [38,0; 44,8] | 300 | 17 | 0,0000 | 35,4 | [31,7; 39,0] | MEJORA |

## Configuración: sin_manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 800/800 · 100,0 % [99,5; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-Empty-8x8-v0 | 799/800 · 99,9 % [99,3; 100,0] | 800/800 · 100,0 % [99,5; 100,0] | 1 | 0 | 1,0000 | 0,1 | [-0,4; 0,7] | NO INFERIOR |
| MiniGrid-Empty-16x16-v0 | 655/800 · 81,9 % [79,1; 84,4] | 800/800 · 100,0 % [99,5; 100,0] | 145 | 0 | 0,0000 | 18,1 | [15,6; 20,9] | MEJORA |
| MiniGrid-FourRooms-v0 | 137/800 · 17,1 % [14,7; 19,9] | 434/800 · 54,2 % [50,8; 57,7] | 328 | 31 | 0,0000 | 37,1 | [33,2; 40,9] | MEJORA |
| MiniGrid-DoorKey-5x5-v0 | 0/800 · 0,0 % [0,0; 0,5] | 558/800 · 69,8 % [66,5; 72,8] | 558 | 0 | 0,0000 | 69,8 | [66,4; 72,8] | MEJORA |
| MiniGrid-DoorKey-6x6-v0 | 0/800 · 0,0 % [0,0; 0,5] | 678/800 · 84,8 % [82,1; 87,1] | 678 | 0 | 0,0000 | 84,8 | [82,1; 87,1] | MEJORA |
| MiniGrid-DoorKey-8x8-v0 | 0/800 · 0,0 % [0,0; 0,5] | 692/800 · 86,5 % [84,0; 88,7] | 692 | 0 | 0,0000 | 86,5 | [83,9; 88,7] | MEJORA |
| MiniGrid-Unlock-v0 | 0/800 · 0,0 % [0,0; 0,5] | 351/800 · 43,9 % [40,5; 47,3] | 351 | 0 | 0,0000 | 43,9 | [40,4; 47,3] | MEJORA |
| MiniGrid-UnlockPickup-v0 | 0/800 · 0,0 % [0,0; 0,5] | 0/800 · 0,0 % [0,0; 0,5] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R1-v0 | 0/800 · 0,0 % [0,0; 0,5] | 0/800 · 0,0 % [0,0; 0,5] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |
| MiniGrid-KeyCorridorS3R2-v0 | 0/800 · 0,0 % [0,0; 0,5] | 0/800 · 0,0 % [0,0; 0,5] | 0 | 0 | 1,0000 | 0,0 | [-0,5; 0,5] | NO INFERIOR |

## Veredicto de la puerta (con manual)

Sin tarea objetivo: no inferioridad en todas las tareas. **CUMPLE**.

# Sobreajuste de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 5)

Desarrollo: semilla 31. Validación: semillas 41, 42 (agregadas). Control: semilla 32 (no decide).
Configuración fija: plazo lógico 40, 20 latidos por paso, sin herencia. IC 95 % de Wilson (z = 1,96).

## Configuración: manual

| Tarea | Desarrollo (31) | Validación | Control (32) | Caída 31 − validación (pp) | IC 95 % Newcombe 1998a | Veredicto |
|---|---|---|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-Empty-8x8-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-Empty-16x16-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-FourRooms-v0 | 27/50 · 54,0 % [40,4; 67,0] | 200/400 · 50,0 % [45,1; 54,9] | 94/200 · 47,0 % [40,2; 53,9] | 4,0 | [-10,4; 17,9] | NO |
| MiniGrid-DoorKey-5x5-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-DoorKey-6x6-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-DoorKey-8x8-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-Unlock-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-UnlockPickup-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-KeyCorridorS3R1-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] | 0,0 | [-7,1; 1,0] | NO |
| MiniGrid-KeyCorridorS3R2-v0 | 1/50 · 2,0 % [0,4; 10,5] | 24/400 · 6,0 % [4,1; 8,8] | 15/200 · 7,5 % [4,6; 12,0] | -4,0 | [-7,2; 4,7] | NO |

## Configuración: sin_manual

| Tarea | Desarrollo (31) | Validación | Control (32) |
|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] |
| MiniGrid-Empty-8x8-v0 | 50/50 · 100,0 % [92,9; 100,0] | 400/400 · 100,0 % [99,0; 100,0] | 200/200 · 100,0 % [98,1; 100,0] |
| MiniGrid-Empty-16x16-v0 | 34/50 · 68,0 % [54,2; 79,2] | 329/400 · 82,2 % [78,2; 85,7] | 164/200 · 82,0 % [76,1; 86,7] |
| MiniGrid-FourRooms-v0 | 12/50 · 24,0 % [14,3; 37,4] | 85/400 · 21,2 % [17,5; 25,5] | 38/200 · 19,0 % [14,2; 25,0] |
| MiniGrid-DoorKey-5x5-v0 | 0/50 · 0,0 % [0,0; 7,1] | 0/400 · 0,0 % [0,0; 1,0] | 0/200 · 0,0 % [0,0; 1,9] |
| MiniGrid-DoorKey-6x6-v0 | 0/50 · 0,0 % [0,0; 7,1] | 0/400 · 0,0 % [0,0; 1,0] | 0/200 · 0,0 % [0,0; 1,9] |
| MiniGrid-DoorKey-8x8-v0 | 0/50 · 0,0 % [0,0; 7,1] | 0/400 · 0,0 % [0,0; 1,0] | 0/200 · 0,0 % [0,0; 1,9] |
| MiniGrid-Unlock-v0 | 0/50 · 0,0 % [0,0; 7,1] | 0/400 · 0,0 % [0,0; 1,0] | 0/200 · 0,0 % [0,0; 1,9] |
| MiniGrid-UnlockPickup-v0 | 0/50 · 0,0 % [0,0; 7,1] | 0/400 · 0,0 % [0,0; 1,0] | 0/200 · 0,0 % [0,0; 1,9] |
| MiniGrid-KeyCorridorS3R1-v0 | 0/50 · 0,0 % [0,0; 7,1] | 0/400 · 0,0 % [0,0; 1,0] | 0/200 · 0,0 % [0,0; 1,9] |
| MiniGrid-KeyCorridorS3R2-v0 | 0/50 · 0,0 % [0,0; 7,1] | 0/400 · 0,0 % [0,0; 1,0] | 0/200 · 0,0 % [0,0; 1,9] |

## Configuración: azar

| Tarea | Desarrollo (31) | Validación | Control (32) |
|---|---|---|---|
| MiniGrid-Empty-5x5-v0 | 28/50 · 56,0 % [42,3; 68,8] | 175/400 · 43,8 % [39,0; 48,6] | 78/200 · 39,0 % [32,5; 45,9] |
| MiniGrid-Empty-8x8-v0 | 20/50 · 40,0 % [27,6; 53,8] | 77/400 · 19,2 % [15,7; 23,4] | 33/200 · 16,5 % [12,0; 22,3] |
| MiniGrid-Empty-16x16-v0 | 6/50 · 12,0 % [5,6; 23,8] | 35/400 · 8,8 % [6,4; 11,9] | 24/200 · 12,0 % [8,2; 17,2] |
| MiniGrid-FourRooms-v0 | 1/50 · 2,0 % [0,4; 10,5] | 10/400 · 2,5 % [1,4; 4,5] | 5/200 · 2,5 % [1,1; 5,7] |
| MiniGrid-DoorKey-5x5-v0 | 3/50 · 6,0 % [2,1; 16,2] | 46/400 · 11,5 % [8,7; 15,0] | 15/200 · 7,5 % [4,6; 12,0] |
| MiniGrid-DoorKey-6x6-v0 | 4/50 · 8,0 % [3,2; 18,8] | 24/400 · 6,0 % [4,1; 8,8] | 10/200 · 5,0 % [2,7; 9,0] |
| MiniGrid-DoorKey-8x8-v0 | 3/50 · 6,0 % [2,1; 16,2] | 10/400 · 2,5 % [1,4; 4,5] | 4/200 · 2,0 % [0,8; 5,0] |
| MiniGrid-Unlock-v0 | 3/50 · 6,0 % [2,1; 16,2] | 23/400 · 5,8 % [3,9; 8,5] | 8/200 · 4,0 % [2,0; 7,7] |
| MiniGrid-UnlockPickup-v0 | 0/50 · 0,0 % [0,0; 7,1] | 2/400 · 0,5 % [0,1; 1,8] | 0/200 · 0,0 % [0,0; 1,9] |
| MiniGrid-KeyCorridorS3R1-v0 | 2/50 · 4,0 % [1,1; 13,5] | 18/400 · 4,5 % [2,9; 7,0] | 8/200 · 4,0 % [2,0; 7,7] |
| MiniGrid-KeyCorridorS3R2-v0 | 0/50 · 0,0 % [0,0; 7,1] | 1/400 · 0,2 % [0,0; 1,4] | 0/200 · 0,0 % [0,0; 1,9] |

## Veredicto de la puerta

**SIN SOBREAJUSTE** en ninguna tarea: la puerta se cumple y las cifras oficiales de MiniGrid pasan a ser las de validación (apartado 5).

Ficheros: g3b_final_manual_31.json, g3b_final_sin_manual_31.json, g3b_final_azar_31.json, g3b_final_g1_manual_31.json, g3b_final_g1_sin_manual_31.json, g3b_final_g1_azar_31.json, p2_manual_n1_41.json, p2_sin_manual_n1_41.json, p2_azar_n1_41.json, p2_manual_n2_41.json, p2_sin_manual_n2_41.json, p2_azar_n2_41.json, p2_manual_n1_42.json, p2_sin_manual_n1_42.json, p2_azar_n1_42.json, p2_manual_n2_42.json, p2_sin_manual_n2_42.json, p2_azar_n2_42.json, p2_manual_n1_32.json, p2_sin_manual_n1_32.json, p2_azar_n1_32.json, p2_manual_n2_32.json, p2_sin_manual_n2_32.json, p2_azar_n2_32.json

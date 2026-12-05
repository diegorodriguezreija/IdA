# M6: mediciones rápidas de desarrollo en MiniGrid

Paso 5 (M6), `docs/DISENO_M6.md`, apartado 2: tras cada pieza, MiniGrid con las semillas de desarrollo 31 y 32, 50 episodios, niveles 1 y 2, con y sin manual. `herramientas/evaluar_minigrid.py --nivel N --semilla S --episodios 50 --plazo-logico 40 --sin-constantes [--sin-manual]`, cada versión desde un worktree en su commit (main 881a677; 4c b209a47, con el mismo `ida/` que 90ac4ae; M6-1 8a6b7fc; M6-1b 9dd1132; M6-2 df0ba47; M6-2c 355b0a2; M6-3 728cf7f). M6-2b no cambia código (solo test). M6-3 se quitó antes de la validación (e815c86): la versión final de la rama tiene el `ida/` de M6-2c, y su columna es la de la rama en la atribución C1 (main, 4c y rama). Éxitos de 50; «=» indica los 50 episodios idénticos (éxito, pasos y latidos) a la columna anterior. Fecha: 5/12/2026. Los JSON están en esta carpeta.

| Config. | Nivel | Semilla | Tarea | main 881a677 | 4c (b209a47) | M6-1 | M6-1b | M6-2 | M6-2c | M6-3 |
|---|---|---|---|---|---|---|---|---|---|---|
| con manual | 1 | 31 | Empty-5x5 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 1 | 31 | Empty-8x8 | 50 | 50 | 50 = | 50 = | 50 | 50 = | 50 |
| con manual | 1 | 31 | Empty-16x16 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 1 | 31 | FourRooms | 26 | 40 | 40 = | 40 = | 42 | 42 = | 42 |
| con manual | 1 | 32 | Empty-5x5 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 1 | 32 | Empty-8x8 | 50 | 50 | 50 = | 50 = | 50 | 50 = | 50 |
| con manual | 1 | 32 | Empty-16x16 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 1 | 32 | FourRooms | 19 | 40 | 40 = | 40 = | 43 | 43 = | 40 |
| con manual | 2 | 31 | DoorKey-5x5 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 = |
| con manual | 2 | 31 | DoorKey-6x6 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 2 | 31 | DoorKey-8x8 | 50 | 50 | 50 = | 50 = | 50 | 50 = | 50 |
| con manual | 2 | 31 | Unlock | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 2 | 31 | UnlockPickup | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 2 | 31 | KeyCorridorS3R1 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 = |
| con manual | 2 | 31 | KeyCorridorS3R2 | 19 | 22 | 22 = | 22 = | 21 | 21 = | 22 |
| con manual | 2 | 32 | DoorKey-5x5 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 = |
| con manual | 2 | 32 | DoorKey-6x6 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 2 | 32 | DoorKey-8x8 | 50 | 50 | 50 = | 50 = | 50 | 50 = | 50 |
| con manual | 2 | 32 | Unlock | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 2 | 32 | UnlockPickup | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| con manual | 2 | 32 | KeyCorridorS3R1 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 = |
| con manual | 2 | 32 | KeyCorridorS3R2 | 24 | 20 | 20 = | 20 = | 18 | 18 = | 21 |
| sin manual | 1 | 31 | Empty-5x5 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| sin manual | 1 | 31 | Empty-8x8 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| sin manual | 1 | 31 | Empty-16x16 | 36 | 50 | 50 = | 50 = | 50 | 50 = | 50 |
| sin manual | 1 | 31 | FourRooms | 10 | 28 | 28 = | 28 = | 31 | 31 = | 30 |
| sin manual | 1 | 32 | Empty-5x5 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| sin manual | 1 | 32 | Empty-8x8 | 50 | 50 | 50 = | 50 = | 50 = | 50 = | 50 |
| sin manual | 1 | 32 | Empty-16x16 | 38 | 50 | 50 = | 50 = | 50 | 50 = | 50 |
| sin manual | 1 | 32 | FourRooms | 8 | 24 | 24 = | 24 = | 32 | 32 = | 30 |
| sin manual | 2 | 31 | DoorKey-5x5 | 0 | 0 = | 0 = | 0 = | 0 = | 0 = | 0 = |
| sin manual | 2 | 31 | DoorKey-6x6 | 0 | 0 | 0 = | 0 = | 0 | 0 = | 0 |
| sin manual | 2 | 31 | DoorKey-8x8 | 0 | 0 | 0 = | 0 = | 0 | 0 = | 0 |
| sin manual | 2 | 31 | Unlock | 0 | 0 | 0 = | 0 = | 0 = | 0 = | 0 |
| sin manual | 2 | 31 | UnlockPickup | 0 | 0 | 0 = | 0 = | 0 | 0 = | 0 |
| sin manual | 2 | 31 | KeyCorridorS3R1 | 0 | 0 = | 0 = | 0 = | 0 = | 0 = | 0 = |
| sin manual | 2 | 31 | KeyCorridorS3R2 | 0 | 0 | 0 = | 0 = | 0 | 0 = | 0 |
| sin manual | 2 | 32 | DoorKey-5x5 | 0 | 0 = | 0 = | 0 = | 0 = | 0 = | 0 = |
| sin manual | 2 | 32 | DoorKey-6x6 | 0 | 0 | 0 = | 0 = | 0 | 0 = | 0 |
| sin manual | 2 | 32 | DoorKey-8x8 | 0 | 0 | 0 = | 0 = | 0 | 0 = | 0 |
| sin manual | 2 | 32 | Unlock | 0 | 0 | 0 = | 0 = | 0 = | 0 = | 0 |
| sin manual | 2 | 32 | UnlockPickup | 0 | 0 | 0 = | 0 = | 0 | 0 = | 0 |
| sin manual | 2 | 32 | KeyCorridorS3R1 | 0 | 0 = | 0 = | 0 = | 0 = | 0 = | 0 = |
| sin manual | 2 | 32 | KeyCorridorS3R2 | 0 | 0 | 0 = | 0 = | 0 | 0 = | 0 |

## Pasos medios en las tareas de navegación (con manual)

| Semilla | Tarea | main 881a677 | 4c (b209a47) | M6-1 | M6-1b | M6-2 | M6-2c | M6-3 |
|---|---|---|---|---|---|---|---|---|
| 31 | Empty-5x5 | 9.32 | 7.54 | 7.54 | 7.54 | 7.54 | 7.54 | 9.12 |
| 31 | Empty-8x8 | 28.94 | 19.4 | 19.4 | 19.4 | 20.6 | 20.6 | 31.3 |
| 31 | Empty-16x16 | 169.32 | 43.0 | 43.0 | 43.0 | 43.0 | 43.0 | 67.58 |
| 31 | FourRooms | 64.34 | 57.9 | 57.9 | 57.9 | 53.82 | 53.82 | 55.5 |
| 32 | Empty-5x5 | 10.78 | 8.08 | 8.08 | 8.08 | 8.08 | 8.08 | 8.72 |
| 32 | Empty-8x8 | 30.86 | 20.0 | 20.0 | 20.0 | 20.0 | 20.0 | 27.94 |
| 32 | Empty-16x16 | 171.04 | 43.0 | 43.0 | 43.0 | 43.0 | 43.0 | 61.48 |
| 32 | FourRooms | 75.06 | 58.54 | 58.54 | 58.54 | 58.22 | 58.22 | 60.18 |

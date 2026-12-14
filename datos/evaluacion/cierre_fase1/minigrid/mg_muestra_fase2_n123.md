# Muestra de la fase 2 de MiniGrid (PUERTAS_CONDUCTA.md, apartado 3)

Semillas: 85, 86, 87, 88. Fase 2 solo para las tareas NO CONCLUYENTE de la fase 1: n = (1,96 + 1,75)² · d / 0,05², con d la proporción de discordantes (mínimo 5,0 %), repartido entre las 4 semillas y redondeado hacia arriba a un múltiplo de 100 por semilla, con un máximo de 1000 por semilla y de 2000 pares en total.

| Configuración | Tarea | Pares (fase 1) | b + c | d | Veredicto (fase 1) | n (fórmula) | Episodios por semilla (fase 2) | Pares (fase 2) |
|---|---|---|---|---|---|---|---|---|
| manual | MiniGrid-Empty-5x5-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Empty-8x8-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Empty-16x16-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-FourRooms-v0 | 800 | 87 | 10,9 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DoorKey-5x5-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DoorKey-6x6-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DoorKey-8x8-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Unlock-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-UnlockPickup-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-KeyCorridorS3R1-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-KeyCorridorS3R2-v0 | 800 | 276 | 34,5 % | **NO CONCLUYENTE** | 1900 | **500** | 2000 |
| manual | MiniGrid-LavaGapS7-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DistShift1-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DistShift2-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Dynamic-Obstacles-8x8-v0 | 800 | 2 | 0,2 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-Empty-5x5-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-Empty-8x8-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-Empty-16x16-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-FourRooms-v0 | 800 | 104 | 13,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-DoorKey-5x5-v0 | 800 | 263 | 32,9 % | INFERIOR | — | — | — |
| sin_manual | MiniGrid-DoorKey-6x6-v0 | 800 | 99 | 12,4 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-DoorKey-8x8-v0 | 800 | 69 | 8,6 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-Unlock-v0 | 800 | 260 | 32,5 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-UnlockPickup-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-KeyCorridorS3R1-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-KeyCorridorS3R2-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-LavaGapS7-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-DistShift1-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-DistShift2-v0 | 800 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-Dynamic-Obstacles-8x8-v0 | 800 | 3 | 0,4 % | NO INFERIOR | — | — | — |

**Fase 2:** 1 tarea(s), en las dos versiones y con las mismas semillas: MiniGrid-KeyCorridorS3R2-v0 (manual), 500 episodios por semilla. Los veredictos se dan con los pares finales.

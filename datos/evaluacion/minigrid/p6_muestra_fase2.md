# Muestra de la fase 2 de MiniGrid (PUERTAS_CONDUCTA.md, apartado 3)

Semillas: 45, 46. Fase 2 solo para las tareas NO CONCLUYENTE de la fase 1: n = (1,96 + 1,75)² · d / 0,05², con d la proporción de discordantes (mínimo 5,0 %), repartido entre las 2 semillas y redondeado hacia arriba a un múltiplo de 100 por semilla, con un máximo de 1000 por semilla.

| Configuración | Tarea | Pares (fase 1) | b + c | d | Veredicto (fase 1) | n (fórmula) | Episodios por semilla (fase 2) | Pares (fase 2) |
|---|---|---|---|---|---|---|---|---|
| manual | MiniGrid-Empty-5x5-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Empty-8x8-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Empty-16x16-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-FourRooms-v0 | 400 | 161 | 40,2 % | MEJORA | — | — | — |
| manual | MiniGrid-DoorKey-5x5-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DoorKey-6x6-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DoorKey-8x8-v0 | 400 | 1 | 0,2 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Unlock-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-UnlockPickup-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-KeyCorridorS3R1-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-KeyCorridorS3R2-v0 | 400 | 112 | 28,0 % | **NO CONCLUYENTE** | 1542 | **800** | 1600 |
| sin_manual | MiniGrid-Empty-5x5-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-Empty-8x8-v0 | 400 | 1 | 0,2 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-Empty-16x16-v0 | 400 | 82 | 20,5 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-FourRooms-v0 | 400 | 168 | 42,0 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-DoorKey-5x5-v0 | 400 | 268 | 67,0 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-DoorKey-6x6-v0 | 400 | 339 | 84,8 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-DoorKey-8x8-v0 | 400 | 359 | 89,8 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-Unlock-v0 | 400 | 183 | 45,8 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-UnlockPickup-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-KeyCorridorS3R1-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-KeyCorridorS3R2-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |

**Fase 2:** 1 tarea(s), en las dos versiones y con las mismas semillas: MiniGrid-KeyCorridorS3R2-v0 (manual), 800 episodios por semilla. Los veredictos se dan con los pares finales.

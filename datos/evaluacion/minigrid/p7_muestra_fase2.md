# Muestra de la fase 2 de MiniGrid (PUERTAS_CONDUCTA.md, apartado 3)

Semillas: 47, 48. Fase 2 solo para las tareas NO CONCLUYENTE de la fase 1: n = (1,96 + 1,75)² · d / 0,05², con d la proporción de discordantes (mínimo 5,0 %), repartido entre las 2 semillas y redondeado hacia arriba a un múltiplo de 100 por semilla, con un máximo de 1000 por semilla.

| Configuración | Tarea | Pares (fase 1) | b + c | d | Veredicto (fase 1) | n (fórmula) | Episodios por semilla (fase 2) | Pares (fase 2) |
|---|---|---|---|---|---|---|---|---|
| manual | MiniGrid-Empty-5x5-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Empty-8x8-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Empty-16x16-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-FourRooms-v0 | 400 | 174 | 43,5 % | MEJORA | — | — | — |
| manual | MiniGrid-DoorKey-5x5-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DoorKey-6x6-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-DoorKey-8x8-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-Unlock-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-UnlockPickup-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-KeyCorridorS3R1-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| manual | MiniGrid-KeyCorridorS3R2-v0 | 400 | 149 | 37,2 % | **NO CONCLUYENTE** | 2051 | **1000** | 2000 |
| sin_manual | MiniGrid-Empty-5x5-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-Empty-8x8-v0 | 400 | 2 | 0,5 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-Empty-16x16-v0 | 400 | 66 | 16,5 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-FourRooms-v0 | 400 | 187 | 46,8 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-DoorKey-5x5-v0 | 400 | 279 | 69,8 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-DoorKey-6x6-v0 | 400 | 343 | 85,8 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-DoorKey-8x8-v0 | 400 | 361 | 90,2 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-Unlock-v0 | 400 | 169 | 42,2 % | MEJORA | — | — | — |
| sin_manual | MiniGrid-UnlockPickup-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-KeyCorridorS3R1-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |
| sin_manual | MiniGrid-KeyCorridorS3R2-v0 | 400 | 0 | 0,0 % | NO INFERIOR | — | — | — |

**Fase 2:** 1 tarea(s), en las dos versiones y con las mismas semillas: MiniGrid-KeyCorridorS3R2-v0 (manual), 1000 episodios por semilla. Los veredictos se dan con los pares finales.

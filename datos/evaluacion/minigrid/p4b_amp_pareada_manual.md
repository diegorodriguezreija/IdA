# Comparación pareada de MiniGrid (PROTOCOLO_MINIGRID.md, apartado 6)

Semillas: 41, 42. Episodios emparejados por su semilla de episodio. Diferencia = nueva − referencia.
MEJORA: más éxitos y McNemar exacto p < 0,05 bilateral. NO INFERIOR: límite inferior del IC 95 % de Newcombe (1998b) > -5,0 pp. INFERIOR: límite superior del IC < 0, o McNemar p < 0,05 con menos éxitos. NO CONCLUYENTE: el IC cruza el margen sin ser INFERIOR (se amplía una sola vez, apartado 6).

## Configuración: manual

| Tarea | Referencia | Nueva | b (solo nueva) | c (solo ref.) | McNemar p | Diferencia (pp) | IC 95 % Newcombe 1998b | Veredicto |
|---|---|---|---|---|---|---|---|---|
| MiniGrid-KeyCorridorS3R2-v0 | 343/800 · 42,9 % [39,5; 46,3] | 325/800 · 40,6 % [37,3; 44,1] | 76 | 94 | 0,1921 | -2,3 | [-5,4; 0,9] | NO CONCLUYENTE |

## Veredicto de la puerta (con manual)

**INCOMPLETA:** faltan con manual en las dos versiones: MiniGrid-Empty-5x5-v0, MiniGrid-Empty-8x8-v0, MiniGrid-Empty-16x16-v0, MiniGrid-FourRooms-v0, MiniGrid-DoorKey-5x5-v0, MiniGrid-DoorKey-6x6-v0, MiniGrid-DoorKey-8x8-v0, MiniGrid-Unlock-v0, MiniGrid-UnlockPickup-v0, MiniGrid-KeyCorridorS3R1-v0.

Avisos:
- p3b_amp_manual_n2_41.json: 400 episodios por tarea; el apartado 2 fija 200 para la semilla 41
- p3b_amp_manual_n2_42.json: 400 episodios por tarea; el apartado 2 fija 200 para la semilla 42
- p4b_amp_manual_n2_41.json: 400 episodios por tarea; el apartado 2 fija 200 para la semilla 41
- p4b_amp_manual_n2_42.json: 400 episodios por tarea; el apartado 2 fija 200 para la semilla 42

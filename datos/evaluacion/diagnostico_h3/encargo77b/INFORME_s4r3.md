# KeyCorridorS4R3 con el núcleo completo y sin aprender

- **Fecha:** 25/12/2026, Windows, 1 proceso, plazo lógico 40, 0 latidos cortados en los dos lotes.
- **Commit:** `efc1f9be` (`ida/` igual que `nucleo/v2-h2` `a6da3bb0`), árbol limpio. Límite del episodio: 480 pasos.
- **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS4R3-v0 [--sin aprender]`.
- **Diferencias:** completo − sin aprender, bootstrap emparejado por linaje (10 000 réplicas), IC 95 %. Tabla completa en `s4r3_COMPARACION.md`.
- **Predicciones:** `083bd191`. Semilla 42, de desarrollo; sin validación.

| Eslabón (P · anterior) | 1–20 sin aprender | 1–20 completo | 81–100 sin aprender | 81–100 completo | Diferencia 81–100 [IC 95 %] |
| --- | ---: | ---: | ---: | ---: | --- |
| **Éxito** | 5,8 % | 11,2 % | 5,5 % | **54,5 %** | **+49,0 [+42,2; +55,2]** |
| ve la llave | 0,758 | 0,780 | 0,725 | 0,768 | +4,2 [+0,7; +7,8] |
| la coge | 0,977 | 0,885 | 0,993 | 0,844 | −14,9 [−19,7; −10,5] |
| ve la puerta con llave llevándola | 0,828 | 0,830 | 0,858 | 0,946 | +8,8 [+4,5; +13,4] |
| la abre | 0,155 | 0,218 | 0,138 | 0,898 | +76,0 [+68,2; +83,1] |
| suelta la llave | 1,000 | 0,940 | 0,941 | 1,000 | +5,9 [+0,0; +13,9] |
| ve el objeto de la meta | 1,000 | 1,000 | 1,000 | 1,000 | 0 |
| lo coge | 0,605 | 0,957 | 0,688 | 0,991 | +30,3 [+15,0; +50,0] |

Diferencia de éxito en 1–20: +5,5 [+1,7; +10,0].

Predicciones: completo 81–100 55 % [35; 75] (medido 54,5 %); sin aprender 10 % (5,5 %); diferencia +45 [+25; +65]
(+49,0). Fallé el eslabón más bajo: predije «ve la llave» o «la coge»; «ve la llave» es el más bajo (0,768), pero «la
coge» baja con el aprendizaje (0,993 → 0,844) y no lo predije.

**Lectura, para el margen de planificar.** Con el núcleo completo, en 81–100, de 400 vidas 307 ven la llave, 259 la
cogen y 218 acaban. Una vez cogida, la cadena se completa en 218 de 259 (84 %). Las pérdidas están antes: 93 vidas no
llegan a ver la llave en 480 pasos y 48 la ven y no la cogen. Sin aprender, casi todas las que cogen la llave y ven la
puerta no la abren (0,138): lo aprendido es sobre todo abrir. No sé por qué «la coge» baja con el aprendizaje; no lo he
mirado.

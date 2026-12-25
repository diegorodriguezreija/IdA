# Encargo 77 · Predicciones antes de medir

- **Fecha:** 25/12/2026, antes de ejecutar ninguna medida del encargo 77.
- **Autor:** el agente que implementa (Opus), sin haber visto resultados con el cambio.
- **Cambio:** `nucleo/v2-h2` `1cad9095` (soltar con destino en una casilla contigua libre, cuerpo de giro).
- **Medida:** `herramientas/diagnostico_h3`, semilla 42, 20 linajes × 100 vidas, 1 proceso, plazo lógico 40.
- **Referencia:** `s3r2_con_fw_bucle` (`be961afd`): éxito 81–100 153/400 (38,3 %); 1–20 69/400 (17,3 %).

## KeyCorridorS3R2, vidas 81–100

| Cantidad | Antes | Predicción (IC 80 % subjetivo) |
| --- | ---: | --- |
| Éxito | 38,3 % | 46 % [38; 54] |
| Eslabón «suelta la llave» (abiertas) | 0,728 | 0,85 [0,76; 0,93] |
| Eslabón «lo coge» (vieron el objeto) | 0,602 | 0,58 [0,48; 0,68] |
| Intentos de soltar sin efecto, tras abrir | 1135 | menos de 60 |
| Vidas que vuelven a coger la llave (de las que abren y fallan) | 46,4 % | 50 % [35; 65] |
| Éxito vidas 1–20 | 17,3 % | 20 % [14; 26] |

Riesgo que espero ver: soltar con efecto también antes de abrir, que puede bajar el eslabón «ve la puerta con llave
llevándola» (0,976). Predigo que baja, a 0,93 [0,85; 0,98].

A2 predice éxito 58 % [50; 66]. Mi predicción es más baja: el cambio quita los intentos sin efecto, pero no el bucle
de volver a coger la llave ni lo que falla después de soltarla («lo coge», 0,60).

## UnlockPickup, vidas 81–100

Diferencia de éxito después − antes: +3 puntos [−4; +10]. No espero una bajada de más de 5 puntos.

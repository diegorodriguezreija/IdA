# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `249679fbb05c66f52e43a6e0300dabf9debe783d` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-UnlockPickup-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/e77_unlock_despues --destino datos/evaluacion/diagnostico_h3/encargo77/unlock_despues`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-UnlockPickup-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 250/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 400 / 400 | 1,000 | [0,990; 1,000] | 0,0 |
| la coge | 400 / 400 | 1,000 | [0,990; 1,000] | 21,0 |
| ve la puerta con llave llevándola | 400 / 400 | 1,000 | [0,990; 1,000] | 30,5 |
| la abre | 376 / 400 | 0,940 | [0,912; 0,959] | 98,0 |
| suelta la llave | 370 / 376 | 0,984 | [0,966; 0,993] | 106,0 |
| ve el objeto de la meta | 370 / 370 | 1,000 | [0,990; 1,000] | 96,0 |
| lo coge | 250 / 370 | 0,676 | [0,626; 0,721] | 115,0 |

Soltaron la llave alguna vez antes de abrir: 355/400 vidas.

### Vidas 81–100 (400 vidas; éxito 400/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 400 / 400 | 1,000 | [0,990; 1,000] | 0,0 |
| la coge | 400 / 400 | 1,000 | [0,990; 1,000] | 10,0 |
| ve la puerta con llave llevándola | 400 / 400 | 1,000 | [0,990; 1,000] | 11,0 |
| la abre | 400 / 400 | 1,000 | [0,990; 1,000] | 22,0 |
| suelta la llave | 400 / 400 | 1,000 | [0,990; 1,000] | 26,0 |
| ve el objeto de la meta | 400 / 400 | 1,000 | [0,990; 1,000] | 22,0 |
| lo coge | 400 / 400 | 1,000 | [0,990; 1,000] | 35,5 |

Soltaron la llave alguna vez antes de abrir: 160/400 vidas.


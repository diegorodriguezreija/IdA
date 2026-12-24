# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-24 · **Commit:** `ec46aaa82543288290a2bfedfc57c1b88e788baa` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R1-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/s3r1_con_fw --destino datos/evaluacion/diagnostico_h3/s3r1_con_fw`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R1-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 271/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 400 / 400 | 1,000 | [0,990; 1,000] | 9,5 |
| la coge | 400 / 400 | 1,000 | [0,990; 1,000] | 24,0 |
| ve la puerta con llave llevándola | 400 / 400 | 1,000 | [0,990; 1,000] | 41,0 |
| la abre | 400 / 400 | 1,000 | [0,990; 1,000] | 55,0 |
| suelta la llave | 303 / 400 | 0,757 | [0,713; 0,797] | 151,0 |
| ve el objeto de la meta | 303 / 303 | 1,000 | [0,987; 1,000] | 52,0 |
| lo coge | 271 / 303 | 0,894 | [0,855; 0,924] | 151,0 |

Soltaron la llave alguna vez antes de abrir: 316/400 vidas.

### Vidas 81–100 (400 vidas; éxito 381/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 400 / 400 | 1,000 | [0,990; 1,000] | 4,0 |
| la coge | 400 / 400 | 1,000 | [0,990; 1,000] | 16,0 |
| ve la puerta con llave llevándola | 400 / 400 | 1,000 | [0,990; 1,000] | 24,0 |
| la abre | 400 / 400 | 1,000 | [0,990; 1,000] | 34,0 |
| suelta la llave | 394 / 400 | 0,985 | [0,968; 0,993] | 82,0 |
| ve el objeto de la meta | 394 / 394 | 1,000 | [0,990; 1,000] | 34,0 |
| lo coge | 381 / 394 | 0,967 | [0,944; 0,981] | 98,0 |

Soltaron la llave alguna vez antes de abrir: 237/400 vidas.


# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-24 · **Commit:** `ec46aaa82543288290a2bfedfc57c1b88e788baa` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R2-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/s3r2_con_fw --destino datos/evaluacion/diagnostico_h3/s3r2_con_fw`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R2-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 69/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 386 / 400 | 0,965 | [0,942; 0,979] | 43,0 |
| la coge | 369 / 386 | 0,956 | [0,931; 0,972] | 74,0 |
| ve la puerta con llave llevándola | 335 / 369 | 0,908 | [0,874; 0,933] | 108,0 |
| la abre | 269 / 335 | 0,803 | [0,757; 0,842] | 140,0 |
| suelta la llave | 129 / 269 | 0,480 | [0,421; 0,539] | 189,0 |
| ve el objeto de la meta | 129 / 129 | 1,000 | [0,971; 1,000] | 117,0 |
| lo coge | 69 / 129 | 0,535 | [0,449; 0,619] | 213,0 |

Soltaron la llave alguna vez antes de abrir: 300/400 vidas.

### Vidas 81–100 (400 vidas; éxito 153/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 380 / 400 | 0,950 | [0,924; 0,967] | 35,0 |
| la coge | 373 / 380 | 0,982 | [0,962; 0,991] | 64,0 |
| ve la puerta con llave llevándola | 364 / 373 | 0,976 | [0,955; 0,987] | 76,0 |
| la abre | 349 / 364 | 0,959 | [0,933; 0,975] | 89,0 |
| suelta la llave | 254 / 349 | 0,728 | [0,679; 0,772] | 150,0 |
| ve el objeto de la meta | 254 / 254 | 1,000 | [0,985; 1,000] | 78,5 |
| lo coge | 153 / 254 | 0,602 | [0,541; 0,661] | 161,0 |

Soltaron la llave alguna vez antes de abrir: 262/400 vidas.


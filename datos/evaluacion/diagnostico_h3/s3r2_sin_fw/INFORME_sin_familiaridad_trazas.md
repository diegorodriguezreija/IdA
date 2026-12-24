# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-24 · **Commit:** `ec46aaa82543288290a2bfedfc57c1b88e788baa` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R2-v0 --sin familiaridad,trazas --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/s3r2_sin_fw --destino datos/evaluacion/diagnostico_h3/s3r2_sin_fw`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ['familiaridad', 'trazas'].
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R2-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 45/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 367 / 400 | 0,917 | [0,886; 0,941] | 43,0 |
| la coge | 327 / 367 | 0,891 | [0,855; 0,919] | 59,0 |
| ve la puerta con llave llevándola | 307 / 327 | 0,939 | [0,907; 0,960] | 99,0 |
| la abre | 227 / 307 | 0,739 | [0,688; 0,785] | 152,0 |
| suelta la llave | 113 / 227 | 0,498 | [0,433; 0,562] | 197,0 |
| ve el objeto de la meta | 113 / 113 | 1,000 | [0,967; 1,000] | 105,0 |
| lo coge | 45 / 113 | 0,398 | [0,313; 0,490] | 211,0 |

Soltaron la llave alguna vez antes de abrir: 295/400 vidas.

### Vidas 81–100 (400 vidas; éxito 65/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 382 / 400 | 0,955 | [0,930; 0,971] | 37,0 |
| la coge | 381 / 382 | 0,997 | [0,985; 1,000] | 50,0 |
| ve la puerta con llave llevándola | 374 / 381 | 0,982 | [0,963; 0,991] | 71,0 |
| la abre | 334 / 374 | 0,893 | [0,858; 0,920] | 115,5 |
| suelta la llave | 158 / 334 | 0,473 | [0,420; 0,527] | 169,0 |
| ve el objeto de la meta | 158 / 158 | 1,000 | [0,976; 1,000] | 73,5 |
| lo coge | 65 / 158 | 0,411 | [0,338; 0,489] | 183,0 |

Soltaron la llave alguna vez antes de abrir: 294/400 vidas.


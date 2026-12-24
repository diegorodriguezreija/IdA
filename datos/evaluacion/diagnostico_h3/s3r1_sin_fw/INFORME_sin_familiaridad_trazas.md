# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-24 · **Commit:** `ec46aaa82543288290a2bfedfc57c1b88e788baa` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R1-v0 --sin familiaridad,trazas --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/s3r1_sin_fw --destino datos/evaluacion/diagnostico_h3/s3r1_sin_fw`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ['familiaridad', 'trazas'].
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R1-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 190/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 362 / 400 | 0,905 | [0,872; 0,930] | 10,0 |
| la coge | 359 / 362 | 0,992 | [0,976; 0,997] | 21,0 |
| ve la puerta con llave llevándola | 357 / 359 | 0,994 | [0,980; 0,998] | 43,0 |
| la abre | 306 / 357 | 0,857 | [0,817; 0,890] | 69,0 |
| suelta la llave | 244 / 306 | 0,797 | [0,749; 0,839] | 162,0 |
| ve el objeto de la meta | 244 / 244 | 1,000 | [0,984; 1,000] | 67,0 |
| lo coge | 190 / 244 | 0,779 | [0,723; 0,826] | 177,0 |

Soltaron la llave alguna vez antes de abrir: 319/400 vidas.

### Vidas 81–100 (400 vidas; éxito 168/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 400 / 400 | 1,000 | [0,990; 1,000] | 2,0 |
| la coge | 400 / 400 | 1,000 | [0,990; 1,000] | 17,5 |
| ve la puerta con llave llevándola | 385 / 400 | 0,963 | [0,939; 0,977] | 47,0 |
| la abre | 366 / 385 | 0,951 | [0,924; 0,968] | 73,0 |
| suelta la llave | 205 / 366 | 0,560 | [0,509; 0,610] | 160,0 |
| ve el objeto de la meta | 205 / 205 | 1,000 | [0,982; 1,000] | 60,0 |
| lo coge | 168 / 205 | 0,820 | [0,761; 0,866] | 173,0 |

Soltaron la llave alguna vez antes de abrir: 339/400 vidas.


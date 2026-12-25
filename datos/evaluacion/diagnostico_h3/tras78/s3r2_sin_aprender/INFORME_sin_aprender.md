# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `bd06f29a59e5ad0ae12921eb9af9172c7b8304c5` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 45 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R2-v0 --sin aprender --dir C:/Users/aline/Documents/diego/IdA/tmp/tras78/s3r2_sin --destino C:/Users/aline/Documents/diego/IdA/wt-77/datos/evaluacion/diagnostico_h3/tras78/s3r2_sin_aprender`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 45, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ['aprender'].
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R2-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 117/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 384 / 400 | 0,960 | [0,936; 0,975] | 45,5 |
| la coge | 383 / 384 | 0,997 | [0,985; 1,000] | 56,0 |
| ve la puerta con llave llevándola | 360 / 383 | 0,940 | [0,912; 0,960] | 82,5 |
| la abre | 158 / 360 | 0,439 | [0,389; 0,491] | 164,0 |
| suelta la llave | 145 / 158 | 0,918 | [0,864; 0,951] | 159,0 |
| ve el objeto de la meta | 145 / 145 | 1,000 | [0,974; 1,000] | 150,0 |
| lo coge | 117 / 145 | 0,807 | [0,735; 0,863] | 190,0 |

Soltaron la llave alguna vez antes de abrir: 376/400 vidas.

### Vidas 81–100 (400 vidas; éxito 112/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 378 / 400 | 0,945 | [0,918; 0,963] | 41,0 |
| la coge | 376 / 378 | 0,995 | [0,981; 0,999] | 53,5 |
| ve la puerta con llave llevándola | 358 / 376 | 0,952 | [0,926; 0,970] | 84,5 |
| la abre | 165 / 358 | 0,461 | [0,410; 0,513] | 155,0 |
| suelta la llave | 159 / 165 | 0,964 | [0,923; 0,983] | 164,0 |
| ve el objeto de la meta | 159 / 159 | 1,000 | [0,976; 1,000] | 152,0 |
| lo coge | 112 / 159 | 0,704 | [0,629; 0,770] | 185,0 |

Soltaron la llave alguna vez antes de abrir: 369/400 vidas.


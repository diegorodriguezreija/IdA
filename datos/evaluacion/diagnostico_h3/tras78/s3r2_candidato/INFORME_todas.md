# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `bd06f29a59e5ad0ae12921eb9af9172c7b8304c5` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 45 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R2-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/tras78/s3r2_cand --destino C:/Users/aline/Documents/diego/IdA/wt-77/datos/evaluacion/diagnostico_h3/tras78/s3r2_candidato`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 45, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R2-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 154/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 386 / 400 | 0,965 | [0,942; 0,979] | 43,0 |
| la coge | 363 / 386 | 0,940 | [0,912; 0,960] | 72,0 |
| ve la puerta con llave llevándola | 329 / 363 | 0,906 | [0,872; 0,932] | 102,0 |
| la abre | 175 / 329 | 0,532 | [0,478; 0,585] | 156,0 |
| suelta la llave | 159 / 175 | 0,909 | [0,857; 0,943] | 163,0 |
| ve el objeto de la meta | 159 / 159 | 1,000 | [0,976; 1,000] | 150,0 |
| lo coge | 154 / 159 | 0,969 | [0,929; 0,986] | 169,5 |

Soltaron la llave alguna vez antes de abrir: 343/400 vidas.

### Vidas 81–100 (400 vidas; éxito 357/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 375 / 400 | 0,938 | [0,909; 0,957] | 32,0 |
| la coge | 368 / 375 | 0,981 | [0,962; 0,991] | 46,0 |
| ve la puerta con llave llevándola | 364 / 368 | 0,989 | [0,972; 0,996] | 48,0 |
| la abre | 357 / 364 | 0,981 | [0,961; 0,991] | 58,0 |
| suelta la llave | 357 / 357 | 1,000 | [0,989; 1,000] | 63,0 |
| ve el objeto de la meta | 357 / 357 | 1,000 | [0,989; 1,000] | 58,0 |
| lo coge | 357 / 357 | 1,000 | [0,989; 1,000] | 66,0 |

Soltaron la llave alguna vez antes de abrir: 119/400 vidas.


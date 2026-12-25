# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `bd06f29a59e5ad0ae12921eb9af9172c7b8304c5` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 45 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS4R3-v0 --sin aprender --dir C:/Users/aline/Documents/diego/IdA/tmp/tras78/s4r3_sin --destino C:/Users/aline/Documents/diego/IdA/wt-77/datos/evaluacion/diagnostico_h3/tras78/s4r3_sin_aprender`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 45, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ['aprender'].
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS4R3-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 28/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 283 / 400 | 0,708 | [0,661; 0,750] | 88,0 |
| la coge | 276 / 283 | 0,975 | [0,950; 0,988] | 114,0 |
| ve la puerta con llave llevándola | 236 / 276 | 0,855 | [0,809; 0,892] | 170,5 |
| la abre | 37 / 236 | 0,157 | [0,116; 0,209] | 360,0 |
| suelta la llave | 37 / 37 | 1,000 | [0,906; 1,000] | 370,0 |
| ve el objeto de la meta | 37 / 37 | 1,000 | [0,906; 1,000] | 360,0 |
| lo coge | 28 / 37 | 0,757 | [0,599; 0,866] | 401,0 |

Soltaron la llave alguna vez antes de abrir: 275/400 vidas.

### Vidas 81–100 (400 vidas; éxito 24/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 310 / 400 | 0,775 | [0,732; 0,813] | 116,0 |
| la coge | 304 / 310 | 0,981 | [0,958; 0,991] | 139,5 |
| ve la puerta con llave llevándola | 241 / 304 | 0,793 | [0,744; 0,835] | 188,0 |
| la abre | 31 / 241 | 0,129 | [0,092; 0,177] | 281,0 |
| suelta la llave | 31 / 31 | 1,000 | [0,890; 1,000] | 289,0 |
| ve el objeto de la meta | 31 / 31 | 1,000 | [0,890; 1,000] | 281,0 |
| lo coge | 24 / 31 | 0,774 | [0,602; 0,886] | 309,0 |

Soltaron la llave alguna vez antes de abrir: 303/400 vidas.


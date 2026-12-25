# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `bd06f29a59e5ad0ae12921eb9af9172c7b8304c5` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 45 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS4R3-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/tras78/s4r3_cand --destino C:/Users/aline/Documents/diego/IdA/wt-77/datos/evaluacion/diagnostico_h3/tras78/s4r3_candidato`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 45, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS4R3-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 44/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 310 / 400 | 0,775 | [0,732; 0,813] | 83,0 |
| la coge | 272 / 310 | 0,877 | [0,836; 0,909] | 149,5 |
| ve la puerta con llave llevándola | 221 / 272 | 0,812 | [0,762; 0,854] | 173,0 |
| la abre | 50 / 221 | 0,226 | [0,176; 0,286] | 317,5 |
| suelta la llave | 49 / 50 | 0,980 | [0,895; 0,996] | 327,0 |
| ve el objeto de la meta | 49 / 49 | 1,000 | [0,927; 1,000] | 314,0 |
| lo coge | 44 / 49 | 0,898 | [0,782; 0,956] | 345,0 |

Soltaron la llave alguna vez antes de abrir: 271/400 vidas.

### Vidas 81–100 (400 vidas; éxito 198/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 308 / 400 | 0,770 | [0,726; 0,809] | 98,0 |
| la coge | 263 / 308 | 0,854 | [0,810; 0,889] | 167,0 |
| ve la puerta con llave llevándola | 236 / 263 | 0,897 | [0,855; 0,928] | 192,5 |
| la abre | 203 / 236 | 0,860 | [0,810; 0,899] | 217,0 |
| suelta la llave | 200 / 203 | 0,985 | [0,957; 0,995] | 216,0 |
| ve el objeto de la meta | 200 / 200 | 1,000 | [0,981; 1,000] | 211,5 |
| lo coge | 198 / 200 | 0,990 | [0,964; 0,997] | 215,0 |

Soltaron la llave alguna vez antes de abrir: 205/400 vidas.


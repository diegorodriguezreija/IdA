# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `efc1f9be62eb6e596b6316b42b1922a69ebba265` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS4R3-v0 --sin aprender --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/e77b_s4r3_sin_aprender --destino datos/evaluacion/diagnostico_h3/encargo77b/s4r3_sin_aprender`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ['aprender'].
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS4R3-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 23/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 303 / 400 | 0,757 | [0,713; 0,797] | 114,0 |
| la coge | 296 / 303 | 0,977 | [0,953; 0,989] | 140,0 |
| ve la puerta con llave llevándola | 245 / 296 | 0,828 | [0,781; 0,866] | 199,0 |
| la abre | 38 / 245 | 0,155 | [0,115; 0,206] | 285,0 |
| suelta la llave | 38 / 38 | 1,000 | [0,908; 1,000] | 290,5 |
| ve el objeto de la meta | 38 / 38 | 1,000 | [0,908; 1,000] | 285,0 |
| lo coge | 23 / 38 | 0,605 | [0,447; 0,744] | 310,0 |

Soltaron la llave alguna vez antes de abrir: 296/400 vidas.

### Vidas 81–100 (400 vidas; éxito 22/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 290 / 400 | 0,725 | [0,679; 0,766] | 98,0 |
| la coge | 288 / 290 | 0,993 | [0,975; 0,998] | 124,0 |
| ve la puerta con llave llevándola | 247 / 288 | 0,858 | [0,813; 0,893] | 179,0 |
| la abre | 34 / 247 | 0,138 | [0,100; 0,186] | 348,0 |
| suelta la llave | 32 / 34 | 0,941 | [0,809; 0,984] | 326,0 |
| ve el objeto de la meta | 32 / 32 | 1,000 | [0,893; 1,000] | 321,5 |
| lo coge | 22 / 32 | 0,688 | [0,514; 0,820] | 365,5 |

Soltaron la llave alguna vez antes de abrir: 288/400 vidas.


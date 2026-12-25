# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `8b48ae5cf3590cf05027acafbd3ee71d6a279c33` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS4R3-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/e78_s4r3 --destino datos/evaluacion/diagnostico_h3/encargo78/s4r3`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS4R3-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 43/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 318 / 400 | 0,795 | [0,753; 0,832] | 86,0 |
| la coge | 273 / 318 | 0,858 | [0,816; 0,893] | 164,0 |
| ve la puerta con llave llevándola | 235 / 273 | 0,861 | [0,815; 0,897] | 203,0 |
| la abre | 49 / 235 | 0,209 | [0,161; 0,265] | 299,0 |
| suelta la llave | 48 / 49 | 0,980 | [0,893; 0,996] | 316,5 |
| ve el objeto de la meta | 48 / 48 | 1,000 | [0,926; 1,000] | 298,0 |
| lo coge | 43 / 48 | 0,896 | [0,778; 0,955] | 310,0 |

Soltaron la llave alguna vez antes de abrir: 271/400 vidas.

### Vidas 81–100 (400 vidas; éxito 153/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 297 / 400 | 0,743 | [0,697; 0,783] | 88,0 |
| la coge | 238 / 297 | 0,801 | [0,752; 0,843] | 168,5 |
| ve la puerta con llave llevándola | 217 / 238 | 0,912 | [0,869; 0,942] | 195,0 |
| la abre | 161 / 217 | 0,742 | [0,680; 0,796] | 206,0 |
| suelta la llave | 160 / 161 | 0,994 | [0,966; 0,999] | 210,5 |
| ve el objeto de la meta | 160 / 160 | 1,000 | [0,977; 1,000] | 205,0 |
| lo coge | 153 / 160 | 0,956 | [0,912; 0,979] | 215,0 |

Soltaron la llave alguna vez antes de abrir: 187/400 vidas.


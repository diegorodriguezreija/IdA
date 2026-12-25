# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `efc1f9be62eb6e596b6316b42b1922a69ebba265` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS4R3-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/e77b_s4r3_completo --destino datos/evaluacion/diagnostico_h3/encargo77b/s4r3_completo`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS4R3-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 45/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 312 / 400 | 0,780 | [0,737; 0,818] | 71,0 |
| la coge | 276 / 312 | 0,885 | [0,844; 0,915] | 134,0 |
| ve la puerta con llave llevándola | 229 / 276 | 0,830 | [0,781; 0,869] | 169,0 |
| la abre | 50 / 229 | 0,218 | [0,170; 0,276] | 260,0 |
| suelta la llave | 47 / 50 | 0,940 | [0,838; 0,979] | 266,0 |
| ve el objeto de la meta | 47 / 47 | 1,000 | [0,924; 1,000] | 250,0 |
| lo coge | 45 / 47 | 0,957 | [0,858; 0,988] | 278,0 |

Soltaron la llave alguna vez antes de abrir: 276/400 vidas.

### Vidas 81–100 (400 vidas; éxito 218/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 307 / 400 | 0,767 | [0,724; 0,806] | 87,0 |
| la coge | 259 / 307 | 0,844 | [0,799; 0,880] | 138,0 |
| ve la puerta con llave llevándola | 245 / 259 | 0,946 | [0,911; 0,968] | 155,0 |
| la abre | 220 / 245 | 0,898 | [0,854; 0,930] | 187,5 |
| suelta la llave | 220 / 220 | 1,000 | [0,983; 1,000] | 193,0 |
| ve el objeto de la meta | 220 / 220 | 1,000 | [0,983; 1,000] | 187,5 |
| lo coge | 218 / 220 | 0,991 | [0,967; 0,998] | 195,0 |

Soltaron la llave alguna vez antes de abrir: 188/400 vidas.


# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `8b48ae5cf3590cf05027acafbd3ee71d6a279c33` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 45 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS4R3-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/tras78/s4r3_retirado --destino C:/Users/aline/Documents/diego/IdA/tmp/tras78/s4r3_retirado_dest`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 45, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS4R3-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 40/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 319 / 400 | 0,797 | [0,755; 0,834] | 82,0 |
| la coge | 277 / 319 | 0,868 | [0,827; 0,901] | 148,0 |
| ve la puerta con llave llevándola | 234 / 277 | 0,845 | [0,797; 0,883] | 180,0 |
| la abre | 50 / 234 | 0,214 | [0,166; 0,271] | 337,5 |
| suelta la llave | 47 / 50 | 0,940 | [0,838; 0,979] | 340,0 |
| ve el objeto de la meta | 47 / 47 | 1,000 | [0,924; 1,000] | 323,0 |
| lo coge | 40 / 47 | 0,851 | [0,723; 0,926] | 334,0 |

Soltaron la llave alguna vez antes de abrir: 277/400 vidas.

### Vidas 81–100 (400 vidas; éxito 140/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 300 / 400 | 0,750 | [0,705; 0,790] | 91,0 |
| la coge | 254 / 300 | 0,847 | [0,802; 0,883] | 180,0 |
| ve la puerta con llave llevándola | 223 / 254 | 0,878 | [0,832; 0,913] | 199,0 |
| la abre | 151 / 223 | 0,677 | [0,613; 0,735] | 246,0 |
| suelta la llave | 148 / 151 | 0,980 | [0,943; 0,993] | 246,0 |
| ve el objeto de la meta | 148 / 148 | 1,000 | [0,975; 1,000] | 240,0 |
| lo coge | 140 / 148 | 0,946 | [0,897; 0,972] | 234,0 |

Soltaron la llave alguna vez antes de abrir: 228/400 vidas.


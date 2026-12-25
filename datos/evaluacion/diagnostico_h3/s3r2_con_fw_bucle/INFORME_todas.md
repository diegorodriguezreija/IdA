# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `aee6a39a200ab8708f77d5eb1785f9fe04f6065b` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R2-v0 --bucle --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/s3r2_con_fw_bucle --destino datos/evaluacion/diagnostico_h3/s3r2_con_fw_bucle`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R2-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 69/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 386 / 400 | 0,965 | [0,942; 0,979] | 43,0 |
| la coge | 369 / 386 | 0,956 | [0,931; 0,972] | 74,0 |
| ve la puerta con llave llevándola | 335 / 369 | 0,908 | [0,874; 0,933] | 108,0 |
| la abre | 269 / 335 | 0,803 | [0,757; 0,842] | 140,0 |
| suelta la llave | 129 / 269 | 0,480 | [0,421; 0,539] | 189,0 |
| ve el objeto de la meta | 129 / 129 | 1,000 | [0,971; 1,000] | 117,0 |
| lo coge | 69 / 129 | 0,535 | [0,449; 0,619] | 213,0 |

Soltaron la llave alguna vez antes de abrir: 300/400 vidas.

### Vidas 81–100 (400 vidas; éxito 153/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 380 / 400 | 0,950 | [0,924; 0,967] | 35,0 |
| la coge | 373 / 380 | 0,982 | [0,962; 0,991] | 64,0 |
| ve la puerta con llave llevándola | 364 / 373 | 0,976 | [0,955; 0,987] | 76,0 |
| la abre | 349 / 364 | 0,959 | [0,933; 0,975] | 89,0 |
| suelta la llave | 254 / 349 | 0,728 | [0,679; 0,772] | 150,0 |
| ve el objeto de la meta | 254 / 254 | 1,000 | [0,985; 1,000] | 78,5 |
| lo coge | 153 / 254 | 0,602 | [0,541; 0,661] | 161,0 |

Soltaron la llave alguna vez antes de abrir: 262/400 vidas.

### Bucle de la llave, vidas 81–100: las 196 vidas que abren la puerta y fallan

- Sueltan la llave con la puerta abierta: 101/196 vidas.
- Vuelven a coger la llave después de soltarla con la puerta abierta: 91/196 vidas (0,464); 482 recogidas en total, hasta 22 en una vida.
- Soltar con efecto, tras abrir: 534 veces.
- Intentos de soltar sin efecto, tras abrir: 1135 en 183/196 vidas; por lo que había delante: ball 591, door 342, wall 202.
- Intentos de soltar sin llevar nada, tras abrir: 0.
- Pasos del entorno desde que abrió hasta el final: mediana 157,5 (mín. 0, máx. 258); pasos que quedaban hasta el límite del episodio al abrir: mediana 157,5 (mín. 0, máx. 258).
- Cómo acabó la vida: tiempo, truncado, lleva key: 144; tiempo, truncado, lleva nada: 52.
- Acciones elegidas tras abrir (total): forward 13386, right 8197, left 2107, pickup 2084, drop 1669, toggle 1570.


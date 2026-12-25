# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `8b48ae5cf3590cf05027acafbd3ee71d6a279c33` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R2-v0 --bucle --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/e78_s3r2 --destino datos/evaluacion/diagnostico_h3/encargo78/s3r2`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R2-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 132/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 373 / 400 | 0,932 | [0,904; 0,953] | 45,0 |
| la coge | 356 / 373 | 0,954 | [0,928; 0,971] | 83,0 |
| ve la puerta con llave llevándola | 330 / 356 | 0,927 | [0,895; 0,950] | 113,0 |
| la abre | 160 / 330 | 0,485 | [0,431; 0,539] | 178,5 |
| suelta la llave | 139 / 160 | 0,869 | [0,808; 0,913] | 179,0 |
| ve el objeto de la meta | 139 / 139 | 1,000 | [0,973; 1,000] | 166,0 |
| lo coge | 132 / 139 | 0,950 | [0,900; 0,975] | 185,5 |

Soltaron la llave alguna vez antes de abrir: 343/400 vidas.

### Vidas 81–100 (400 vidas; éxito 353/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 372 / 400 | 0,930 | [0,901; 0,951] | 33,0 |
| la coge | 363 / 372 | 0,976 | [0,955; 0,987] | 49,0 |
| ve la puerta con llave llevándola | 359 / 363 | 0,989 | [0,972; 0,996] | 51,0 |
| la abre | 354 / 359 | 0,986 | [0,968; 0,994] | 63,0 |
| suelta la llave | 353 / 354 | 0,997 | [0,984; 1,000] | 66,0 |
| ve el objeto de la meta | 353 / 353 | 1,000 | [0,989; 1,000] | 63,0 |
| lo coge | 353 / 353 | 1,000 | [0,989; 1,000] | 70,0 |

Soltaron la llave alguna vez antes de abrir: 87/400 vidas.

### Bucle de la llave, vidas 81–100: las 1 vidas que abren la puerta y fallan

- Sueltan la llave con la puerta abierta: 0/1 vidas.
- Vuelven a coger la llave después de soltarla con la puerta abierta: 0/1 vidas (0,000); 0 recogidas en total, hasta 0 en una vida.
- Soltar con efecto, tras abrir: 0 veces.
- Intentos de soltar sin efecto, tras abrir: 0 en 0/1 vidas; por lo que había delante: ninguno.
- Intentos de soltar sin llevar nada, tras abrir: 0.
- Pasos del entorno desde que abrió hasta el final: mediana 1,0 (mín. 1, máx. 1); pasos que quedaban hasta el límite del episodio al abrir: mediana 1,0 (mín. 1, máx. 1).
- Cómo acabó la vida: tiempo, truncado, lleva key: 1.
- Acciones elegidas tras abrir (total): forward 1.


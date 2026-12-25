# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `249679fbb05c66f52e43a6e0300dabf9debe783d` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R2-v0 --bucle --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/e77_s3r2_despues --destino datos/evaluacion/diagnostico_h3/encargo77/s3r2_despues`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-KeyCorridorS3R2-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 154/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 380 / 400 | 0,950 | [0,924; 0,967] | 45,0 |
| la coge | 361 / 380 | 0,950 | [0,923; 0,968] | 72,0 |
| ve la puerta con llave llevándola | 330 / 361 | 0,914 | [0,881; 0,939] | 104,0 |
| la abre | 178 / 330 | 0,539 | [0,485; 0,592] | 171,5 |
| suelta la llave | 160 / 178 | 0,899 | [0,846; 0,935] | 177,5 |
| ve el objeto de la meta | 160 / 160 | 1,000 | [0,977; 1,000] | 165,0 |
| lo coge | 154 / 160 | 0,963 | [0,921; 0,983] | 190,5 |

Soltaron la llave alguna vez antes de abrir: 344/400 vidas.

### Vidas 81–100 (400 vidas; éxito 368/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 377 / 400 | 0,943 | [0,915; 0,961] | 32,0 |
| la coge | 375 / 377 | 0,995 | [0,981; 0,999] | 41,0 |
| ve la puerta con llave llevándola | 375 / 375 | 1,000 | [0,990; 1,000] | 46,0 |
| la abre | 371 / 375 | 0,989 | [0,973; 0,996] | 58,0 |
| suelta la llave | 369 / 371 | 0,995 | [0,981; 0,999] | 62,0 |
| ve el objeto de la meta | 369 / 369 | 1,000 | [0,990; 1,000] | 57,0 |
| lo coge | 368 / 369 | 0,997 | [0,985; 1,000] | 65,0 |

Soltaron la llave alguna vez antes de abrir: 121/400 vidas.

### Bucle de la llave, vidas 81–100: las 3 vidas que abren la puerta y fallan

- Sueltan la llave con la puerta abierta: 1/3 vidas.
- Vuelven a coger la llave después de soltarla con la puerta abierta: 1/3 vidas (0,333); 83 recogidas en total, hasta 83 en una vida.
- Soltar con efecto, tras abrir: 84 veces.
- Intentos de soltar sin efecto, tras abrir: 0 en 0/3 vidas; por lo que había delante: ninguno.
- Intentos de soltar sin llevar nada, tras abrir: 0.
- Pasos del entorno desde que abrió hasta el final: mediana 1,0 (mín. 0, máx. 262); pasos que quedaban hasta el límite del episodio al abrir: mediana 1,0 (mín. 0, máx. 262).
- Cómo acabó la vida: tiempo, truncado, lleva key: 2; tiempo, truncado, lleva nada: 1.
- Acciones elegidas tras abrir (total): pickup 84, drop 84, right 45, forward 37, left 12, toggle 1.


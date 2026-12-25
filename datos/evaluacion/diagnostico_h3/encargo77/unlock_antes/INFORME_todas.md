# Diagnóstico del hito 3 · ¿Dónde se rompe la cadena de KeyCorridor?

- **Fecha:** 2026-12-25 · **Commit:** `e01c4f4f30f26f8382d7ea4f64d2ad7576da9ff6` · **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-UnlockPickup-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/diagnostico_h3/e77_unlock_antes --destino datos/evaluacion/diagnostico_h3/encargo77/unlock_antes`
- **Configuración:** núcleo v2, `contrato=2`, sin manual, semilla 42, 20 linajes × 100 vidas, plazo lógico 40, `nucleo_sin` = ().
- **Lectura:** probabilidad de cada eslabón entre las vidas que llegaron al anterior (el primero, entre todas), con su IC de Wilson al 95 %; mediana del primer paso (`env.step`) de las que llegaron. Los eslabones se leen del estado del mundo; IdA no recibe nada.

## MiniGrid-UnlockPickup-v0

20 linajes; latidos cortados: 0.

### Vidas 1–20 (400 vidas; éxito 71/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 400 / 400 | 1,000 | [0,990; 1,000] | 0,0 |
| la coge | 400 / 400 | 1,000 | [0,990; 1,000] | 23,0 |
| ve la puerta con llave llevándola | 399 / 400 | 0,998 | [0,986; 1,000] | 29,0 |
| la abre | 397 / 399 | 0,995 | [0,982; 0,999] | 69,0 |
| suelta la llave | 370 / 397 | 0,932 | [0,903; 0,953] | 106,5 |
| ve el objeto de la meta | 370 / 370 | 1,000 | [0,990; 1,000] | 65,0 |
| lo coge | 71 / 370 | 0,192 | [0,155; 0,235] | 125,0 |

Soltaron la llave alguna vez antes de abrir: 305/400 vidas.

### Vidas 81–100 (400 vidas; éxito 373/400)

| Eslabón | Llegan / de | P(eslabón · anterior) | IC 95 % | Mediana del primer paso |
| --- | ---: | ---: | --- | ---: |
| ve la llave | 400 / 400 | 1,000 | [0,990; 1,000] | 0,0 |
| la coge | 400 / 400 | 1,000 | [0,990; 1,000] | 11,0 |
| ve la puerta con llave llevándola | 400 / 400 | 1,000 | [0,990; 1,000] | 13,0 |
| la abre | 400 / 400 | 1,000 | [0,990; 1,000] | 21,0 |
| suelta la llave | 393 / 400 | 0,983 | [0,964; 0,991] | 55,0 |
| ve el objeto de la meta | 393 / 393 | 1,000 | [0,990; 1,000] | 21,0 |
| lo coge | 373 / 393 | 0,949 | [0,923; 0,967] | 74,0 |

Soltaron la llave alguna vez antes de abrir: 141/400 vidas.


# Bucle de la llave en KeyCorridorS3R2, con F y W (ampliación del diagnóstico del hito 3)

- **Fecha:** 25/12/2026, de 03:46:56 a 03:53:32, en Windows, 1 proceso.
- **Commit:** `aee6a39a`, que solo amplía el registro; sobre `647897d9`, sin cambios en `ida/`.
- **Comando:**
  ```
  python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas MiniGrid-KeyCorridorS3R2-v0 --bucle
  ```
- **Configuración:** núcleo v2, `contrato=2`, sin manual, plazo lógico 40, F, W y B encendidas.
- **Latidos cortados:** 0 en los 20 linajes.

## Las vidas son las mismas

Comparadas con `../s3r2_con_fw/resultados_todas.jsonl` (commit `ec46aaa8`), las 2000 vidas coinciden en éxito, pasos, causa, latidos cortados y el primer paso de los siete eslabones y de soltar antes de abrir (diferencias: 0 de 2000).

## Vidas 81–100 que abren la puerta y fallan: 196

| Recuento | Valor |
| --- | --- |
| Sueltan la llave con la puerta abierta | 101/196 vidas |
| Vuelven a coger la llave después de soltarla con la puerta abierta | **91/196 vidas (46,4 %)** |
| Recogidas en total | 482, hasta 22 en una vida |
| Soltar con efecto, tras abrir | 534 veces |
| Intentos de soltar sin efecto, tras abrir | **1135 veces, en 183/196 vidas** |
| — por lo que había delante | pelota 591, puerta 342, pared 202 |
| Intentos de soltar sin llevar nada | 0 |
| Vidas donde los intentos sin efecto superan a soltar con efecto más recogidas | 118/196 |
| Vidas con algún intento sin efecto frente a una pelota | 169/196 |
| Vidas que nunca sueltan la llave tras abrir | 95/196; 83 de ellas con intentos sin efecto |
| Pasos desde que abrió hasta el final | mediana 157,5 (mín. 0, máx. 258) |
| Pasos que quedaban hasta el límite del episodio (270) al abrir | los mismos: todas acaban por el límite |
| Cómo acabó la vida | por tiempo, truncada por el límite: 196/196; 144 llevando la llave, 52 sin nada |
| Acciones elegidas tras abrir (total) | forward 13386, right 8197, left 2107, pickup 2084, drop 1669, toggle 1570 |

## Contra la hipótesis de A2 («entra en un bucle de coger y soltar la llave»)

La hipótesis tiene dos criterios de refutación:

- **Vuelve a coger la llave en menos del 20 % de esas vidas:** no se da. Vuelve a cogerla en el 46,4 % (91/196).
- **Dominan los intentos sin efecto:** se da. De los 1669 intentos de soltar tras abrir, 1135 (68 %) no sueltan nada, frente a 534 que sí. Contando por vidas, los intentos sin efecto superan a soltar con efecto más recogidas en 118 de 196.

Por el segundo criterio, la hipótesis queda refutada tal como está escrita. El bucle de coger y soltar existe en cerca de la mitad de esas vidas, pero lo más frecuente es intentar soltar la llave frente a una casilla ocupada: una pelota (591), una puerta (342) o una pared (202).

## Límites

- **No sé qué pelota tenía delante.** El registro anota solo el tipo de lo que hay delante; no comprobé si esa pelota es el objeto de la meta.
- **Una sola condición y una sola semilla de grupo** (42). No hay comparación con otra condición.

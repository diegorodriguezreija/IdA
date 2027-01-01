# Encargo 102 · Puertas y predicciones, antes de medir

**Fecha:** 1/1/2027. **Quién:** Claude Code (Opus 5.6). Hasta aquí solo se han visto los mapas de las semillas 1 a 3 (desarrollo), con sus pasos mínimos. No se ha corrido ningún control al azar.

**Semillas de mapa:** 102000 a 102199, las mismas para el resolvedor y para el control al azar. No se mide IdA.

**Orden:** primero el resolvedor; con su mediana se fija el límite de pasos (10 × la mediana, redondeado a entero) en `entornos.LIMITES`; después, el control al azar con ese límite.

## Puertas, para cada uno de los 8 entornos

| # | Puerta |
| --- | --- |
| P1 | Los 200 mapas tienen solución |
| P2 | Los 200 planes, repetidos en `MundoMiniGrid(contrato=2)`, acaban con éxito en los mismos pasos, con la misión reconocida |
| P3 | En los 200 mapas hace falta lo que el puzle dice: sin cada interacción necesaria no hay solución, y sin las que sobran la hay (tabla `NECESARIAS` y `SOBRAN` de `medir.py`) |
| P4 | El máximo del resolvedor cabe en el límite de pasos |
| P5 | `MetaALaVista`: la meta está en la primera imagen en los 200 mapas. `EscuelaCaja`: en ninguno |
| P6 | El control al azar tiene éxito en el 10 % de las vidas o menos en los entornos que piden al menos coger, abrir y llegar (todos menos `LlaveInutil` y `EscuelaCaja`, en los que solo se informa) |

Si una puerta falla, se publica así. No se rediseña el entorno con estas semillas.

## Predicciones

| Entorno | Mediana del resolvedor | Éxito al azar |
| --- | --- | --- |
| DosLlaves | 17 a 22 | 0 a 5 % |
| DosPuertas | 27 a 34 | 0 a 1 % |
| PasoTapado | 28 a 35 | 0 a 1 % |
| MetaALaVista | 22 a 29 | 0 a 3 % |
| LlaveInutil | 8 a 12 | 10 a 30 % |
| EscuelaPuerta | 13 a 18 | 1 a 8 % |
| EscuelaCaja | 5 a 9 | 10 a 35 % |
| Examen | 15 a 20 | 0 a 5 % |

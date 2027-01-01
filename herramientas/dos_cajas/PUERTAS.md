# Encargo 105 · Puertas y predicciones, antes de medir

**Fecha:** 1/1/2027. **Quién:** Claude Code (Opus 5.6). Hasta aquí solo se han visto las semillas 0 a 19 (desarrollo), con sus pasos mínimos. No se ha corrido ningún control al azar. No se mide IdA.

**Semillas:** 105000 a 105199, las mismas para el resolvedor y para el azar. La semilla s usa el linaje (s // 2) % 200, así que cada linaje ve las dos necesidades.

**Orden:** primero el resolvedor; con su mediana se fija el límite de pasos de cada tipo (10 × la mediana) en `mundo.LIMITES`; después, el azar con ese límite.

## Puertas

| # | Puerta |
| --- | --- |
| P1 | Las 200 semillas de cada tipo tienen solución |
| P2 | Los 200 planes de cada tipo, repetidos en `MundoDosCajas`, acaban bien en los mismos pasos y sin error de posición |
| P3 | Nada delata el contenido: en las 200 semillas de cada tipo, dos linajes de contenido opuesto perciben exactamente lo mismo hasta abrir la primera caja |
| P4 | EXAMEN: si no se puede abrir la caja buena, no hay solución, en las 200 semillas |
| P5 | EXAMEN: 100 semillas con hambre y 100 con sed, y la caja buena es la roja en 100 |
| P6 | El máximo del resolvedor cabe en el límite de pasos |
| P7 | Azar en el EXAMEN (10 vidas por semilla, 2000): la primera caja abierta es la buena entre el 45 y el 55 % de las veces, contando solo las vidas que abren alguna |

Si una puerta falla, se publica así. No se rediseña el mundo con estas semillas.

## Predicciones

| | Mediana del resolvedor |
| --- | --- |
| E1 | 8 a 10 |
| E2a y E2b | 4 a 6 |
| EXAMEN | 5 a 7 |

Azar en el EXAMEN: abre alguna caja en el 50 a 85 % de las vidas; primera elección, 47 a 53 %.

# Encargo 107 · Puertas y predicciones, antes de medir

**Fecha:** 2/1/2027. **Quién:** Claude Code (Opus 5.6). Hasta aquí solo se han visto las semillas 0 a 19 (desarrollo), con el resolvedor. No se ha corrido ningún control al azar. No se mide IdA.

**Semillas:** 107000 a 107199, las mismas para el resolvedor y para el azar.

**Límite de pasos,** uno solo para todos los tipos y variantes: 5 × la mediana de «llegar a la despensa con la llave, diez usos y el viaje mínimo hasta la fruta», hacia arriba hasta un múltiplo de 50. Lo fija el resolvedor, antes del azar.

## Puertas

| # | Puerta |
| --- | --- |
| P1 | Las 200 semillas tienen solución con cada variante y en las dos escuelas, y cada plan, repetido en `MundoGemelas`, acaba saciado en los mismos pasos y sin error de posición |
| P2 | Sin pistas: en las 200 semillas, las tres variantes dan las mismas Observaciones y los mismos Efectos hasta el primer uso con la llave, por el camino del resolvedor y en un paseo al azar de hasta 100 pasos |
| P3 | La DURA y la ATASCADA siguen siendo iguales hasta el cuarto uso inclusive, y se separan en el quinto; la BUENA se separa en el primero. En las 200 |
| P4 | Al nacer se ven la llave y la despensa y no se ve la fruta, en las 200 |
| P5 | Con la ATASCADA, sin la fruta no hay solución, en las 200 |
| P6 | Diez usos y el viaje a la fruta caben en la mitad del límite en todas las semillas, y ese plan se repite en el mundo |
| P7 | El Repertorio real ofrece coger la llave, usar la despensa, comer la fruta, ir a las tres y recorrer; un guion que solo elige entre lo ofrecido acaba todos los tipos y variantes dentro del límite, también con diez usos de la ATASCADA (pruebas, 8 semillas por caso) |
| P8 | Azar (10 vidas por semilla y variante): con el mismo azar, el primer uso cae en el mismo paso con las tres variantes en las 2000 vidas |
| P9 | Azar: con la ATASCADA se sacia en el 10 % de las vidas o menos (comer la fruta no sale por casualidad) |

Si una puerta falla, se publica así. No se rediseña el mundo con estas semillas.

## Predicciones

| | Predicción |
| --- | --- |
| Mediana de pasos, BUENA | 8 a 10 |
| Mediana de pasos, DURA | 12 a 14 (cuatro más que la BUENA) |
| Mediana de pasos, ATASCADA | 25 a 27 |
| Límite | 250 |
| Azar: vidas que usan la despensa con la llave | 8 a 25 % |
| Azar, ATASCADA: vidas que comen la fruta | menos del 3 % |

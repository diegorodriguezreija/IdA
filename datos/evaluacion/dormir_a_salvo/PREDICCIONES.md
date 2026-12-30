# Encargo 93: puertas y predicciones, fijadas antes de medir

Escrito el 30/12/2026, antes de usar las semillas 7105 y 7106. Guion: `medir_93.py`. Plazo lógico 40, 0 latidos cortados, 24 linajes por grupo. «base»: el núcleo actual con las cuatro mejoras de D24 y sin hipótesis de S3 (D25). «salvo»: base más `dormir_a_salvo` (D26).

| Puerta | Qué | Pasa si | Predicción del autor |
| --- | --- | --- | --- |
| A | Interruptores apagados | Conducta idéntica a `main`, pytest completo y pruebas nuevas en verde | Pasa |
| B | Pradera 2 con manual, semilla 7105, 10 vidas, cuentan las 6-10 | El límite inferior del IC del 95 % de la diferencia de pasos es > 0 **y** los mordiscos dormida bajan al menos un 40 % | Entre +300 y +1200 pasos |
| C | Crafter con manual, semilla 7106, 12 vidas, cuentan las 7-12 | La Score no baja más de 2 puntos | ±1 |

**Cómo se calcula, fijado aquí.** La unidad es el linaje (la media de sus vidas que cuentan), pareado por sorteo. IC: 10 000 remuestreos de linajes (4 000 para la Score), percentiles 2,5 y 97,5. Entre vidas pasan solo las pistas, en los dos grupos. En C decide la estimación puntual de la diferencia de Score.

**Mordiscos dormida:** los que recibe el cuerpo mientras duerme, sumados en todas las vidas que cuentan. Decide la bajada del total, no la tasa por 1000 pasos, que también se publica. Si «salvo» vive más, el total es la medida más exigente.

**Lo que puede apartar el resultado de la predicción.** Ensayo con la semilla de desarrollo 31, 8 linajes, vidas 3-4 de 4, en la pradera 2:

| | Pasos frente a base | Mordiscos dormida (base: 5) |
| --- | --- | ---: |
| Lo construido | +638 [−130; +1434] | 7 |
| Prototipo F | +661 [−1008; +2177] | 9 |
| Prototipo F con la distancia del cuerpo | +358 [−1172; +1712] | 9 |

En esa muestra, mínima, los mordiscos dormida son pocos y no bajan. **La segunda condición de B puede fallar.** Crafter, 6 linajes, vidas 3-4 de 4: Score 20,5 → 21,5.

Si una puerta falla, no se ajusta nada: se informa.

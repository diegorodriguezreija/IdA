# Encargo 88: puertas y predicciones, fijadas antes de medir

Escrito el 29/12/2026, antes de usar las semillas 7088 y 7089. Guion: `medir_88.py`. Plazo lógico 40, 0 latidos cortados.

| Puerta | Qué | Pasa si | Predicción |
| --- | --- | --- | --- |
| A | Los cuatro interruptores apagados | Conducta idéntica a `main` y pytest completo en verde | Pasa |
| B | Pruebas nuevas de cada mejora | En verde | Pasa |
| C | Pradera, semilla 7088, 24 linajes × 16 vidas, cuentan las 9-16, con manual: v1 contra las cuatro encendidas | El límite inferior del IC del 95 % de la diferencia de pasos es > 0 | Del autor: entre +150 y +450 pasos |
| D | Crafter, semilla 7089, 16 linajes × 10 vidas, cuentan las 6-10, con manual | La Score no baja más de 2 puntos | Pasa |

**Cómo se calcula, fijado aquí.** La unidad es el linaje (la media de sus vidas que cuentan), pareado por sorteo. IC: 10 000 remuestreos de linajes (4 000 para la Score), percentiles 2,5 y 97,5. En D decide la estimación puntual de la diferencia de Score, no su IC; se publican los dos. Entre vidas solo pasa la sección «pistas». Los `ensayo_*` del guion usan la semilla 31 y solo comprueban que funciona.

**Lo que puede apartar el resultado del prototipo.** El mérito de una búsqueda no cuenta lo que está sin probar (decisión del autor, 29/12/2026) y `recto` ya no pierde el rumbo nuevo.

Si C o D fallan, no se ajusta nada: se informa.

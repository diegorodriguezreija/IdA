# Encargo 99: puertas y predicciones, fijadas antes de medir

Escrito el 31/12/2026, antes de usar las semillas 7121 y 7122. Guion: `medir_99.py`. Plazo lógico 40, 0 latidos cortados. «base»: el núcleo actual con D24 y D26, S3 apagado. «riesgo»: base más `riesgo_del_sitio` (D27).

| Puerta | Qué | Pasa si | Predicción del autor |
| --- | --- | --- | --- |
| A | Interruptores apagados | Conducta idéntica a `main`, pytest completo y pruebas nuevas en verde | Pasa |
| B | Pradera 2 con manual, cuerpo en cascada y `cansancio_de_descanso`. Semilla 7121, 32 linajes de 10 vidas, cuentan las 6-10 | El límite inferior del IC del 95 % de la diferencia de pasos es > 0 **y** las muertes por lobo bajan al menos un 20 % | Entre +100 y +600 pasos |
| C | Crafter con manual, semilla 7122, 24 linajes de 12 vidas, cuentan las 7-12 | La Score no baja más de 2 puntos | ±1 |

**Cómo se calcula, fijado aquí.** La unidad es el linaje (la media de sus vidas que cuentan), pareado por sorteo. IC: 10 000 remuestreos de linajes (4 000 para la Score), percentiles 2,5 y 97,5. Entre vidas pasan las pistas y, con «riesgo», sus cuentas a la mitad. La bajada de muertes por lobo es la del total de las vidas que cuentan, no la tasa por paso. En C decide la estimación puntual.

**El riesgo de cada suelo** se da al morir en la última vida: la mediana entre linajes y cuántos lo tienen en la mitad de lo normal o menos.

## Predicción del implementador

- **B no pasa.** Diferencia entre −200 y +400 pasos, con el 0 dentro del intervalo, y las muertes por lobo bajan menos del 20 %.
- **C pasa, casi sin ponerlo a prueba:** más de la mitad de las vidas serán idénticas en los dos grupos.

Se apoya en un ensayo pequeño con la semilla de desarrollo 31:

| Ensayo | base | riesgo | Diferencia |
| --- | ---: | ---: | --- |
| Pradera 2, 8 linajes, vidas 3-4 de 4, pasos | 4210 | 3819 | −391 [−1331; +593] |
| Muertes por lobo (16 vidas) | 5 | 5 | |
| Crafter, 6 linajes, vidas 3-4 de 4, Score | 21,5 | 21,5 | 0 (las 12 vidas duran lo mismo) |

**Fidelidad al prototipo.** Con la misma semilla, 6 linajes y 4 vidas, 21 de 24 vidas duran exactamente lo mismo con lo construido que con `riesgo.py` (opciones P y H). Una diferencia conocida: aquí S1 cuenta antes de decidir; allí, después.

Si una puerta falla, no se ajusta nada: se informa.

# Encargo 90: puertas y predicciones, fijadas antes de medir

Escrito el 30/12/2026, antes de usar las semillas 7095, 7096 y 7097. Guion: `medir_90.py`. Plazo lógico 40, 0 latidos cortados, 24 linajes por grupo. «base»: el núcleo actual con las cuatro mejoras de D24. «S3»: base más `probar_hipotesis` (D25).

| Puerta | Qué | Pasa si | Predicción del autor |
| --- | --- | --- | --- |
| A | Interruptor apagado | Conducta idéntica a `main`, pytest completo y pruebas nuevas en verde | Pasa |
| B | Sin manual, semilla 7095, 40 vidas, cuentan las 21-40: UnlockPickup, KeyCorridorS3R2, MultiRoom-N2-S4, MiniHack LockedDoor y Room-Monster-15x15 | El límite inferior del IC del 95 % de la diferencia de éxito es > 0 en al menos cuatro de las cinco | S3: 60-85, 30-45, 85-97, 95-100 y 50-62 % |
| C | Pradera con manual, semilla 7096, 16 vidas, cuentan las 9-16 | El límite inferior del IC del 95 % de la diferencia es > −100 pasos | Entre +100 y +500 |
| D | Crafter con manual, semilla 7097, 12 vidas, cuentan las 7-12 | La Score no baja más de 2 puntos | Pasa |

**Cómo se calcula, fijado aquí.** La unidad es el linaje (la media de sus vidas que cuentan), pareado por sorteo. IC: 10 000 remuestreos de linajes (4 000 para la Score), percentiles 2,5 y 97,5. En D decide la estimación puntual de la diferencia de Score; se publica también su IC. Entre vidas pasan las pistas en los dos grupos y, en S3, además la sección «valor_actos» (pesos y veces).

**Lo que puede apartar el resultado de la predicción.** Las predicciones salen del prototipo, que anulaba la novedad y el cansancio con su operación «0». Lo construido los conserva (decidido por el autor, 30/12/2026). Ensayo con la semilla de desarrollo 31, 8 linajes, vidas 16-30 de 30, S3: UnlockPickup 82,5, KeyCorridor 42,5, MultiRoom 99,2, LockedDoor 40,8 y Room-Monster 55,8 %. **LockedDoor quedará, previsiblemente, muy por debajo de 95-100.** En el ensayo de Crafter, S3 no decidió en ningún latido.

Si una puerta falla, no se ajusta nada: se informa.

# Encargo 106: puertas y predicciones, fijadas antes de medir

2/1/2027, antes de usar las semillas 7151 a 7155. Guion: `medir_106.py`, que vive las vidas con el medidor del 103. Plazo lógico 40, 0 latidos cortados.

- **«sin regla»:** la Proactiva del 103, con la regla neutralizada desde el medidor.
- **«con regla»:** la misma, con la regla.
- **«sin Proactiva»:** `probar_hipotesis` sin `proactiva_s3`.
- Las cuatro mejoras de D24 están encendidas en los tres grupos.

| Puerta | Qué | Pasa si (sobre la estimación) | Predicción |
| --- | --- | --- | --- |
| A | Interruptor apagado (semilla 31) | `EQUIVALENCIA: OK`, idéntico a `main` y suite en verde | Pasa |
| B | Dos cajas, semilla 7151, 40 linajes, protocolo de la puerta G del 103 | Con la regla, la primera caja es la buena en ≥ 90 % de los 80 exámenes, y no menos que sin ella | Pasa. Con regla, 92 a 100 %; sin ella, 75 a 90 % |
| C | Pradera con manual, semilla 7152, 24 × 10, cuentan las vidas 6-10 | con regla − sin regla ≥ −100 pasos | Pasa. Diferencia entre −60 y +60: la regla casi no habla; si no habla nunca, 0 exacto |
| D | Crafter con manual, semillas 7153 y 7154 juntas, 24 × 12 cada una, las 12 vidas | con regla − sin Proactiva ≥ −1 de Score | Entre −1,5 y +1,5: puede fallar por ruido |
| E | Room-Monster-15x15 sin manual (WSL), semilla 7155, 24 × 40 | con regla − sin regla ≥ −5 puntos de éxito | Pasa. Entre 0 y +10 |
| F | Latidos de vidas sin la regla en los que hoy gana una urgencia | La decisión no cambia en ninguno | Pasa: 0 cambios |

## La regla, como queda escrita

Con un plan para una necesidad (no un experimento), a `Hipotesis` no la callan los candidatos con la marca `prueba` en el origen. La llevan dos propuestas de S1 (probar algo nuevo y acercarse a ello) y `_jugar`, `_soltar_para_probar` y `_explorar_efectos` de `PerseguirMetas`. A las de S1 se les pide además la condición de `_corta`. Las de seguridad no cuentan nunca.

- **Por qué la marca también en S1.** El encargo cita la condición de `_corta`. Sola no basta: cuando S1 se mueve, la clase de su propuesta es la del suelo, así que «no sé si alimenta» sale cierto también cuando va hacia comida conocida. En el ensayo de la pradera, esa lectura cambia 95 de los 2691 latidos en que gana S1 hacia lo que cree que sacia, y F no pasaría. Con la marca cambian 0. En las dos cajas, las dos lecturas dan lo mismo.
- **`_explorar_efectos` lleva la marca, pero hoy no tiene efecto.** Solo prueba si hay metas pendientes, y con ellas S3 calla igual que antes, como pide el encargo.
- **`Prevision` no cambia.** Ya planea en esos latidos: solo deja de hacerlo con metas pendientes y otro candidato, con el sueño ineludible o sin terreno. Hay una prueba que lo comprueba.

## Cómo se calcula, fijado aquí

- **La unidad es el linaje**, pareado por sorteo. IC del 95 %: 10 000 remuestreos de linajes (4000 para la Score).
- **B** cuenta sobre los 80 exámenes: no abrir ninguna caja es un fallo.
- **D** junta los 48 linajes y calcula una Score con sus 576 vidas por grupo. Como dato, las vidas 1-6 y 7-12 y cada semilla por separado.
- **C** da además las muertes por lobo y los mordiscos. No son puerta.
- **F.** Se viven vidas sin la regla y, en cada latido, se repite la decisión de `Hipotesis` con ella sobre el mismo estado. Si en los dos casos calla, lo que queda del latido es igual y la decisión también. Son urgencias: la seguridad, los reflejos y el Core; dormir o ir a dormir; S1 hacia lo que cree que sacia; y S2 o S3 al servicio de una necesidad con déficit de 0,35 o más. Una prueba de S1 no es una urgencia, aunque apriete el hambre: es lo que la regla quiere cambiar. Lotes `F_pradera`, `F_crafter`, `F_monster` y `F_cajas`, con la semilla de desarrollo 31, más todos los latidos de los grupos sin la regla de B, C y E.
- **«Habla»:** latidos en que S3 decide y sin la regla habría callado.

## De dónde salen las predicciones

Del prototipo del encargo (dos cajas, 74 → 80 de 80) y de estos ensayos con la semilla 31, que no miden ninguna puerta:

| Ensayo, semilla 31 | sin regla | con regla | Habla, por vida |
| --- | ---: | ---: | ---: |
| Dos cajas, 12 linajes, aciertos de 24 | 20 | 24 | 0,72 |
| Pradera, 4 linajes, vidas 1-2, pasos | 1874 | 1874 | 0 |
| Room-Monster, 8 linajes, vidas 1-20, éxito | 76,2 % | 83,8 % | 0,81 |

| Ensayo, semilla 31 | sin Proactiva | con regla | Habla, por vida |
| --- | ---: | ---: | ---: |
| Crafter, 4 linajes, vidas 1-2, Score | 9,43 | 14,32 | 0 |

En los ensayos, la regla no habla en la pradera ni en Crafter. **Si en las puertas tampoco habla, C y D no dicen nada sobre ella:** C daría 0 y D sería otra réplica de la puerta C del 103.

Si una puerta falla, no se ajusta nada: se informa.

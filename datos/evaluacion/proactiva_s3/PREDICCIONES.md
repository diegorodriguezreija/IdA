# Encargo 103: puertas y predicciones, fijadas antes de medir

2/1/2027, antes de usar las semillas 7140, 7141, 7142, 7143 y 7147. Guion: `medir_103.py`. Plazo lógico 40, 0 latidos cortados. «sin»: el núcleo actual con las cuatro mejoras de D24 y `probar_hipotesis`. «con»: lo mismo con `proactiva_s3` (D29).

| Puerta | Qué | Pasa si | Predicción |
| --- | --- | --- | --- |
| A | Interruptor apagado (semilla 31) | `EQUIVALENCIA: OK`, idéntico a `main` acción a acción y suite completa en verde | Pasa |
| B | Cinco puzles sin manual, semilla 7140, 16 linajes × 20 vidas, cuentan las 1-10 | con − sin ≥ +30 puntos de éxito, con el límite inferior del IC > 0, en al menos 4 de 5 | Pasa 4 de 5. DosLlaves +45 a +65, LlaveInutil +12 a +30 (no llega), MetaALaVista +50 a +70, DosPuertas +60 a +80, PasoTapado +45 a +65 |
| C | Crafter con manual, semilla 7141, 24 × 12, cuentan las 7-12 | La Score no baja más de 1 punto (estimación) | Entre −2 y +2: puede fallar por ruido. S3 decide en menos del 1 % de los latidos |
| D | Pradera con manual, semilla 7142, 24 × 10, cuentan las 6-10 | La diferencia de pasos no baja de −100 (estimación) | Entre 0 y +500 |
| E | Room-Monster-15x15 sin manual (WSL), semilla 7143, 24 × 40 | El éxito no baja más de 5 puntos (estimación) | Entre +20 y +35 |
| F | Efecto heredado falso, «usar la caja sacia», con 200 confirmaciones, en UnlockPickup, semilla 7140, 24 linajes | Éxito ≥ 90 % en la 2.ª vida | Entre 79 y 96 %: no sé si pasa |
| G | Dos cajas, semilla 7147, 40 linajes: 8 vidas de E1, 6 pares de E2a y E2b y dos exámenes por separado | La primera caja es la buena en ≥ 75 % de las vidas que abren alguna, con el límite inferior del IC > 50 %; con los efectos de las cajas intercambiados, < 25 % | con 80 a 97 %, sin 40 a 60 %, intercambiado 2 a 15 % |

## Cómo se calcula, fijado aquí

- **La unidad es el linaje**, pareado por sorteo. IC del 95 %: 10 000 remuestreos de linajes (4 000 para la Score). En G, aciertos entre vidas que abren, remuestreando linajes.
- **Herencia:** pistas y «valor_actos» (pesos y veces) en los dos grupos; «efectos», solo en «con».
- **E:** el encargo no dice qué vidas cuentan. Cuentan las 40; se dan también las 21-40, las del encargo 90.
- **G:** el linaje i usa el contenido del linaje i − 1 del mundo (20 y 20). Los dos exámenes usan dos semillas seguidas, que dan una con hambre y otra con sed. El control intercambia las dos cajas solo en la sección «efectos».
- **D** da además las muertes por lobo y los mordiscos, con y sin. No son puerta.
- **Siempre:** latidos por segundo, potencia gastada, cuántas veces planea S3 por vida, en cuántas decisiones interviene y el número de contextos de «efectos». La velocidad en la pradera se mide aparte, con un solo proceso (`--coste`).

## Cómo se lee la puerta F

El encargo no dice a quién se le da el efecto falso. Lo decido aquí, antes de medir, y A1 puede corregirlo:

- **Es la puerta (`F_criado`):** un linaje con 10 vidas vividas. La vida 11 hereda el efecto falso y cuenta la 12, la segunda con él. El falso va el primero de la lista, para que gane los empates con el verdadero: es el caso exigente.
- **Como dato (`F`):** un linaje recién nacido que solo hereda el efecto falso; cuenta la vida 2. No sirve de puerta: en el ensayo, el mismo linaje sin efecto falso tampoco llega (38 % en la vida 2). **Con esta lectura, F no pasaría.**
- **Como dato (`F_final`):** igual que `F_criado`, con el falso el último de la lista.

Si `F_criado` falla, «efectos» no se hereda, como fija el añadido del encargo.

## De dónde salen las predicciones

De las cifras del prototipo que da el encargo (B, C, D y G) y de ensayos con la semilla de desarrollo 31, que no miden ninguna puerta. El código hace lo mismo que el prototipo de referencia (modo D, con el arreglo de `desaparece` y los empates en orden fijo) acción a acción en las 31 corridas comparadas: seis puzles, UnlockPickup, pradera, Crafter y dos cajas.

| Ensayo, semilla 31 | sin | con |
| --- | ---: | ---: |
| DosLlaves, 3 linajes, vidas 1-10, éxito | 20,0 % | 86,7 % |
| Room-Monster, 8 linajes, vidas 1-20, éxito | 45,6 % | 76,2 % |
| Pradera, 3 linajes, vidas 1-2, pasos | 1275 | 2399 |
| Crafter, 3 linajes, vidas 1-2, Score | 8,05 | 9,44 |
| Dos cajas, 12 linajes, primera caja buena | 52,4 % | 87,0 % (intercambiado, 8,7 %) |

| Ensayo de F, semilla 31, 24 linajes, éxito | sin efecto falso | con efecto falso |
| --- | ---: | ---: |
| `F_criado`, vidas 11 y 12 | 100 y 100 % | 29,2 y 87,5 % |
| `F_final`, vidas 11 y 12 | 100 y 100 % | 66,7 y 91,7 % |
| `F`, vida 2 | 37,5 % | 25,0 % |

Si una puerta falla, no se ajusta nada: se informa.

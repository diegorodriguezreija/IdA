# Encargo 107 · El mundo de las gemelas: informe

**Fecha:** 2/1/2027. **Quién:** Claude Code (Opus 5.6). No se ha medido IdA.

**Resultado:** el mundo está hecho y pasa las nueve puertas de [`PUERTAS.md`](PUERTAS.md), fijadas antes de medir. De las 6 predicciones se cumplen 3. No se ha tocado `ida/`.

## El mundo

Se crea con `MundoGemelas(tipo, variante)`. Es una franja de 5 × 32 casillas, orientada al azar, con el cuerpo cuadrícula de giro, hambre y sin manual. El cuerpo ve a su alrededor hasta 7 casillas.

- **La llave,** en el suelo, a 2 o 3 pasos de donde nace.
- **La despensa,** una puerta cerrada en la pared, a 5 pasos. Sacia al usarla con la llave en la mano.
- **La otra comida,** una fruta, a 24–26 pasos de donde nace y a 23–27 de la despensa. No se ve al nacer.

| Tipo | Qué hay |
| --- | --- |
| ESCUELA_DESPENSA | La llave y la despensa, que abre a la primera |
| ESCUELA_COMIDA | Solo la fruta, en su mismo sitio |
| EXAMEN | Todo, con una variante. Una vida |
| VIDAS | Como el EXAMEN, para vidas seguidas: la variante es la misma en todas y cada vida estrena la despensa |

Las variantes: **BUENA** abre al primer uso con la llave, **DURA** al quinto y **ATASCADA** nunca. Un uso que no abre no cambia nada que se perciba. El mapa depende solo de la semilla. Todos los tipos acaban al saciarse o a los 250 pasos.

**Registro** (`diagnostico()`): latido y paso del primer uso con la llave, usos con ella, pasos desde el primer uso fallido hasta alejarse y hasta comer, qué comió y si usó la despensa antes que la otra comida. Además: usos sin llave, usos hechos al volver tras alejarse y número de vida.

## Medidas

200 semillas (107000 a 107199). Entre paréntesis, la predicción; en negrita, la que falla.

| | Con solución | Pasos mínimos: mediana | Máximo |
| --- | --- | --- | --- |
| BUENA | 200/200 | **11** (8–10) | 15 |
| DURA | 200/200 | **15** (12–14) | 19 |
| ATASCADA | 200/200 | 27 (25–27) | 29 |
| ESCUELA_DESPENSA | 200/200 | 11 | 15 |
| ESCUELA_COMIDA | 200/200 | 27 | 28 |

- **Las tres perciben lo mismo** hasta el primer uso con la llave, en las 200 semillas: mismas Observaciones y mismos Efectos, por el camino del resolvedor y en un paseo al azar de hasta 100 pasos. La DURA y la ATASCADA siguen iguales hasta el cuarto uso y se separan en el quinto.
- **Con la ATASCADA, sin la fruta no hay solución** en ninguna semilla.
- **El límite sobra:** llegar a la despensa, diez usos y el viaje a la fruta piden 45 pasos de mediana y 52 como máximo.
- **El cuerpo ofrece todos los actos.** Con el Repertorio y el Motor reales del núcleo v2, un guion que solo elige entre los actos ofrecidos acaba todos los casos dentro del límite, también con diez usos de la ATASCADA y buscando la fruta con «recorrer» (8 semillas por caso, en las pruebas). Sustituye la elección del Tribunal: no dice nada de lo que haría IdA.

**Azar** (10 vidas por semilla y variante, 6000, eligiendo por igual entre las 7 acciones elementales; las tres variantes reciben el mismo azar):

| | BUENA | DURA | ATASCADA |
| --- | --- | --- | --- |
| Vidas que usan la despensa con la llave | 96 de 2000: **4,8 %** (8–25 %) | 96 | 96 |
| Usos en esas vidas: mediana y máximo | 1 y 1 | 2 y 5 | 2 y 11 |
| Vidas que comen de la despensa | 96 | 5 | 0 |
| Vidas que comen la fruta | 0 | 0 | 0 (menos del 3 %) |

El primer uso cae en el mismo paso con las tres variantes en las 2000 vidas.

## Decisiones que conviene revisar

1. **Alejarse** es llegar a 4 casillas o más de la despensa (`LEJOS`), la primera vez. Quien se aleja y vuelve se ve en `usos_al_volver`.
2. **En VIDAS, la DURA empieza de cero en cada vida:** hacen falta otros cinco usos. Las semillas de las vidas las pone quien mide; puede repetir mapa o cambiarlo.
3. **ESCUELA_COMIDA deja la fruta a unos 25 pasos,** como en el EXAMEN. Enseña también que hay que recorrer para encontrarla, pero un individuo que no la encuentre no aprende que se come.
4. **La llave no se puede soltar** (el mundo no tiene ese verbo), para que nadie la pierda por el camino.

## Al medir IdA

- **Mirar cuántas vidas de ESCUELA_COMIDA llegan a comer.** Sin eso, la fruta del EXAMEN no es de una clase conocida.
- **La terquedad solo existe en las vidas que usan la despensa con la llave.** Hay que dar cuántas son.
- **El azar no sirve de referencia de terquedad:** solo 96 vidas de 2000 llegan a usarla. La comparación útil es entre variantes, con las mismas semillas.
- **Dejarla pronto no es siempre mejor.** Hasta el quinto uso nada distingue la DURA, en la que compensa insistir, de la ATASCADA.

## Repetir

```
python -m herramientas.gemelas.medir resolver --salida <carpeta>
python -m herramientas.gemelas.medir azar --salida <carpeta>
python -m pytest -q herramientas/gemelas
```

Los datos por semilla y por vida están en [`resultados/`](resultados/). `pytest` sin argumentos (y por tanto la CI) solo mira `tests/` y no pasa estas pruebas.

**Sobriedad (D18) y generalidad (D20):** no se toca `ida/`; Componentes, piezas propias y parámetros, igual que antes.

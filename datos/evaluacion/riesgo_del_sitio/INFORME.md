# Encargo 99: el riesgo del sitio (D27)

31/12/2026. Rama `nucleo/riesgo-del-sitio`, desde `origin/main` (`44fd98e8`). Medido en `09f3cf58`. Las puertas y las predicciones se subieron antes de medir ([`PREDICCIONES.md`](PREDICCIONES.md)).

«base»: el núcleo actual con D24 y D26, sin hipótesis de S3. «riesgo»: base más `riesgo_del_sitio`.

## Resultado

**La puerta B no pasa.** Las muertes por lobo bajan un 40 %, pero la mejora en pasos no se distingue de 0. No se ha ajustado nada después de medir. El interruptor queda apagado.

| Puerta | Resultado | Pasa |
| --- | --- | --- |
| A. Interruptores apagados | `EQUIVALENCIA: OK`. Idéntico a `main` acción a acción y en el legado en 35 casos (7 mundos; modos actual, D24, D25, D26 y v2). pytest: 2965 en verde, 0 fallos, 22 saltados, 1 fallo esperado (xfail) | Sí |
| B. Pradera 2 con manual, cuerpo en cascada y `cansancio_de_descanso`. Semilla 7121, 32 linajes de 10 vidas, cuentan las 6-10 | Pasos: 3966 → 4222, **+256 [−36; +537]** (se pedía un límite inferior > 0); mejoran 20 de 32 linajes. Muertes por lobo: 53 → 32, **−40 % [−55; −21]** (se pedía −20 %) | **No** |
| C. Crafter con manual, semilla 7122, 24 linajes de 12 vidas, cuentan las 7-12 | Score 23,72 [22,25; 24,88] → 23,70 [22,19; 24,88]: **−0,02 [−0,34; +0,36]** (−2 como mucho) | Sí |

Plazo lógico 40, 0 latidos cortados. IC del 95 % por linajes pareados.

**Las predicciones.** La estimación de B cae en el rango del autor (de +100 a +600), pero con un intervalo que incluye el 0. El implementador predijo que B no pasaría y acertó en los pasos; se equivocó en los lobos (esperaba menos del 20 %). C sale como esperaban los dos.

## Causas de muerte

| Pradera 2 (160 vidas por grupo) | base | riesgo |
| --- | ---: | ---: |
| Lobo | 53 | 32 |
| Sed | 23 | 29 |
| Hambre | 11 | 13 |
| Llega viva al tope de 6000 pasos | 73 | 86 |

| Crafter (144 vidas por grupo) | base | riesgo |
| --- | ---: | ---: |
| Zombi | 65 | 63 |
| Hambre | 38 | 39 |
| Desgaste | 19 | 19 |
| Sed | 17 | 17 |
| Flecha | 2 | 3 |
| Agotamiento («cansancio») | 2 | 2 |
| Esqueleto | 1 | 1 |

## Qué riesgo aprende para cada suelo

1 es lo normal; menos, más seguro. Al acabar la última vida de cada linaje, con lo heredado. «Suelo mejor»: linajes con el riesgo en 0,5 o menos.

| Pradera 2 | Riesgo, mediana [cuartiles] | Prueba, mediana | Suelo mejor |
| --- | --- | ---: | ---: |
| Árida | 0,29 [0,22; 0,48] | 0,71 | 24 de 32 |
| Río | 0,58 [0,42; 0,72] | 0,42 | 9 de 32 |
| Vado | 1,00 [0,99; 1,10] | 0,01 | 0 de 32 |
| Llanura | 1,10 [0,74; 1,35] | 0,85 | 2 de 32 |
| Orilla | 1,75 [1,36; 2,46] | 0,68 | 0 de 32 |

| Crafter | Riesgo, mediana [cuartiles] | Prueba, mediana | Suelo mejor |
| --- | --- | ---: | ---: |
| Piedra | 0,23 [0,16; 0,30] | 0,77 | 24 de 24 |
| Agua | 0,29 [0,23; 0,37] | 0,82 | 23 de 24 |
| Árbol | 0,45 [0,38; 0,52] | 0,55 | 15 de 24 |
| Carbón | 0,78 [0,71; 0,90] | 0,22 | 2 de 24 |
| Mesa | 0,90 [0,86; 0,93] | 0,10 | 0 de 24 |
| Hierro | 0,91 [0,86; 0,97] | 0,09 | 1 de 24 |
| Horno | 0,96 [0,90; 0,98] | 0,04 | 0 de 24 |
| Diamante | 0,97 [0,96; 0,99] | 0,03 | 0 de 22 |
| Hierba | 0,99 [0,73; 1,17] | 0,94 | 1 de 24 |
| Arena | 1,10 [0,94; 1,35] | 0,63 | 0 de 24 |
| Camino | 2,28 [1,91; 2,86] | 0,71 | 0 de 24 |
| Lava | 4,87 [1,88; 7,47] | 0,05 | 0 de 23 |

En la pradera 2 aprende que la orilla, donde está el agua, tiene más riesgo, y que la zona árida tiene menos. En Crafter, los suelos con menos riesgo que se aprenden bien (piedra, agua y árbol) no se pueden pisar: no sirven como destino. La lava cuenta como peligrosa ella misma.

## Lo que se ve en los datos

**Pradera 2.**

- Las muertes por lobo bajan de 0,084 a 0,047 por cada 1000 pasos. Los mordiscos despierta, de 161 a 117 (de 0,25 a 0,17 por 1000 pasos), y dormida, de 59 a 45 (de 0,09 a 0,07).
- Las muertes por sed suben de 23 a 29 (de 0,036 a 0,043 por 1000 pasos) y las de hambre, de 11 a 13. De las 53 vidas que en «base» mata un lobo, con «riesgo» 21 llegan al tope, 21 mueren igualmente por un lobo, 7 de sed y 4 de hambre.
- El sueño se cae más veces por agotamiento (157 → 261) y más vidas mueren con la energía a 0 (36 → 43).
- Va a dormir a otro suelo en 102 de las 160 vidas: 10 931 latidos, 71 de mediana en esas vidas y hasta 526 en una.
- Al huir coincide con el suelo mejor en 3537 de 10 777 latidos de huida, en 76 vidas.
- 53 de las 160 vidas dan el mismo resultado en los dos grupos (pasos, causa y vitales). El tope de 6000 pasos corta 73 y 86 vidas: la diferencia sin tope no se conoce.

**Una explicación posible, sin comprobar:** el suelo con menos riesgo es el más alejado del agua, y parte de lo que se gana con los lobos se paga en sed, hambre y energía. Las diferencias en sed y hambre son pequeñas (6 y 2 muertes) y pueden ser azar.

**Crafter. La puerta C casi no pone a prueba la regla.** 133 de las 144 vidas dan el mismo resultado en los dos grupos. No va a dormir a otro suelo ninguna vez y al huir lo usa en 138 latidos de 16 vidas.

## Diferencias con el prototipo (`riesgo.py`, opciones P y H)

1. Con un hogar conocido solo duerme en él, como manda D26. El prototipo la haría salir.
2. El destino tiene que poder pisarse y no ser peligroso. El prototipo no miraba si era peligroso.
3. S1 cuenta antes de decidir; el prototipo, después.
4. «La mitad de riesgo» es como en el prototipo, por decisión del autor: 0,5 × el menor entre el riesgo del sitio y 1.

## Límites

- Una semilla por puerta, ya gastada: 7121 y 7122.
- Solo se ha medido el conjunto: no se sabe cuánto aportan `Huir` y `Refugiarse` por separado.
- El arreglo de S3 (no elegir dormir tras un susto) solo tiene pruebas, como pedía el encargo.
- En Crafter no se enciende `cansancio_de_descanso`: el encargo solo lo pide para la pradera 2.
- La pradera 2 es la de `44fd98e8`, sin el relieve del encargo 97.
- MiniHack no se ha comprobado (necesita WSL).

## Sobriedad (D18) y generalidad (D20)

- **Componentes y estrategias:** ninguno nuevo; se amplían `Supervivencia`, `Huir`, `Refugiarse` e `Hipotesis`. **Piezas propias de un mundo:** 0 antes y 0 después.
- **Interruptores:** 1. **Sección de memoria:** 1 («riesgo»), con `Supervivencia` como dueña. **Constantes nuevas:** 7, con los valores del encargo y sin ajustar: radio 3, previo 10, mitad 0,5, 40 pasos, herencia 0,5, casi igual 0,1 y cansancio 0,85.
- **Generalidad:** nada nombra clases de un mundo (`test_pureza` en verde y las pruebas nuevas usan clases inventadas). «Peligroso» es lo que cree la memoria. El radio y los pasos son de cuadrícula; no se ha probado si valen en otras escalas.
- **Las tres preguntas de D18:** no busca Score; sirve a la seguridad. Con B sin pasar, su beneficio para la vida entera no está demostrado.

## Cómo repetirlo

```
python datos/evaluacion/riesgo_del_sitio/medir_99.py --puerta B --salida CARPETA_TEMPORAL --procesos 2
python datos/evaluacion/riesgo_del_sitio/medir_99.py --puerta B --resumir datos/evaluacion/riesgo_del_sitio/B
```

Igual con `C`. Los resúmenes están en `resumen_B.json` y `resumen_C.json`.

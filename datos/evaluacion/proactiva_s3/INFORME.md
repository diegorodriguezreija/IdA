# Encargo 103: la Proactiva de S3 (D29)

2/1/2027. Rama `nucleo/proactiva-103`, con `origin/main` (`ed55de05`) fusionado. Medido en `d845cef7`. Las puertas y las predicciones se subieron antes de medir ([`PREDICCIONES.md`](PREDICCIONES.md)).

«sin»: el núcleo actual con las cuatro mejoras de D24 y `probar_hipotesis`. «con»: lo mismo con `proactiva_s3`.

## Resultado

**Pasan A, B, D, E y G. No pasan C ni F.** No se ha ajustado nada.

| Puerta | Resultado | Pasa |
| --- | --- | --- |
| A. Apagado | `EQUIVALENCIA: OK`. Idéntico a `main` acción a acción y en el legado en 20 casos (semilla 31): Crafter, pradera, dos cajas, DosPuertas y PasoTapado, con y sin `probar_hipotesis`. pytest: 3096 en verde, 0 fallos, 22 saltados, 1 fallo esperado. En WSL, tres ficheros: 99 en verde | Sí |
| B. Puzles, semilla 7140 | 4 de 5 llegan a +30 puntos; tabla siguiente | Sí |
| C. Crafter, semilla 7141, vidas 7-12 | Score 23,56 → 22,17: **−1,39 [−2,36; −0,56]**. Se admitía −1 | **No** |
| D. Pradera, semilla 7142, vidas 6-10 | 1275 → 1463 pasos: **+188 [−58; +410]**. Mejoran 16 de 24 linajes | Sí |
| E. Room-Monster, semilla 7143, 40 vidas | 53,4 → 79,2 %: **+25,7 [22,4; 28,9]**. Mejoran los 24 linajes. Vidas 21-40: +26,9 [22,1; 31,0] | Sí |
| F. Efecto heredado falso, semilla 7140 | **87,5 % [70,8; 100]** en la 2.ª vida: 21 de 24. Hacían falta 22 | **No** |
| G. Dos cajas, semilla 7147 | La primera caja es la buena en **90,1 % [81,7; 97,2]** de las vidas que abren alguna (64 de 71) y en el 80 % de los 80 exámenes | Sí |

Puerta B, éxito en % de las vidas 1-10, 16 linajes:

| Puzle | sin | con | Diferencia [IC 95 %] | Predicción | Vidas 11-20 |
| --- | ---: | ---: | --- | --- | --- |
| DosLlaves | 25,0 | 68,8 | +43,8 [32,5; 54,4] | 45 a 65: por debajo | 25,0 → 100 |
| LlaveInutil | 71,9 | 98,1 | +26,2 [15,6; 37,5] | 12 a 30: dentro | 93,8 → 100 |
| MetaALaVista | 36,9 | 97,5 | +60,6 [55,0; 66,2] | 50 a 70: dentro | 51,2 → 100 |
| DosPuertas | 3,1 | 71,9 | +68,8 [65,6; 71,9] | 60 a 80: dentro | 5,0 → 98,1 |
| PasoTapado | 5,6 | 55,0 | +49,4 [35,6; 62,5] | 45 a 65: dentro | 7,5 → 96,2 |

LlaveInutil no llega a +30 porque sin la Proactiva ya se resuelve el 72 %. Las demás predicciones se cumplen. 0 latidos cortados en los doce lotes.

## La herencia de «efectos»: se mantiene, provisional

El añadido del encargo fijó que, si F falla, «efectos» no se hereda. **F no pasa, por un linaje. La herencia se mantiene por decisión del autor (2/1/2027),** con el interruptor apagado, hasta medir la terquedad entre generaciones (encargo 107). El código no cambia: es el que se midió.

**Qué pasa en F.** Éxito en % por vida; el efecto falso entra en la 11 y la puerta mira la 12:

| | Vida 11 | 12 | 13 | 14 | 15-20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sin efecto falso | 100 | 100 | 100 | 100 | 100 |
| Con él, gana los empates (la puerta) | 20,8 | 87,5 | 91,7 | 100 | 100 |
| Con él, los pierde (como dato) | 45,8 | 100 | 95,8 | 100 | no medido |

El efecto falso cuesta cerca de una vida y desde la 14 no se nota. En un linaje recién nacido, que solo hereda lo falso, pesa más: 8,3 % en la vida 2 frente al 33,3 % sin él, y 79,2 % frente a 95,8 % en la 10.

**Qué se pierde si no se hereda** (semilla de desarrollo 31, 8 linajes, vidas 1-10; orienta, no es una puerta):

| Éxito en % | sin Proactiva | con, hereda | con, no hereda |
| --- | ---: | ---: | ---: |
| DosLlaves | 20,0 | 78,8 | 26,2 |
| LlaveInutil | 61,2 | 97,5 | 78,8 |
| MetaALaVista | 38,8 | 97,5 | 71,2 |
| DosPuertas | 5,0 | 65,0 | 2,5 |
| PasoTapado | 3,8 | 33,8 | 8,8 |
| Dos cajas, aciertos de las que abren | 11 de 21 | 20 de 23 | 13 de 23 |

Sin herencia, solo MetaALaVista pasaría de +30: **la puerta B fallaría.** En las dos cajas el acierto queda cerca del azar, porque lo aprendido en la escuela no llega al examen.

**La lectura de F es mía.** El encargo no dice a quién se le da el efecto falso. Elegí un linaje con 10 vidas vividas y el caso exigente, antes de medir. Con la lectura de recién nacido también falla, pero ahí el linaje sin efecto falso tampoco llega al 90 %.

## Crafter: una bajada que no se repite en la réplica

**La puerta C sigue constando como no pasada.** Lo medido con su semilla, la 7141:

- **S3 interviene poco:** decide en 286 de 44 578 latidos sin la Proactiva (46 de 144 vidas) y en 347 de 41 444 con ella (45 de 144). En 171 de esas 347 hace el primer acto del plan.
- **La bajada aparece aunque S3 no decida.** En las 99 vidas en que no decidió nunca, los logros bajan 0,45 por vida; en las 45 en que sí, 0,56.
- **Las vidas divergen pronto:** solo 2 de las 24 primeras vidas son iguales. Con el interruptor, el `Repertorio` evita lo que hace daño y eso cambia también los sorteos. No he comprobado si es la causa.
- **No aparece en las vidas 1-6:** 9,90 logros por vida sin y 9,97 con. En las 7-12, 10,41 y 9,92.
- El intervalo no incluye el 0, pero es una sola semilla.

**Réplica de A1,** hecha después con el código de esta rama: semilla 7150, 24 linajes de 12 vidas. Son las cifras que dio A1; sus datos no están en esta carpeta y no las he recalculado.

| Score, vidas 7-12 | |
| --- | ---: |
| sin | 21,75 |
| con | 22,29 |
| Placebo: con, y `ValorPlan` a 0 | 22,09 |

| Con − sin | Diferencia [IC 95 %] |
| --- | --- |
| Vidas 7-12 | +0,53 [−1,09; +2,47] |
| Las 12 vidas | +0,24 [−1,24; +1,71] |

La bajada de la 7141 no se repite. La réplica tampoco demuestra una mejora: los dos intervalos incluyen el 0.

## Pradera: lobos y mordiscos

120 vidas por grupo (las 6-10). No es puerta.

| | sin | con | Diferencia por vida [IC 95 %] |
| --- | ---: | ---: | --- |
| Muertes por lobo | 48 | 44 | −0,03 [−0,16; +0,08] |
| Mordiscos | 202 | 200 | −0,02 [−0,51; +0,48] |
| Muertes por lobo por 1000 pasos | 0,31 | 0,25 | |
| Mordiscos por 1000 pasos | 1,32 | 1,14 | |
| Muertes por sed / hambre / agotamiento | 25 / 24 / 0 | 21 / 13 / 1 | |
| Llegan vivas al final | 23 | 41 | |

Por vida, lobos y mordiscos quedan igual. La puerta D dice que no estorba; **no demuestra que mejore,** porque el intervalo incluye el 0.

## Dos cajas

| | Aciertan / abren / exámenes | % de las que abren [IC 95 %] | Con hambre | Con sed |
| --- | --- | --- | --- | --- |
| con | 64 / 71 / 80 | 90,1 [81,7; 97,2] | 31 de 36 | 33 de 35 |
| sin | 31 / 69 / 80 | 44,9 [33,3; 56,5] | 16 de 36 | 15 de 33 |
| con, efectos intercambiados | 4 / 73 / 80 | 5,5 [1,3; 11,0] | 3 de 37 | 1 de 36 |

El control indica que la elección sale de «efectos»: al intercambiarlos, elige la otra caja. Queda algo por debajo del prototipo (96 % de las que abren y 91 % de los 80).

**Un límite de la escuela:** abrir la segunda caja acaba la vida, y del último acto solo se ve si alivió. Cada vida de E1 enseña el contenido de una sola caja.

## Cuánto planea y cuánto cuesta

La pieza `Plan` va a `ef` y no cuesta atención ni potencia: es una deuda, declarada en D29. Medias por vida del grupo «con», en todas las vidas:

| | Latidos | Con plan | Con experimento | Decide S3 | Hace el acto del plan o experimento |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pradera | 1464 | 207,3 | 64,4 | 702,1 | 17,5 |
| Crafter | 297 | 4,7 | 17,2 | 2,5 | 1,4 |
| Room-Monster | 16 | 13,8 | 1,5 | 13,4 | 11,9 |
| Dos cajas | 18 | 3,6 | 10,6 | 6,7 | 3,2 |

En la pradera planea en 272 latidos por vida y solo en 17,5 se hace ese acto: casi todo ese trabajo no llega a la conducta.

| Con frente a sin | Latidos por segundo | Potencia por latido |
| --- | --- | --- |
| Pradera, un proceso solo (semilla 31, 4 vidas de hasta 1500 latidos) | 261,5 → 211,6: −19 % | 8,84 → 8,96 |
| Pradera, durante la medida | 178,1 → 135,6: −24 % | 8,37 → 8,75 |
| Crafter, durante la medida | 62,7 → 61,5: −2 % | 12,00 → 11,98 |
| Room-Monster, durante la medida | 141,8 → 120,3: −15 % | 4,61 → 5,35 |
| Dos cajas, durante la medida | 409,1 → 364,0: −11 % | 2,18 → 2,29 |

- **La pradera no pasa del 25 %, pero se acerca.** Las vidas de los dos grupos no son las mismas, así que parte de la diferencia es de conducta.
- **«Efectos» no tiene tope de contextos.** De la primera a la última vida: pradera, de 5 a 8,3 (10 vidas); Room-Monster, de 4,5 a 7,5 (40); dos cajas, de 4,4 a 12,5 (22); **Crafter, de 11,5 a 65,9 (12), y seguía creciendo.**

## Diferencias con el prototipo (modo D)

El código hace lo mismo acción a acción en 31 corridas (semilla 31), una vez puestos en el prototipo los dos primeros cambios:

1. `desaparece` no cuenta cuando IdA pisa la casilla, como pide el añadido.
2. Al averiguar, los empates van en orden fijo: la misma semilla da la misma vida en dos procesos.
3. Se conserva el filtro de D26 (no dormir tras un susto), que el prototipo se saltaba.
4. La herencia va por el legado y no por la memoria del proceso.
5. No planea cuando `Hipotesis` no puede decidir. No se ha tocado cuándo cede `Hipotesis`.

## Límites

- Una sola semilla por puerta, ya gastada: 7140, 7141, 7142, 7143 y 7147. La réplica de Crafter gastó la 7150.
- No se ha medido por separado cuánto aportan el plan, los experimentos y el daño.
- Las constantes son las del prototipo. Ninguna se ha ajustado.

## Sobriedad (D18) y generalidad (D20)

- **Componentes:** uno nuevo, `Prevision`, montado solo con el interruptor (el mapa pasa de 90 a 91 elementos). **Secciones de la Memoria:** una, «efectos». **Estrategias:** ninguna. **Piezas propias de un mundo:** 0 antes y 0 después. **Contrato del cuerpo:** un método, `Cuerpo.terreno`.
- **Interruptores:** 1. **Constantes nuevas:** 15, con los valores del prototipo; la lista está en D29.
- **Generalidad:** nada nombra clases de un mundo (`test_pureza` en verde; las pruebas de unidad usan clases inventadas). Hay mejora demostrada en los puzles de MiniGrid, MiniHack y las dos cajas; en la pradera no está demostrada, y en Crafter bajó con la semilla 7141 y no con la 7150. El terreno solo existe en la cuadrícula: un cuerpo sin él no planea.
- **Las tres preguntas de D18:** no busca Score. Sirve a S3: saber qué provoca cada acto y usarlo.

## Cómo repetirlo

```
python datos/evaluacion/proactiva_s3/medir_103.py --puerta C --salida CARPETA_TEMPORAL --procesos 3
python datos/evaluacion/proactiva_s3/medir_103.py --puerta C --resumir datos/evaluacion/proactiva_s3/C
python datos/evaluacion/proactiva_s3/medir_103.py --coste
python datos/evaluacion/proactiva_s3/sin_herencia.py
```

Las demás puertas: `B_DosLlaves`, `B_LlaveInutil`, `B_MetaALaVista`, `B_DosPuertas`, `B_PasoTapado`, `D`, `E` (en WSL), `F_criado` (la puerta F), `F` (recién nacido), `F_final` y `G`. Los resúmenes están en `resumen_*.json`.

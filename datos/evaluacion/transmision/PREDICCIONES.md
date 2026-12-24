# Encargo 74 · ¿Qué legado se transmite? · Predicciones (fijadas antes de medir)

**Fecha:** 24/12/2026. **Rama:** `diagnostico/miedo-y-herencia`. No se ha vivido ninguna vida con la semilla 40. El piloto de `B` usó la semilla 33: 3 vidas en la pradera y en UnlockPickup, y 4 en Room-Monster.

## Diseño (lo fijado)

- **Configuración:** semilla 40, 48 linajes en 8 poblaciones fijas de 6. La vida `g` del linaje `i` usa `Azar(40).derivar(10000·i + g)`, en todas las condiciones. En el cambio de mundo, UnlockPickup sigue con `g` = 61–120.
- **`B`:** en cada paso, 1 menos el déficit de la necesidad más apretada, leído de la `Interocepcion` del latido. Si un latido avanza varios pasos (el sueño), esos pasos toman el valor del latido. Tras el último paso, los que quedan hasta la duración posible cuentan 1 si hubo éxito y 0 si no. La pradera no tiene meta: su `B` es la media de la calidad de los pasos vividos, sobre 3000.
- **T:** el padre transmite su legado si su `B` es igual o mayor que la media de las 10 vidas anteriores del linaje (las que haya; si no hay ninguna, lo transmite). Si es menor, transmite el que recibió. El historial sigue en el cambio de mundo.
- **S:** tras cada bloque de 10 vidas, si al linaje le quedan vidas (también tras la vida 60 de DoorKey en el cambio de mundo), en cada población el peor linaje recibe una copia del legado del mejor, y el segundo peor, del segundo mejor. Los empates se deciden por índice.
- **A:** con el mismo calendario, se sortean 4 linajes distintos de la población: los 2 primeros reciben copias de los 2 siguientes. El sorteo usa su propio azar, `derivar(900000 + 1000·población + vida)`, que no toca el de las vidas.
- **Unidad:** la población (8). Medias por población y diferencias emparejadas, con IC 95 % de la t (7 grados de libertad).
- **Hundidos:** menos de 400 pasos en la pradera, o un éxito del 25 % o menos en las demás tareas.
- **Ejecución:** la pradera en Windows; UnlockPickup, Room-Monster y DoorKey → UnlockPickup, en ese orden, en WSL. Un proceso en cada sitio.

## Predicciones en cifras (media por población; diferencias [IC 95 %])

| Tarea (ventana) | R | S − R | A − R | S − A | T − R | Hundidos de 48: R / T / S / A |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Pradera, pasos (31–50) | 700 | +200 [+50; +350] | +60 [−80; +200] | +140 [0; +280] | +60 [−60; +180] | 18 / 15 / 7 / 15 |
| UnlockPickup, % (41–60) | 80 | +5 [−2; +12] | 0 | +5 | −5 [−12; +2] | 2 / 4 / 0 / 2 |
| Room-Monster, % (41–60) | 60 | +3 [−3; +9] | 0 | +3 | +1 [−5; +7] | 0 / 0 / 0 / 0 |
| DoorKey → UnlockPickup, % (1–20) | 20 | +3 | 0 | +3 | −5 | 30 / 32 / 28 / 30 |
| DoorKey → UnlockPickup, % (41–60) | 60 | +8 [−2; +18] | 0 | +8 | −3 | 6 / 7 / 3 / 6 |

## Lecturas previstas

- **Pradera:** S supera a R con el IC por encima de 0. Frente a A, la diferencia es positiva, pero con el IC en el límite: es probable que salga «seleccionar funciona», aunque no es seguro.
- **T:** no supera a R con el IC por encima de 0 en ninguna tarea, y no se acerca a S en la pradera. En UnlockPickup, T empeora un poco: descartar vidas malas también tira lo que enseñan.
- **En MiniGrid y MiniHack** las diferencias son pequeñas (≤ 8 puntos) y ninguna excluye el 0.

## Precisiones de A2 (añadidas tras lanzar la medida, sin haber mirado ningún resultado)

1. **Duración posible de una vida para `B`:** en la pradera, 3000 pasos (`LONGITUD_DEFECTO`; el diagnóstico de la pradera no da `max_pasos`, y se usa `mundo.longitud`). En MiniGrid y MiniHack, el `max_pasos` del diagnóstico del episodio, leído tras `reiniciar`. Es lo que ya hacía el código (`herramientas/transmision.py`, `vivir`).
2. **El legado:** exactamente lo que devuelve `memoria.legado()` al acabar la vida, completo y sin tocar, en R, T, S y A. T guarda tal cual el que recibió el padre; S y A copian el legado entero. El arquetipo es fijo (el Equilibrado) y no forma parte del legado. También es lo que ya hacía el código.

## Linajes que nacen hundidos y linajes que se hunden después (descriptivo)

- **Clasificación,** con R y por linaje (los sorteos son los mismos en todas las condiciones):
  - **hundido:** media de la ventana que cuenta por debajo de 400 pasos (o del 25 % de éxito o menos);
  - **nace hundido:** hundido y con la media de las vidas 1–10 de la tarea que cuenta también por debajo del umbral;
  - **se hunde después:** hundido y con las vidas 1–10 por encima del umbral.
- **Diferencia por linaje** (condición menos R) como dato descriptivo, sin que decida.
- **Predicción de A2:** T solo ayuda a los que se hunden después, y S queda por encima de T.
- **Mi predicción,** en la pradera: de unos 18 hundidos en R, unos 12 nacen hundidos y unos 6 se hunden después. T: +30 pasos de media por linaje en los dos grupos. S: +150 en los que nacen hundidos y +200 en los que se hunden después.

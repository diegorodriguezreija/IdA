# Encargo 74 · ¿Qué legado se transmite? — informe

Núcleo v2, `contrato=2`, sin manual, plazo lógico 40, arquetipo Equilibrado. **Semilla 40**, 48 linajes en 8 poblaciones fijas de 6. Medido el 2026-12-24: pradera en Windows (13:30–16:22), el resto en WSL (13:31–15:55). **0 latidos cortados** en los 128 trabajos (32 de pradera, 96 de cuadrícula). Predicciones fijadas antes de medir en `PREDICCIONES.md` (commits `4fe8674e`, `9e436839`).

```
python -m herramientas.transmision medir   --tareas pradera --salida <tmp>/pradera --semilla 40
python -m herramientas.transmision medir   --tareas unlockpickup,room_monster,doorkey_unlockpickup --salida <tmp>/cuadricula --semilla 40
python -m herramientas.transmision resumen --tareas <las mismas> --salida <tmp>/<carpeta>
```

Datos: `pradera/` y `cuadricula/` (`resultados.jsonl`, `bitacora.log`, `resumen.json`).

## Resultados (unidad: población, n = 8; diferencias emparejadas, IC 95 % t)

Métrica: pasos vividos en la pradera; % de éxito en las demás. Hundidos: linajes (de 48) con media < 400 pasos o ≤ 25 % de éxito en la ventana.

| Tarea (ventana) | R | T | S | A | S−R | S−A | A−R | T−R | S−T | Hundidos R/T/S/A |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |
| Pradera (31–50) | 677 | 526 | 1032 | 734 | **+355 [+142; +568]** | +298 [−27; +624] | +57 [−167; +281] | **−151 [−261; −42]** | **+506 [+336; +677]** | 18/31/0/16 |
| UnlockPickup (41–60) | 66,7 | 60,1 | 84,9 | 76,7 | **+18,2 [+10,0; +26,4]** | +8,2 [−1,6; +18,1] | +10,0 [−0,3; +20,3] | −6,6 [−17,1; +4,0] | **+24,8 [+16,7; +32,9]** | 4/12/0/1 |
| Room-Monster (41–60) | 62,6 | 65,4 | 66,0 | 62,8 | +3,4 [−1,1; +8,0] | +3,2 [−3,7; +10,2] | +0,2 [−5,7; +6,1] | +2,8 [−2,7; +8,3] | +0,6 [−4,5; +5,7] | 2/0/0/2 |
| DoorKey→UP (1–20) | 22,3 | 22,6 | 34,1 | 19,0 | **+11,8 [+0,4; +23,2]** | +15,1 [−4,5; +34,7] | −3,3 [−18,5; +11,8] | +0,3 [−19,7; +20,3] | +11,5 [−7,2; +30,1] | 31/29/19/33 |
| DoorKey→UP (41–60) | 47,9 | 77,4 | 85,6 | 31,5 | **+37,7 [+14,6; +60,8]** | **+54,2 [+24,3; +84,0]** | −16,5 [−41,5; +8,6] | +29,5 [−1,3; +60,3] | +8,2 [−6,4; +22,9] | 18/5/0/26 |

**Lectura según la tabla del encargo:**
- **S supera a R con IC > 0** en la pradera, UnlockPickup y las dos ventanas de DoorKey→UP. No lo supera en Room-Monster.
- **S supera también a A con IC > 0 solo en DoorKey→UP 41–60** («seleccionar funciona, y no por copiar sin más»).
  - En la pradera y UnlockPickup, S−A no excluye el 0. Por la tabla, eso es «ayuda mezclar legados, no elegirlos».
  - Pero A−R tampoco excluye el 0 en ninguna tarea: copiar al azar no muestra efecto por sí solo.
- **T no supera a R con IC > 0 en ninguna tarea.**
  - **Empeora la pradera**: −151 [−261; −42], y 31 hundidos frente a 18.
  - En UnlockPickup va a peor (−6,6, IC con 0), con 12 hundidos frente a 4. Encaja con «descartar las vidas malas también tira lo que enseñan», sin significación.
- **T no se acerca a S:** S−T > 0 con IC por encima de 0 en la pradera y UnlockPickup.

## Por linaje (descriptivo, no decide; diferencia con R del mismo linaje)

Clases, según R:
- **Nace hundido:** hundido en la ventana y también en las vidas 1–10 de la tarea contada.
- **Se hunde:** hundido en la ventana pero no en las vidas 1–10.
- **Sano:** el resto.

| Tarea | Nace hundido: n · T · S · A | Se hunde: n · T · S · A | Sano: n · T · S · A |
| --- | --- | --- | --- |
| Pradera | 17 · +223 · +786 · +298 | 1 · −92 · +580 · −86 | 30 · −366 · +104 · −75 |
| UnlockPickup | 4 · +22,5 · +71,2 · +66,2 | 0 | 44 · −9,2 · +13,4 · +4,9 |
| Room-Monster | 0 | 2 · +35,0 · +40,0 · +32,5 | 46 · +1,4 · +1,8 · −1,2 |
| DoorKey→UP (41–60) | 18 · +76,7 · +90,3 · +11,4 | 0 | 30 · +1,2 · +6,2 · −33,2 |

- **Predicción de A2, «T solo ayuda a los que se hunden después»: no se cumple.**
  - Casi no hay linajes que se hundan después: 1, 0, 2 y 0.
  - Lo que gana T lo ganan los que nacen hundidos.
  - En la pradera, T pierde −366 de media en los sanos.
- **Predicción de A2, «S queda por encima de T»: se cumple** en los tres grupos de todas las tareas.
- En S, un linaje sustituido continúa con el legado de otro. Que S deje 0 hundidos es en parte por construcción, y lo mismo vale para A. La comparación limpia es la de poblaciones de arriba.

## Predicciones que fallaron

- **Pradera:**
  - Predije T−R +60 y sale −151.
  - Predije S−R +200 [+50; +350] y sale +355, por encima de mi intervalo.
  - Predije hundidos 18/15/7/15 y salen 18/31/0/16.
  - R (700 → 677) y A−R (+60 → +57) salieron como predije.
- **UnlockPickup:** predije S−R +5 y A−R 0; salen +18,2 y +10,0. T−R (−5 → −6,6) salió como predije.
- **Room-Monster:** salió como predije: diferencias pequeñas, sin significación.
- **DoorKey→UP 41–60:** predije T−R −3 y sale +29,5. Predije S−R +8 y sale +37,7. R sale más bajo de lo previsto: 47,9 frente a 60.
- **Clases de linaje en la pradera:** predije unos 12 que nacen hundidos y 6 que se hunden después; salen 17 y 1.

## Dudas y límites

- **T retiene el legado recibido en una fracción alta de las vidas:** 52 % en la pradera, 53 % en UnlockPickup, 38 % en Room-Monster y 35 % en DoorKey.
  - En la pradera, `B` es baja y ruidosa (R: 0,16 de media), así que media vida no transmite nada de lo aprendido.
  - Eso explicaría la caída de los sanos. No lo he comprobado por separado.
- **8 poblaciones dan IC anchos;** por ejemplo, S−A en la pradera va de −27 a +624. La diferencia entre «S supera a A» y «no lo supera» depende aquí de esta anchura.
- **Todo es una sola semilla (40),** sin validación en otras semillas.
- **No cambié `ida/` ni `herramientas/arnes/`.** Las condiciones se aplican en `herramientas/transmision.py`.
- **`tests/test_transmision.py`: 7 pasados** al terminar la medición (Windows, 9,4 s). La parte `por_linaje` (`086dcc97`) no tiene test propio.

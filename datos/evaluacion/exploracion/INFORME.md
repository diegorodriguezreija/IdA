# Encargo 79: explorar por lo que falta por ver. Informe

Fecha: 2026-12-26. Rama `diagnostico/exploracion`, desde `congelado-2026-12-25`. No se ha cambiado nada en `ida/` ni en `herramientas/arnes/`: las variantes se aplican en memoria desde `herramientas/exploracion.py` y se retiran al acabar (lo comprueba `tests/test_exploracion.py`, 5 tests). Las predicciones y la lectura se subieron antes de medir la parte B (commit 27083133).

## Resultado

**No vale ninguna variante.** Por la regla fijada, no se mide la semilla 49 y no se prueban más variantes sin A2. **Ninguna variante reduce a la mitad los retornos inútiles en las tareas de desarrollo**: el problema sigue ahí.

## Parte A

Se midieron MazeWalk-9x9 y Corridor-R3 con 5 linajes (semillas 6200–6204) y las vidas 1–10 de cada uno. Las 200 vidas salen idénticas al examen.

| Tarea | Versión | Éxitos | Actos por tramo de recorrer | Casillas nuevas cada 10 pasos | Ve la salida |
| --- | --- | ---: | ---: | ---: | ---: |
| MazeWalk | nueva | 33/50 | 1,60 | 3,27 | 33/50 |
| MazeWalk | anterior | 50/50 | 12,07 | 7,90 | 50/50 |
| Corridor | nueva | 1/50 | 1,41 | 0,30 | 5/50 |
| Corridor | anterior | 15/50 | 9,10 | 1,76 | 21/50 |

- **La nueva casi nunca termina un tramo de recorrer.** De los tramos que acaban sin llegar a la frontera (1042 en MazeWalk y 8671 en Corridor), casi siempre había frontera alcanzable.
- **El cambio de acto lo decide el azar.** La diferencia media de valor entre el acto elegido y recorrer es +0,018 y +0,009, menor que la temperatura (0,03). Los actos a los que cambia son sobre todo «ir:escalera_arriba», «comer» y «tocar».
- **Retornos inútiles:** son los «ir:» hacia algo ya alcanzado en esa vida que no sirvió de nada. Son el 25,2 % de los actos en MazeWalk (19,7 casillas por vida) y el 22,8 % en Corridor (198,6 casillas por vida).

Esto coincide con A1. El detalle está en `parte_a/parte_a.md`.

## Parte B: semilla 48

20 linajes con plazo lógico 40 y 0 latidos cortados en todo el lote. Cuentan las vidas 1–20 y 81–100 de 100 (en la pradera, las vidas 31–50 de 50). La tabla da la diferencia emparejada con R y su IC 95 % de t.

| Tarea | R | I | C | IC | V |
| --- | ---: | --- | --- | --- | --- |
| FourRooms (desarrollo) | 88,4 | −42,6 [−49,7; −35,6] | **+6,0 [+3,4; +8,6]** | −57,1 [−62,5; −51,8] | −0,8 [−3,4; +1,9] |
| MultiRoom-N2-S4 (desarrollo) | 97,6 | +1,3 [−0,2; +2,8] | +0,6 [−0,6; +1,9] | +1,5 [+0,3; +2,7]¹ | −97,4 |
| KeyCorridorS4R3 (desarrollo) | 30,4 | **+8,0 [+2,3; +13,7]** | −3,4 [−9,4; +2,6] | **+12,4 [+7,3; +17,5]** | −30,4 |
| UnlockPickup | 77,5 | +4,9 [−0,6; +10,3] | +3,5 [−1,3; +8,3] | +6,1 [+0,3; +11,9] | — |
| DoorKey-8x8 | 99,8 | +0,1 | +0,1 | +0,3 | — |
| KeyRoom-S5 | 95,3 | +1,3 [−0,4; +2,9] | +2,1 [+0,7; +3,5] | −1,6 [−3,5; +0,2] | — |
| Room-Monster-15x15 | 81,5 | **−10,1 [−15,7; −4,6]** | −1,8 [−5,1; +1,6] | **−11,8 [−17,2; −6,3]** | — |
| Pradera (pasos vividos) | 734 | **−460 [−636; −284]** | **−427 [−600; −254]** | **−469 [−642; −296]** | — |

¹ R pasa del 90 %, así que la mejora se juzga en pasos, y IC tarda 2,0 pasos más [+1,4; +2,6].

- **I:** mejora en 1 de las 3 tareas de desarrollo (S4R3). Baja más de lo permitido en Room-Monster y en la pradera. En FourRooms queda más de 5 puntos por debajo de V (límite inferior −48,7).
- **C:** mejora en 1 de 3 (FourRooms). Baja más de lo permitido en la pradera.
- **IC:** mejora en 1 de 3 (S4R3). Baja más de lo permitido en Room-Monster y en la pradera, y queda por debajo de V en FourRooms.
- **La pradera no decide el resultado.** C, que es la única que no cae en Room-Monster, mejora solo en 1 de las 3 tareas de desarrollo y tampoco valdría sin la pradera. No se ha diagnosticado por qué las tres variantes viven 430–470 pasos menos en la pradera. Queda sin verificar si se debe a la variante o a cómo la aplica el guion en ese mundo.
- **Prueba de paciencia:** ninguna variante baja más de 5 puntos en UnlockPickup ni en S4R3. En C, S4R3 baja −3,4 [−9,4; +2,6].

## Retornos inútiles (porcentaje de los actos)

| Variante | FourRooms | MultiRoom | S4R3 |
| --- | ---: | ---: | ---: |
| R | 0,01 | 6,7 | 32,3 |
| I | 0,00 | 11,1 | 31,8 |
| C | 0,02 | 5,8 | 31,7 |
| IC | 0,10 | 11,5 | 31,9 |

- **Donde los retornos pesan, ninguna variante los reduce a la mitad:** S4R3 queda en torno al 32 % con todas.
- **I e IC los aumentan en MultiRoom:** del 6,7 % de R al 11,1 % y al 11,5 %.
- **En FourRooms no hay nada que reducir:** R ya está en el 0,01 %. El análisis marca que I los reduce a la mitad allí, pero eso no tiene sentido partiendo de casi cero.
- **Solo bajan a la mitad en Room-Monster** (15,8 % → 7,4 % con I y 6,7 % con IC), y precisamente ahí pierden más de 10 puntos de éxito.

## Predicciones frente a resultados

- **Ninguna vale:** le di un 50 % y es lo que ha ocurrido.
- **Acertadas:**
  - «I mejora S4R3» (25 %).
  - «I o IC bajan más de 5 en S4R3» (35 %): no ocurre, ya que las dos mejoran.
- **Falladas:**
  - «I mejora FourRooms» (50 %): cae 42,6.
  - «C mueve menos de 3 puntos en todas» (60 %): sube 6,0 en FourRooms.
  - «Alguna reduce a la mitad los retornos en 2 de 3» (25 %): no.
- **Sin aplicación:** las dos que dependían de que hubiera una elegida, porque no la hay.

## Comandos y datos

- **Parte A:** `python herramientas/exploracion.py parte-a` (en WSL).
- **Parte B:** `python herramientas/exploracion.py parte-b --semilla 48 --tareas … --variantes R I C IC [V] --salida <tmp>`, con MiniHack en WSL y el resto en Windows, un proceso en cada sitio.
- **Análisis:** `python herramientas/exploracion.py analizar --salida <tmp> --semilla 48 --desarrollo MiniGrid-FourRooms-v0 MiniGrid-MultiRoom-N2-S4-v0 MiniGrid-KeyCorridorS4R3-v0 --guardas MiniGrid-UnlockPickup-v0 MiniGrid-DoorKey-8x8-v0 MiniHack-KeyRoom-S5-v0 MiniHack-Room-Monster-15x15-v0 pradera`.
- **Datos** en `parte_b/`: `analisis_s48.md` y `analisis_s48.json`, los linajes en `linajes_s48.tar.gz` y los dos logs.

Sobriedad: ningún Componente, pieza ni parámetro nuevo en `ida/` (0 antes y 0 después).

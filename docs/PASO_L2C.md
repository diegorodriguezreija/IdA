# Paso L2c: lo heredado guía, pero se vive

Encargo del 8/12/2026, autorizado por el autor. Rama `conducta/linaje-l2c` desde `main` (`cc99b16`), con los commits de L2b
traídos con `cherry-pick -x`. Puertas fijadas antes de medir en [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md) (`f413e76`).

## Parte A: un requisito heredado no vivido no anula la curiosidad

**Revisión de diseño (escrita antes de medir).**

- *Qué cambia.* `Requisitos.incertidumbre` (`ida/s3/interpretar/requisito.py`) daba 0 a todo par (verbo, clase) con
  requisito, también al heredado. Ahora un requisito heredado y aún no ejecutado en esta vida (`por_vivir`) da 1, como lo
  no probado. La primera ejecución de ese verbo sobre esa clase, con efecto o sin él, lo cierra. `conocidos` (M6-2) no lo
  cuenta hasta entonces: es la otra cara de la misma incertidumbre.
- *Qué no cambia.* El requisito sigue en la sección y guía los planes como hoy (`puede_salir`, `tasa_estimada`, la
  resolución de metas). Lo que declara el manual (en esta vida o en el linaje, `fuente` «manual») es un previo D19 y sigue
  cerrando la incertidumbre. El legado no cambia (`por_vivir` no se escribe en él).
- *Con otra geometría, otros objetos o más distractores.* El estado es por par (verbo, clase): no depende de posiciones ni
  de la forma del mundo. Los distractores no tienen requisito heredado (solo pasa lo que tuvo efecto, `exitos ≥ 1`), así que
  ya se probaban hoy y nada cambia para ellos. El coste añadido está acotado por el número de requisitos heredados: como
  mucho una prueba de curiosidad por cada uno en cada vida, y solo si la curiosidad lo elige (M6b la frena si hay peligro a
  la vista y cede ante la tarea, M6c). En un mundo con muchos objetos útiles heredados, la hija practica cada uno una vez.
- *Sin constante nueva.* Un campo de estado (`por_vivir`) en `RequisitoAccion`; ningún parámetro, Componente ni estrategia.
  Nada propio de ningún mundo.
- *Base biológica.* Lo heredado es una predisposición que guía, pero se ejercita: aprendizaje por instinto (Gould y Marler,
  1987).

**Mecanismo.** Un requisito heredado y aún no ejecutado en esta vida cuenta como no probado para la curiosidad
(incertidumbre 1, fuera de `conocidos`) hasta su primera ejecución. Sigue guiando los planes (`2cbd8e2`).

### Puerta de A (linajes 201–210, G = 20, sin manual salvo P02 invertido; 8/12/2026)

- **Comando:** `evaluar_minigrid.py --semilla S {--herencia | --herencia-control} --generaciones 20 --plazo-logico 40 --quiet`.
  A en `2cbd8e2` y control en `main` (`cc99b16`), en worktrees desprendidos. 3 en paralelo, 0 latidos cortados.
- **Integridad:** OK (árbol limpio, 20 generaciones, mismas semillas por generación, control sin herencia; g1 igual en los dos brazos).
- **Datos:** `datos/evaluacion/minigrid/linaje/l2c/` (lanzador `lanzar.py`, análisis `analizar.py` con scipy 1.18.1, `res_*.json`).

**(a) DoorKey-8x8 y Unlock: NO CUMPLE.**

| Tarea | E por linaje (201–210) | Suma (umbral ≥ −10) | Mediana (≥ 0) | Wilcoxon E < 0, p (≥ 0,05) | Éxitos g2–20, A / control | L2b (sin A): suma |
|---|---|---|---|---|---|---|
| DoorKey-8x8 | 0, −2, 0, 1, −2, −4, −3, 0, −3, −4 | −17 | −2 | 0,016 | 152 / 169 | −169 |
| Unlock | −3, −1, −6, −10, −1, −2, −2, −3, −4, −7 | −39 | −3 | 0,00098 | 46 / 85 | −85 |

A recupera la mayor parte de la caída, pero no toda. Por eso **no hay ventaja del linaje fuera de la lava**: E < 0 en las dos.
Diagnóstico (lectura de los JSON, sin cambio de código), vidas g2–20:

| Tarea | Brazo | Cogen la llave | Paso de la primera llave (mediana) | Abren la puerta |
|---|---|---|---|---|
| DoorKey-8x8 | A / control | 190 / 190 | 99 / 81 | 152 / 170 |
| Unlock | A / control | 166 / 186 | 99 / 80 | 46 / 85 |

Con A, la hija coge la llave unos 20 pasos más tarde y abre menos puertas. La causa del retraso no está verificada.

**(b) La lava no pierde nada: CUMPLE.** Las sumas con A son iguales a las de `main` con herencia, linaje a linaje:

| Tarea | Suma de E, A / `main` | Suma de L, A / `main` |
|---|---|---|
| LavaGapS7 sin manual | 190 / 190 | 190 / 190 |
| DistShift1 sin manual | 190 / 190 | 190 / 190 |
| LavaGapS7 con P02 invertido | 180 / 180 | 180 / 180 |

**(c) FourRooms sin manual (solo informa):** E = 0, 2, 2, −1, 1, 0, 0, −1, 2, 1; suma +6, mediana 0,5 (108 / 102 éxitos).

**(d) Firmas sin herencia: idénticas a `main`.** Como referencia se usaron los datos del paso T (`889235f`, el mismo `ida/`
que `main`). MiniGrid 31–32, niveles 1–3, con y sin manual, 50 episodios: 30 de 30 tareas × condición × semilla idénticas
(`comparar_episodios.py`). Crafter 31–33 a 100 000 pasos: 347, 329 y 348 episodios idénticos.

**Veredicto: A no cumple (2a). Según el encargo, PARA: la parte B no se hace.** A no se puede fusionar sola, porque su
puerta no se cumple.

## Parte B: no se hizo

Por la regla del punto 2 («Si A no cumple, PARA: no hagas B»). No se usaron las semillas 61–62 ni 119–121.

## Equivalencia (no regenerada)

`equivalencia.py`: `EQUIVALENCIA: FALLA`. 31, 32, el legado de 31h, mínimo, archivos, Crafter, ajedrez y snake son idénticos.
En 31h (Crafter con herencia, 3000 pasos) los pasos y los logros son idénticos. Solo cambia la constante
`s3.estrategias_completadas`: n de 5 a 1, y en los episodios 6, 7, 8 y 10 pasa de 100 a None. El mecanismo de ese cambio
no está verificado.

## Notas

- **La caída ya existía en `efeafe3`, antes de L2.** Venía de heredar requisitos ([`PASO_L2B.md`](PASO_L2B.md) §2–3).
- **Sobriedad (D18).** Sin Componentes, estrategias, piezas ni parámetros nuevos. Un campo de estado (`RequisitoAccion.por_vivir`).
  Base tocada: `ida/s3/interpretar/requisito.py`, con el permiso del encargo.
- **Pendiente abierto:** B16 en [`PENDIENTES.md`](PENDIENTES.md) (supersticiones heredadas y falta de extinción por fallo).

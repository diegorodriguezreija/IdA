# Encargo 54a · El fallo de `test_valoracion` al combinar `conducta/buscar` con `main`

21/12/2026. Código: `conducta/buscar` con `origin/main` (`f388076f`) fusionado. Puerta fijada antes de medir: [`con_olvido.py`](con_olvido.py).

## Causa

- **No es B.4.** Con `Objeto.UNO_POR_CLASE = False` el fallo sigue. `Valoracion` valora todo lo percibido antes de que
  `Objeto` elija lo atendido. En el latido 404 solo hay una vaca a la vista (`vaca_6`) y está atendida.
- **Con dos o más vacas a la vista** (57 latidos en la semilla 3, 31 en la 31), todas reciben el mismo valor y la más
  cercana está atendida siempre.
- **Es un defecto del olvido (R10), que ya estaba en `main`.** Decaía lo que la vida añadió a `c_exp`, pero no el peso de
  sus confirmaciones, y lo vivido y olvidado diluía el manual. Con el manual (0,8), «vaca NUTRITIVO» vale 0,55 sin comer
  ninguna; tras 1, 2 y 3 comidas, y olvidadas, bajaba a 0,467, 0,425 y 0,40. Con una comida cruza 0,5 a los 223 latidos.
- **Huir solo lo destapa:** la creencia cae en el latido 323 con y sin Huir; con Huir, después se ve una vaca.

## Arreglo

- `Proposicion.excitatoria_en`: al olvidar, la confianza vuelve a la de antes de vivirlo. Sin manual ni herencia da lo
  mismo que antes. Ablación: `OLVIDO_ENTERO = False`.
- `tests/test_olvido_r10.py`: el defecto, reproducido con 1, 2, 3, 12 y 40 comidas, y el caso de la herencia.
- `tests/test_valoracion.py`: arreglado el olvido, el test llegaba a otra diferencia, esta de R2 (fase 1): un COMER sin
  efecto baja la creencia bajo 0,5 unos latidos. El modelo antiguo la refleja solo para clases con un fallo observado y
  con inhibición. Con `OLVIDO_ENTERO = False` el test sigue fallando.

## Medida (sin el arreglo → con él; plazo lógico 40, 0 latidos cortados en las 18 órdenes)

| Mundo | Semillas | Sin → con | Diferencia |
|---|---|---|---|
| FourRooms con manual | 31–32, 200 episodios | 180 → 180 éxitos | 0 episodios distintos |
| FourRooms sin manual | 31–32, 200 episodios | 171 → 171 éxitos | 0 episodios distintos |
| Ajedrez | 31–32, 200 partidas | 58,75 % → 58,75 % | 0 partidas distintas |
| Crafter, vida mediana | 31–33, 20 000 pasos | 250,5 → 250,5 pasos (198 y 196 episodios) | Hodges–Lehmann 1,000 |
| Crafter, Score | 31 / 32 / 33 | 21,73 / 24,79 / 19,63 → 21,38 / 24,48 / 19,73 | informa |

**Puerta: se cumple.** Razón 1,000 ≥ 0,95 y ningún logro baja (p de Holm = 1,0 en los 22). La mayor bajada sin
corregir es `make_stone_pickaxe`, −2,0 puntos (p = 0,22). Son semillas de desarrollo; no es una mejora de Score.

## Límites y pendiente

- `equivalencia.py` no se ha ejecutado y las referencias no se han regenerado.
- No se ha medido con herencia, donde la fórmula también cambia.
- **Sin tocar:** en el latido 435 de la semilla 3, IdA gira y bebe en la misma acción; la sed resta 1 y el trago la
  repone. El efecto neto es 0, R2 lo cuenta como fallo y «agua NUTRITIVO» pasa de 0,93 a 0,47 unos 2 latidos.

## D18 y D20

- **D18:** 0 Componentes, 0 estrategias, 0 piezas propias y 0 parámetros nuevos; 1 interruptor de ablación.
- **D20:** la regla no nombra ningún mundo ni clase. Actúa donde hay manual o herencia y algo vivido que se olvida.
  Ningún rasgo del arquetipo la modula.

## Órdenes

`con_olvido.py <antes|despues> herramientas/evaluar_crafter.py --sin-herencia --semilla S --pasos 20000 --plazo-logico 40`;
`... herramientas/evaluar_minigrid.py --entorno MiniGrid-FourRooms-v0 --semilla S --episodios 100 [--sin-manual] --plazo-logico 40`;
`... ajedrez S 100 <salida>`. Análisis: [`analiza.py`](analiza.py) → [`analisis.json`](analisis.json); datos en `datos/`.

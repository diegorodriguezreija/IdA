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

- La equivalencia y las pruebas con herencia se midieron después, en el encargo 54b (sección siguiente). Las
  referencias no se han regenerado.
- **Sin tocar** (anotado como F2-24): en el latido 435 de la semilla 3, IdA gira y bebe en la misma acción; la sed resta 1 y el trago la
  repone. El efecto neto es 0, R2 lo cuenta como fallo y «agua NUTRITIVO» pasa de 0,93 a 0,47 unos 2 latidos.

## D18 y D20

- **D18:** 0 Componentes, 0 estrategias, 0 piezas propias y 0 parámetros nuevos; 1 interruptor de ablación.
- **D20:** la regla no nombra ningún mundo ni clase. Actúa donde hay manual o herencia y algo vivido que se olvida.
  Ningún rasgo del arquetipo la modula.

## Órdenes

`con_olvido.py <antes|despues> herramientas/evaluar_crafter.py --sin-herencia --semilla S --pasos 20000 --plazo-logico 40`;
`... herramientas/evaluar_minigrid.py --entorno MiniGrid-FourRooms-v0 --semilla S --episodios 100 [--sin-manual] --plazo-logico 40`;
`... ajedrez S 100 <salida>`. Análisis: [`analiza.py`](analiza.py) → [`analisis.json`](analisis.json); datos en `datos/`.

# Encargo 54b · El arreglo frente a las pruebas de la fase 1 y la equivalencia

21/12/2026. Código: el de arriba (`ef30595f`). Tres versiones: «antes» (rama, `OLVIDO_ENTERO = False`), «despues»
(rama, `True`) y «main» (`origin/main`, `f388076f`). Semillas de desarrollo: laboratorio 31–32, Crafter 31–33, linajes
201–210. 215 órdenes, plazo lógico 40, 3 procesos, salida 0 en todas, 0 trazas de error y 0 latidos cortados (registros y
resúmenes). Datos, resúmenes y guiones en [`lab/`](lab/).

## Qué pruebas usan R10 y qué puede cambiar

El arreglo solo cambia `excitatoria_en` cuando la proposición tiene manual o herencia (`c_aut` o `c_her`). Sin ellos,
`antes + (exc − antes)·r` es `c_base + (c_exp − c_base)·r`, la fórmula anterior. Con `OLVIDO = False` (ablación
`sin_r10`), `_decae()` es falso y el arreglo no actúa, por eso no se mide `sin_r10`.

- **Usan R10:** olvido y ahorro, extinción con y sin elección, recuperación espontánea, apetito específico, instinto,
  linajes, Crafter con herencia y respuesta demorada.
- **Usan además manual o herencia:** extinción asistida (manual), instinto (`--legados`), linajes y Crafter con herencia.
- **No medidas aquí:** la respuesta demorada (sin manual ni herencia; la cubre la vida «laboratorio» de la equivalencia,
  idéntica) y el olvido `--ahorro-s` de la fase 2.

**Comparación fichero a fichero** ([`lab/compara.py`](lab/compara.py) → [`lab/comparacion.txt`](lab/comparacion.txt), sin
las claves de tiempo, commit y árbol). Antes y después son idénticos en olvido (MiniGrid y cámara), elección (los dos),
extinción sin asistir (los dos), apetito, instinto (los dos, también `sin_previo`) y los 40 linajes. Solo difieren la
extinción asistida (los dos mundos) y Crafter con herencia.

## Veredictos del laboratorio (IdA; antes / despues / main)

| Prueba | Antes | Despues | Main | Fase 1 |
|---|---|---|---|---|
| Olvido, MiniGrid | olvido 0,224 [0,181; 0,267] y ahorro 0,378 [0,232; 0,524]: aparecen | idéntico | olvido 0,241, ahorro 0,683: aparecen | 0,252 y 1,92: aparecen |
| Olvido, cámara | 0,043 [0,021; 0,064] y 1,52 [1,22; 1,83]: aparecen | idéntico | idéntico | igual |
| Elección, MiniGrid (instrumento NO VALE, F1-14) | adquisición 0,84, extinción 0,33 y recuperación aparecen | idéntico | 0,92, 0,39, aparecen | adquisición y extinción aparecen; recuperación sin potencia |
| Elección, cámara | 0,99, 0,70 y recuperación aparecen | idéntico | idéntico | igual |
| Extinción sin asistir, MiniGrid | adquisición 0,84, extinción 0,33 y recuperación aparecen | idéntico | 0,95, 0,35, aparecen | recuperación no aparece |
| Extinción sin asistir, cámara | las tres aparecen (extinción 0,71) | idéntico | idéntico | igual |
| **Extinción asistida, MiniGrid** | adquisición 0,95 y extinción 0,30 aparecen; **recuperación sin potencia** | adquisición y extinción iguales; **recuperación aparece** | las tres aparecen | — |
| Extinción asistida, cámara | adquisición no aparece; extinción 0,69 y recuperación aparecen | extinción 0,70; resto igual | como antes | — |
| Apetito específico, cámara | aparece | idéntico | idéntico | aparece |
| Instinto, MiniGrid | ventaja 193 [167; 220], práctica y flexibilidad aparecen; `sin_previo`: ninguna | idéntico | ventaja 181, el resto igual | igual |
| Instinto, cámara | ventaja no aparece (0,083), flexibilidad aparece; `sin_previo` igual | idéntico | idéntico | igual |

**Un veredicto cambia con el arreglo, y vuelve al de main:** recuperación espontánea en la extinción asistida de
MiniGrid. Pausa larga frente a corta: sin el arreglo 0,106 [0,014; 0,197], p de Holm 0,053, «sin potencia»; con él
0,139 [0,055; 0,223], p de Holm 0,007, «aparece»; main 0,150 [0,075; 0,225], p de Holm 0,0004. Normal frente a sin
efecto: 0,110 (Holm 0,027), 0,143 (0,001) y 0,142 (0,001). No hay referencia de la fase 1 con esta especificación.

Las diferencias con la fase 1 que salen igual en las tres versiones (ahorro de MiniGrid más bajo; recuperación de la
extinción de MiniGrid que ahora aparece) no vienen del arreglo, y la de ahorro tampoco solo de la rama (main da 0,683).
Los sintéticos de la elección de MiniGrid se regeneraron (hash `86de…`) y el instrumento no vale por el positivo en la
recuperación («sin potencia»), como en F1-14; los demás instrumentos valen.

## Pruebas con herencia (G5, F1-10, F1-11)

- **Linajes** (201–210, G = 20; sin manual en 5 entornos, y manual falso en LavaGapS7): antes y despues idénticos en los 40
  ficheros. Con herencia, 0 muertes en lava en g2–20 (frente a 190 del control en LavaGapS7 y DistShift1, y 182 con el
  manual falso); E = +182 con el manual falso. Igual que main y que F1-10.
- **Crafter con herencia** (31–33, 20 000 pasos, `--manual estricto`), D17/Holm con 223 episodios pareados:

| | Antes | Despues | Main |
|---|---|---|---|
| Score 31 / 32 / 33 | 10,07 / 7,45 / 6,51 | 7,38 / 10,19 / 7,46 | 9,28 / 8,22 / 8,50 |
| Vida mediana (episodios) | 227 (230) | 232 (225) | 233,5 (228) |
| `place_plant` | 31,8 % | 17,9 % | 27,2 % |
| `collect_drink` | 66,4 % | 69,5 % | 91,5 % |
| Muertes por sed | 17 | 26 | 5 |

  Las tasas son las de los episodios pareados (antes y main, frente a despues). Al parear antes con main, `place_plant`
  es 31,8 % frente a 26,9 % y `collect_drink` 66,8 % frente a 91,9 %.

  Despues frente a antes: vida Hodges–Lehmann 1,026; **`place_plant` baja 13,9 puntos [−20,6; −7,2], p de Holm 0,003**
  (sobre todo la semilla 31: 31,1 % → 4,0 %); ningún otro logro cambia. Despues frente a main: vida 0,996; `collect_drink`
  baja 21,4 puntos (Holm < 0,001) y `place_table` sube 13,8. Antes frente a main: `collect_drink` baja 25,1 puntos (Holm
  < 0,001). La caída de la bebida no es del arreglo, sino de la rama: está igual en antes, y en la semilla 33 (19–22 %
  frente a 87 % en main).
- **F1-11** (herencia frente a sin herencia en Crafter) se midió con semillas reservadas (91–97); no se repite aquí.

## Equivalencia (`herramientas/equivalencia.py`, en serie y sin nada más en marcha)

- **Interruptores del paso 1 (las dos caras), `DESEMPATAR_SALIDA` y `OLVIDO_ENTERO` apagados:** `EQUIVALENCIA: OK`
  frente a las referencias actuales ([`lab/equivalencia/equivalencia_off.txt`](lab/equivalencia/equivalencia_off.txt)).
- **Solo `OLVIDO_ENTERO` encendido:** cambian Crafter 31h (con herencia) y su legado, y en Crafter 32 solo
  `amplitud_agotada` de un episodio (30,99 → 30,52), sin otra diferencia. Idénticos: Crafter 31, la vida del laboratorio,
  y en la invariancia mínimo, archivos, crafter, ajedrez y snake.
- **Todo encendido:** cambian todas las vidas salvo snake (Crafter 31, 32 y 31h, laboratorio con 1129 diferencias,
  mínimo, archivos, crafter y ajedrez).

## Lectura

- El arreglo no cambia ningún veredicto del laboratorio frente a main; devuelve a main el único que cambiaba sin él (la
  recuperación asistida en MiniGrid, que sin el arreglo queda a 0,003 del umbral de Holm).
- Fuera del laboratorio, el único efecto medido es Crafter con herencia: `place_plant` baja 13,9 puntos en 3 semillas de
  desarrollo. Queda como resultado negativo, sin validar con otras semillas.

**Órdenes:** [`lab/ordenes.py`](lab/ordenes.py) `<temporal> <rama> <main>` genera las 215 para `fase3_paso1b/lote.sh`
(`P=3`). Resúmenes: `herramientas/laboratorio.py resumen --prueba P [--eleccion] --mundo M --datos <carpeta> --salida
…`, con los sintéticos de `cierre_fase1/animales/`, `fase1_paso0d/parte1/d3_it2/` (elección de la cámara),
`fase1_paso3/iteracion4/cam_instinto/` y `lab/datos/sint/` (elección de MiniGrid), más los ficheros `ida` de cada versión
→ [`lab/resumenes/`](lab/resumenes/) ([`tabla_ida.txt`](lab/resumenes/tabla_ida.txt)). Linajes:
`fase1_paso3/analizar_linajes.py <dir> her_{sin,falso} <dir> ctl_{sin,falso} --json …`. Crafter:
[`lab/crafter_her.py`](lab/crafter_her.py) → [`lab/resumenes/crafter_her.json`](lab/resumenes/crafter_her.json).

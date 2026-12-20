# F2-19 (encargo 39): el giro entre dos lugares. Diseño

> Rama `conducta/giro`, desde `main` (`6b837031`). 20/12/2026. Escrito antes del código del arreglo y antes de medir nada nuevo. Para el director, el revisor y el autor.

## 1. El camino, fijado antes de ver más datos

Decidido por el director y el revisor el 20/12/2026:

1. Este paso: arreglar el giro, con su puerta.
2. El paso 4 se repite **una sola vez**, sobre `main` con el arreglo, con el mismo umbral (1,25), 360 vidas y semillas nuevas, ninguna vista con ese mecanismo y escritas antes de medir. La variante 5120–5129, solo si pasa. **Condición:** se repite solo si la potencia predicha con el giro arreglado (§7) es ≥ 80 %. Si no, se va al punto 3 sin medir.
3. Si falla, o si no llega al 80 %: segunda y última iteración de diseño, una regla de repaso con contexto temporal (F2-18).
4. Si esa también falla: se aparca la consolidación. La fase 2 se cierra con el paso 3 y la consolidación queda como límite documentado.

## 2. La causa

Una pieza contigua y recordada se valora con dos distancias distintas según se vea o no:

| La pieza, a un paso | Compite como | Distancia que se le aplica | Dónde (`main`) |
|---|---|---|---|
| De frente, se ve | Cosa | 1, del cuerpo a la pieza | `Alimentarse._vale_mas_lejos`, `ida/s1/reaccionar/estrategias/alimentarse.py:415`, sobre `Valoracion.orden_cosa` (`ida/s1/sentir/valoracion.py:168`) |
| De espaldas, no se ve | Lugar: su casilla está «por ver» | 0, de la casilla a la pieza | `Valoracion.orden_lugares`, `ida/s1/sentir/valoracion.py:216-219` |

Con el mismo valor `v`, de espaldas vale `v` y de frente `v·(1 − 1/alcance)`. Si otro destino queda entre los dos, el individuo se gira hacia la pieza, la ve, prefiere el otro, se gira hacia él, deja de verla y vuelve a empezar. Girarse no cambia nada de lo que sabe, pero sí su decisión.

**El caso del encargo 37, reproducido en `main`** (`tests/test_giro_entre_dos_lugares.py`; salida en `parteA_main.txt`): de espaldas, 0,635; de frente, 0,595; el otro lugar, 0,631. Los objetivos alternan `celda_-1_-3`, `celda_-1_-1`, `celda_-1_-3`…

Solo pasa si algún recuerdo sesga la competición (`Valoracion._fuentes` no es None). Sin recuerdos todas las piezas creídas valen 0,6 y ningún otro lugar supera `0,6·(1 − 1/alcance)`.

## 3. El arreglo

**Principio (director y revisor):** para la misma pieza, lo que se percibe no puede valer menos que su recuerdo. A igual distancia, una pieza vale lo mismo como lugar que como cosa.

**Regla:** en `Valoracion.orden_lugares`, un lugar que **es** la posición de la pieza no acerca a ella: es ella. Su distancia es la del cuerpo a la pieza, la misma que se le aplica de frente. Los demás lugares no cambian.

> si `d(lugar, pieza) = 0`, el valor es `v·(1 − d(cuerpo, pieza)/alcance)`; si no, `v·(1 − d(lugar, pieza)/alcance)`, como hasta ahora.

**Corrección del 20/12/2026, antes de medir.** El test de integración descubrió una segunda vía del mismo giro. De espaldas, la casilla de una caja recordada también heredaba el valor de **otra** caja situada detrás de ella. Al mirarla, la casilla deja de ser un lugar y ese valor desaparece. Con la regla anterior sola, ese caso sigue girando (`test_no_gira_entre_dos_lugares`, caso «otra pieza detrás de ella»). Se añade:

> si la pieza no se ve, su casilla se recuerda ocupada: vale solo lo que la pieza, no lo que haya detrás.

La puerta y las predicciones no cambian.

**Por qué aquí y no en `_vale_mas_lejos`.** También se igualan los dos valores subiendo el de la cosa a `v`. Pero eso cambia decisiones sin giro: comer lo cercano en vez de ir a algo mejor. Con la regla elegida, una decisión solo cambia si otro destino está entre `v·(1 − 1/alcance)` y `v`, que es la condición del giro.

**Qué no cambia:**

- El rasgo `nutritivo` de los lugares, que es el umbral (opción B del paso 2). Solo cambia el orden.
- Los mundos sin espacio, los que entregan `nutritivo` hecho y cualquier latido sin recuerdos que compitan.

| D18 y D20 | |
|---|---|
| Componentes, estrategias y parámetros nuevos | 0 |
| Interruptor de ablación | Ninguno. La comparación es con `main` |
| Generalidad | La regla usa posiciones y distancias del cuerpo; no nombra mundos ni clases |
| Rasgo del arquetipo que lo modula | Ninguno |
| Biología | El valor descuenta el coste de llegar (Stephens y Krebs, 1986, ya usado en `GANANCIA_NETA`). Ese coste no depende de si se mira la pieza |
| Sistema | S1 |

**Límite conocido.** La regla cubre las piezas contiguas cuando los recuerdos compiten. Si una pieza recordada se puede pisar (la meta de MiniGrid), su casilla no cuenta como paso hacia otra hasta que se ve. Quedan otras causas de girarse sin avanzar, vistas al trazar la vida del test de integración, todas en rachas cortas que no agotaban la ventana:

- `SeguirEnMovimiento`, sin nada que comer a la vista, mira a un lado y a otro por novedad.
- `SeguirEnMovimiento` solo compara lugares. Si `Alimentarse` no come una caja contigua, esa caja le atrae de espaldas y desaparece de frente.
- `Alimentarse` por hábito, con la creencia por debajo del umbral: varias cajas a la misma distancia empatan y el orden depende de hacia dónde mira.
- `RecordarComida` mide la distancia desde el cuerpo y el gradiente, desde el lugar.

No se arreglan en este paso. El contador separa las rachas por estrategia y según compitan o no los recuerdos.

## 4. Qué se cuenta como giro

**La definición del encargo 37:** tras la última elección, alternar entre dos lugares vecinos, girando sin avanzar, hasta agotar la ventana. En concreto, una respuesta **gira** si:

1. agota la ventana sin completar las elecciones (`censurada`); y
2. en más de la mitad de los latidos que van desde su última elección (desde que se abre, si no hay ninguna) hasta el final, el objetivo es el de dos latidos antes y distinto del anterior, y ni ese latido ni el anterior ejecutan un avance.

**Tasa:** respuestas que giran entre las válidas (ni previas, ni anuladas, ni sin elecciones), las mismas del encargo 37.

**Fuera del laboratorio no hay respuestas.** Allí, y como información en todas partes, se cuentan **rachas**: cuatro o más latidos seguidos de MOVER en la misma casilla con los objetivos A, B, A, B. Se dice qué estrategia las propone.

**La condición del giro:** los latidos en que la regla nueva y la vieja eligen distinto destino. Se calcula igual en los dos árboles, solo leyendo.

## 5. La puerta

En la prueba del paso 3: 120 vidas pareadas, semillas 31 y 32, plazo lógico 40 y 0 latidos cortados.

| | Puerta |
|---|---|
| G1 | Tasa de giro de la rama ≤ 0,1 % de las respuestas **y** menor que la de `main` |
| G1b | **Añadida por el autor el 20/12/2026, antes de medir la rama** y con datos de `main` ya conocidos: en el hito del paso 2, 120 vidas, la tasa de giro de la rama también ≤ 0,1 % **y** menor que la de `main` (23 de 2861, 0,80 %) |
| G2 | (b) del paso 3 no inferior: el límite inferior del IC 95 % de la diferencia pareada por vida (rama − `main`) está por encima de −0,10 |
| G3 | El hito del paso 2 conserva (b), (c) y la pendiente, con las reglas del paso 3 |

En G2 la base sin episódica se cancela al parear: la diferencia es la de K̄_R en las celdas cortas con sucesos. El intervalo es el del instrumento (`comparar_medias`).

**G1 tiene poco margen para fallar por arriba y poco para distinguir.** En los datos ya guardados, `main` agota la ventana en 4 de 2785 respuestas de esa prueba (0,14 %): pasar exige 2 o menos. El hito, con 23 de 2861 (0,80 %), dice más. Por eso se añadió G1b: en el hito, pasar exige también 2 o menos.

**Identidad de la fase 1** (10 vidas por prueba y semilla). Solo debe cambiar donde había giro: en toda vida que cambie, el primer latido distinto debe cumplir la condición del giro. Si no, parada.

**Regresión:** lo que cambie en la identidad, con 30 vidas por condición. **Humo:** Crafter 31–33, 20 000 pasos, Score ≥ 80 % de `main` por semilla y ningún logro perdido (PUERTAS 8.4 modificado); MiniGrid, como en el paso 3.

## 6. Predicciones

| Prueba | `main` | Rama | En qué sentido |
|---|---|---|---|
| Giro, prueba del paso 3 | 3 o 4 de 2785 | 0 (1 como mucho) | Baja |
| Giro, hito del paso 2 | 21 a 23 de 2861 | 0 a 2 | Baja |
| Giro, cámara | **0** | 0 | No hay lugares: la regla no actúa |
| Giro, Crafter | **0** por esta causa | 0 | Idéntico |
| (b) del paso 3, rama − `main` | — | Entre −0,02 y +0,03 | Casi nada |
| Hito: (b) | +2,69 | Entre +2,68 y +2,75 | Sube algo, sobre todo en (2, 4) |
| Hito: (c) y pendiente | Aparecen; −0,033 | Aparecen; entre −0,045 y −0,030 | La carga 2 puede subir |
| Identidad de la fase 1, cámara | — | Idéntica | — |
| Identidad de la fase 1, MiniGrid | — | Cambian pocas vidas o ninguna | Solo con varias piezas recordadas |
| Humo: Crafter y MiniGrid | — | Idénticos | — |

**Por qué Crafter no puede cambiar.** Allí una casilla ocupada no se entrega como lugar, y lo recordado no entra en el gradiente porque «nutritivo» sirve a dos necesidades. Ningún lugar está a distancia 0 de una pieza que compita. Puede haber rachas por otras causas; si las hay, se dirán.

## 7. La potencia para el paso 4, cómo se calculará

Con el simulador del paso 4, sin IdA y sin semillas nuevas de medición. Se fija ahora:

1. Se recalibra solo con lo medido directamente en la prueba del paso 4: la tasa de codificación, la calma por ensayo y la tasa de giro. **No se ajusta nada para que salga +1,267.**
2. P₁ es (b) en las largas simulado **con** el giro. Lo que no explica es R = P₁ − 1,267.
3. P₀ es lo mismo **sin** giro. La predicción conservadora es P₀ − R. Si R saliera negativo, no se suma nada: R = 0.
4. La potencia es la proporción de réplicas de 360 vidas en que (b) supera 1,25, unilateral y con α = 0,01, tras restar R a cada vida. Se da también con la regla exacta del instrumento, que es bilateral.
5. Llega si es ≥ 80 %.

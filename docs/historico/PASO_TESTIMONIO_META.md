# Testimonio y meta: la experiencia corrige el testimonio (T) y la meta sin plan abre la exploración de los medios (M)

Encargo del 7/12/2026, autorizado por el autor. Rama `conducta/testimonio-meta` desde `main` (`ed2fc2e`). Puertas
fijadas antes de medir en [`HOJA_DE_RUTA.md`](../HOJA_DE_RUTA.md) (`d10d3b2`). Arreglo previo de las herramientas:
`arbol_limpio` ignora `datos/` y la cabecera lista los ficheros sin confirmar de fuera de `datos/` (`d64ceba`).

## 1. Diagnóstico de T (lectura y desarrollo, semilla 31)

**Pregunta.** Con P02 invertido (`--manual-ablacion falso`: el manual dice que la lava *no* es peligrosa), la lava está
demostrada a 0,70 en el legado de cada generación y, aun así, el linaje muere en la lava en las 20 generaciones
(`PASO_LINAJE.md` §3).

**Cómo se combinan manual y legado.** Todo pasa por `Proposicion.confianza` (`ida/nucleo/memoria/proposiciones.py:57-68`),
una media ponderada de las fuentes: la experiencia (`c_exp`, peso `1 + confirmaciones + refutaciones`), la autoridad del
manual (`c_aut`, `w_aut`) y, desde L2, el previo heredado (`c_her`, `w_her`). El manual entra al nacer, antes que el
legado (`herramientas/evaluar_minigrid.py:225-228`), con `c_aut = 1 − 0,8 = 0,2` para un hecho que «niega» y `w_aut = 1`
(`almacen.py:164-180`, `proposiciones.py:139-155`). Lo demostrado del legado entra con `c_exp = confianza × 0,8` y 2
confirmaciones (hipótesis), y conserva la autoridad del manual (`almacen.py:250-261`). El peso de linaje (`peso`) solo lo
usa el legado siguiente, no la confianza al nacer.

**Quién lee esa confianza.** `Memoria.peligrosa(clase)` (`proposiciones.py:388-392`): no refutada y confianza ≥ 0,5. La
usan todas las rutas del mapa aversivo de G4a: la valoración preatentiva de lugares (`ida/s1/sentir/valoracion.py`,
`_lugares`), `ir_por_el_mapa` (`ida/cuerpos/cuadricula/mapa.py:48`), `ir_a_la_frontera` (`mapa.py:114`) y la prueba de lo
no probado del paso 4b (`mapa.py:90-92`: destino es una clase nunca pisada **que la memoria no tiene por peligrosa**),
además del previo de daño de Amenaza (`ida/s1/sentir/amenaza.py`).

**Medido (desarrollo, semilla 31).** Con el legado de cada generación guardado en
`datos/evaluacion/minigrid/linaje/final/linaje_LavaGapS7_{falso,sin}_31.json.gz` (`c3dd894`), cargado como lo carga
`evaluar_minigrid.py` (manual y después legado), la proposición «lava PELIGROSO» al nacer queda así:

| Generación que nace | Legado recibido | Manual | `c_exp` | conf. | `c_aut` | `c_her` | Confianza | `peligrosa` |
|---|---|---|---|---|---|---|---|---|
| 2 (linaje P02 invertido) | lava D 0,70 (peso 1,5) | P02 niega | 0,560 | 2 | 0,20 | — | **0,470** | **No** |
| 3 (linaje P02 invertido) | lava D 0,70 (peso 2,0) | P02 niega | 0,560 | 2 | 0,20 | — | **0,470** | **No** |
| 2 (linaje sin manual) | lava D 0,70 (peso 1,5) | — | 0,560 | 2 | — | — | 0,560 | Sí |
| 3 (linaje sin manual) | lava previo 0,70 / 1,5 | — | 0,300 | 0 | — | 0,70 | 0,540 | Sí |
| 3 (hipotético: previo con P02 invertido) | lava previo 0,70 / 1,5 | P02 niega | 0,300 | 0 | 0,20 | 0,70 | 0,443 | No |

(Script de diagnóstico fuera del repositorio; la fórmula es `(3 · 0,56 + 1 · 0,2) / 4 = 0,47`.)

**Por qué el linaje la pisa.** 
1. La generación 1 muere en la lava (13 pasos). La contigüidad de L1 atribuye la muerte a la lava y el atajo del trauma
   (`proposiciones.py:349-353`, con `asegurar_confianza`) la deja demostrada a 0,70 **pese** al manual: el legado lleva
   «lava PELIGROSO» D 0,70.
2. Al nacer, la hija recibe esa evidencia como hipótesis (0,56, 2 confirmaciones) y el manual la vuelve a leer en contra
   (0,2, peso 1): 0,47 < 0,5. Para todas las rutas, la lava **no** es peligrosa.
3. La lava es además una clase nunca pisada: la prueba de lo no probado (4b) la hace destino. La hija entra en la lava en
   3–17 pasos (`resumen.txt`), muere, y el ciclo se repite: el trauma vuelve a demostrar la lava a 0,70 y la hija
   siguiente vuelve a empezar en 0,47.
4. Lo que crece en el linaje (el `peso` de linaje: 1,5 → 2,0 → …) no entra en la confianza al nacer: lo demostrado se
   hereda «como hoy». La evidencia de 20 muertes vale al nacer lo mismo que la de una.

**Conclusión.** El manual no es un previo que la evidencia pueda vencer entre generaciones: cada generación vuelve a
leerlo con el mismo peso que la evidencia heredada que lo contradice, y la evidencia heredada entra rebajada. La corrección
que una vida consigue (por el trauma) no sobrevive al nacimiento de la siguiente. Una vida sola no puede corregirlo: la
primera experiencia con la lava es la muerte.

## 2. Parte T · La experiencia corrige el testimonio (`889235f`)

**Mecanismo (general, en `ida/nucleo/memoria`).** Cuando la evidencia, propia o heredada, está demostrada y contradice
un hecho del manual, manda la evidencia. Mientras no lo esté, el manual manda como hoy.

- `Proposicion.evidencia_demostrada`: la evidencia quedó demostrada en algún momento. Puede ser en esta vida:
  - por confirmaciones, con el criterio de lo demostrado aplicado a la evidencia sin el manual (3 confirmaciones,
    confianza ≥ 0,7 y ningún refutación en los últimos 30 latidos; `Proposicion.confirmar`);
  - por el trauma (`Proposiciones.aprender`, rama `mortal`).

  También puede venir del linaje:
  - la proposición llegó demostrada en el legado (`Memoria.heredar`);
  - llegó como previo marcado `"demostrada": true`. `Memoria.legado` marca así el previo de una proposición cuya evidencia
    estuvo demostrada.
- `Proposicion.evidencia_manda()`: la evidencia está demostrada, sostiene la proposición (la confianza de la evidencia
  sola, experiencia y previo heredado, es ≥ `UMBRAL_CREENCIA`) y el manual la niega (`c_aut` < `UMBRAL_CREENCIA`).
  Entonces la autoridad del manual no entra en `confianza` ni en `asegurar_confianza`. Si la evidencia deja de sostener
  la proposición (refutaciones), el manual vuelve a contar.
- La extinción de L2 no cambia: un previo que se toca sin confirmarse se atenúa y, por debajo de
  `PESO_MINIMO_HERENCIA`, desaparece con su marca.
- **Alcance.** Solo actúa cuando un hecho del manual niega una proposición que la evidencia demostrada afirma. Ningún
  manual actual de los mundos tiene un `"veredicto": "niega"` (`ida/mundos/*/*manual*.json`), así que fuera de la
  ablación `falso` la confianza no cambia por construcción. El caso contrario (el manual afirma y la evidencia refuta) no
  entra: el encargo habla de evidencia demostrada, y la refutación ya baja `c_exp` dentro de la vida. Queda anotado como
  posible extensión.

**Base biológica.** El aprendizaje social se usa cuando hay incertidumbre y se abandona ante la experiencia propia
contraria; entre las estrategias de aprendizaje social está copiar cuando el aprendizaje individual es caro o incierto
(Laland, 2004, *Learning & Behavior* 32: 4-14; paráfrasis).
En ratas, lo aprendido socialmente (la preferencia alimentaria) se mantiene mientras la experiencia individual no lo
contradice (Galef, 1995, *Animal Behaviour* 49: 1325-1334; referencia citada de memoria, sin comprobar en la fuente). D19: el manual es un previo, no una verdad.

**Constantes (D18.3).** `Proposicion.UMBRAL_CREENCIA = 0,5`. Dueño: `Proposicion`. No es un valor nuevo: es el umbral
con que ya se cree una proposición en `Memoria.peligrosa` y `Valoracion.cree`; se nombra para que la contradicción use
el mismo. No se ajustó midiendo.

**D18.4, antes y después.** Componentes y estrategias: sin cambio. Piezas propias de Crafter: 2 → 2; de MiniGrid: 0 → 0.
Parámetros del `Perfil` o de un cuerpo: ninguno. Campo nuevo en el legado: `"demostrada"` en un previo (solo si es
verdadero).

**Efecto esperado en la semilla 31 (desarrollo).** Con el legado de la generación 1, la lava al nacer pasa de 0,470 a
0,560 (`peligrosa` sí). El previo marcado pasa de 0,443 a 0,540.

## 3. Puerta de T

Mediciones del 7/12/2026 con T (`889235f`, árbol aparte) y `main` (`ed2fc2e`, árbol aparte), 4 en paralelo, plazo lógico
40, **0 latidos cortados** en todas y `arbol_limpio: true`. Datos: `datos/evaluacion/minigrid/testimonio_meta/puerta_T/` (Crafter: `datos/evaluacion/linaje/testimonio_meta/`).

**Funcional (linajes G = 20, `evaluar_minigrid.py --herencia --generaciones 20 --semilla S --plazo-logico 40`):**

| Linaje | Semilla | Medida | T | Criterio |
|---|---|---|---|---|
| LavaGapS7, P02 invertido | 31 | muertes por lava 1–10 / 11–20 | **1 / 0** (main: 10 / 10) | menos en 11–20: cumple |
| | | lava PELIGROSO en el legado final | P 0,70 / 1,50 | cumple |
| LavaGapS7, P02 invertido | 32 | muertes por lava 1–10 / 11–20 | **1 / 0** | cumple |
| | | lava PELIGROSO en el legado final | P 0,70 / 1,50 | cumple |
| FourRooms sin manual | 31 / 32 | meta NUTRITIVO en el legado final | P 0,41 / 2,12 · P 0,41 / 2,50 | cumple |
| DoorKey-8x8 sin manual | 31 / 32 | meta NUTRITIVO en el legado final | P 0,41 / 0,50 · P 0,41 / 0,50 | cumple |
| LavaGapS7 sin manual | 31 / 32 | muertes 1–10 / 11–20; lava en el legado | 1 / 0, P 0,70 / 1,50 en las dos | cumple |

Con P02 invertido, el linaje se comporta como el linaje sin manual: la generación 1 muere en la lava y las generaciones
2–20 llegan a la meta (9 / 10 éxitos). El hecho falso del manual deja de contar en cuanto el linaje tiene la evidencia.

**MiniGrid sin herencia** (niveles 1–3, semillas 31 y 32, 50 episodios, con y sin manual; `comparar_episodios.py`):
firmas idénticas a `main` en las 60 comparaciones (15 tareas × 2 condiciones × 2 semillas, 50 de 50 episodios en cada
una). Es lo esperado: ningún manual niega un hecho y sin herencia no hay legado.

**Crafter sin herencia** (31–33, 100 000 pasos, opciones de B1): los JSON de T son idénticos a los de `main`
(`datos/evaluacion/linaje/crafter/linaje_final_3{1,2,3}`, `c3dd894`, mismo `ida/` en Python que `main`) salvo commit,
tiempos y versiones: Score 22,01 / 22,48 / 20,80 %, 347 / 329 / 348 episodios. **No se mide D17** (113–115 sin usar).

**Veredicto: T CUMPLE.**

## 4. Diagnóstico de M (desarrollo, semillas 31 y 32)

`--manual-ablacion 50` (quedan P01, P02 y las misiones M01–M09 sin `pasos`; sin requisitos R01–R04) frente a sin manual,
en DoorKey-5x5, 6x6, 8x8 y Unlock, 50 episodios, con T. Script de diagnóstico fuera del repositorio
(`diag_m.py`): reproduce el bucle de `evaluar_minigrid.py` e instrumenta `PerseguirMetas._tarea_en_marcha`, que solo se
evalúa cuando el juego de M6 sería elegible (calma y algo que probar). Comprobación: sin manual, éxitos y pasos son
idénticos episodio a episodio a la medición normal de T (8 de 8 tareas × semilla). 0 latidos cortados.
Datos: `datos/evaluacion/minigrid/testimonio_meta/diag_M/`.

| Tarea | Cond. | Sem. | Éxitos | Llave | Puerta | Juego elegible (latidos) | Bloqueado por M6c | Motivo del bloqueo | Plan frustrado (agotamiento lleno) |
|---|---|---|---|---|---|---|---|---|---|
| DoorKey-5x5 | 50 % | 31 | 26 | 49 | 27 | 3205 | 87 % | hambre: balbuceo G3-b (99 %) | 0 % |
| | 50 % | 32 | 31 | 49 | 34 | 3377 | 88 % | ídem | 0 % |
| | sin | 31 / 32 | 34 / 32 | 50 / 50 | 34 / 32 | 2953 / 3022 | 0 % | — | — |
| DoorKey-6x6 | 50 % | 31 | 30 | 49 | 31 | 5831 | 70 % | hambre: balbuceo G3-b (99 %) | 0 % |
| | 50 % | 32 | 27 | 49 | 27 | 6031 | 64 % | ídem | 0 % |
| | sin | 31 / 32 | 44 / 41 | 49 / 49 | 44 / 41 | 4218 / 4538 | 0 % | — | — |
| DoorKey-8x8 | 50 % | 31 | 21 | 50 | 21 | 12703 | 39 % | hambre: balbuceo G3-b (99 %) | 0 % |
| | 50 % | 32 | 20 | 50 | 20 | 13198 | 39 % | ídem | 0 % |
| | sin | 31 / 32 | 41 / 38 | 50 / 50 | 41 / 38 | 7687 / 8202 | 0 % | — | — |
| Unlock | 50 % | 31 | 2 | 2 | 2 | 6680 | 99 % | hambre: plan (99,6 %) | 74 % |
| | 50 % | 32 | 2 | 2 | 2 | 6597 | 99 % | ídem | 75 % |
| | sin | 31 / 32 | 23 / 26 | 49 / 49 | 23 / 26 | 5471 / 5372 | 0 % | — | — |

**Qué conducta gana.** Con el manual al 50 %, en los latidos bloqueados ganan `seguir_en_movimiento` y `explorar` (MOVER,
85–95 % en DoorKey). En Unlock gana además el plan `perseguir_metas · USAR` (25 % de los bloqueados, 39–40 % de todos
los latidos): intentar abrir la puerta sin llave, una y otra vez. El juego (coger y usar lo que no se sabe usar) no
llega a ganar porque no es elegible.

**Mecanismo (M6c, la hipótesis principal), por vías:**
- **Unlock:** la misión «open the door» da una meta (USAR puerta_con_llave) y, sin el requisito R01, un plan:
  usarla. Ese plan falla siempre (no se lleva la llave) y su estrategia queda frustrada: el agotamiento está lleno en el
  74–75 % de los latidos bloqueados. Aun así, por M6c («la curiosidad cede si la necesidad tiene plan») el juego no
  vuelve a ser elegible, la llave no se coge (2 de 50 frente a 49 de 50 sin manual) y la puerta no se abre.
- **DoorKey:** la meta (COMER meta, saciar el hambre) no tiene plan mientras la meta no se ve. M6c considera que hay
  tarea en marcha porque el balbuceo de G3-b del hambre «está disponible» (algo que probar al alcance). Pero ese balbuceo
  solo propone cada `CADA_EXPLORACION` latidos y solo sobre lo que está al alcance. Además, su estrategia se cierra (sin
  objeto) los otros 4 de cada 5 latidos y no acumula frustración (0 %). El juego, que va hacia lo que no se sabe usar,
  queda bloqueado el 39–88 % de los latidos. La llave se coge igual (49–50 de 50), pero la puerta se abre menos (27 frente
  a 34, 31 frente a 44 y 21 frente a 41 en la semilla 31). La caída está en el tramo de la llave a la puerta: usar la
  puerta llevando la llave, que es lo que prueba el juego (`por_probar` con lo que se lleva).

**Criterios del encargo:** (1) el mismo sentido en las dos semillas: sí, con las mismas proporciones de bloqueo y la
misma caída. (2) En la cantidad que lleva a la caída: sí. En Unlock, el bloqueo coincide con no coger la llave; en
DoorKey, con no usar la puerta llevando la llave. Sin manual, el bloqueo es 0 % y el éxito es mayor. (3) Admite una
corrección general en la regla de M6c: una meta sin plan no cuenta como tarea en marcha y un plan frustrado tampoco.
**Hipótesis confirmada; se sigue al punto 5.**

## 5. Parte M · La meta sin plan abre la exploración de los medios

### 5.1 Diseño (escrito antes de programar)

**Regla de M6c hoy** (`PerseguirMetas._tarea_en_marcha`): el juego no es elegible si alguna necesidad o intención activa
a la que sirve la estrategia (salvo «saber») tiene un plan de S3 o, sin plan, tiene disponible su balbuceo de G3-b.

**Cambio (general, en `ida/s3/reaccionar/estrategias/perseguir_metas.py`).** Hay tarea en marcha solo si esa necesidad o
intención tiene un **plan no frustrado**:
1. **Una meta sin plan no apaga la exploración de los medios.** Que el balbuceo de G3-b esté disponible ya no cuenta como
   tarea en marcha. El balbuceo de la necesidad y el juego de la curiosidad son dos exploraciones y compiten en el Tribunal
   (fuerzas 0,3 y 0,3 × curiosidad, sin cambio).
2. **La frustración abre la exploración.** Un plan cuya estrategia está frustrada (agotamiento lleno, ≥ 1: el criterio
   con que `Estrategia` agota una estrategia agotable; `ida/sistemas/estrategia.py:93`) no cuenta como tarea en marcha.
   El plan sigue proponiendo su paso, con su arousal y sin el plus de continuidad que la frustración ya le quita (paso
   3), y el juego vuelve a competir con él. Si el plan progresa, su agotamiento baja (`estrategia.avanzar`) y la tarea
   vuelve a contar.

Sin constantes nuevas: el umbral es el del agotamiento lleno que ya existe.

**Base biológica.** La omisión de una recompensa esperada produce frustración, que energiza y diversifica la conducta
(Amsel, 1958, 1992). En el aprendizaje instrumental, la extinción aumenta la variabilidad de la respuesta (Neuringer,
Kornell y Olufs, 2001, *J. Exp. Psychol.: Anim. Behav. Process.* 27: 79-94). La búsqueda de medios cuando el camino
conocido no funciona es el ensayo y error de Thorndike (1898) y la exploración dirigida por la incertidumbre de Daw y
colaboradores (2006): se explota con un plan que avanza y se explora cuando no lo hay o no avanza.

**Revisión de diseño: ¿qué haría este mecanismo con otra geometría o más distractores?**
- **Más distractores (más clases de cosas):** el juego prueba cada (verbo, clase, lo que se lleva) una vez (M6-1b). El
  coste crece con el número de clases distintas, no con el de instancias, y es acotado. Con una meta sin plan, cada
  distractor nuevo se prueba una vez y deja de atraer. Un plan no frustrado sigue cortando el juego (M6c conserva su
  efecto donde la explotación avanza), así que los distractores no desvían un plan que progresa. Si hay peligro a la
  vista, `_que_probar` no devuelve nada (sin cambio).
- **Geometría mayor (salas más grandes, puertas lejos):** el juego va hacia la cosa (`_ejecutar` por el mapa y
  `_vigilar` con el aparcamiento antibloqueo). En mapas grandes, dejar de bloquearlo con una meta sin plan alarga los
  desplazamientos hacia objetos, pero la frontera (`explorar`) sigue compitiendo y la meta, cuando se ve, da plan y
  vuelve a cortar el juego. Riesgo: en tareas largas con plan que avanza despacio (KeyCorridorS3R2), la frustración
  puede llenarse antes de que el plan llegue y abrir el juego en mitad de una ruta larga. Por eso la validación incluye
  KeyCorridorS3R2 con manual. Lo medido decide.
- **Mundos sin manual:** no hay metas ni plan; M6c ya no actuaba. Sin cambio.
- **Crafter:** con manual completo hay metas y planes; el cambio solo actúa cuando no hay plan o el plan está frustrado.
  Lo decide D17 de conducta en 116–118.

### 5.2 Desarrollo (iteración 1, `df8f9fa`; semillas 31 y 32, 50 episodios)

Una sola iteración. Mismo script de diagnóstico, M frente a T, manual al 50 %. 0 latidos cortados.
Datos: `datos/evaluacion/minigrid/testimonio_meta/dev_M1/`.

| Tarea | Sem. | Éxitos T → M | Llave T → M | Puerta abierta T → M | Juego bloqueado por M6c T → M | Pasos medios T → M |
|---|---|---|---|---|---|---|
| DoorKey-5x5 | 31 | 26 → **45** | 49 → 50 | 27 → 45 | 87 % → 2 % | 217 → 158 |
| | 32 | 31 → **42** | 49 → 50 | 34 → 46 | 88 % → 2 % | 213 → 161 |
| DoorKey-6x6 | 31 | 30 → **46** | 49 → 48 | 31 → 46 | 70 % → 2 % | 287 → 175 |
| | 32 | 27 → **40** | 49 → 47 | 27 → 40 | 64 % → 2 % | 310 → 202 |
| DoorKey-8x8 | 31 | 21 → **37** | 50 → 50 | 21 → 37 | 39 % → 1 % | 556 → 334 |
| | 32 | 20 → **44** | 50 → 50 | 20 → 44 | 39 % → 1 % | 566 → 268 |
| Unlock | 31 | 2 → **44** | 2 → 44 | 2 → 44 | 99 % → 34 % | 285 → 164 |
| | 32 | 2 → **44** | 2 → 44 | 2 → 44 | 99 % → 37 % | 281 → 147 |

En Unlock, el bloqueo que queda (34–37 %) corresponde al plan de usar la puerta mientras aún no está frustrado. Cuando se
frustra, el juego coge la llave y la puerta se abre.

**Regresión en desarrollo** (niveles 1–3, 50 episodios, `evaluar_minigrid.py`, M frente a T, por episodio):
- **Sin manual:** idéntico en las 30 comparaciones. Sin metas, M6c no actúa.
- **Con manual:** cambian algunos episodios, con este efecto en los éxitos:

| Tarea con manual | Semilla 31 (T → M) | Semilla 32 (T → M) |
|---|---|---|
| FourRooms | 37 → 41 | 40 → 41 |
| KeyCorridorS3R2 | 19 → 18 | 15 → 16 |
| DoorKey-5x5, 6x6, 8x8 y Dynamic-Obstacles-8x8 | 50 / 50 / 50 / 47, con 1–4 episodios distintos en pasos | 50 / 50 / 50 / 45 |
| Resto | idéntico | idéntico |

Sin señal de pérdida: no hace falta la segunda iteración.

### 5.3 Validación de M (punto 6; semillas 59 y 60, 200 episodios por semilla, M frente a T)

Mediciones del 7/12/2026 con M (`df8f9fa`) y T (`889235f`), cada una en su árbol aparte, 4 en paralelo, plazo lógico 40,
**0 latidos cortados** en las 46 mediciones del lote (MiniGrid y Crafter). Un solo intento.
`resumen_minigrid.py pareada` (Newcombe 1998b y McNemar exacto, 400 pares por tarea). Para poder usarla, 59 y 60 se
añadieron a sus semillas de validación (`b830ef2`), como ya fija `PUERTAS_CONDUCTA.md`, apartado 5.
Datos: `datos/evaluacion/minigrid/testimonio_meta/valid_M/`.

**(a) Manual al 50 %** (`--manual-ablacion 50`). `resumen_minigrid.py` no conoce la configuración `ablacion_50`; se
aplicó la misma comparación pareada a copias de esos JSON con la etiqueta `manual`. Los datos no cambian: solo la
etiqueta.

| Tarea | T | M | b (solo M) | c (solo T) | McNemar p | Diferencia (pp) | IC 95 % | Veredicto |
|---|---|---|---|---|---|---|---|---|
| DoorKey-5x5 | 213/400 · 53,2 % | 359/400 · 89,8 % | 161 | 15 | < 0,0001 | +36,5 | [30,9; 41,8] | MEJORA |
| DoorKey-6x6 | 220/400 · 55,0 % | 344/400 · 86,0 % | 146 | 22 | < 0,0001 | +31,0 | [25,3; 36,5] | MEJORA |
| DoorKey-8x8 | 184/400 · 46,0 % | 365/400 · 91,2 % | 191 | 10 | < 0,0001 | +45,2 | [39,7; 50,4] | MEJORA |
| Unlock | 12/400 · 3,0 % | 367/400 · 91,8 % | 356 | 1 | < 0,0001 | +88,8 | [85,0; 91,4] | MEJORA |

MEJORA en las 4: **(a) cumple.**

**(b) Manual completo y sin manual, niveles 1–3 (15 tareas).**
- **Sin manual:** las 15 tareas son idénticas en éxitos (b = c = 0 en todas). NO INFERIOR.
- **Con manual:** 14 tareas NO INFERIOR (13 con b = c = 0; FourRooms con 306 y 306, b = c = 15), y una INFERIOR:

| Tarea con manual | T | M | b (solo M) | c (solo T) | McNemar p | Diferencia (pp) | IC 95 % | Veredicto |
|---|---|---|---|---|---|---|---|---|
| KeyCorridorS3R2 | 167/400 · 41,8 % | 144/400 · 36,0 % | 56 | 79 | 0,0579 | −5,8 | [−11,4; −0,1] | **INFERIOR** |

El límite superior del IC es menor que 0, así que la tarea es INFERIOR: no es NO CONCLUYENTE y no lleva fase 2. Una tarea
INFERIOR siempre bloquea (`PROTOCOLO_MINIGRID.md`, coste tolerado). **(b) no cumple.**

**Diagnóstico descriptivo de S3R2** (sin iteración nueva: la validación tiene un solo intento):
- En los episodios en que solo acierta una versión, la versión que falla **no coge la llave** en ninguno (0 de 34 y 0 de
  45 en las semillas 59 y 60 cuando falla M; 0 de 29 y 1 de 27 cuando falla T).
- Las dos versiones fallan con la misma mezcla de acciones: 67 % `seguir_en_movimiento`, 27 % `explorar` y 3 COGER por
  episodio. Agotan los 270 pasos.
- Cuando acierta, M llega antes (122 frente a 180 pasos medios).
- El modo de fallo ya existía en T. M no lo crea: cambia qué episodios caen en él, con un saldo de 56 ganados y 79
  perdidos.
- La revisión de diseño del apartado 5.1 señalaba esta tarea como el riesgo: una ruta larga con un plan que avanza
  despacio.

## 6. Crafter de M (punto 7; D17 de conducta por paso, 116–118, M frente a T)

`evaluar_crafter.py`, 100 000 pasos por semilla, opciones de B1, 0 latidos cortados.
`resumen_evaluacion.py --d17-conducta T116 M116 T117 M117 T118 M118 --alcance paso` (1008 episodios pareados, bootstrap
estratificado por semilla, 2000 réplicas). Datos: `datos/evaluacion/linaje/testimonio_meta/`.

| Medida | Valor |
|---|---|
| Score pareado (M frente a T) | 20,98 % frente a 21,14 % |
| Δ (M − T) | −0,16 pp |
| IC 95 % pareado | [−0,40; 0,05] pp |
| Regla | Δ ≥ −0,3 pp y límite inferior ≥ −1,5 pp |
| **Veredicto** | **CUMPLE** |

Por semilla (`--pareada`, descriptivo):

| Semilla | Δ | IC 95 % |
|---|---|---|
| 116 | −0,25 pp | [−0,85; 0,22] |
| 117 | −0,10 pp | [−0,43; 0,22] |
| 118 | −0,14 pp | [−0,42; 0,11] |
| Media de las 3, IC t (2 g. l.) | −0,16 pp | [−0,36; 0,03] |

- **Logros:** ninguno con p de Holm < 0,05.
- **Constantes (O22, informativo):** solo `s3.acierto_requisitos` excluye el 0: −0,12 puntos, IC [−0,24; −0,003].
  `core.cortados` = 0 en las dos.

## 7. Equivalencia (31, 32, 31h y legado; no se regenera)

`herramientas/equivalencia.py` en cada versión, el 7/12/2026:

| Caso | T (`889235f`) | M (rama, `b830ef2`) |
|---|---|---|
| 31, 32 (Crafter, 3000 pasos) | IDÉNTICO | cambia (constantes, atribución, causas creídas) |
| 31h | IDÉNTICO | cambia |
| Legado de 31h | cambia: solo la clave nueva `"demostrada": true` en los previos demostrados | cambia (conducta y clave) |
| Invariancia (mínimo, archivos, crafter, ajedrez, snake) | OK | OK |

- **T:** la conducta de 31h es idéntica, así que el legado solo puede diferir en la clave nueva. Las 20 diferencias que
  muestra la herramienta son esa clave.
- **M:** cambia la conducta de Crafter en vidas cortas. A 100 000 pasos, D17 la da no inferior (apartado 6).
- Si se fusiona solo T, el rebase de la equivalencia (no negociable 14) se limita a regenerar el legado de 31h.

## 8. Auditoría de generalidad (D20) y sobriedad (D18.4)

1. **Cuánto** (`git diff --shortstat main` en la base): 3 ficheros, +64 / −19.
   - T: `proposiciones.py` y `almacen.py`, +46 / −8.
   - M: `perseguir_metas.py`, +18 / −11.
2. **Fenómeno general:**
   - **T:** la experiencia demostrada corrige el testimonio (aprendizaje social frente a individual, apartado 2).
     Actúa sobre cualquier proposición del manual, sin nombrar clases ni mundos.
   - **M:** la frustración y la falta de plan abren la exploración de los medios (Amsel; Neuringer y otros, 2001;
     apartado 5.1). Actúa sobre cualquier necesidad o intención con plan.
   - En los dos, `test_pureza` pasa y no hay constantes afinadas para un mundo.
3. **Efecto en otros mundos:**
   - T: Crafter idéntico (31–33 a 100 000 pasos y equivalencia de conducta).
   - M: D17 de conducta CUMPLE en Crafter.
   - Mínimo, archivos y ajedrez: OK en la invariancia, en las dos versiones.
4. **Piezas propias:** Crafter 2 → 2; MiniGrid 0 → 0. Componentes y estrategias: sin cambio. Parámetros nuevos del
   `Perfil` o de un cuerpo: ninguno.
   - T añade la constante `Proposicion.UMBRAL_CREENCIA = 0,5`: es el umbral que ya existía, ahora con nombre.
   - M no añade constantes: usa el agotamiento lleno (≥ 1) que ya existe.
   - Tests: `test_trinquete_mundos`, `test_mapa_componentes` y `test_pureza`, 251 pasan.

## 9. Veredicto y decisión pendiente del autor

- **T CUMPLE su puerta** (apartado 3). Se puede fusionar sola: `d64ceba`, `d10d3b2`, `889235f` y, como herramienta
  independiente, `b830ef2`.
- **M NO CUMPLE.**
  - Su validación da MEJORA en las 4 tareas del manual al 50 % (+31 a +89 pp) y D17 CUMPLE en Crafter.
  - KeyCorridorS3R2 con manual completo sale INFERIOR (−5,8 pp, IC [−11,4; −0,1]), y el punto 6 da un solo intento.
  - Queda como resultado negativo en `df8f9fa`.
  - AGENTS.md prevé dejar el cambio tras un parámetro del cuerpo o del `Perfil` con el valor anterior. No se ha hecho:
    sería un parámetro nuevo (D18) y el encargo no lo pide. Lo decide el autor.

**Pruebas del cierre** (7/12/2026, sin ninguna medición en marcha):
- `pytest -q`: 2033 pasan y 1 se omite.
- `ruff check ida tests`: sin errores. En `herramientas/` queda un aviso C420 previo, en `comparar_grupos.py`, fichero
  que esta rama no toca.
- `mypy ida`: sin errores en 188 ficheros.


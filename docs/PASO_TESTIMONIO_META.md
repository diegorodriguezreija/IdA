# Testimonio y meta: la experiencia corrige el testimonio (T) y la meta sin plan abre la exploración de los medios (M)

Encargo del 7/12/2026, autorizado por el autor. Rama `conducta/testimonio-meta` desde `main` (`ed2fc2e`). Puertas
fijadas antes de medir en [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md) (`d10d3b2`). Arreglo previo de las herramientas:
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
40, **0 latidos cortados** en todas y `arbol_limpio: true`. Datos: `datos/evaluacion/minigrid/testimonio_meta/puerta_T/`.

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

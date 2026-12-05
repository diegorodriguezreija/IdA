# M6c: el juego cede ante la tarea y curiosidad espacial por mundo (rama `conducta/m6c`)

Encargo del 5/12/2026. Decisión del autor: M6b es resultado negativo por su puerta, pero es la primera capacidad sin
manual demostrada en validación (45 y 46). M6c corrige sus dos causas (KeyCorridorS3R2 con manual y Crafter) sobre
`conducta/m6b`, con el criterio de D21 (decisión nueva, `docs/DISENO_COMPONENTES.md`).

**Estado final (segunda ronda, abajo):** A3 se quitó (e6dfd32); la rama es M6b + A1 corregido. Resultado negativo por la
puerta de MiniGrid (KeyCorridorS3R2 con manual, INFERIOR por 0,015 pp en el límite superior del IC); Crafter cumple D17.

## Parte A: cambios

| Paso | Commit | Qué cambia |
|---|---|---|
| A1 | bf417a5 | El balbuceo de curiosidad (intención «saber», `PerseguirMetas`) no es elegible mientras una necesidad o intención activa a la que sirve S3 tenga un plan (un primer paso hacia una meta o una petición; para una necesidad, su plan) o su balbuceo de G3-b esté disponible: explotar con camino conocido, explorar sin él (inspirado en Daw y colaboradores, 2006). Sin manual no hay metas: no cambia nada |
| A1, corrección | bc3901f | A1 cedía ante G3-b solo en los latidos en que G3-b prueba (cada `CADA_EXPLORACION`): en 4 de cada 5 seguía jugando. Ahora cede mientras G3-b esté disponible (metas que sacian la necesidad y algo que probar al alcance). Diagnóstico abajo |
| A2 | 00fee92 (herramienta) | Atribución por mecanismo en Crafter. Sin corrección: ninguna pieza de M6 concentra las divergencias (tabla abajo) |
| A3 | 8e6c747 | `Perfil.curiosidad_espacial` en [0, 1], dueño `Explorar` (D21, paso 2, aplicado en paralelo al paso 1 por decisión del autor). Con 1 (defecto), la exploración espacial del 4c; con 0, la de antes (el vecino más nuevo). Crafter declara 0 |

### A1: el juego cede ante la tarea

`PerseguirMetas._tarea_en_marcha` (`ida/s3/reaccionar/estrategias/perseguir_metas.py`), una vez por latido: para cada
impulso o intención activa (intensidad por encima de su objetivo) a la que sirve la estrategia, salvo «saber», si es
«progresar», hay tarea si alguna meta pendiente se resuelve (`_resolver`, en el orden de `decidir`) o alguna petición se sabe
conseguir; si es una necesidad que no se sacia directamente, hay tarea si tiene plan (`_plan_necesidad`) o G3-b disponible.
Tests: `test_m6c_el_juego_cede_ante_la_tarea` y `test_m6c_el_juego_cede_ante_g3b_tambien_entre_pruebas`.

**Diagnóstico de la corrección** (desarrollo, KeyCorridorS3R2 con manual, semillas 31 y 32, 200 episodios cada una, plazo
lógico 40; variantes sin commit en worktrees aparte):

| Versión | Éxitos de 400 |
|---|---|
| `main` (881a677) | 162 |
| 4c (90ac4ae) | 160 |
| M6 (e815c86) | 160 |
| M6b (47c93d2) | 140 |
| A1 + A3 (8e6c747) | 137 |
| V1: G3-b disponible sin el reloj (la corrección, bc3901f) | 163 |
| V2 (solo diagnóstico): el juego cede siempre que la necesidad activa tenga metas pendientes | 160 |

La caída de S3R2 con manual aparece con M6b (4c y M6 están a la altura de `main`). Sonda de 100 episodios (semilla 31): el
balbuceo de curiosidad ganaba 4,6 latidos por episodio en M6b y 2,9 con A1; `main` no lo tiene. Con el reloj quitado de la
condición, S3R2 vuelve a 163 de 400.

### A2: atribución por mecanismo en Crafter

`herramientas/diagnostico_coste_crafter.py divergencia` (ampliada en 00fee92): Crafter, semilla 31, 100 000 pasos, sin
herencia, plazo lógico 40; `main` (881a677, Score 21,45, igual que en la parte A del encargo de M6b: la herramienta no
cambia la conducta) frente a la rama con A1 (bf417a5, sin A3 ni la corrección; Score 22,01). Por vida (la vida `g` es el
mismo mundo en las dos), el primer latido en que la Acción ejecutada difiere y quién la propone en la rama.

| Pieza que gana el primer latido distinto en la rama | Vidas | Latido (mediana) | Score `main` | Score rama | collect_sapling | place_plant | make_wood_pickaxe | make_wood_sword |
|---|---|---|---|---|---|---|---|---|
| exploración espacial del 4c (frontera) | 228 | 1 | 22,97 | 23,77 | 68 → 68 | 67 → 68 | 80 → 79 | 73 → 68 |
| sin divergencia | 37 | — | 10,66 | 10,66 | 57 → 57 | 57 → 57 | 38 → 38 | 27 → 27 |
| `perseguir_metas` («progresar») · MOVER | 28 | 36 | 21,54 | 23,38 | 86 → 93 | 86 → 89 | 96 → 89 | 93 → 86 |
| `refugiarse` (cansancio) · MOVER | 13 | 204 | 12,47 | 9,58 | 77 → 77 | 77 → 77 | 62 → 69 | 38 → 38 |
| sin candidatos · ESPERAR | 7 | 50 | 23,23 | 26,00 | 71 → 86 | 71 → 86 | 100 → 100 | 100 → 100 |
| exploración espacial del 4c (prueba) | 7 | 56 | 17,67 | 23,97 | 86 → 86 | 86 → 86 | 100 → 100 | 100 → 100 |
| `refugiarse` (seguridad) · MOVER | 6 | 103 | 18,27 | 17,92 | 67 → 67 | 67 → 67 | 67 → 67 | 17 → 33 |
| `recordar_comida` (hambre) · MOVER | 6 | 166 | 17,99 | 15,98 | 67 → 67 | 67 → 67 | 67 → 67 | 67 → 67 |
| `perseguir_metas` («progresar») · COMER | 3 | 48 | 10,69 | 6,35 | 33 → 33 | 33 → 33 | 33 → 67 | 33 → 33 |
| `recordar_comida` (sed) · MOVER | 2 | 107 | 20,86 | 15,65 | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| `alimentarse` (sed) · COMER | 1 | 53 | 5,61 | 2,52 | 100 → 0 | 100 → 0 | 100 → 100 | 100 → 100 |

Logros: % de vidas del grupo, `main` → rama. 338 vidas comunes: Score 21,44 → 22,12.

| Qué cambió antes que la Acción (301 vidas con divergencia) | Vidas |
|---|---|
| nada | 237 |
| «saber» + estrategias | 25 |
| estrategias | 18 |
| «saber» + estrategias + azar | 11 |
| «saber» | 6 |
| estrategias + azar | 3 |
| azar | 1 |

**Lectura.** La exploración espacial del 4c gana la primera divergencia en 235 de las 301 vidas que divergen, casi siempre en
el primer latido. El balbuceo de curiosidad y `estudiar` (al servicio de «saber») no ganan ninguna. La intensidad de «saber»
(M6b) cambia antes que la Acción en 42 vidas, sin ganar el latido distinto. En Crafter, M6-1, M6-1b, M6-2 y M6-2b solo
actúan a través de «saber» y del balbuceo, y M6-2c (`motivacion.calma`) es el mismo criterio que tenía `Explorar` en `main`
(alarma < 0,3 y hambre < 0,6). **Ninguna pieza de M6 concentra las divergencias; no se aplica ninguna corrección.** Lo que
las concentra es la exploración espacial del 4c, que trata A3. La tabla es de la rama con A1 sin su corrección; la
corrección solo hace ceder más al balbuceo.

### A3: curiosidad espacial por mundo (D21, paso 2)

`Explorar._nuevo` (`ida/s2/reaccionar/estrategias/explorar.py`): el lugar hacia la frontera suma `PESO_FRONTERA` (3, mayor
que todo el recorrido de la puntuación de un lugar, 2,7) × `curiosidad_espacial` frente al vecino más nuevo. Con 1, la
frontera siempre gana (la exploración del 4c); con 0, la frontera ni se calcula (la de antes del 4c). Crafter declara 0
en su `Perfil` (`ida/mundos/crafter/adaptador.py`) como **valor heredado provisional (D21)**: mundo abierto con recursos a
la vista y predadores; compensa aprovechar lo cercano antes que buscar lo no visto (teoría del forrajeo; Stephens y Krebs,
1986). Elegido de antemano como extremo, sin probar valores intermedios. Con 0, Crafter deja de vigilar la exploración
espacial del 4c, que queda vigilada solo por MiniGrid. MiniGrid usa el defecto. La intención «saber» no depende de este
parámetro. Tests: `test_m6c_curiosidad_espacial_por_mundo` y `test_m6c_crafter_declara_curiosidad_espacial_0_y_minigrid_el_defecto`.

**D18.** Ningún Componente ni estrategia nuevos; piezas propias de Crafter y de MiniGrid sin cambios. Un parámetro nuevo,
`Perfil.curiosidad_espacial` (dueño: `Explorar`), y una constante de diseño, `Explorar.PESO_FRONTERA` = 3.

## Parte B: desarrollo (semillas 31 y 32)

Código: `main` (`ida/` de 881a677), M6b (47c93d2) y la rama (bc3901f: A1 con su corrección y A3). MiniGrid con plazo lógico
40 y sin constantes; datos en `datos/evaluacion/minigrid/m6c_desarrollo/` (`m6c` es la rama; `m6c_a1a3`, la rama antes de
la corrección de A1). 0 latidos cortados en todas las mediciones.

### B1: KeyCorridorS3R2 con manual (200 episodios por semilla)

| Versión | 31 | 32 | Total |
|---|---|---|---|
| `main` | 75/200 | 87/200 | 162/400 (40,5 %) |
| M6b | 67/200 | 73/200 | 140/400 (35,0 %) |
| Rama (bc3901f) | 86/200 | 77/200 | 163/400 (40,8 %) |

### B2: MiniGrid, niveles 1 y 2 (50 episodios por semilla; éxitos de 100)

| Tarea | Con manual: `main` | M6b | Rama | Sin manual: `main` | M6b | Rama |
|---|---|---|---|---|---|---|
| Empty-5x5 | 100 | 100 | 100 | 100 | 100 | 100 |
| Empty-8x8 | 100 | 100 | 100 | 100 | 100 | 100 |
| Empty-16x16 | 100 | 100 | 100 | 74 | 100 | 100 |
| FourRooms | 45 | 82 | 77 | 18 | 45 | 45 |
| DoorKey-5x5 | 100 | 100 | 100 | 0 | 66 | 66 |
| DoorKey-6x6 | 100 | 100 | 100 | 0 | 85 | 85 |
| DoorKey-8x8 | 100 | 100 | 100 | 0 | 79 | 79 |
| Unlock | 100 | 100 | 100 | 0 | 49 | 49 |
| UnlockPickup | 100 | 100 | 100 | 0 | 0 | 0 |
| KeyCorridorS3R1 | 100 | 100 | 100 | 0 | 0 | 0 |
| KeyCorridorS3R2 | 43 | 34 | 34 | 0 | 0 | 0 |

Sin manual, la rama da exactamente lo mismo que M6b (sin metas, A1 no cambia nada; MiniGrid usa `curiosidad_espacial` = 1).
Contadores de la cadena sin manual (`herramientas/cadena_minigrid.py`, `datos/evaluacion/m6c_cadena_31.json` y `_32`),
idénticos a los de M6b: coge la llave · USA la puerta con la llave · puerta abierta · meta, semillas 31/32.

| Tarea | Llave | USAR puerta con la llave | Puerta abierta | Meta |
|---|---|---|---|---|
| DoorKey-5x5 | 50/50 | 34/32 | 34/32 | 34/32 |
| DoorKey-6x6 | 49/49 | 44/41 | 44/41 | 44/41 |
| DoorKey-8x8 | 50/50 | 41/38 | 41/38 | 41/38 |
| Unlock | 49/49 | 23/26 | 23/26 | 23/26 |
| UnlockPickup | 49/48 | 19/23 | 19/23 | 0/0 |
| KeyCorridorS3R1 | 50/50 | 34/37 | 34/37 | 0/0 |
| KeyCorridorS3R2 | 12/7 | 1/1 | 1/1 | 0/0 |

DoorKey y Unlock sin manual no pierden la cadena.

### B3: comprobación previa: **PARA**

| Condición | Resultado | |
|---|---|---|
| KeyCorridorS3R2 con manual (B1) no más de 3 pp por debajo de `main` | 40,8 % frente a 40,5 % (+0,3 pp) | Pasa |
| Éxitos sin manual en el nivel 2 | DoorKey 5x5/6x6/8x8 y Unlock | Pasa |
| Crafter 31 y 32 (`m6c_crafter_31`, `_32` frente a `p3b_31` y `main_7e52808_32`; 680 pares): límite superior del IC 95 % pareado de la Score ≥ −0,3 pp | −0,70 pp [−1,64; 0,22] | Pasa |
| Crafter 31 y 32: ningún logro baja con p de Holm < 0,05 (McNemar exacta, Holm sobre los 22 logros) | `place_furnace`: 22 vidas solo en la rama y 61 solo en `main`, p = 0,00002, **p de Holm = 0,0005**; −5,74 pp [−8,38; −3,09] | **No pasa** |
| Barrido de hambre (`hambre_m6c_*.json` frente a `hambre_main_*`): menos de 4 muertes por hambre más que `main` | mínimo 4 → 6 (p = 0,625); archivos 12 → 12 | Pasa |

Los cuatro logros que fallaron en M6b ya no bajan: `collect_sapling` −0,29, `place_plant` −0,44, `make_wood_pickaxe`
−0,44 y `make_wood_sword` −1,03 pp, ninguno con p de Holm < 0,05. Además de `place_furnace`, la cadena de la piedra baja
con IC que excluye el 0 pero sin Holm < 0,05: `make_stone_sword` −3,24, `make_stone_pickaxe` −2,50, `collect_coal` −2,50 y
`collect_wood` −1,62 pp.

**Por la regla de B3, no se ha medido la parte C** (ni las semillas 47 y 48 ni la D17 de conducta). Crafter 33 de la rama
(`m6c_crafter_33.json`, Score 20,13) se midió en paralelo para C2 y no se ha usado para decidir.

**Atribución, sin verificar.** `place_furnace` en Crafter 31: `main` 41,1 %, M6b 40,1 %, A1 38,6 % (Score 22,01) y la rama
34,2 % (Score 19,91); en 32: `main` 42,1 %, M6b 38,0 % y la rama 38,0 %; en 33: 36,9 %, 37,1 % y 34,1 %. En 31, la bajada
aparece entre A1 y la rama, que solo añade A3 (`curiosidad_espacial` = 0 en Crafter) y la corrección de A1. Separarlas
exigiría medir Crafter con `curiosidad_espacial` = 1, y el encargo prohíbe probar otros valores. Queda para el autor.

## Segunda ronda (decisión del arquitecto principal, aprobada por el autor, 5/12/2026)

Hipótesis del arquitecto: la caída de `place_furnace` la causa A3; con `curiosidad_espacial` = 0, Crafter pierde la frontera,
que en el paso 4 subía `collect_stone`, `place_stone` y `place_table`, y el horno necesita piedra y mesa. La premisa
ecológica de A3 era errónea: el árbol tecnológico de Crafter exige ir lejos.

### A: comprobación (Crafter 31 y 32, desarrollo)

La rama de 91810f9 con `curiosidad_espacial` = 1 en Crafter (equivale a M6b + A1 corregido), 100 000 pasos, sin herencia,
plazo lógico 40, 0 latidos cortados (`datos/evaluacion/m6c_a_31.json` y `_32`), frente a `p3b_31` y `main_7e52808_32`
(667 pares). Δ e IC: `resumen_evaluacion.py --pareada-conjunta`; p: McNemar exacta, Holm sobre los 22 logros.

| Logro | Δ (pp) | IC 95 % pareado | Solo rama | Solo `main` | p | p de Holm |
|---|---|---|---|---|---|---|
| `place_furnace` | −1,95 | [−6,60; 2,40] | 106 | 119 | 0,424 | 1,00 |
| `collect_stone` | +0,90 | [−3,75; 5,25] | 116 | 110 | 0,740 | 1,00 |
| `place_stone` | +1,05 | [−3,45; 5,40] | 117 | 110 | 0,691 | 1,00 |
| `place_table` | −0,45 | [−3,60; 2,55] | 52 | 55 | 0,847 | 1,00 |
| `collect_sapling` | −3,30 | [−7,35; 0,90] | 85 | 107 | 0,129 | 1,00 |
| `place_plant` | −3,15 | [−7,20; 1,05] | 87 | 108 | 0,152 | 1,00 |
| `make_wood_pickaxe` | −1,95 | [−5,70; 1,35] | 65 | 78 | 0,316 | 1,00 |
| `make_wood_sword` | −3,15 | [−6,90; 0,60] | 70 | 91 | 0,115 | 1,00 |

Score (solo como dato; con 2 semillas no decide): +0,97 pp [−0,55; 2,45]. Ningún logro de los 22 con p de Holm < 0,05.

### B: regla aplicada

Ningún logro baja con p de Holm < 0,05: **se quita A3 entero** (e6dfd32, revierte 8e6c747: el parámetro, su uso en
`Explorar`, su test y el valor de Crafter; un parámetro sin uso no se queda, D18). D21 se queda como criterio. La rama
final (e6dfd32) difiere de `conducta/m6b` en `ida/` solo en `ida/s3/reaccionar/estrategias/perseguir_metas.py` (A1 y su
corrección).

### C: puerta (`docs/PUERTAS_CONDUCTA.md`, apartado 6, semillas 47 y 48)

**C0, reutilización.** `herramientas/comparar_episodios.py` no existe en el repositorio. Por eso no se reutilizó: se
midieron de nuevo 31, 32 y 33 con el commit final (`m6c_fin_*`). Los JSON de 31 y 32 son idénticos a `m6c_a_31` y
`m6c_a_32` en todos los episodios (comparación directa de las listas `por_episodio`, `mecanismos`,
`latidos_cortados_por_episodio` y `score_ci_95`): quitar A3 con valor 1 no cambia la conducta. Se guardan `m6c_a_*` y
`m6c_fin_33`.

**C1, comprobación previa con el commit final: pasa.**

| Condición | Resultado |
|---|---|
| KeyCorridorS3R2 con manual, 31 y 32, 400 episodios | 163/400 (40,8 %) frente a 162/400 de `main` |
| Éxitos sin manual en el nivel 2 (50 episodios por semilla) | DoorKey-5x5 34 y 32, 6x6 44 y 41, 8x8 41 y 38, Unlock 23 y 26 |
| Crafter 31 y 32: ningún logro con p de Holm < 0,05 | Ninguno (el menor, `defeat_skeleton`, sube; p de Holm 1,00) |
| Crafter 31 y 32: límite superior del IC de la Score ≥ −0,3 pp | +0,97 pp [−0,55; 2,45] |
| Barrido de hambre | mínimo 4 → 6 (p = 0,625); archivos 12 → 12 |

**C2, MiniGrid (47 y 48): no cumple.** Referencias de `main` (`ida/` de 881a677; `ref7_*`) y rama (e6dfd32; `p7_*`), 200
episodios por semilla, con manual, sin manual y azar, plazo lógico 40, 0 latidos cortados. No se miró ningún episodio de
47 ni 48. Tablas en `datos/evaluacion/minigrid/p7_pareada_fase1.md`, `p7_muestra_fase2.md` (escrita y subida antes de
medir la fase 2, 05f826b) y `p7_pareada_fase2.md`.

- **MEJORA:** FourRooms con manual 48,2 → 79,2 % (+31,0 pp [25,1; 36,5]); sin manual, Empty-16x16 83,5 → 100 %, FourRooms
  17,2 → 58,0 %, DoorKey-5x5 0 → 69,8 %, DoorKey-6x6 0 → 85,8 %, DoorKey-8x8 0 → 90,2 % y Unlock 0 → 42,2 %.
- **NO INFERIOR:** el resto, salvo KeyCorridorS3R2 con manual.
- **KeyCorridorS3R2 con manual:** fase 1, 43,8 → 40,0 % (−3,7 pp [−9,7; 2,2]), NO CONCLUYENTE, d = 37,2 %; fase 2, 1000
  episodios por semilla (2000 pares): 40,2 → 37,6 % (−2,6 pp [−5,1; −0,015]), McNemar p = 0,053: **INFERIOR** (límite
  superior del IC < 0). Una tarea INFERIOR siempre bloquea.
- **Criterio de M6:** cumple en DoorKey-5x5 (69,8 % [65,1; 74,0] frente a 8,0 % [5,7; 11,1] del azar), DoorKey-6x6, DoorKey-8x8
  y Unlock; no en UnlockPickup, KeyCorridorS3R1 ni KeyCorridorS3R2 (0/400).

En desarrollo (31 y 32, 400 episodios) la misma tarea daba 163 frente a 162 de `main`; en validación, la diferencia queda
justo por debajo del 0 en el límite superior. En desarrollo, la corrección de A1 quitó la caída que venía del reloj (M6b
140/400, rama 163/400); lo que queda en validación no está diagnosticado (no se miraron episodios de 47 ni 48).

**C3, Crafter (D17 de conducta por paso): cumple.** `resumen_evaluacion.py --d17-conducta --alcance paso`: `m6c_fin_31`,
`_32` y `_33` frente a `p3b_31`, `main_7e52808_32` y `main_881a677_33` (1014 pares). Score 21,85 % frente a 21,63 %;
Δ +0,23 pp, IC 95 % pareado [−1,05; 1,52] (regla: Δ ≥ −0,3 y límite inferior ≥ −1,5). Ningún logro con p de Holm < 0,05;
los más bajos, `place_plant` −5,03 pp (p de Holm 0,066), `collect_sapling` −4,83 (0,086), `make_wood_sword` −4,44
(0,119) y `make_wood_pickaxe` −3,94 (0,160). O22 con IC que excluye el 0: `core.amplitud_agotada` +1,01 %
[0,18; 1,83] y `core.uso_plazo` +0,005 % [0,003; 0,007].

**C4.** C3 cumple, así que no aplica el intercambio. La puerta falla por C2. Sin más intentos con estas semillas: lo decide
el autor.

**C5, equivalencia** (`herramientas/equivalencia.py` en e6dfd32): ajedrez OK; cambian Crafter y mínimo (conducta), y también
archivos (semilla 1, latido 20: ESPERAR → COGER). El cambio de archivos ya está en `conducta/m6b` (47c93d2), con las mismas
primeras divergencias: no lo introduce M6c.

## Comprobaciones y auditoría de generalidad (D20)

- e6dfd32: `pytest` 1698 pasados, 1 omitido y 1 fallo de tiempo bajo carga (`test_api_v1.py::test_lanzar_minimo_y_recibir_registros_por_sse`,
  con cuatro mediciones en marcha; solo pasa); `ruff` y `mypy` limpios.
- Base frente a `conducta/m6b`: 1 fichero, +48 / −3 líneas (`perseguir_metas.py`: A1 y su corrección). Frente a `main`: 14
  ficheros, +370 / −47. Ningún cambio nombra un mundo.
- Fenómeno: el juego cede ante la tarea (explotación con camino conocido, exploración sin él; Daw y colaboradores, 2006).
- D18: ningún Componente, estrategia ni parámetro nuevos frente a M6b (A3 se quitó); piezas propias de Crafter y MiniGrid
  sin cambios.
- Efecto en los demás mundos: barrido de hambre (C1) y equivalencia (C5).
- A3 se decidió con las semillas 31 y 32, las mismas del filtro D17: sesgo optimista pequeño, cubierto por el control de
  fase con semillas nuevas.

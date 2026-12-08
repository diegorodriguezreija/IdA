# Paso 5 (M6) · Resultados

> Rama `conducta/m6` (sobre `conducta/explorar-c`, con `main` fusionado hasta `881a677`). Diseño: [`DISENO_M6.md`](DISENO_M6.md). Puerta: [`PUERTAS_CONDUCTA.md`](../PUERTAS_CONDUCTA.md), apartado 6. Medido el 5/12/2026, cada versión desde un `git worktree` en su commit, con plazo lógico 40 y 0 latidos cortados salvo que se diga. **Pendiente de la revisión del arquitecto principal y de la fusión.**

## 1. M6-0 · Diagnóstico previo (desarrollo)

**Crafter 31, código del 4c** (`herramientas/diagnostico_m6.py crafter --semilla 31`; `datos/evaluacion/m6diag_m6_0_crafter_31.json`): 348 vidas, 97 121 latidos, **475 latidos de prueba (0,49 %)**, 0 discrepancias con la búsqueda del cuerpo.

| Clase | Latidos | Vidas con prueba | Tramos | Tramos por vida (media; máx.) | Latidos por tramo (media; máx.) | Vidas en que acabó pisada | Vidas con ≥ 2 tramos |
|---|---|---|---|---|---|---|---|
| arena | 353 | 122 | 146 | 1,20; 8 | 2,42; 5 | 118 | 15 |
| camino | 122 | 46 | 73 | 1,59; 13 | 1,67; 5 | 45 | 12 |

Reparto por décimo de la vida: 339 de los 475 latidos (71 %) en el primer 10 %; 30 en la segunda mitad. Son pocas pruebas cortas al nacer, con alguna repetición (camino, hasta 13 tramos en una vida). El coste existe pero es pequeño (0,49 % de los latidos); no contradice del todo la premisa, así que el paso siguió.

**KeyCorridorS3R2, con manual, 31 y 32, 50 episodios** (`diagnostico_m6.py minigrid`; `m6diag_m6_0_s3r2_*.json`): 630 y 606 propuestas del balbuceo; 61 % sobre paredes (COGER 244 + USAR 140 y 237 + 144). El 63,7 % y el 61,7 % repiten un par (verbo, clase) ya propuesto en el episodio, pero **cada par se ejecuta una sola vez por episodio** (pared: 50 ejecuciones de COGER y 50 de USAR en 50 episodios, todas anotadas después en «intentos»): lo que se repite son propuestas que pierden en el Tribunal (solo el 34–37 % se ejecutan), no un bucle de pruebas. **Sin manual**, 0 propuestas del balbuceo (sin metas no es elegible).

## 2. Piezas

| Pieza | Commit | Mecanismo en desarrollo | ¿Se queda? |
|---|---|---|---|
| M6-1 · incertidumbre en un solo sitio | `8a6b7fc` | Tests de la consulta. MiniGrid 31 y 32: los 2200 episodios de desarrollo (44 series de 50), idénticos al 4c (nadie la lee). | Sí |
| M6-1b · contexto en los intentos | `9dd1132` | **No.** Sin manual, en DoorKey-5x5 y Unlock (31 y 32, 50 episodios), 0 propuestas del balbuceo; en el nivel 2 sin manual el organismo no coge la llave en ningún episodio (0 de 50 en las 7 tareas, código del 4c). MiniGrid idéntico a M6-1 en los 2200 episodios de desarrollo. Crafter 31 frente al 4c: Score −0,25 pp [−0,72; 0,06], ningún logro con IC que excluya el 0. | Sí: no hace lo que debe, pero no empeora nada medido (la regla quita solo si se dan las dos) |
| M6-2 · curiosidad que se apaga | `df0ba47` | **Sí.** Curva (`m6diag_m62_cur_*.json`): Crafter 31, 0,99 al nacer, 0,61 en los latidos 2–100, 0,29 en 101–300, 0,06 en 301–1000; mediana al final de la vida 0,21. MiniGrid: FourRooms 0,79–0,80 en los latidos 2–100; S3R2 0,66 y 0,33 en 101–300. MiniGrid frente a M6-1b: FourRooms con manual 40 → 42 y 40 → 43, sin manual 28 → 31 y 24 → 32; S3R2 con manual 22 → 21 y 20 → 18. Crafter 31 frente a M6-1b: Score −0,78 pp [−1,84; 0,29]; casi todos los logros por debajo, ninguno citable como cambio (una semilla, sin corrección de Holm). | Sí (su mecanismo hace lo que debe) |
| M6-2b · sin «televisor ruidoso» | `9fedf75` | Test: abrir y cerrar una puerta enseña la primera vez y nada después. Sin cambio de código. | Sí |
| M6-2c · curiosidad solo en calma | `355b0a2` | Barrido de hambre: 50 de 50 vidas idénticas a M6-2 en mínimo y en archivos. MiniGrid idéntico a M6-2. Crafter 31 frente a M6-2: +0,03 pp [−0,13; 0,23]. | Sí |
| M6-3 · probar por valor | `728cf7f`, quitada en `e815c86` | **No.** Crafter 31: latidos de prueba 475 (4c) → 506; ya estaban concentrados al nacer (71 % → 69 % en el primer décimo); plántulas sin recuperar (`collect_sapling` 69,5 → 67,9 %, `place_plant` 69,0 → 67,3 % frente al 4c, tasas de la vida medida, sin significación); frente a M6-2c, Score −0,02 pp [−0,42; 0,43]. **Empeora:** en Empty con manual alarga las rutas (pasos medios en Empty-16x16, 43 → 67,6 y 61,5; Empty-8x8, 20,6 → 31,3 y 20,0 → 27,9), porque estar en la frontera ya no deja probar el suelo al nacer. | **No: se quita antes de la validación** |

La rama final (`e815c86`) tiene el `ida/` de M6-2c. Tabla completa por pieza: `datos/evaluacion/minigrid/m6_desarrollo/tabla_por_pieza.md`.

## 3. C1 · Atribución en desarrollo (informa)

MiniGrid, éxitos de 50 (`main` · 4c · rama), con los JSON de `datos/evaluacion/minigrid/m6_desarrollo/`:

| Config. | Tarea | Semilla 31 | Semilla 32 |
|---|---|---|---|
| con manual | Empty-5x5, 8x8 y 16x16 | 50 · 50 · 50 | 50 · 50 · 50 |
| con manual | FourRooms | 26 · 40 · 42 | 19 · 40 · 43 |
| con manual | DoorKey-5x5, 6x6 y 8x8, Unlock, UnlockPickup, KeyCorridorS3R1 | 50 · 50 · 50 | 50 · 50 · 50 |
| con manual | KeyCorridorS3R2 | 19 · 22 · 21 | 24 · 20 · 18 |
| sin manual | Empty-5x5 y 8x8 | 50 · 50 · 50 | 50 · 50 · 50 |
| sin manual | Empty-16x16 | 36 · 50 · 50 | 38 · 50 · 50 |
| sin manual | FourRooms | 10 · 28 · 31 | 8 · 24 · 32 |
| sin manual | las 7 del nivel 2 | 0 · 0 · 0 | 0 · 0 · 0 |

Crafter 31 (`resumen_evaluacion.py --pareada`; `main` = `p3b_31`, 4c = `p4c_31`, rama = `m6dev_m62c_31`, el mismo `ida/` que `p5_31`): 4c − `main`, Score 0,00 pp [−1,82; 1,82]; rama − `main`, −1,07 [−2,90; 0,81]; rama − 4c, −0,99 [−2,07; 0,19]. Los logros de una sola semilla no se citan como cambio (sin corrección de Holm); los de las tres semillas, con Holm, están en C4.

## 4. C2 · Barrido de hambre (cumple)

`herramientas/barrido_hambre.py` (una vida por semilla, 1 a 50, 300 latidos, plazo lógico 40; `datos/evaluacion/hambre_*.json`). `main` (881a677) frente a la rama (`e815c86`): **mínimo, 4 → 3** muertes por hambre (discordantes 2 y 1, McNemar exacta p = 1,00; 44 vidas idénticas); **archivos, 12 → 12** (discordantes 1 y 1, p = 1,00; 48 idénticas). Límite: 4 o más. Atribución: 4c idéntico a `main`; la diferencia viene de M6-2.

## 5. C3 · MiniGrid en validación (43 y 44): no cumple

Fase 1: la rama (`e815c86`), 200 episodios por semilla, niveles 1 y 2, con y sin manual (`datos/evaluacion/minigrid/p5_*_4*.json`, 0 latidos cortados), frente a `ref5_*` de `main` `881a677` medidas por Flash (`cf67421`; 12 ficheros: con manual, sin manual y azar × niveles 1 y 2 × semillas 43 y 44). `resumen_minigrid.py pareada --m6` (`p5_pareada_fase1.md`), 400 pares por tarea:

- **Ninguna tarea INFERIOR ni NO CONCLUYENTE** (sin fase 2: `p5_muestra_fase2.md`).
- MEJORA: FourRooms con manual 53,2 → 82,5 % (+29,2 pp [23,6; 34,6]); sin manual, FourRooms 20,2 → 61,5 % (+41,2 pp [35,5; 46,5]) y Empty-16x16 77,8 → 100,0 % (+22,3 pp [18,3; 26,6]).
- KeyCorridorS3R2 con manual 38,2 → 38,8 % (+0,5 pp [−4,7; 5,7], NO INFERIOR); el resto, NO INFERIOR (casi todas al 100 % en las dos).
- **Criterio de M6, no cumple:** sin manual, 0/400 en las 7 tareas del nivel 2; el azar, entre 0/400 (UnlockPickup) y 38/400 (DoorKey-5x5, 9,5 %). En ninguna tarea del nivel 2 el límite inferior de Wilson sin manual supera el superior del azar. En el nivel 1, las cuatro tareas sí lo superan.

La puerta de MiniGrid no se cumple por el criterio propio de M6. Es lo que adelantaba la hipótesis contraria de M6-1b: sin manual, el organismo nunca coge la llave y el balbuceo no es elegible (sin metas), así que el contexto de los intentos no tiene nada que reabrir.

## 6. C4 · Crafter, D17 de conducta por paso (31–33): no cumple

La rama (`e815c86`), 100 000 pasos del entorno por semilla, sin herencia, manual estricto (`datos/evaluacion/p5_31.json`, `p5_32.json`, `p5_33.json`; 352, 338 y 349 episodios; 0 latidos cortados; `p5_31` idéntico episodio a episodio a `m6dev_m62c_31`). `resumen_evaluacion.py --d17-conducta p3b_31 p5_31 main_7e52808_32 p5_32 main_881a677_33 p5_33 --alcance paso` (`main_881a677_33` de Flash, `cf67421`), 1023 episodios pareados, 2000 réplicas estratificadas:

| Medida | Valor |
|---|---|
| Score (pareados) | 21,58 % (`main`) → 20,70 % (rama) |
| Δ (rama − `main`) | −0,88 pp, EE 0,57 |
| IC 95 % pareado | [−1,97; 0,24] pp |
| Regla | Δ ≥ −0,3 y límite inferior ≥ −1,5 |
| **Veredicto** | **NO CUMPLE** |

Logros con p de Holm < 0,05 (los demás, sin cambio citable): `collect_sapling` 70,8 → 63,8 % (−6,94 pp [−10,17; −3,52], Holm 0,001), `place_plant` 70,2 → 63,0 % (−7,14 [−10,36; −3,81], Holm 0,001), `make_wood_sword` 67,8 → 61,9 % (−5,96 [−9,19; −3,03], Holm 0,003) y `make_wood_pickaxe` 77,0 → 72,4 % (−4,59 [−7,43; −1,76], Holm 0,038). Constantes O22 con IC que excluye el 0 (informan): `core.amplitud_agotada` +1,00 % [0,18; 1,82], `core.uso_plazo` +0,005 %, `s2.signo_primera` −3,62 % [−5,77; −1,41], `s3.acierto_requisitos` −0,81 % [−1,48; −0,15].

**Diagnóstico de los cuatro logros que bajan (obligatorio).** Son logros del principio de la vida que dependen de explorar: plántulas en la hierba y madera para la mesa y las herramientas. En desarrollo (Crafter 31), la bajada llega con M6-2: M6-1b − 4c, Score −0,25 pp [−0,72; 0,06]; M6-2 − M6-1b, −0,78 [−1,84; 0,29], con los cuatro logros entre −2 y −3,5 pp; M6-2c − M6-2, +0,03 [−0,13; 0,23]. Por mecanismo: la curiosidad es una media del saber nuevo **por latido**, que en Crafter es muy bajo. Por eso cae a 0,29 entre los latidos 101 y 300 y a 0,06 después, mientras la vida media dura 278 latidos (`m6diag_m62_cur_crafter_31.json`). La exploración de S2 queda multiplicada por esa cifra la mayor parte de la vida, y el organismo deja de recorrer la hierba y el bosque que dan esos logros. A eso se suma lo que ya traía el 4c (plántulas −3,3 pp en su propia ampliación de D17). Pregunta abierta para el diseño: la escala de la curiosidad (saber por latido frente a una intensidad en [0, 1]) no es la de una tasa de enseñanza del mundo; con esta escala, «el mundo deja de enseñar» llega en unos 300 latidos en cualquier mundo.

## 7. Veredicto

**Resultado negativo.** No se cumplen la puerta de MiniGrid (criterio de M6: ningún éxito sin manual en el nivel 2, por debajo del azar) ni D17 de conducta en Crafter (Δ −0,88 pp [−1,97; 0,24]). Cumplen el barrido de hambre y la no inferioridad de todas las tareas de MiniGrid (con mejoras en FourRooms y Empty-16x16 sin manual, que ya daba el 4c). Sin segundo intento con estas semillas; no se fusiona. Se decide con el autor (`PUERTAS_CONDUCTA.md`, apartado 6.5).

Hipótesis contraria (escrita antes de validar, `560ea4b`): se cumplen sus dos ramas. En Crafter 31, los latidos de prueba no bajan con M6 (475 → 506 con M6-3) y las plántulas no se recuperan (bajan más). En el nivel 2 sin manual, el organismo nunca coge la llave, y M6-1b no lo desbloquea.

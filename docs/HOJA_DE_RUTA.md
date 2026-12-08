# Hoja de ruta de IdA

> Vigente desde el 3/12/2026. **Este documento manda sobre el orden de trabajo.** Si otro documento (PENDIENTES, VISION, DISENO_MINIGRID, PLAN_COMPONENTES) da otro orden, manda este. El *qué* y el *cómo* de cada decisión siguen en `DISENO_COMPONENTES.md`; las tareas abiertas, con su detalle, en `PENDIENTES.md`.
>
> Acordada por el autor con dos revisiones de arquitectura (3/12/2026). Se actualiza al cerrar cada paso. Revisión del 4/12/2026: para llegar antes a las capacidades, el almacén único se une a M6 (que es quien lo necesita) y Frustración pasa a ser el paso 3.

## Dónde estamos

- **Crafter:** cerrado y publicado. M7: 17,49 % ± 0,79 (10 semillas reservadas, 1000–1009), revisión independiente R1, etiqueta `crafter-publicacion-v1`, PR #39 a `danijar/crafter` (2/12/2026). Queda como banco de regresión.
- **Mejora posterior de Crafter (G3, presupuesto de amplitud por etapa):** +2,86 puntos en desarrollo (semilla 32, frente a `g2_32`) y +2,28 y +4,05 en validación (semillas 41 y 42, frente a `f1`). Score por semilla de la referencia actual: entre 19,43 % y 21,25 %. Solo desarrollo y validación: pendiente de una evaluación reservada nueva (paso 8).
- **MiniGrid (fase B):** G1, G2, G3, G3-c, G3-a y G3-b cerrados. **Cifras oficiales (validación, semillas 41 y 42, 400 episodios por tarea; paso 2):** con manual, Empty ×3, DoorKey ×3, Unlock, UnlockPickup y KeyCorridorS3R1 al 100 %, FourRooms al 50,0 % y KeyCorridorS3R2 al 6,0 %; sin manual, Empty-16x16 al 82,2 %, FourRooms al 21,2 % y 0 % en todo el nivel 2. Sin sobreajuste a la semilla 31 en ninguna tarea (`datos/evaluacion/minigrid/p2_sobreajuste.md`). Tras el paso 3: KeyCorridorS3R2 con manual al 42,2 % y FourRooms al 52,2 % (validación). Tras M6 (validación 47 y 48): primera capacidad sin manual en el nivel 2.
- **Referencia de D17 en Crafter:** `g3b_31` (`e7a3df6`), `g3b_32` (`62e0ab5`, 22,48 % `[20,76; 23,96]`, 329 ep, 0 cortados), `g3b_41` (`e7a3df6`) y `g3b_42` (`62e0ab5`, 21,97 % `[20,28; 23,42]`, 340 ep, 0 cortados). Para pasos nuevos de conducta tras la fase B se usan bloques nuevos (`PUERTAS_CONDUCTA.md` §7.1).
- **Paso 1 (3/12/2026):** `main` cumple D17 en desarrollo y validación. La semilla 41 sale idéntica en 351 de 351 episodios; la 31, en 346 de 350 (Score +0,02 puntos). Las 4 diferencias de la 31 las introduce **G3-b**: medidos hasta el paso 32 000, `01e6463` (antes de G3-a) y `78a2ad6` (G3-a, sin G3-b) salen idénticos a la referencia antigua en 113 de 113 episodios, y difieren de `main` en el episodio 103. El ajuste `0b68606` no cambia Crafter. La equivalencia, que cubre 3000 latidos, no podía verlo: G3-b cambia Crafter en vidas largas, de forma poco frecuente y sin efecto en la Score.

## Pasos

| # | Paso | Quién | Puerta | Estado |
|---|---|---|---|---|
| 0 | **Higiene y documentación:** esta hoja de ruta; `AGENTS.md` al día; PENDIENTES solo con lo abierto; D19 (conocimiento de partida) y D20 (auditoría de generalidad) en `DISENO_COMPONENTES.md`; los JSON de evaluación en el repositorio | Redacta el arquitecto principal, revisa el segundo, aprueba el autor, copia Flash | Equivalencia OK | En curso |
| 1 | **Medir el `main` actual en Crafter** con D17 (desarrollo y validación) | Flash | Cumple D17 | **Hecho** (3/12/2026): cumple; las diferencias de la semilla 31 vienen de G3-b |
| 2 | **Protocolo de MiniGrid** ([`PROTOCOLO_MINIGRID.md`](PROTOCOLO_MINIGRID.md)): semillas de desarrollo, validación y reservadas; una tarea reservada por nivel; umbral de sobreajuste fijado antes de medir; clasificación del manual de MiniGrid según D19; **G1–G3 medidos con las semillas de validación** | Diseña el arquitecto principal, revisa el segundo, mide Flash; aprueba el autor | Protocolo aprobado; G1–G3 en validación sin caída por encima del umbral, o diagnosticada | **Hecho** (4/12/2026): sin sobreajuste en ninguna tarea; las cifras oficiales pasan a ser las de validación |
| 3 | **Frustración con la dopamina** (B11 y B11b; Amsel, 1958): el plus de continuidad de la conducta en marcha se apaga cuando su progreso queda por debajo de lo esperado. **Progreso = bajada de la necesidad a la que sirve la conducta** (decisión 16), frente a un ritmo esperado que se aprende (dopamina tónica) en lugar de la constante actual. La novedad **no** cuenta como progreso (se reserva para la curiosidad de M6) | Opus | KeyCorridorS3R2: MEJORA en validación; NO INFERIOR en el resto (`resumen_minigrid.py pareada`); D17 en Crafter | **Hecho** (4/12/2026): S3R2 del 6,0 % al 42,2 % en validación (MEJORA, +36,2 pp [30,7; 41,5]); NO INFERIOR en el resto, con y sin manual; Crafter cumple D17 (+0,79 pp) |
| 4 | **Umbrales de necesidad relativos o aprendidos** (hoy el hambre es 0 el primer 30 % del episodio de MiniGrid y recordar la comida no es posible hasta el 54,5 %) | Opus | FourRooms: MEJORA en validación; NO INFERIOR en el resto; D17 en Crafter | **Resultado negativo** (4/12/2026): FourRooms +19,8 pp, pero Empty-16x16 sin manual INFERIOR tras la ampliación |
| 4b | Probar lo no probado y volver a lo visto | Opus | — | **Resultado negativo** (4/12/2026): grandes mejoras en MiniGrid; Crafter no cumple D17 y S3R2 no concluyente |
| 4c | Curiosidad sin tantear lo conocido (D19) | Opus | — | **Resultado negativo** (4/12/2026): MiniGrid cumple (FourRooms 52 → 82 % con manual y 20 → 57 % sin manual, en validación 51–52); Crafter no cumple D17 tras la ampliación (plántulas −3,3 pp). La rama se conserva y M6 se construye encima |
| 5 | **M6, motivación intrínseca** ([`DISENO_M6.md`](DISENO_M6.md)), sobre la exploración del 4c | Opus | En validación (semillas 43 y 44): éxito sin manual **por encima del azar** (`--m6`) y saber ganado por unidad de tiempo mayor que un explorador aleatorio | **Hecho por excepción del autor** (5/12/2026): M6 (juego con objetos y curiosidad) con la exploración del 4c. Sin manual, en validación (47–48): DoorKey 5x5/6x6/8x8 de 0 a 70/86/90 %, Unlock de 0 a 42 %, FourRooms de 17 a 58 %; con manual, FourRooms de 48 a 79 %. Coste aceptado: KeyCorridorS3R2 con manual −2,6 pp. Crafter cumple D17 (+0,23 pp). |
| 5b | **La frontera cede ante un plan** (extensión de A1: explotar si hay camino conocido, también en la exploración espacial) | Opus | KeyCorridorS3R2 con manual frente a la versión del paso 3, con 2000 pares: Δ ≥ −1,5 pp y límite superior del IC ≥ 0; sin perder lo de sin manual del nivel 2; D17 de conducta en Crafter | **Resultado negativo** (5/12/2026): la rama es idéntica a main en KeyCorridorS3R2 (1000 episodios de desarrollo: el plan de S3 ya gana siempre que hay camino conocido; la hipótesis contraria se cumplió) y Crafter no cumple D17 de conducta (Δ −0,60 pp [−1,66; 0,49]). Rama conducta/frontera-plan conservada sin fusionar. [`PASO5B.md`](PASO5B.md) |
| 6 | **G4:** LavaGap, DistShift, Dynamic-Obstacles y Memory, con el protocolo del paso 2. El diseño de las tareas de peligro puede adelantarse mientras otro paso mide | Opus | Protocolo del paso 2 | **G4a hecho (fusionado en `main` el 7/12/2026):** LavaGapS7, DistShift1 y DistShift2 al 100 % con manual; Dynamic-Obstacles-8x8 al 96,5 % con manual y 96,2 % sin manual (53–54); niveles 1–2 idénticos a `main`; Crafter D17 (`101–103`) Δ 0,00 pp [0,00; 0,00]. Pendiente G4b (`MemoryS7`) |
| 7 | **G5:** curva de ablación del manual (100 %, 50 %, 0 % y un hecho falso), medición con herencia y, a la vez, **la evaluación reservada de Crafter** (semillas 4000–4009, solo si la comprobación 5.1b del protocolo obliga a medirla; las 2000–2009 se gastaron en el cierre de la fase B) con todo lo acumulado. En G5, el adaptador generaliza los marcadores de las plantillas de misión (LockedRoom, M09; regla 4.3 del protocolo) | Flash mide; revisión ciega | Protocolo previo aprobado | Protocolo aprobado (6/12/2026): [`docs/PROTOCOLO_G5.md`](PROTOCOLO_G5.md). MemoryS7 y MemoryS13Random quedan fuera de G5 hasta el paso de memoria. Antes de medir: precondiciones del apartado 1.2, comprobaciones 4.2, 4.2b, 5.1 y 5.1b, y coste total. **G5 medido (bloques A y B, verificados por los dos arquitectos); cerrado ([`CIERRE_G5.md`](CIERRE_G5.md)). El bloque C pasa a la evaluación reservada del linaje (3100–3109, LavaCrossingS9N2), tras T y M.** |
| 8 | **G6 y laboratorio animal (fase A)** | — | — | — |

Tras el 5b: cierre de la fase: control de Crafter frente a ef9a235 (61–67), validación de MiniGrid (81–84), transferencia a las tareas de G4 (81–84, solo en agregado), chequeo T0 de Snake y sensibilidad al arquetipo; después, evaluación reservada de Crafter.

## Cierre de la fase (encargo del 5/12/2026, rama `medicion/cierre-fase`)

**Criterio, fijado antes de medir (5/12/2026).** Compara el `main` final (`f4e3318`, el `ida/` que se mide) con el inicio de la fase (`ef9a235`). Solo deciden B1 y B2; el resto informa.

- **B1 · Crafter, control de fase** (`PUERTAS_CONDUCTA.md`, apartado 4): `main` final y `ef9a235` (worktree), semillas 61 a 67, 100 000 pasos del entorno, opciones de siempre (`--vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`), sin parada temprana. `resumen_evaluacion.py --d17-conducta --alcance fase`. **Cumple** si Δ (main − ef9a235) ≥ −0,3 pp **y** el límite inferior del IC 95 % pareado (bootstrap estratificado por semilla) ≥ −1,0 pp. Logros con McNemar y Holm: informan; se vigilan `place_plant` y `collect_sapling` (PENDIENTES). Un logro que baje con p de Holm < 0,05 lleva diagnóstico en el informe, sin bloquear.
- **B2 · MiniGrid, validación de fin de fase:** `main` final frente a `ef9a235`, semillas 81 a 84, niveles 1 y 2, con manual, sin manual y azar, plazo lógico 40. Fase 1: 200 episodios por semilla (800 pares por tarea). Fase 2, solo para las tareas NO CONCLUYENTE: los pares de `resumen_minigrid.py muestra` (`PUERTAS_CONDUCTA.md`, apartado 3; 96 % de potencia para el margen de 5 pp), repartidos por igual entre las cuatro semillas (múltiplo de 100 por semilla) y con el tope de 2000 pares; la tabla de muestra se sube antes de medir la fase 2. **Cumple** si ninguna tarea sale INFERIOR (veredictos de `resumen_minigrid.py pareada`: MEJORA, NO INFERIOR, INFERIOR, NO CONCLUYENTE). Se informan las MEJORA.
- **B3 · KeyCorridorS3R2 con manual (vigilancia, no decide):** `main` final frente al paso 3 (`7e52808`, worktree), semillas 81 y 82, 1000 episodios cada una (2000 pares). Para `main` se reutilizan los episodios de B2 si `comparar_episodios.py` confirma firmas idénticas. Δ, IC 95 % (Newcombe) y McNemar.
- **B4 · Transferencia a tareas no vistas (solo informa, solo cifras agregadas):** LavaGapS7, DistShift1, DistShift2, Dynamic-Obstacles-8x8 y MemoryS7, con `main` final, `ef9a235` y azar, semillas 81 a 84, 200 episodios, con y sin manual. Antes de medir se escribe qué misiones casan con una plantilla del manual; Memory se informa como «misión no reconocida» si no casa. Sin plantillas nuevas ni cambios en el manual.
- **B5 · Sensibilidad al arquetipo (solo informa):** `herramientas/sensibilidad_arquetipo.py` en Crafter (semilla 31, 20 000 pasos) y en MiniGrid FourRooms (semillas 31 y 32, 20 episodios), con `main` final y con `ef9a235`. Se dice si baja mucho de una versión a otra.
- **B6 · Snake, T0:** si el adaptador admite un modo sin interfaz, 10 episodios; errores, longitud media y causa de fin.

Si B1 y B2 cumplen: «Siguiente: evaluación reservada de Crafter (2000–2009); encargo propio tras la revisión». Si alguna no cumple: «Cierre no superado: <cuál>; lo decide el autor». Mediciones en paralelo solo con plazo lógico y 0 latidos cortados; pytest nunca en paralelo con mediciones.

**Resultados (5–6/12/2026; detalle en [`CIERRE_FASE.md`](CIERRE_FASE.md)).** 0 latidos cortados en todas las mediciones.

- **B1 · Crafter, control de fase:** NO CUMPLE. Δ (main − ef9a235) −0,79 pp, IC 95 % [−1,45; −0,15] (2388 pares, 61–67). Bajan con p de Holm < 0,05 collect_wood, place_table, make_wood_pickaxe y make_wood_sword; place_plant y collect_sapling, sin cambio significativo.
- **B2 · MiniGrid, niveles 1 y 2:** CUMPLE. Ninguna tarea INFERIOR; sin fase 2 (ninguna NO CONCLUYENTE); MEJORA en 9: FourRooms y KeyCorridorS3R2 con manual; Empty-16x16, FourRooms, DoorKey 5x5/6x6/8x8 y Unlock sin manual.
- **B3 · KeyCorridorS3R2 con manual, main frente a 7e52808:** 39,1 % frente a 41,5 % (2000 pares), Δ −2,4 pp [−5,1; 0,2], McNemar p 0,072. Informa.
- **B4 · Transferencia:** en LavaGapS7, DistShift1 y DistShift2, 0–5,1 % en las dos versiones (azar 2,5–2,8 %), muerte en la lava; Dynamic-Obstacles-8x8, main 23,5 % con manual y 28,9 % sin manual (ef9a235 21,2 % y 4,8 %; azar 0 %); MemoryS7, 0 % y misión no reconocida.
- **B5 · Sensibilidad al arquetipo:** no baja. Crafter 31: 1,8–4,4 % de latidos con otra acción en ef9a235 y 2,0–4,2 % en main; FourRooms 31–32: sube (0–2,2 % → 0–5,5 %); el Reactivo no cambia ninguna decisión en FourRooms.
- **B6 · Snake:** funciona sin interfaz; 10 vidas, 0 errores, longitud media 6,8. T0 sigue abierto (modo con reloj lógico).

**Cierre no superado: B1 (Crafter, control de fase frente a ef9a235); lo decide el autor.**

Decisión del autor (6/12/2026): segunda excepción de la fase B. Se acepta el coste de Crafter del control de fase (Δ −0,79 pp [−1,45; −0,15], tramo de la exploración del 4c, sin mecanismo encontrado en desarrollo) con la revisión de puertas del apartado 7 de PUERTAS_CONDUCTA.md. Fase B cerrada. Siguiente: evaluación reservada de Crafter (2000–2009) y G4.

**Anotaciones del 6/12/2026 (encargo nocturno, rama `diag/atribucion-fase`), escritas antes de medir.**

- **(a) Atribución de B1 en tres tramos:** frustración (`ef9a235` → `7e52808`), exploración del 4c (`7e52808` → `b209a47`, último commit de `conducta/explorar-c`) y M6 (`b209a47` → `main`). Un tramo recibe la reparación solo si la parte 1 (Δ por tramo; el más negativo, o cualquiera con Δ ≤ −0,4 pp) y la parte 2 (mecanismo: primera madera, mesa y pico, y conducta ganadora en los latidos 1–100) señalan al mismo tramo. Si no coinciden, no se repara y lo decide el autor. Sin veredicto: estas semillas no vuelven a decidir. El veredicto de la reparación se tomará en Crafter 71–77.
- **(b)** Desde el 6/12/2026, LavaGapS7, DistShift1 y DistShift2 son tareas de desarrollo de G4 y dejan de contar como transferencia. La transferencia de G4 se juzga en LavaCrossingS9N1 (reservada) y en tareas no vistas.

## Reparación del 4c (encargo del 6/12/2026, rama `conducta/reparacion-4c`)

Autorizada por el autor (6/12/2026) tras la atribución del cierre (`docs/DIAG_ATRIBUCION.md`, rama `diag/atribucion-fase`): el coste de B1 está en el tramo de la exploración del 4c (`7e52808` → `b209a47`), con la misma firma que en la puerta del propio 4c (plántulas y plantas). Escrito antes de medir.

- **Reparación del 4c. Puerta tras el diagnóstico:** se sigue solo si el mecanismo es claro, es decir: (1) la diferencia entre 7e52808 y b209a47 va en el mismo sentido en las semillas 31, 32 y 33; (2) está en una cantidad que lleva a las plántulas o las plantas (intentos de recoger sobre hierba, o conducta ganadora en el Tribunal cuando hay algo útil al alcance); (3) admite una corrección general que no apaga la frontera. Veredicto en Crafter 71–77 con la regla de B1 (Δ frente a ef9a235 ≥ −0,3 pp y límite inferior ≥ −1,0 pp) y en MiniGrid 53–54 (ninguna tarea INFERIOR frente a main, niveles 1 y 2, con y sin manual). Un solo intento en validación.
- El control de la próxima fase en Crafter usará las semillas 91–97, y las puertas de Crafter por paso, semillas sin usar en el desarrollo.

**Resultado (6/12/2026; detalle en [`PASO_R4C.md`](PASO_R4C.md)).** Reparación del 4c: diagnóstico sin mecanismo claro (punto 1: los intentos de recoger sobre hierba bajan en 31, 32 y 33, pero los retoños recogidos y `collect_sapling` suben en la 31; punto 2: la conducta que gana a coger hierba no cambia de forma consistente, la frontera y la prueba ocupan el sitio del vecino más nuevo; punto 3: sin una conducta concreta, no hay corrección general que proponer); lo decide el autor (propuesta del revisor: segunda excepción con la revisión de puertas, y pasar a G4). La medición de `ef9a235` en 71–77 se canceló; 71–77 siguen sin usar para decidir.

## G4a · Peligro en el espacio (encargo del 6/12/2026, rama `mundo/g4a-peligro`)

**Criterio, fijado antes de medir en validación (6/12/2026).** Compara `mundo/g4a-peligro` (`3abd9a2`) frente a `main` (`62e0ab5`, worktree). Mecanismos (0 Componentes nuevos, 0 piezas propias de mundo nuevas, 1 parámetro booleano de cuerpo `observar_al_girar`): (1) valoración preatentiva de lugares ocupados por una clase peligrosa (`Valoracion._lugares`); (2) mapa cognitivo aversivo (`ir_por_el_mapa`, `ir_a_la_frontera`, `vecinos_de_lugar`); (3) control sensoriomotor de lazo cerrado al girar hacia casillas no vistas (`por_ver`) o al detectar dinamismo espontáneo (`MapaCuadricula.dinamico`), activado con `observar_al_girar=True` en `MundoMiniGrid`.

- **MiniGrid, validación (par nuevo 53 y 54, 200 episodios por semilla = 400 pares por tarea, plazo lógico 40):**
  - **Nivel 3 (peligro):** `LavaGapS7`, `DistShift1`, `DistShift2` y `Dynamic-Obstacles-8x8`, con manual, sin manual y azar. **Cumple** si hay MEJORA (`resumen_minigrid.py pareada`, McNemar p < 0,05) en `LavaGapS7`, `DistShift1` y `DistShift2` con manual y en `Dynamic-Obstacles-8x8` con y sin manual, y ninguna tarea INFERIOR.
  - **Niveles 1 y 2 (regresión):** las 11 tareas de desarrollo, con y sin manual. **Cumple** si ninguna tarea sale INFERIOR (`resumen_minigrid.py pareada`; si alguna sale NO CONCLUYENTE, ampliación según `PUERTAS_CONDUCTA.md`).
- **Crafter, D17 de conducta (bloque nuevo 101–103, `PUERTAS_CONDUCTA.md` §7.1–7.2):** 100 000 pasos del entorno por semilla, opciones de B1 (`--vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`), 0 latidos cortados. `resumen_evaluacion.py --d17-conducta --alcance paso` (Δ ≥ −0,3 pp y límite inferior IC 95 % pareado ≥ −1,5 pp) más media de diferencias por semilla con IC *t* (§7.2). Equivalencia previa en `3abd9a2`: `EQUIVALENCIA: OK` (Crafter, mínimo, archivos y ajedrez idénticos).

**Resultado (6/12/2026; detalle en [`PASO_G4A.md`](PASO_G4A.md), código `610c053`):** **CUMPLE.** Primer intento (`3abd9a2`, con `por_ver` en `observar_al_girar`) dio `INFERIOR` en `DoorKey-6x6` sin manual (−7,5 pp); corregido restringiendo `observar_al_girar` a `mapa.dinamico` (`610c053`). En validación MiniGrid (`53–54`, 400 pares/tarea, 0 latidos cortados): nivel 3 `MEJORA` en las 5 combinaciones objetivo (`LavaGapS7`, `DistShift1`, `DistShift2` al **100,0 %** con manual; `Dynamic-Obstacles-8x8` al **96,5 %** con manual y **96,2 %** sin manual; azar 0–1,5 %); niveles 1 y 2 idénticos a `main` (`b = 0, c = 0`, 22/22 `NO INFERIOR`). En Crafter (`101–103`, 1033 pares, 0 latidos cortados): Δ **0,00 pp** `[0,00; 0,00]` (por semilla: +0,00 pp, IC *t* `[0,00; 0,00]`), **CUMPLE**. Siguiente bloque sin usar en Crafter: `104–106`.

## Linaje (encargo del 7/12/2026, rama `conducta/linaje`)

Diagnóstico de partida: [`DIAG_HERENCIA_MINIGRID.md`](DIAG_HERENCIA_MINIGRID.md) (`60c803d`). Tres partes, un commit cada una, en este orden: **L3** (la meta se aprende), **L1** (el daño se atribuye por contigüidad) y **L2** (herencia de lo no demostrado). Diseño y tablas: `docs/PASO_LINAJE.md`. Como mucho dos iteraciones por parte, juzgadas en desarrollo.

**Criterio, fijado antes de medir (7/12/2026).**

- **Puerta funcional (desarrollo, semilla 31, versión final).** Linajes de G = 20 con `evaluar_minigrid.py --herencia --generaciones 20 --semilla 31 --plazo-logico 40`:
  - FourRooms y DoorKey-8x8 sin manual: `meta NUTRITIVO` en el legado final.
  - LavaGapS7 sin manual: `lava PELIGROSO` en el legado final, y menos muertes por lava en las generaciones 11–20 que en las 1–10.
  - LavaGapS7 con P02 invertido (`--manual-ablacion falso`): `lava PELIGROSO` en el legado final pese al manual (el hecho falso, refutado en el linaje).
  - Se informa, por linaje y por generación, de los éxitos y las muertes por lava. Se mide tras cada parte (informa) y decide la versión final. 0 latidos cortados.
- **Crafter, D17 de conducta por parte (`PUERTAS_CONDUCTA.md` §7.1–7.2),** cada parte frente a la anterior: 100 000 pasos del entorno por semilla, opciones de B1 (`--vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`), 0 latidos cortados; `resumen_evaluacion.py --d17-conducta --alcance paso`. **Cumple** si Δ ≥ −0,3 pp **y** el límite inferior del IC 95 % pareado ≥ −1,5 pp; se informa además la media de las diferencias por semilla con su IC *t*.
  - **L3** frente a `main` (`87fa485`): bloque **107–109**.
  - **L3 + L1** frente a L3: bloque **110–112**.
  - **L2:** si las firmas de Crafter sin herencia de L3 + L1 + L2 son idénticas a las de L3 + L1 en las semillas de desarrollo 31–33 (D17 es sin herencia), no se mide; si no, bloque **113–115** frente a L3 + L1.
  - Una parte que no cumpla se para, no se fusiona con las demás y se dice (§7.3).
- **MiniGrid, validación (versión final frente a `main`):** semillas **57–58**, 200 episodios por semilla, niveles 1–3, con y sin manual, `--plazo-logico 40`; fases 1 y 2 de `PUERTAS_CONDUCTA.md` §3 con `resumen_minigrid.py pareada`. **Cumple** si ninguna tarea sale INFERIOR. Dos intentos como máximo (§3.3 de `PROTOCOLO_MINIGRID.md`).
- **Equivalencia:** cambiará (al menos «31h legado»; Crafter si L3 o L1 lo cambian). No se regenera la referencia: se informa de qué cambia y por qué. El rebase, tras la fusión y con autorización del autor.

**Bloques de semillas de este paso.** Crafter: 31–33 (desarrollo), 107–109 (L3), 110–112 (L1) y 113–115 (L2, solo si hace falta). MiniGrid: 31–32 (desarrollo) y 57–58 (validación final). Ninguna otra de validación ni reservada.

**Reservada nueva para el futuro bloque C (herencia sin manual sobre lava): `MiniGrid-LavaCrossingS9N2-v0`; nunca se ha ejecutado.** Añadida a `TAREAS_RESERVADAS` (`herramientas/evaluar_minigrid.py`) y a la tabla del apartado 4 de `PROTOCOLO_MINIGRID.md`. No se ejecuta en este paso.

**Higiene.** Los JSON se escriben fuera del repositorio (carpeta temporal) durante la medición y se copian después, para que las cabeceras digan `arbol_limpio: true`.

**Resultado (7/12/2026; todas las mediciones con 0 latidos cortados; pendiente de revisión y de la autorización de la fusión).**

- **Puerta funcional:** CUMPLE con la versión final (`c3dd894`).
  - FourRooms y DoorKey-8x8 sin manual: `meta NUTRITIVO` en el legado.
  - LavaGapS7 sin manual: `lava PELIGROSO` en el legado, con 1 muerte por lava en las generaciones 1–10 y 0 en las 11–20.
  - LavaGapS7 con P02 invertido: `lava PELIGROSO` demostrada en el legado, aunque el linaje sigue muriendo en las 20 generaciones (`PASO_LINAJE.md` §3).
- **Crafter:**
  - L3 frente a `main` (107–109): CUMPLE, con Δ 0,00 pp e IC [0,00, 0,00].
  - L3 + L1 frente a L3 (110–112): CUMPLE, con Δ 0,00 pp e IC [0,00, 0,00].
  - L2: sin medir, porque sus firmas son idénticas a las de L3 + L1 en 31–33.
- **MiniGrid (57–58):** ninguna tarea INFERIOR. Las 30 comparaciones (15 tareas, con y sin manual) dan b = c = 0.
- **Equivalencia:**
  - Cambian 31h y 31h legado.
  - 31, 32 y la invariancia siguen iguales.

## Testimonio y meta (encargo del 7/12/2026, rama `conducta/testimonio-meta`)

Dos pasos de conducta por partes: **T** (la experiencia corrige el testimonio) y **M** (la meta sin plan abre la exploración de los medios). Diseño, diagnósticos y tablas: `docs/PASO_TESTIMONIO_META.md`. Puertas copiadas literalmente del encargo, antes de medir:

**Puerta de T (punto 3):**
- Funcional, linajes G = 20 en las semillas 31 y 32: LavaGapS7 con P02 invertido, menos muertes por lava en las generaciones 11–20 que en las 1–10 en los dos linajes, y lava PELIGROSO en el legado. Los otros tres linajes de la puerta del linaje (FourRooms y DoorKey-8x8 sin manual, LavaGapS7 sin manual), en 31 y 32, deben seguir cumpliendo.
- MiniGrid sin herencia, niveles 1–3, semillas 31 y 32, 50 episodios, con y sin manual: firmas idénticas a main (comparar_episodios.py). Si alguna difiere, explica por qué antes de seguir.
- Crafter sin herencia, 31–33: si las firmas son idénticas a main, no se mide D17; si no, D17 de conducta en 113–115 (Δ ≥ −0,3 pp y límite inferior ≥ −1,5 pp).
Si T no cumple, PARA: no empieces M.

**Validación de M (punto 6; semillas 59 y 60, 200 episodios por semilla, M frente a T):**
 (a) manual al 50 % en DoorKey-5x5, 6x6, 8x8 y Unlock: MEJORA en al menos tres de las cuatro;
 (b) manual completo y sin manual, niveles 1–3 (15 tareas): ninguna INFERIOR, KeyCorridorS3R2 con manual incluida (fases 1 y 2 de PUERTAS_CONDUCTA.md).
 Un solo intento en validación.

**Crafter de M (punto 7):** D17 de conducta en 116–118, M frente a T (Δ ≥ −0,3 pp y límite inferior ≥ −1,5 pp; media por semilla con IC t, descriptiva).
 Si T cumple y M no, T se puede fusionar sola: dilo en el informe.

**Bloques de semillas de este paso.** MiniGrid: 31–32 (desarrollo) y 59–60 (validación de M). Crafter: 31–33, 113–115 (solo si la puerta de T lo pide) y 116–118.

**Resultado (7/12/2026; detalle en [`PASO_TESTIMONIO_META.md`](PASO_TESTIMONIO_META.md)):**
- **T (`889235f`): hecho y fusionado (7/12/2026):** con P02 invertido, muertes por lava en las generaciones 1–10 / 11–20 de 1 / 0 (`main`: 10 / 10) en las semillas 31 y 32. MiniGrid sin herencia, 60/60 idénticos a `main`. Crafter 31–33 idéntico a `main`: sin D17 (113–115 sin usar).
- **M (`df8f9fa`): resultado negativo (7/12/2026):** KeyCorridorS3R2 con manual INFERIOR frente a T (−5,8 pp [−11,4; −0,1], McNemar p = 0,058); (a) MEJORA en las 4 tareas con el manual al 50 % (+31 a +89 pp); D17 de conducta en Crafter CUMPLE (Δ −0,16 pp [−0,40; 0,05]). Rama `conducta/testimonio-meta` conservada; sigue en M2.

## Linaje L2b · que la herencia no fije supersticiones (encargo del 8/12/2026, rama `conducta/linaje-l2b`)

Origen: en la evaluación reservada del linaje ([`LINAJE_RESULTADOS.md`](LINAJE_RESULTADOS.md)), con herencia DoorKey-8x8 y Unlock dan 0 éxitos de 190 frente a 173 y 86 del control. Diagnóstico de código, ablación y, solo si procede, el cambio. Detalle: [`PASO_L2B.md`](PASO_L2B.md). Estadístico de linaje (el de [`PROTOCOLO_LINAJE.md`](PROTOCOLO_LINAJE.md)): por linaje, en las generaciones 2–20, emparejado generación a generación con su control: E = éxitos con herencia − éxitos del control; L = muertes por lava del control − muertes por lava con herencia. Criterios copiados literalmente del encargo, antes de medir:

**Regla del punto 3 (fijada antes de medir la ablación del punto 2):**
 - Si en DoorKey-8x8 y Unlock la mediana de E es ≥ 0 con L2 apagado, la caída viene de heredar hipótesis: sigue al punto 4.
 - Si en alguna de las dos la mediana de E es < 0, parte de la caída es la meta sin los medios y L2b no puede resolverla sola: PARA tras escribir el diagnóstico y la ablación en docs/PASO_L2B.md.

**Puerta del punto 5 (desarrollo, linajes 201–210, G = 20, fijada antes de medir):**
 (a) DoorKey-8x8 y Unlock sin manual, L2b con herencia frente al control: mediana de E ≥ 0, y Wilcoxon unilateral de E < 0 (scipy.stats.wilcoxon, zero_method="wilcox", alternative="less") con p ≥ 0,05, en las dos.
 (b) La lava no pierde nada: LavaGapS7 y DistShift1 sin manual, y LavaGapS7 con P02 invertido. Mide también main con herencia en esos mismos linajes; con L2b, las sumas de E y de L no pueden ser menores que las de main.
 (c) FourRooms sin manual: solo se informa E.

**Bloques de semillas de este paso.** MiniGrid: 31–32 (desarrollo), linajes de desarrollo 201–210, y 61–62 solo si el punto 6 lo pide. Crafter: 31–33, y 119–121 solo si el punto 6 lo pide.

**Resultado (8/12/2026; detalle en [PASO_L2B.md](PASO_L2B.md)): detenido por la regla del punto 3.** Ablación sin L2 (efeafe3) frente al control de main, linajes 201–210: mediana de E −17 en DoorKey-8x8 y −8 en Unlock (0 éxitos en g2–20 frente a 169 y 85). Con L2 (main), E es idéntica linaje a linaje. Diagnóstico: los requisitos heredados ponen a 0 la incertidumbre de COGER llave y el balbuceo de curiosidad deja de probarla (0 de 190 vidas cogen la llave, frente a 190 y 186 en el control). Quitarlos del legado en la semilla 31 lo recupera en DoorKey (14/19 éxitos). L2b no se implementa; queda la propuesta para la revisión.

## Linaje L2c · lo heredado guía, pero se vive (encargo del 8/12/2026, rama `conducta/linaje-l2c`)

Dos partes con su commit y su puerta: A (un requisito heredado no vivido no anula la curiosidad) y B (USAR sin efecto no es éxito). Detalle: [`PASO_L2C.md`](PASO_L2C.md). Estadístico de linaje: el de L2b (arriba). Puertas copiadas literalmente del encargo, antes de medir:

**Puerta de A (punto 2):**
 2. Puerta de A (desarrollo, linajes 201–210, G = 20; fijada antes de medir):
 (a) DoorKey-8x8 y Unlock sin manual, A con herencia frente al control: mediana de E ≥ 0, y scipy.stats.wilcoxon(E, zero_method="wilcox", alternative="less") con p ≥ 0,05, en las dos.  y además, en cada una de las dos tareas, la suma de E en los 10 linajes ≥ −10 (unos −5 pp sobre las 190 vidas emparejadas).
 (b) La lava no pierde nada: LavaGapS7 y DistShift1 sin manual, y LavaGapS7 con P02 invertido; las sumas de E y de L con A no pueden ser menores que con main en esos mismos linajes.
 (c) FourRooms sin manual: solo se informa E.
 (d) Firmas sin herencia (MiniGrid 31–32, 50 episodios, niveles 1–3, con y sin manual; Crafter 31–33): deben ser idénticas a main, porque A solo actúa sobre lo heredado. Si alguna difiere, explícalo.
 Si A no cumple, PARA: no hagas B.

**Puerta de B (punto 4):**
 4. Puerta de B:
 (a) Repite 2(a) y 2(b) con B: deben seguir cumpliéndose.
 (b) Firmas sin herencia, B frente a A, como en 2(d). Las tareas de MiniGrid que cambien: validación pareada en 61–62, 200 episodios por semilla, ninguna INFERIOR (fases 1 y 2 de PUERTAS_CONDUCTA.md). Si Crafter cambia, D17 de conducta en 119–121 (Δ ≥ −0,3 pp y límite inferior ≥ −1,5 pp). Lo que no cambie no se mide.
 Si B no cumple, A se puede fusionar sola: dilo.

**Bloques de semillas de este paso.** MiniGrid: 31–32 (desarrollo), linajes de desarrollo 201–210, y 61–62 solo si el punto 4 lo pide. Crafter: 31–33, y 119–121 solo si el punto 4 lo pide.

**Resultado (8/12/2026; detalle en [PASO_L2C.md](PASO_L2C.md)): A no cumple 2(a); B no se hace.** Con A (`2cbd8e2`), linajes 201–210: DoorKey-8x8 E suma −17, mediana −2, p = 0,016; Unlock E suma −39, mediana −3, p = 0,00098 (sin A, en L2b: −169 y −85). 2(b) cumple (lava igual que `main`), 2(c) FourRooms E +6, 2(d) firmas idénticas a `main`. Queda B16 en [`PENDIENTES.md`](PENDIENTES.md).

## En paralelo (baratos, sin bloquear)

- ~~**Referencia completa de D17:** medir `g3b_32` y `g3b_42` con `main`~~ (hecho el 6/12/2026 en `medicion/ref-d17`, commit `62e0ab5`: `g3b_32` 22,48 % y `g3b_42` 21,97 %, 0 latidos cortados).
- **Sensibilidad al arquetipo:** constante tipo O22, solo de observación: con la misma semilla, qué fracción de decisiones cambia entre arquetipos. Se vigila que no caiga hacia 0 de una versión a otra.
- **T0 · Chequeo de Snake:** **hecho** (6/12/2026): modo simulado con reloj lógico (`--opcion simulado=1`, sin Playwright ni red, `tiempo_real=False`) incorporado a `herramientas/invariancia.py` y `herramientas/equivalencia.py`. Quedan T1 (revisión en tiempo real) y T2 (MiniGrid en tiempo real), según PENDIENTES.
- **JSON de MiniGrid del otro PC:** subir desde `F:\code\IdA` los de G1, G2 y B14.

## Horizonte (sin fecha)

BabyAI (lenguaje), formas de pensar (arbitraje entre sistemas por fiabilidad de sus predicciones, idea f de VISION), fase L · Linaje, gemelo digital de una habitación y robot. Las ideas del diseño original (VISION, sección 8) se consultan al diagnosticar y diseñar; no son pasos.

## Reglas de trabajo

- **Cada paso, una rama;** a `main` solo con su puerta cumplida y la autorización del autor.
- **Reparto:** Flash ejecuta y mide, y copia documentos aprobados; no redacta diseño ni interpreta resultados. Opus diseña dentro de lo fijado e implementa. El arquitecto principal redacta los documentos de diseño y los encargos y revisa los informes; un segundo arquitecto hace la revisión doble. El autor aprueba.
- **Validaciones de verdad:** semillas que no se han mirado, revisiones ciegas y la comprobación del autor. La coincidencia entre agentes de la misma familia da confianza en el razonamiento, pero no es una validación independiente.
- **Puertas de los pasos de conducta:** [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) (aprobado el 4/12/2026). Control de la fase actual frente a `ef9a235`, con las semillas 61–67 de Crafter y 81–84 de MiniGrid, tras M6.
- **Atribuir con datos:** cuando una diferencia admite dos explicaciones, se mide la que las separa antes de escribirla como causa.
- **Política de datos (6/12/2026):** episodios en .json.gz; resúmenes sin comprimir.

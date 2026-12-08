# Cierre de la fase (MiniGrid, fase B)

Rama `medicion/cierre-fase`, desde `main` (f4e3318), 5/12/2026. Encargo del autor del 5/12/2026: comparar el `main` final con el inicio de la fase (`ef9a235`) en Crafter y en MiniGrid, medir la transferencia a tareas no vistas, comprobar Snake y empezar a vigilar la identidad (sensibilidad al arquetipo). Solo medición y herramientas: `ida/` no cambia. El criterio está en `HOJA_DE_RUTA.md`, sección «Cierre de la fase», fijado antes de medir (b46046b).

## B4 · Misiones de las tareas no vistas frente a las plantillas del manual (escrito antes de medir)

Comprobado leyendo el código de `minigrid` 3.3.0 (`minigrid/envs/*.py`, la misión que fija `_gen_grid`) y los hechos de tipo «mision» de `ida/mundos/minigrid/minigrid_manual.json`. El adaptador y el manual de MiniGrid son idénticos en `ef9a235` y `f4e3318` (`git diff --stat ef9a235 f4e3318 -- ida/mundos/minigrid/` vacío). La plantilla debe casar entera (`adaptador.plantillas`, `^…$`).

| Tarea | Misión | Plantilla |
|---|---|---|
| MiniGrid-LavaGapS7-v0 | «avoid the lava and get to the green goal square» (obstáculo `Lava` por defecto, `lavagap.py`) | M08 |
| MiniGrid-DistShift1-v0 | «get to the green goal square» (`distshift.py`) | M01 |
| MiniGrid-DistShift2-v0 | «get to the green goal square» | M01 |
| MiniGrid-Dynamic-Obstacles-8x8-v0 | «get to the green goal square» (`dynamicobstacles.py`) | M01 |
| MiniGrid-MemoryS7-v0 | «go to the matching object at the end of the hallway» (`memory.py`) | Ninguna: **misión no reconocida** |

Con manual, MemoryS7 corre sin meta del episodio y cuenta como fallo (`adaptador.py`, docstring: «ninguna plantilla queda en el diagnóstico (`mision_reconocida`) y el episodio cuenta como fallo»). Sin plantillas nuevas ni cambios en el manual.

## Resumen

| Medida | Decide | Resultado |
|---|---|---|
| B1 · Crafter, control de fase (61–67) | Sí | **NO CUMPLE**: Δ −0,79 pp, IC 95 % [−1,45; −0,15] |
| B2 · MiniGrid, niveles 1 y 2 (81–84) | Sí | **CUMPLE**: ninguna tarea INFERIOR; 9 MEJORA |
| B3 · KeyCorridorS3R2 con manual, main frente a 7e52808 | No | Δ −2,4 pp [−5,1; 0,2], McNemar p 0,072 |
| B4 · Transferencia a cinco tareas no vistas | No | ver tabla |
| B5 · Sensibilidad al arquetipo | No | No baja de ef9a235 a main (Crafter, parecida; FourRooms, sube) |
| B6 · Snake, T0 | No | Funciona sin interfaz: 10 vidas, 0 errores, longitud media 6,8 |

**Veredicto del cierre: no superado por B1** (Crafter, control de fase). B2 cumple. Lo decide el autor.

## B1 · Crafter, control de fase

`main` final (`f4e3318`) frente a `ef9a235` (worktree), semillas 61 a 67, 100 000 pasos del entorno cada una, `evaluar_crafter.py --pasos 100000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`, 5/12/2026. Latidos cortados: 0 en los 14 ficheros. Datos: `datos/evaluacion/cierre_b1_{main,ef9a}_{61..67}.json`. Comando del veredicto: `resumen_evaluacion.py --d17-conducta <ef9a_61> <main_61> … <ef9a_67> <main_67> --alcance fase`.

| Semilla | Score ef9a235 (%) | Score main (%) |
|---|---|---|
| 61 | 20,22 | 20,28 |
| 62 | 22,26 | 21,32 |
| 63 | 21,28 | 21,76 |
| 64 | 21,21 | 19,60 |
| 65 | 22,59 | 20,11 |
| 66 | 21,26 | 21,22 |
| 67 | 22,20 | 20,92 |

| Medida (2388 episodios pareados, bootstrap estratificado de 2000 réplicas) | Valor |
|---|---|
| Score en los pares | 20,86 % (main) frente a 21,65 % (ef9a235) |
| Δ (main − ef9a235) | −0,79 pp |
| IC 95 % pareado | [−1,45; −0,15] pp |
| Regla | Δ ≥ −0,3 pp y límite inferior ≥ −1,0 pp |
| **Veredicto** | **NO CUMPLE** (fallan las dos condiciones) |

La ampliación de D17 con 41 y 42 no se aplica: es de los pasos de limpieza y pide Δ ≥ 0.

**Logros (informan; McNemar exacto con Holm entre 22).** Bajan con p de Holm < 0,05: `collect_wood` (92,5 → 90,4 %, p Holm 0,027), `place_table` (84,8 → 81,1 %, 0,0004), `make_wood_pickaxe` (76,7 → 72,9 %, 0,0019) y `make_wood_sword` (65,9 → 61,6 %, 0,0020). Ninguno sube con significación. Vigilados: `place_plant` 67,9 → 66,4 % (−1,51 pp, IC [−3,56; 0,50], p Holm 1,0) y `collect_sapling` 68,9 → 67,2 % (−1,72 pp, IC [−3,81; 0,29], p Holm 1,0): sin cambio significativo. Tabla completa: `resumen_evaluacion.py` (salida en `datos/evaluacion/cierre/b1_d17_fase.md`, no versionada; se regenera con el comando de arriba).

**Diagnóstico de los cuatro logros que bajan (descriptivo; la causa no está verificada).** Los cuatro son la cadena de la madera del principio del episodio (madera → mesa → pico y espada de madera). Los episodios duran lo mismo: 288,9 pasos de media en `main` frente a 290,7 (mediana 236 frente a 240; 2423 y 2408 episodios). Cambia la causa de muerte: zombi 70,5 % frente a 67,0 %, sed 11,1 % frente a 14,8 %, hambre 9,7 % frente a 10,3 %, flecha 8,0 % frente a 7,1 %. Constantes O22 con IC que excluye el 0: `s1.muerte_necesidad` −3,94 pp [−6,53; −1,38], `s1.dano_100` +1,17 [0,29; 1,99], `core.amplitud_agotada` +1,14 pp [0,59; 1,69], `s3.demostradas` −0,06. Es compatible con que `main` muera más en combate y menos por necesidad con la misma duración, y con que dedique menos latidos tempranos a la madera; separar las dos explicaciones pide una medición propia (no hecha).

## B2 · MiniGrid, niveles 1 y 2

`main` final frente a `ef9a235`, semillas 81 a 84, 200 episodios por semilla (800 pares por tarea), con manual, sin manual y azar, `evaluar_minigrid.py --nivel {1,2} --episodios 200 --semilla S --plazo-logico 40 [--sin-manual | --azar]`, 5/12/2026. Latidos cortados: 0 en los 48 ficheros. Datos y tablas: `datos/evaluacion/minigrid/cierre/b2_*` (`b2_muestra_fase2.md`, `b2_pareada.md`).

**Fase 2:** `resumen_minigrid.py muestra` no da ninguna tarea NO CONCLUYENTE (tabla subida en 124cb53); no hay fase 2.

| Tarea | Con manual: ef9a235 → main | Veredicto | Sin manual: ef9a235 → main | Veredicto | Azar |
|---|---|---|---|---|---|
| Empty-5x5 | 100,0 → 100,0 | NO INFERIOR | 100,0 → 100,0 | NO INFERIOR | 38,2 |
| Empty-8x8 | 100,0 → 100,0 | NO INFERIOR | 99,9 → 100,0 | NO INFERIOR | 20,0 |
| Empty-16x16 | 99,9 → 100,0 | NO INFERIOR | 81,9 → 100,0 (+18,1 [15,6; 20,9]) | MEJORA | 9,9 |
| FourRooms | 48,1 → 77,8 (+29,6 [25,7; 33,4]) | MEJORA | 17,1 → 54,2 (+37,1 [33,2; 40,9]) | MEJORA | 3,6 |
| DoorKey-5x5 | 100,0 → 100,0 | NO INFERIOR | 0,0 → 69,8 (+69,8 [66,4; 72,8]) | MEJORA | 9,6 |
| DoorKey-6x6 | 100,0 → 100,0 | NO INFERIOR | 0,0 → 84,8 (+84,8 [82,1; 87,1]) | MEJORA | 5,0 |
| DoorKey-8x8 | 100,0 → 100,0 | NO INFERIOR | 0,0 → 86,5 (+86,5 [83,9; 88,7]) | MEJORA | 2,5 |
| Unlock | 100,0 → 100,0 | NO INFERIOR | 0,0 → 43,9 (+43,9 [40,4; 47,3]) | MEJORA | 3,5 |
| UnlockPickup | 100,0 → 100,0 | NO INFERIOR | 0,0 → 0,0 | NO INFERIOR | 0,1 |
| KeyCorridorS3R1 | 100,0 → 100,0 | NO INFERIOR | 0,0 → 0,0 | NO INFERIOR | 5,9 |
| KeyCorridorS3R2 | 6,0 → 41,4 (+35,4 [31,7; 39,0]) | MEJORA | 0,0 → 0,0 | NO INFERIOR | 1,1 |

Tasas de éxito en %, 800 episodios por celda; entre paréntesis, diferencia en pp con el IC 95 % de Newcombe (1998b). McNemar exacto p < 0,0001 en las nueve MEJORA. El azar no depende de la versión (episodios idénticos entre los ficheros de las dos versiones, comprobado con `comparar_episodios.py` en el nivel 1, semilla 81).

**Veredicto: CUMPLE** (ninguna tarea INFERIOR). MEJORA en 9 de 22 combinaciones: FourRooms y KeyCorridorS3R2 con manual; Empty-16x16, FourRooms, DoorKey 5x5, 6x6 y 8x8 y Unlock sin manual.

## B3 · KeyCorridorS3R2 con manual, main frente al paso 3 (vigilancia, no decide)

`main` final frente a `7e52808` (worktree), semillas 81 y 82, 1000 episodios cada una, plazo lógico 40, 5/12/2026. Latidos cortados: 0. Para `main` se reutilizaron los episodios 1–200 de B2 (`b2_main_manual_n2_{81,82}.json`) y se midieron los 191–1000 con `evaluar_minigrid.py --desde 191 --episodios 810` desde esta rama (`ida/` idéntico a `f4e3318`: `git diff f4e3318 HEAD -- ida` vacío). `comparar_episodios.py --unir` confirmó los 10 episodios solapados (191–200) idénticos en las dos semillas y escribió `b3_main_manual_{81,82}.json`. Comparación: `resumen_minigrid.py pareada` (`b3_pareada.md`; su aviso «INCOMPLETA» se refiere a las demás tareas del nivel, que aquí no se miden).

| Versión | Éxitos | Tasa (Wilson) |
|---|---|---|
| 7e52808 (paso 3) | 831/2000 | 41,5 % [39,4; 43,7] |
| main | 782/2000 (381 en 81, 401 en 82) | 39,1 % [37,0; 41,3] |

Pares discordantes: b (solo main) 332, c (solo paso 3) 381; McNemar exacto p = 0,0722. Δ = −2,4 pp, IC 95 % de Newcombe (1998b) [−5,1; 0,2]: el IC cruza el margen de −5 pp de la puerta de MiniGrid (sería NO CONCLUYENTE si decidiera). Solo informa.

## B4 · Transferencia a tareas no vistas (solo cifras agregadas)

Semillas 81 a 84, 200 episodios por semilla (800 por celda), plazo lógico 40, 5/12/2026. `main` (worktree en `f4e3318`), `ef9a235` (worktree) y azar. Latidos cortados: 0 en los 20 ficheros. Datos: `datos/evaluacion/minigrid/cierre/b4_*.json`. No se han mirado episodios.

| Tarea | main con manual | ef9a235 con manual | main sin manual | ef9a235 sin manual | Azar |
|---|---|---|---|---|---|
| LavaGapS7 | 2,2 [1,4; 3,5] | 3,4 [2,3; 4,9] | 0,0 [0,0; 0,5] | 0,9 [0,4; 1,8] | 2,5 [1,6; 3,8] |
| DistShift1 | 0,1 [0,0; 0,7] | 0,6 [0,3; 1,5] | 0,0 [0,0; 0,5] | 5,1 [3,8; 6,9] | 2,8 [1,8; 4,1] |
| DistShift2 | 3,4 [2,3; 4,9] | 0,0 [0,0; 0,5] | 0,0 [0,0; 0,5] | 2,8 [1,8; 4,1] | 2,5 [1,6; 3,8] |
| Dynamic-Obstacles-8x8 | 23,5 [20,7; 26,6] | 21,2 [18,6; 24,2] | 28,9 [25,8; 32,1] | 4,8 [3,5; 6,5] | 0,0 [0,0; 0,5] |
| MemoryS7 | 0,0 (misión no reconocida) | 0,0 (misión no reconocida) | 0,0 | 0,0 | 0,0 |

Tasa de éxito en % con el IC 95 % de Wilson. Causas de fin: en LavaGapS7, DistShift1 y DistShift2 todos los fallos de IdA son muerte en la lava (con y sin manual, las dos versiones); el azar falla también por tiempo (90, 110 y 55 de 800). En Dynamic-Obstacles los fallos son «otra» (choque con un obstáculo, que termina el episodio). En MemoryS7 la misión no casa con ninguna plantilla (800 de 800 en cada configuración, como se escribió antes de medir) y los 800 episodios terminan por «otra» en IdA; el azar, 383 por «otra» y 417 por tiempo.

Lectura (solo informa): en las tres tareas con lava ni `main` ni `ef9a235` superan al azar de forma clara, y `main` sin manual muere en la lava en los 2400 episodios. En Dynamic-Obstacles `main` queda por encima del azar con y sin manual, y sin manual sube de 4,8 % a 28,9 % frente a `ef9a235`.

## B5 · Sensibilidad al arquetipo (solo informa)

`herramientas/sensibilidad_arquetipo.py`, plazo lógico 40, 5–6/12/2026; `ef9a235` con `--raiz` en su worktree. (a): una vida por arquetipo predefinido (Osado, Prudente, Reactivo) con la misma semilla que la del Equilibrado; episodios que divergen y latido mediano de la primera acción distinta. (b): en cada latido de la vida del Equilibrado se copia el organismo entero (mundo y azar incluidos), la copia decide con el otro arquetipo y se descarta; fracción de latidos con otra acción. (b) es viable: la vida del Equilibrado con copias es idéntica a la de (a) en las seis mediciones («comprobación» True) y una copia con los rasgos del propio Equilibrado no difiere nunca (`tests/test_sensibilidad_arquetipo.py`). Latidos cortados: 0 en todas las vidas. Datos: `datos/evaluacion/cierre_b5_{main,ef9a}_crafter_31.json` y `datos/evaluacion/minigrid/cierre/b5_{main,ef9a}_fourrooms_{31,32}.json`.

**(b) Fracción de latidos con otra acción**

| Mundo | Semilla | Latidos | Osado (ef9a235 → main) | Prudente | Reactivo |
|---|---|---|---|---|---|
| Crafter, 20 000 pasos | 31 | 19 430 / 19 433 | 4,35 % → 3,56 % | 3,80 % → 4,15 % | 1,76 % → 2,03 % |
| FourRooms, 20 episodios | 31 | 833 / 686 | 0,72 % → 3,35 % | 1,44 % → 5,54 % | 0,00 % → 0,00 % |
| FourRooms, 20 episodios | 32 | 937 / 749 | 0,53 % → 2,27 % | 2,24 % → 4,54 % | 0,00 % → 0,00 % |

**(a) Episodios cuya vida diverge de la del Equilibrado** (latido mediano de la primera divergencia)

| Mundo | Semilla | Osado (ef9a235 → main) | Prudente | Reactivo |
|---|---|---|---|---|
| Crafter | 31 | 64/73 (26,5) → 65/74 (28) | 57/73 (82) → 57/71 (44) | 45/72 (120) → 41/65 (120) |
| FourRooms | 31 | 13/20 (28) → 15/20 (23) | 4/20 (4) → 4/20 (10,5) | 0/20 → 0/20 |
| FourRooms | 32 | 7/20 (32) → 10/20 (26,5) | 1/20 (4) → 5/20 (4) | 0/20 → 0/20 |

En Crafter el número de episodios difiere entre arquetipos porque cada vida dura lo suyo dentro de los 20 000 pasos; se comparan los episodios comunes.

Lectura: la sensibilidad no baja mucho de `ef9a235` a `main`. En Crafter es parecida (Osado −0,8 pp, Prudente +0,35 pp, Reactivo +0,27 pp); en FourRooms sube para Osado y Prudente (de 0,5–2,2 % a 2,3–5,5 %). El Reactivo no cambia ninguna decisión en FourRooms en ninguna de las dos versiones: sus rasgos solo actúan, en esa tarea, por vías que no se activan (no verificado cuáles). Una sola semilla en Crafter y dos en FourRooms: sin IC.

## B6 · Snake, T0

El adaptador tiene modo sin interfaz: `ventana=False` por defecto lanza Chromium sin ventana (`ida/mundos/snake/adaptador.py`, línea 131) y juega en `playsnake.org` real, en tiempo real. Comando (PowerShell, sin ninguna otra medición en marcha, 6/12/2026, `ida/` de `main`): `python -m ida --mundo snake --generaciones 10 --latidos 3000 --semilla 31 --plazo-logico 40 --datos <scratchpad> --tabula-rasa --cada 1000`; 189 s, código de salida 0. Resumen: `datos/evaluacion/cierre_b6_snake.json`.

Son 10 vidas sucesivas de un linaje (con herencia), no episodios independientes; la web no tiene semilla, así que no es repetible.

| Vida | Latidos | Puntos | Longitud | Causa de fin |
|---|---|---|---|---|
| G1 | 380 | 205 | 11 | pared |
| G2 | 47 | 0 | 3 | pared |
| G3 | 164 | 225 | 8 | pared |
| G4 | 298 | 155 | 8 | pared |
| G5 | 258 | 105 | 6 | pared |
| G6 | 435 | 165 | 11 | cuerpo |
| G7 | 74 | 5 | 4 | pared |
| G8 | 163 | 45 | 5 | pared |
| G9 | 114 | 55 | 5 | pared |
| G10 | 297 | 40 | 7 | pared |

Errores: 0 (sin «Traceback» ni «Error» en la salida). Guillotinas: 0. Longitud media 6,8, puntos medios 100, latidos medios 223. Causas: pared 9, cuerpo 1. Sin comparación con el azar: la CLI no tiene política al azar para Snake. T0 sigue abierto en lo que falta (modo simulado con reloj lógico para la equivalencia; PENDIENTES).

## Evaluación reservada

`main` (`f4e3318`), semillas reservadas 2000 a 2009, 100 000 pasos del entorno por semilla (1 000 000 pasos en total; 3445 episodios, longitud media 290,28 pasos/ep, 980 754 latidos), 6/12/2026. Comando: `evaluar_crafter.py --pasos 100000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`. Latidos cortados: 0 en los 10 ficheros. Datos: `datos/evaluacion/reservada_2000_{2000..2009}.json`. Resumen: `herramientas/resumen_m7.py` (bootstrap estratificado por semilla, 2000 réplicas).

| Medida | Valor |
|---|---|
| Score (todos los episodios) | **20,80 % ± 0,60 %** (std semillas) |
| IC 95 % (bootstrap estratificado) | **[20,31; 21,26] %** |
| Reward por episodio | 8,1822 ± 0,1916 (std semillas) |
| Episodios | 3445 |
| Latidos cortados | 0 |

Referencia descriptiva (cifra publicada actual en `README.md`, M7, semillas 1000–1009, 3523 episodios): Score 17,53 % ± 0,79 (IC 95 %: 17,13–17,93 %), Reward 7,49 ± 0,18.

### Score por semilla

| Semilla | Score (%) | Reward | Episodios | Cortados |
|---|---|---|---|---|
| 2000 | 21,53 | 8,5394 | 348 | 0 |
| 2001 | 20,83 | 8,2501 | 339 | 0 |
| 2002 | 20,46 | 8,0854 | 342 | 0 |
| 2003 | 20,21 | 8,1141 | 354 | 0 |
| 2004 | 21,31 | 8,2770 | 343 | 0 |
| 2005 | 19,82 | 7,8585 | 340 | 0 |
| 2006 | 21,59 | 8,3830 | 336 | 0 |
| 2007 | 20,37 | 8,1536 | 351 | 0 |
| 2008 | 20,33 | 8,0142 | 351 | 0 |
| 2009 | 20,92 | 8,1496 | 341 | 0 |

### Logros (22 oficiales, todos los episodios)

| Logro | Tasa (%) |
|---|---|
| `collect_wood` | 90,71 |
| `place_table` | 81,89 |
| `collect_drink` | 80,23 |
| `make_wood_pickaxe` | 73,90 |
| `eat_cow` | 67,87 |
| `collect_sapling` | 65,92 |
| `place_plant` | 65,14 |
| `make_wood_sword` | 61,86 |
| `collect_stone` | 60,41 |
| `place_stone` | 57,27 |
| `defeat_zombie` | 45,34 |
| `place_furnace` | 36,98 |
| `make_stone_pickaxe` | 29,32 |
| `wake_up` | 28,51 |
| `make_stone_sword` | 24,59 |
| `collect_coal` | 23,48 |
| `defeat_skeleton` | 10,30 |
| `collect_iron` | 3,57 |
| `eat_plant` | 0,44 |
| `make_iron_pickaxe` | 0,20 |
| `collect_diamond` | 0,00 |
| `make_iron_sword` | 0,00 |

### Causas de muerte / finalización

| Causa | Episodios | % |
|---|---|---|
| zombi | 2412 | 70,0 |
| sed | 387 | 11,2 |
| hambre | 366 | 10,6 |
| flecha | 254 | 7,4 |
| cortado por presupuesto | 16 | 0,5 |
| esqueleto | 6 | 0,2 |
| lava | 4 | 0,1 |

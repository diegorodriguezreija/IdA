# Paso 5b: la frontera cede ante un plan (resultado negativo)

Rama `conducta/frontera-plan`, desde `main` en f4e3318 (5/12/2026). Encargo: eliminar el coste de la exploración espacial
en KeyCorridorS3R2 con manual (−2,6 pp, aceptado por excepción en M6c) sin perder lo ganado. Autorizado a tocar la base.

**Resultado: negativo.** La comprobación previa (B) pasa, pero la D17 de conducta de Crafter (C4, semillas 31–33) **no
cumple** (Δ −0,60 pp, la regla pide Δ ≥ −0,3). En desarrollo, la rama da en KeyCorridorS3R2 con manual exactamente lo mismo
que `main`, episodio a episodio: el cambio no toca la tarea que debía arreglar. **No se han medido las semillas de
validación 53 y 54** (ver C).

## Parte 0

- `main` en f4e3318, árbol limpio. `pytest` 1701 pasados y 1 omitido; `ruff` y `mypy` limpios; `EQUIVALENCIA: OK`.
- 0.3 (4eface0): puerta del 5b en `HOJA_DE_RUTA.md`; `PUERTAS_CONDUCTA.md`, apartado 7 sin la frase de la rama de M6 y
  apartado 5 con la transferencia a G4 en 81–84.

## Parte A: cambio (0d4550a)

- `PerseguirMetas.paso` (S3) fija la fase `camino_conocido` de su pieza `Estrategia` mientras la necesidad o intención a
  la que sirve (no «saber») tiene un primer paso de plan. Por construcción de `_resolver`, solo hay primer paso si lo
  siguiente está localizado: a la vista o al alcance, en la memoria topológica o en el mapa del cuerpo
  (`acercarse_a_clase`, `ir_por_el_mapa`; en el plan parcial de G3-b, lo que se lleva). Sin plan, 0, como antes.
- `Explorar` (S2) no pide la frontera ni lo no probado (`Cuerpo.ir_a_la_frontera`) mientras alguna estrategia activa esté
  en esa fase (`motivacion.camino_conocido`); entonces elige el vecino más nuevo, como antes del paso 4. S3 corre después
  de S2, así que lee lo que S3 dejó en el latido anterior (como `cautela`).
- Geometría: ninguna nueva; la localización es la del mapa del cuerpo y la memoria, que ya existían.
- Biología: explotar con camino conocido y explorar sin él (inspirado en Daw y colaboradores, 2006).
- Hipótesis contraria, escrita en el registro antes de medir (673230e): «si el coste de S3R2 no viniera de que la frontera
  compite con un plan con camino conocido, esto no lo eliminará».
- Tests: `test_5b_la_frontera_cede_ante_un_plan_con_camino_conocido` y
  `test_5b_el_planificador_marca_el_camino_conocido_solo_con_plan` (`tests/test_paso4_frontera.py`). `pytest` 1703
  pasados y 1 omitido; `ruff` y `mypy` limpios.

## Parte B: desarrollo y comprobación previa

MiniGrid con plazo lógico 40 y sin constantes; datos en `datos/evaluacion/minigrid/p5b_desarrollo/`. Versiones: `main`
(worktree de f4e3318), la rama (673230e, `ida/` de 0d4550a) y la del paso 3 (worktree de 7e52808). 0 latidos cortados en
todas las mediciones.

### B1: KeyCorridorS3R2 con manual (500 episodios por semilla)

| Versión | 31 | 32 | Total |
|---|---|---|---|
| Paso 3 (7e52808) | 191 | 212 | 403/1000 (40,3 %) |
| `main` (f4e3318) | 219 | 205 | 424/1000 (42,4 %) |
| Rama | 219 | 205 | 424/1000 (42,4 %) |

La rama es **idéntica a `main` en los 1000 episodios** (todos los campos de `por_episodio` salvo el tiempo). Frente al
paso 3: 169 éxitos solo en la rama y 148 solo en el paso 3 (+2,1 pp). En estas semillas no hay coste que quitar.

**Diagnóstico (solo desarrollo, semilla 31, 30 episodios; script de un solo uso que envuelve `evaluar_minigrid.py` y
cuenta, sin cambiar la conducta).** La fase se fija: `camino_conocido` es verdadero en 408 consultas de `Explorar`, todas
con el plan del hambre (`perseguir_metas` sirviendo a «hambre»: la meta del manual sacia el hambre). En esos latidos la
frontera daba un lugar en 357 casos; el vecino más nuevo coincide con él en 276 y difiere en 132. Pero la acción ejecutada
en el latido anterior era siempre la del plan de S3 («metas (hambre): bola ← COGER bola…», «… puerta_con_llave…»): mientras
hay plan, la propuesta de `Explorar` no gana en el Tribunal, y quitarle la frontera no cambia nada. Es lo que predice la
hipótesis contraria: en desarrollo, el coste de S3R2 no viene de que la frontera compita con un plan con camino conocido.

### B2: MiniGrid, niveles 1 y 2 (50 episodios por semilla; éxitos de 100)

| Tarea | Con manual: `main` | Rama | Sin manual: `main` | Rama |
|---|---|---|---|---|
| Empty-5x5 | 100 | 100 | 100 | 100 |
| Empty-8x8 | 100 | 100 | 100 | 100 |
| Empty-16x16 | 100 | 100 | 100 | 100 |
| FourRooms | 77 | 77 | 45 | 45 |
| DoorKey-5x5 | 100 | 100 | 66 | 66 |
| DoorKey-6x6 | 100 | 100 | 85 | 85 |
| DoorKey-8x8 | 100 | 100 | 79 | 79 |
| Unlock | 100 | 100 | 49 | 49 |
| UnlockPickup | 100 | 100 | 0 | 0 |
| KeyCorridorS3R1 | 100 | 100 | 0 | 0 |
| KeyCorridorS3R2 | 34 | 34 | 0 | 0 |

Sin manual, idéntico episodio a episodio (sin metas no hay plan). Con manual cambian episodios en FourRooms (31 y 32),
DoorKey-8x8 (31 y 32) y Unlock (31), con los mismos éxitos. Contadores de la cadena sin manual
(`herramientas/cadena_minigrid.py`, `datos/evaluacion/p5b_cadena_31.json` y `_32`), idénticos a los de M6c:

| Tarea | Llave | USAR puerta con la llave | Puerta abierta | Meta |
|---|---|---|---|---|
| DoorKey-5x5 | 50/50 | 34/32 | 34/32 | 34/32 |
| DoorKey-6x6 | 49/49 | 44/41 | 44/41 | 44/41 |
| DoorKey-8x8 | 50/50 | 41/38 | 41/38 | 41/38 |
| Unlock | 49/49 | 23/26 | 23/26 | 23/26 |
| UnlockPickup | 49/48 | 19/23 | 19/23 | 0/0 |
| KeyCorridorS3R1 | 50/50 | 34/37 | 34/37 | 0/0 |
| KeyCorridorS3R2 | 12/7 | 1/1 | 1/1 | 0/0 |

### B3: Crafter 31 y 32

Rama (`datos/evaluacion/p5b_crafter_31.json` y `_32`; 100 000 pasos, sin herencia, plazo lógico 40, 0 latidos cortados)
frente a la rama final de M6c, cuyo `ida/` es el de `main` (`m6c_a_31` y `m6c_a_32`, idénticos a `m6c_fin_*`; M6C.md).
674 pares. Score: 22,31 % (`main`) frente a 21,53 % (rama); Δ (rama − `main`) −0,78 pp, IC 95 % pareado [−2,13; 0,60]
(`resumen_evaluacion.py --pareada-conjunta`). McNemar exacta con Holm sobre los 22 logros: ninguno con p de Holm < 0,05
(los menores: `collect_sapling`, 102 solo en la rama frente a 70 solo en `main`, p de Holm 0,39; `wake_up`, 76 frente a
107, p de Holm 0,55).

### B4: comprobación previa: pasa

| Condición | Resultado | |
|---|---|---|
| B1: la rama no más de 2 pp por debajo del paso 3 | 42,4 % frente a 40,3 % (+2,1 pp) | Pasa |
| B2: no desaparecen éxitos sin manual del nivel 2 | Idéntico a `main` | Pasa |
| B3: ningún logro baja con p de Holm < 0,05 | Ninguno | Pasa |
| B3: límite superior del IC de la Score ≥ −0,3 pp | −0,78 pp [−2,13; 0,60] | Pasa |
| Barrido de hambre (`hambre_p5b_*` frente a `hambre_m6c_fin_*`, `ida/` de `main`) | mínimo 6 → 6, archivos 12 → 12; las 50 vidas idénticas en los dos | Pasa |

## Parte C: puerta

**C4, Crafter (D17 de conducta por paso): NO CUMPLE.** `resumen_evaluacion.py --d17-conducta --alcance paso` con
`p5b_crafter_31`, `_32` y `_33` frente a `m6c_a_31`, `m6c_a_32` y `m6c_fin_33` (rama final de M6c, `ida/` de `main`), 1015
pares. Score 21,24 % (rama) frente a 21,84 %; **Δ −0,60 pp**, EE 0,54, IC 95 % pareado [−1,66; 0,49]. Regla: Δ ≥ −0,3 pp y
límite inferior ≥ −1,5 pp; falla por Δ y por el límite inferior. Ningún logro con p de Holm < 0,05 (los menores:
`collect_sapling` +4,33 pp, p de Holm 0,13; `eat_cow` +4,24, 0,20; `place_plant` +3,84, 0,30). O22 con IC que excluye
el 0: `core.uso_plazo` −0,002 % [−0,004; −0,000].

**C1–C3 (MiniGrid, semillas 53 y 54): no medidas.** C4 usa solo semillas de desarrollo y regresión (31–33) y su
resultado ya fija el veredicto del paso (C5: si falla cualquier puerta, para). Medir 53 y 54 no podía cambiarlo, y en
desarrollo la rama da en S3R2 lo mismo que `main` episodio a episodio. Se dejan sin gastar; lo decide el autor. Si el
autor no lo acepta, las mediciones de C1 y C2 pueden hacerse tal cual con los worktrees que se conservan.

Sin segundo intento.

## D18 y D20

- D18: ningún Componente, estrategia ni parámetro nuevos; una constante de nombre de fase (`motivacion.CAMINO_CONOCIDO`).
  Piezas propias de Crafter y de MiniGrid sin cambios.
- D20: base frente a `main`, 3 ficheros, +35 / −5 (`ida/s2/reaccionar/estrategias/explorar.py`,
  `ida/s3/reaccionar/estrategias/perseguir_metas.py`, `ida/sistemas/motivacion.py`); no nombra ningún mundo. Efecto en
  los demás mundos: barrido de hambre idéntico; cambia Crafter (C4).
- Lectura: el cambio solo actúa donde `Explorar` gana el Tribunal con un plan activo; en S3R2 eso no ocurre (B1) y en
  Crafter sí, con coste en la Score. El coste de S3R2 de M6c (−2,6 pp, semillas 47 y 48) sigue sin diagnosticar; en
  desarrollo (31 y 32) `main` está +2,1 pp por encima del paso 3.

Worktrees conservados (en el directorio temporal de la sesión): `wt/main` (f4e3318) y `wt/p3` (7e52808).

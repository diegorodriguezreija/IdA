# Fase 2, paso 2 (encargo 27): la memoria de trabajo. Informe de la parada en el hito

> Rama `conducta/memoria-trabajo`. 17/12/2026. Diseño: [`DISENO.md`](DISENO.md), partes C y F, aprobado con cambios por el director el 17/12/2026.
> **Iteración 3, «opción B» (§11, 18/12/2026): pasan los pasos 1 a 10 del orden.** El hito pasa en el laboratorio (ΔK_R = +2,467) y en la variante reservada 5090–5099 (+2,442; (c) aparece). La regresión de la fase 1 da resúmenes idénticos a `main`, y el humo cumple en Crafter y MiniGrid. **Queda el aprovechamiento en Crafter (paso 11)**, preparado y sin ejecutar. Los diagnósticos de solo lectura (§11.12 y §11.13): la cámara anula menos por una razón legítima (la rama se equivoca menos y conserva la creencia en W; ningún umbral lee la memoria), y C_carga sale más alto que en la simulación por las celdas de carga baja y demora corta de la simulación. Sin merge.
> **Con el lector (§10, 17/12/2026): el hito pasa** (ΔK_R = +2,518; (a), (c), (e) y D6 cumplen), **pero la regresión de la fase 1 falla**: cambian los veredictos de la adquisición en la extinción de la cámara y del olvido y el ahorro (MiniGrid) y del ahorro (cámara), por la memoria de trabajo de la iteración 1. Parada: sin humo, sin variante reservada (5090–5099 sin gastar) y sin el aprovechamiento en Crafter.
>
> **Iteración de diseño 2 (§8): el hito vuelve a fallar (b)** (ΔK_R = +1,005), **por un fallo de la implementación**: la comparación no actuaba nunca. Corregido en `75fee34`, sin volver a medir. Parada.
>
> **Iteración 1:** **Resultado: el hito falla (b) en el laboratorio** (ΔK_R = +1,008 frente a U = 1,25). Por la regla del director («parar en el primer fallo»), no se han ejecutado la variante reservada (5090–5099, sin gastar), la regresión de la fase 1 ni los controles de humo. No se ha fusionado.

## 1. Lo hecho, en el orden del encargo

| Paso | Qué | Resultado | Tiempo |
|---|---|---|---|
| 1 | Código: sección `activo` (`ida/nucleo/memoria/activo.py`), `MemoriaTrabajo` (`ida/core/memoria/memoria_trabajo.py`, `ACTIVA = True`), juicio anotado en `Aprendizaje`, lectura en `Valoracion`; D7 en `DISENO_COMPONENTES.md`; `componentes.toml`; tests | pytest 2385 passed; ruff OK; mypy 2.5.0 OK (sin mediciones en marcha) | pytest 5 min 3 s |
| 2 | P1: equivalencia con el interruptor apagado | `EQUIVALENCIA: OK` | 3 min 54 s |
| 3 | Inventario por ejecución (regla a) | ver §2 | arnés 3 min 46 s; pruebas animales 7 min 56 s (`main`) + 8 min 2 s (rama) |
| — | Ablación por identidad (D7) y registro de solo lectura (D6, punto 5) | idénticos (ver §3) | 3 min 48 s |
| 4 | Hito en el laboratorio, 120 vidas pareadas con B1 | **(b) falla**; (a), (c), (e) y D6 cumplen (ver §4) | 5 min 36 s (con la cámara) |
| 5 | Cámara, 120 vidas (información) | ver §5 | incluido arriba |
| — | Diagnóstico de solo lectura del fallo | ver §6 | 16 s |
| 4 (f), 6, 7, 8 | Variante reservada, regresión, humo, HOJA | **no ejecutados** (parada) | — |

Commits: `b4f86af` (D7 y PENDIENTES F2-3), `e966a14` (mecanismo y tests), `9d8f723` (registro de solo lectura del aparato), y el de este informe.

## 2. Inventario de lo que cambia (paso 3)

**Arnés con el interruptor encendido** (`herramientas/equivalencia.py`, plazo lógico 40; registro en `p1/equivalencia_encendida.log`):
- Cambian Crafter 31, 32 y 31h y el humo de Crafter (semilla 2, diverge en el latido 97). Es lo que predice D8: Crafter no declara `nutritivo`.
- No cambian mínimo, archivos, ajedrez ni snake: declaran `nutritivo` (`Perfil.rasgos_declarados`).

**Pruebas animales de la fase 1** (`laboratorio.py ejecutar --plazo-logico 40`, semillas 31 y 32, 10 vidas, rama frente a `main` en un worktree de `38412e0`; hash SHA-256 de cada fila de vida sin `t_segundos`; `inventario/identidad_lab.py`; datos en `inventario/datos/`):

| Prueba | Semilla 31 (iguales / vidas) | Semilla 32 |
|---|---|---|
| Cámara, extinción | 16/40 | 11/40 |
| Cámara, extinción con elección | 16/40 | 12/40 |
| Cámara, olvido | 18/30 | 3/30 |
| Cámara, apetito específico | 1/10 | 1/10 |
| Cámara, instinto | 22/30 | 14/30 |
| MiniGrid, extinción | 10/40 | 11/40 |
| MiniGrid, extinción con elección | 10/40 | 10/40 |
| MiniGrid, olvido | 0/30 | 4/30 |
| MiniGrid, instinto | **40/40 (idéntico)** | **40/40 (idéntico)** |

0 latidos cortados en todas. En la extinción, la condición `sin_efecto` no cambia en ninguna. Todo lo que cambia (todo salvo el instinto de MiniGrid) habría entrado en la regresión con 60 vidas.

## 3. Ablación por identidad (D7) y registro de solo lectura (D6, punto 5)

- Envoltorio `inventario/apagada.py`: apaga `MemoriaTrabajo.ACTIVA` en el proceso, sin cambiar el código.
- **Respuesta demorada, ablación frente a B1** (`inventario/identidad_rd.py`, hash de `ensayos` sin `valor_W_muestra` ni `entrada_viva_muestra`, y de `pasos`; 10 vidas): laboratorio 10/10 y 10/10, cámara 10/10 y 10/10 (semillas 31 y 32). La rama registra los campos nuevos (320 y 211 por fichero); B1 no.
- **`main` de hoy (`38412e0`) frente a B1, cámara:** 10/10 y 10/10. Con la identidad del laboratorio de la parte B (20/20), B1 vale como `main` en los dos mundos (regla d).
- **Extinción con elección, ablación frente a `main`** (10 vidas): 40/40 en los dos mundos y las dos semillas.
- **(e) se cumple por identidad.**

## 4. El hito en el laboratorio (paso 4)

Orden: `herramientas/laboratorio_rd.py ejecutar --mundo minigrid --agente ida --semilla {31,32} --vidas 60 --plazo-logico 40` (rama, `9d8f723`). `main`: B1 (`rd_minigrid_ida_b1_{31,32}`, `c6ad37b`, 60 vidas por semilla). Análisis: `hito/analiza_hito.py` (escrito antes de medir; `laboratorio_estadistica.rd_resumen`, pareado por semilla y vida). 120 vidas; 0 latidos cortados en la rama y en `main`.

| Puerta | Predicción (D5) | Rama | `main` (B1) | Veredicto |
|---|---|---|---|---|
| (a) K̄_R(1, 0), margen 0,15 | 1,00 | 1,00 (Δ +1,012) | −0,012 | aparece |
| **(b) ΔK_R > 1,25** (Wilcoxon sobre ΔK_R − 1,25, p < 0,01, media > 0) | +2,68 | **ΔK_R +1,008** (media − U = −0,242) | — | **falla** |
| (c) C_carga y C_demora, margen 0,10 | +0,19 y +0,33 | +0,555 y +0,794; demora efectiva interpretable | — | aparece |
| (e) ablación | identidad | identidad (§3) | — | cumple |
| M_A = 0,0333, M_O = 0,049 por celda (D6) | — | todas las celdas dentro | — | cumple |

K_R,med: rama 1,010; `main` 0,003. Secundaria con K: ΔK +1,243, (b) no pasa.

**K_R por celda (rama / `main`):** (1,0) 1,00 / −0,01 · (1,4) 1,00 / 0,00 · (1,48) 1,00 / 0,00 · (2,4) 1,05 / −0,01 · (4,4) 0,99 / 0,02 · (6,4) 1,00 / −0,01. D5 predecía 1,00 · 1,00 · 1,00 · 1,44 · 2,82 · 3,75.

**Información (no son puerta):**
- Curva de demora: plana, K_R(1, 0) = K_R(1, 4) = K_R(1, 48) = 1,00, como predice D3.
- PI: −0,006, no aparece (predicción +0,08).
- m por carga: siempre m = k.
- Carga 6, elegida según el orden de recogida (1.ª…6.ª): rama 0,35 · 0,45 · 0,75 · 0,90 · 0,96 · 1,00; `main` 0,93 · 0,86 · 0,73 · 0,61 · 0,45 · 0,43.
- Anulados medios: rama 0,016; `main` 0,016. D6.3: anulados con alguna W cebada con entrada viva 7/1868 (0,4 %), sin ella 39/1012 (3,9 %).
- Valor de W al abrir la respuesta: rama 0,640; `main` 0,666.

## 5. La cámara (paso 5, información)

Misma orden con `--mundo camara`; `main`: B1 de la cámara. 120 vidas; 0 latidos cortados.

- (a) aparece (+1,004). **(b) pasa: ΔK_R +3,376** (predicción +3,60). (c) aparece: C_carga +0,160, C_demora +0,160 (predicción +0,10).
- K_R por celda: 1,00 · 1,00 · 1,00 · 2,00 · 4,00 · 4,09. Curva de demora plana; PI +0,017, no aparece.
- **Anulados:** rama 0,033, `main` 0,255. Valor de W al abrir la respuesta: rama 0,718, `main` 0,413. Es la dirección que predecía D5 (se equivoca menos, devalúa menos, anula menos).
- D6 en la cámara (no es puerta): 9 celdas fuera de M_A y M_O, todas con menos anulados u omisiones en la rama. La estandarización no se puede calcular para los anulados: B1 no registra `valor_W_muestra`. Con las omisiones de la celda (2,4) da −0,153, fuera de M_O.

## 6. Diagnóstico del fallo (solo lectura; lo interpreto, no está decidido)

1. **La rama acierta la primera elección siempre y se equivoca en la segunda.** Con los datos del hito (§4), cargas 2–6: 487 ensayos con las dos primeras acertadas y 950 con la primera acertada y la segunda errada. En 948 de esos 950, la segunda elección es la posición vecina de la primera (índice ±1 en el semidiamante); después recorre el semidiamante en orden (ejemplo: recogidas 5, 6, 1, 2, 3, 8; elecciones 8, 7, 6, 5, 3, 4).
2. **Las W recordadas no se ven tras la primera elección** (`hito/traza_segunda.py`, semilla 31, 3 vidas, 36 ensayos de prueba, 16 s; `hito/datos/traza_segunda_31.json`):
   - en el latido de la primera elección, IdA ve 2–5 de las 9 W (2,89 de media; 2 en 16 ensayos, 3 en 14, 5 en 6);
   - las entradas de las W cebadas restantes están en la sección `activo`. Ejemplo (vida 1, ensayo 11, carga 6): entradas `caja_-1_-3` (0,75), `caja_-2_-2` (0,5) y `caja_-3_-1` (0,25); a la vista solo `caja_4_0` (la que come) y `caja_3_-1`, su vecina.
3. **Lectura:** la vista de MiniGrid es egocéntrica y parcial. Al ir a la primera W, las demás recordadas quedan fuera de la vista, y la memoria solo actúa sobre piezas percibidas (D4: «en el valor de cada pieza percibida»). La segunda elección va a la vecina visible.
   - D4 y D5 suponían todas las W a la vista durante la respuesta. Es lo que pasa en la cámara, donde (b) pasa.
   - Es un error del diseño (D4), no de la implementación: el mecanismo guarda los ids correctos y `Valoracion` los aplica a lo que se ve.
4. **Lo que no he comprobado:** si con la vista entera del laboratorio (sin girar) el resultado cambiaría; cuántas W se ven en los latidos siguientes de la respuesta; el comportamiento en las otras semillas de la traza.

## 7. D18 y D20

**D18 (antes → después):**
- Componentes generales: +1 (`MemoriaTrabajo`, `CORE.Memoria`). Modificado: `Valoracion`.
- Secciones de la Memoria: +1 (`activo`).
- Estrategias: 0. Piezas propias de cada mundo: sin cambios.
- Parámetros: `MemoriaTrabajo.CAPACIDAD` = `Regulacion.AMPLITUD_ACCION` (ningún número nuevo) y el interruptor `ACTIVA`.

**D20, auditoría de generalidad:**
- Base: 6 ficheros, +185 / −4 (`git diff --stat origin/main -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3`).
- Ningún nombre de mundo en el código nuevo (`grep -iE "minigrid|camara|crafter|caja|cuenco"` sobre los dos ficheros nuevos: vacío). `tests/test_pureza.py` pasa.
- El mecanismo actúa en todo mundo que no declara `nutritivo`.

## 8. Cambios fuera del mecanismo que conviene revisar

- `tests/test_valoracion.py`: la comparación con la valoración antigua de Crafter recibe ahora lo activo antes de cada latido y espera v + (1 − v)·a. La igualdad sigue siendo exacta.
- `tests/test_laboratorio.py`: el recuento del catálogo pasa de 77 a 78 (y el nombre del test).
- `tests/test_duenos_memoria.py`: la sección `activo` se vigila con su fichero dueño.
- Citas desplazadas una línea por la línea nueva de `latido.py` (291, 373, 388 → 292, 374, 389) en `tests/test_t5b.py`, `docs/DISENO_OBSERVABILIDAD.md` e `ida/telemetria/web/lab/biologia.js`.
- `herramientas/laboratorio_rd.py`: registro de solo lectura (D6, punto 5).

## 9. Preguntas para el director

1. ¿Cómo sigue el paso? (b) falla en el laboratorio por la vista parcial (§6). En la cámara pasa.
2. La variante reservada 5090–5099 sigue sin gastar.


## 8. Iteración de diseño 2: parada en el hito (17/12/2026)

Diseño: [`DISENO.md`](DISENO.md), sección H. Lo aprobado está en H.11; las notas de la implementación, en H.12.

Lo implementado:
- la ganancia neta en `Alimentarse` (`GANANCIA_NETA`), solo en la rama sin necesidades (H.12);
- el borrado reaferente en `MemoriaTrabajo`;
- sin lector.

Commits: `ec8c937` (H.11), `ba7bcab` (HOJA y F2-5), `18dfe15` (código y tests), `a84306b` (H.12) y `75fee34` (la corrección de §8.3).

**Alcance de lo que puede demostrar el hito** (decisión 4 del director). Sin el lector, el hito demuestra que la memoria de lo reciente y valioso orienta la elección entre lo que se percibe. No demuestra que IdA recuerde dónde está lo que no ve.

### 8.1 Lo hecho

| Paso | Qué | Resultado | Tiempo |
|---|---|---|---|
| 1 | Código y tests | pytest 2392 passed; ruff OK; mypy 2.5.0 OK | pytest 5 min 17 s |
| 2 | P1, con los dos interruptores apagados en el árbol (temporal, sin commit, como en la iteración 1) | `EQUIVALENCIA: OK` (`iter2/medicion/p1/equivalencia_apagados.log`) | 3 min 56 s |
| 3 | Inventario: arnés y pruebas animales en tres configuraciones | ver §8.2. **No vale como prueba de la comparación** (§8.3) | arnés 2 × 4 min; pruebas 14 min |
| 4 | Hito, laboratorio, 120 vidas pareadas con B1 | **(b) falla: ΔK_R +1,005** | 5 min 25 s (lote con 5 y la ablación) |
| 4 (e) | Ablación (memoria apagada, comparación encendida) frente a B1, 10 vidas por semilla | 10/10 idénticas en los dos mundos y las dos semillas | incluido arriba |
| 5 | Cámara, 120 vidas (información) | como la iteración 1 (§8.2) | incluido arriba |
| — | Diagnóstico de solo lectura | fallo de la implementación (§8.3) | unos 3 min |
| 6–8 | Regresión, humo, variante reservada | **no ejecutados** (parada). 5090–5099 siguen sin gastar | — |

**Un apunte sobre P1 y el arnés:** `herramientas/equivalencia.py` ejecuta cada mundo en un subproceso (línea 76), así que el envoltorio `iter2/medicion/interruptores.py` no llega a ellos.
- El primer intento de P1 con el envoltorio midió en realidad la rama con los dos interruptores encendidos. Su registro se guarda con ese nombre (`equivalencia_ambos_encendidos_por_subproceso.log`).
- P1 y el arnés de solo la comparación se repitieron cambiando el interruptor en el árbol, de forma temporal y sin commit.
- `laboratorio.py` y `laboratorio_rd.py` corren en el proceso: allí el envoltorio sí actúa. Cada registro empieza con la línea `[interruptores] ...`.

### 8.2 Resultados

**Arnés** (`herramientas/equivalencia.py`, plazo lógico 40):
- con solo la comparación: `EQUIVALENCIA: OK`;
- con las dos encendidas: cambian Crafter 31, 32 y 31h y el humo de Crafter (semilla 2, latido 97), como en la iteración 1.

**Pruebas animales de la fase 1** (`iter2/medicion/lanzar_inventario.sh`, 10 vidas por prueba y semilla, 0 latidos cortados; `main`: los datos de la iteración 1, porque `main` sigue en `38412e0`):
- con solo la comparación, 18/18 ficheros idénticos a `main`;
- con las dos encendidas, cambia todo salvo el instinto de MiniGrid, y es **idéntico vida a vida a la rama de la iteración 1** (18/18).

**Hito en el laboratorio** (`hito/analiza_hito.py minigrid ... rd_minigrid_mt2 ... rd_minigrid_ida_b1 60`; `iter2/medicion/hito/hito_laboratorio.json`; 0 latidos cortados):

| Puerta | Predicción (H.11) | Medido |
|---|---|---|
| (a) K̄_R(1,0) | 1,00 | +1,012, aparece |
| **(b) ΔK_R > 1,25** | +2,29 | **+1,005 (K_R,med 1,007 frente a 0,003): falla** |
| (c) | +0,333; +0,443 | aparece: C_carga +0,562, C_demora +0,796 |
| (e) | idéntica a `main` | 10/10 idénticas en cada mundo y semilla |
| D6 | — | cumple (anulados medios 0,022 frente a 0,016) |
| Curva de demora; PI | plana; +0,056 | plana (1,0 · 1,0 · 1,0); +0,004 |

**Cámara** (información; `iter2/medicion/hito/camara.json`): ΔK_R +3,376, (c) aparece (+0,160), anulados 0,033 frente a 0,255 de `main` y valor de W al abrir la respuesta 0,72 frente a 0,41. Coincide con la iteración 1: en la cámara no hay espacio y nada de la iteración 2 actúa.

### 8.3 La causa: la comparación no actuaba (fallo de la implementación)

- **Las vidas cambian, pero la racha no.** Las 120 vidas de la rama son distintas de las de la iteración 1 (0/60 idénticas por semilla, `inventario/identidad_rd.py`). Aun así ΔK_R es el mismo, y las pruebas animales son idénticas a la iteración 1.
- **Lo que dice la traza** (`iter2/medicion/traza_comparacion.py`, solo lectura; semilla 31, 2 vidas, y semilla 32, 3 vidas). En las 37 elecciones erradas con algo al alcance, `_vale_mas_lejos` dio False:
  - en 15 no había ningún destino de comida (ninguna cebada a la vista);
  - en 22 había destino, y en dos de ellos el destino valía 0,7875, más que lo que estaba al alcance (0,6 · 15/16 = 0,5625).
- **La causa** (`iter2/medicion/traza/depura_vml.py`): las piezas que da `objetos(ctx)` (`ida/sistemas/piezas.py`), que son las que devuelve `_al_alcance`, solo llevan `clase` y `rasgos`, sin `datos`. `_vale_mas_lejos` leía la posición de esa pieza, la distancia salía `None` y la regla devolvía False siempre. **En IdA, la comparación no actuó nunca.** Las vidas cambiaron solo por el borrado reaferente.
- **Por qué no lo vieron los tests:** la pieza de prueba llevaba `datos`.
- **La corrección** (`75fee34`, sin medir): la posición se lee de la exterocepción con `_posicion(ctx, id)` (`ida/s1/comun.py:114`), como hace `_hacia`. El test reproduce ahora el caso real (la pieza al alcance sin `datos`): falla con el código de `18dfe15` (2 de 4) y pasa con la corrección. pytest 2392 passed; ruff y mypy OK.
- **Comprobación en una vida de depuración** (semilla 32, vida 1, solo lectura): la regla da True en 8 de los 48 latidos de la respuesta con algo al alcance. Antes, en 0.

**Qué queda en pie y qué no:**
- **En pie:**
  - P1 (con los dos interruptores apagados el código nuevo no corre);
  - la ablación (e), porque sin memoria todas las W valen lo mismo;
  - la cámara.
- **Hay que repetirlo con `75fee34`:** el arnés y las pruebas animales con la comparación (sola y con la memoria), y el hito. El inventario de solo la comparación (idéntico a `main`) no prueba nada, porque la regla no actuaba.

### 8.4 Un segundo hallazgo: la simulación sobrestimaba la regla

La traza de la vista de la iteración 1 (`iter2/datos/vista_{31,32}.json.gz`) muestra que **los 1069 COMER de la respuesta comen su W en el mismo latido**, también los 358 en que la W estaba de lado. IdA gira y come como una sola sinergia del motor, sin volver a decidir con la vista nueva.

`sim_mt2.py` modelaba el giro como un latido aparte con una nueva decisión, que a menudo dejaba ver las cebadas que quedaban. Con la variable `RD_SINERGIA=1` (girar y comer en el mismo latido; `iter2/sim/sinergia_lab_*.txt`; 20 réplicas × 60 vidas):

| Escenario | Sin sinergia (H.8, H.11) | Con sinergia |
|---|---|---|
| Iteración 1 | +1,06 | +1,08 (medido: +1,008) |
| **Comparación y borrado reaferente, sin lector (lo implementado)** | +2,29; (b) 20/20 | **+1,51; (b) 16/20**; K_R(4,4) 1,60, K_R(6,4) 1,63; (c) aparece 20/20 |
| Con el lector | +2,48; 20/20 | +2,50; 20/20 |

- La validación de la iteración 1 no cambia: allí siempre se come lo que está al alcance, así que da igual cuándo se decide.
- **La predicción para el código corregido baja a +1,51**, por encima de 1,5 por 0,01, y (b) pasa en 16 de 20 réplicas.
- **Con el lector, la predicción no depende de esta suposición:** +2,50.
- Ninguna de estas cifras vuelve al diseño. El modelo sigue sin reproducir la confianza de `main` (H.2).

### 8.5 Decisión del autor

El hito ha fallado en las dos iteraciones. En la segunda la causa es un fallo de la implementación, no el diseño, pero el diseño tal como se implementaría tiene ahora una predicción con margen escaso. Opciones:
1. **Repetir con `75fee34` desde el paso 1** (tests, P1, inventario, hito), con las mismas puertas y semillas. Predicción: ΔK_R +1,51, (b) en 16/20 réplicas.
2. **Añadir el lector (F2-5) a este paso.** Predicción: +2,50, (b) en 20/20, sin depender de la sinergia. Va contra la decisión 2 (D18).
3. **Replantear el enfoque.** Es lo que preveía el director si el hito volvía a fallar.

No se ha fusionado. La variante reservada 5090–5099 sigue sin gastar.


## 10. Con el lector (DISENO, H.13): el hito pasa; parada en la regresión de la fase 1 (17/12/2026)

Respuesta del director a la parada de la iteración 2: se añade el lector del índice por relación (F2-5) y se mide una sola vez, parando en el primer fallo.

**Resultado:**
- el hito en el laboratorio **pasa**: (a), (b) ΔK_R +2,518, (c), (e) y D6, este tras la estratificación de su regla;
- la **regresión de la fase 1 falla**: cambian veredictos en la extinción de la cámara (la adquisición), en el olvido de MiniGrid (el olvido y el ahorro) y en el olvido de la cámara (el ahorro).

Por la orden del director, no se han ejecutado los controles de humo (8), la variante reservada (9; 5090–5099 siguen sin gastar) ni el aprovechamiento en Crafter (10). No se ha fusionado.

### 10.1 Lo hecho

| Paso | Qué | Resultado | Tiempo |
|---|---|---|---|
| — | La simulación, antes de medir: el orden de la marca reaferente | con la sinergia y el orden del código, ΔK_R **+2,54**, 20 de 20 (§10.2) | 3 corridas, unos 5 min |
| — | Documentos antes de medir | HOJA fila 2 y F2-5, nota fechada (`bf6c9e9`); DISENO H.13 (`a427cb4`) | — |
| 1 | El lector y sus tests (`3a59a5e`) | pytest 2398 passed; ruff OK; mypy 2.5.0 OK | pytest 5 min 14 s |
| 2 | P1, con los dos interruptores apagados en el árbol (temporal, sin commit) | `EQUIVALENCIA: OK` (`iter3/medicion/p1/`) | unos 4 min |
| 2 (e) | Memoria apagada y comparación encendida, frente a B1, 10 vidas por semilla | 10/10 idénticas en los dos mundos y las dos semillas (`iter3/medicion/e/`) | 67 s |
| 3 | Contadores de solo lectura: 3 vidas por mundo del laboratorio y Crafter corto | todas las reglas actúan donde el diseño dice (§10.3) | laboratorio 1 min; Crafter 20 000 pasos, unos 9 min |
| 4 | Inventario en tres configuraciones | §10.4 | 36 corridas, 2 procesos, unos 25 min |
| 5 | Hito, 120 vidas pareadas con B1 | **pasa** (§10.5) | 5 min 50 s; `main` con el registro para D6, 6 min 33 s |
| 6 | Cámara (información) | como antes: ΔK_R +3,376 | 38 s |
| 7 | Regresión de la fase 1 | **falla** (§10.6) | 44 corridas, 3 procesos, unos 58 min de reloj (167 min de proceso) |
| 8–10 | Humo, variante reservada, aprovechamiento en Crafter | **no ejecutados** (parada) | — |

### 10.2 La simulación antes de medir: la condición de «vuelto a ver»

**Qué se comprobó.** El director pidió confirmar que el simulador aplica la condición igual que el código. En el código, `Valoracion` es preatentiva y la preatención corre antes de `aprender` (`ida/core/latido.py`, pasos 3b y 4). Por eso, en el latido t+2, el gradiente lee lo que dejó el `aprender` del latido t+1:
- las marcas, con la percepción de t+1;
- la comida de t, registrada después de marcar.

**El primer modelo del retraso estaba mal.** Marcaba con la percepción de t y registraba antes de marcar. Así marcaba la W recién comida y la borraba en el latido siguiente, y daba −0,01. No corresponde al código y se descartó (DISENO, H.13, punto 4).

**Con el orden del código** (`RD_MARCA_TRAS=1`; `iter2/sim/sinergia_tras2_lab_*.txt`):
- con el lector, **+2,54, 20 de 20**;
- sin el lector, +1,50, 14 de 20.

Commits: `9d8e2f6` y `ec1591a`.

### 10.3 El lector y la comprobación de que actúa

**Dónde actúa** (`3a59a5e`; DISENO, H.13, punto 5):
- **Rama sin necesidades.** Las entradas marcadas cuya pieza no se ve entran en `deseables` del gradiente, en `Valoracion._lugares` (`ida/s1/sentir/valoracion.py`, en el bloque `if gradiente:`). Lo hacen con hambre y con el rasgo «nutritivo» sin ambigüedad entre las necesidades declaradas (`Valoracion._nutritivo_sin_ambiguedad`).
- **Rama por necesidad.** En `Alimentarse._actuar_por_necesidad`, paso ACERCARSE, `Alimentarse._recordada` va hacia lo recordado que satisface el impulso según «satisface» (`SATISFACE_MIN`), después de lo visible y antes de `_destino_olor`. `_paso_por_necesidad` y `_elegible_por_necesidad` la tienen en cuenta.
- **El movimiento,** con `_hacia_pos` (`ida/s1/comun.py`), separado de `_hacia` sin cambiar su resultado.
- **La sección da lo recordado:** `Activo.recordadas` (`ida/nucleo/memoria/activo.py`).

**Tests** (`tests/test_lector.py`, 6):
- la sección;
- la rama por necesidad: la comida con hambre, el agua con sed y nunca la comida con sed; la propuesta; sin recuerdo válido;
- la ambigüedad de Crafter;
- la integración con las piezas del mundo real: en una vida del laboratorio (semilla 31, vida 1), algún lugar huele a una W recordada que no se ve. Con `MemoriaTrabajo.ACTIVA` apagado, ninguno. En la sonda previa fueron 246 de 3572 lugares.

**Contadores** (`iter3/medicion/contadores.py`, que envuelve los métodos sin cambiar lo que devuelven; latidos en que actúa cada regla; 0 latidos cortados):

| Regla | MiniGrid, laboratorio (3 vidas) | Cámara (3 vidas) | Crafter, semilla 31, 20 000 pasos (72 episodios) |
|---|---|---|---|
| La comparación | 110 | 0 (sin espacio) | 0 (rama por necesidad: H.12) |
| El lector, en el gradiente | 575 | 0 (sin espacio) | 0 (nutritivo ambiguo: H.13) |
| El lector, en la rama por necesidad | 0 (rama sin necesidades) | 0 | **727** (857 propuestas «… (recordada)») |
| El borrado reaferente | 219 (278 entradas) | 0 (sin campo visual) | 0 (ver abajo) |

**En Crafter el borrado reaferente no actúa.** El adaptador no entrega `cuerpo["casillas"]`, así que `Cuadricula.percibidas` da None (`ida/cuerpos/cuadricula/__init__.py:96-101`). Sin campo visual solo se marca (H.12, punto 3). Lo recordado en Crafter se olvida solo por desplazamiento, efecto nulo, otra clase o sueño. Habría que tenerlo en cuenta si se mide el aprovechamiento.

### 10.4 Inventario por ejecución (10 vidas por prueba y semilla, 0 latidos cortados; `iter3/medicion/inventario/`)

- **Solo la comparación:** 18/18 ficheros idénticos a `main`.
- **Las dos encendidas:** 18/18 idénticos a las dos encendidas de la iteración 2. En las pruebas de la fase 1, ni el lector ni la comparación corregida cambian nada.
- **Las dos encendidas, frente a `main`:** cambia todo salvo el instinto de MiniGrid, como en las iteraciones 1 y 2.

### 10.5 El hito en el laboratorio (`hito/analiza_hito.py`; `iter3/medicion/hito/`; 0 latidos cortados)

| Puerta | Predicción (H.13) | Medido |
|---|---|---|
| (a) K̄_R(1,0) | 1,00 | +1,012, aparece |
| **(b) ΔK_R > 1,25** | **+2,54** | **+2,518, p = 0,0: pasa** (K_R,med rama 2,521; `main` 0,003) |
| (c) C_carga / C_demora | +0,29 / +0,38 | +0,283 / +0,376, aparecen |
| (e) memoria apagada, comparación encendida | idéntica a B1 | 10/10 por semilla y mundo (§10.1) |
| D6 | — | cumple tras la estratificación (abajo) |
| Curva de demora (información) | — | rama 1,0 en D = 0, 4 y 48; `main` −0,01, 0,00 y 0,00 |
| PI (información) | +0,118 | +0,059, aparece |

**D6.**
- **Primero, frente a B1:** la celda (1,48) se sale de M_A = 0,0333 en los anulados. La rama anula menos: 0,0083 frente a 0,0437, una diferencia de −0,0354. B1 no registra el valor de W al empezar la muestra, así que no se podía estratificar.
- **Según la regla** (DISENO, D6.2, y `analiza_hito.py`), hace falta `main` medido con ese registro: la ablación por identidad, con la memoria apagada y 60 vidas por semilla (`iter3/medicion/d6/`). Es idéntica a B1 en 60 de 60 vidas en las dos semillas (`identidad_rd.py`).
- **Con ella** (`hito_laboratorio_d6.json`), la diferencia estandarizada de la celda es −0,013, dentro de M_A, y D6 cumple. Por la regla, la diferencia bruta se atribuye a que la rama valora más la W (0,78 frente a 0,67 al abrir la respuesta), con esa cautela.
- **D6.3:** 0 anulados en 1237 muestras con alguna W cebada con entrada viva, frente a 9 de 1643 sin ella.

**Cámara** (información; `iter3/medicion/hito/camara.json`): ΔK_R +3,376, C +0,160, PI +0,017 (no aparece); anulados 0,033 frente a 0,255. Es la cifra de las iteraciones 1 y 2: en la cámara no actúa nada de lo nuevo.

### 10.6 La regresión de la fase 1: falla

**Cómo se midió** (`iter3/medicion/regresion/`; `lanzar.sh` y `ordenes.txt`):
- `laboratorio.py ejecutar ... --vidas 30` por semilla (31 y 32), es decir 60 vidas por prueba, con plazo lógico 40 y 0 latidos cortados en las 44 corridas;
- la rama en `3a59a5e` y `main` en el worktree de `38412e0`;
- con la estructura del paso 0d: IdA, la ablación sin R2 en la elección y la referencia al azar en la extinción. La referencia se ejecutó solo en la rama y se copió a la carpeta de `main`, porque no depende del árbol;
- las pruebas son las que cambian según el inventario. El instinto de MiniGrid no cambia, así que vale por identidad.

**El criterio** (DISENO, D8, regla b): los mismos veredictos y al menos el 50 % de cada magnitud.

| Prueba | Veredictos, rama / `main` | Magnitud mínima rama/`main` | |
|---|---|---|---|
| MiniGrid, extinción | iguales (aparecen los tres) | 0,99 | cumple |
| MiniGrid, extinción con elección (IdA y sin R2) | iguales | 0,66 (recuperación, pausa larga frente a corta: +0,150 frente a +0,228) | cumple |
| Cámara, extinción con elección (IdA y sin R2) | iguales | 0,94 | cumple |
| **Cámara, extinción** | **adquisición: no aparece / aparece**; extinción y recuperación iguales | subida en A: **0,000** frente a +0,275 | **falla** |
| **MiniGrid, olvido** | **olvido: no aparece / aparece; ahorro: no aparece / aparece** | olvido 0,000 frente a +0,233; ahorro 0,000 frente a +0,750 | **falla** |
| **Cámara, olvido** | olvido: no aparece en las dos; **ahorro: no aparece / aparece** | ahorro 0,000 frente a +1,550 | **falla** |
| Cámara, apetito específico | iguales (aparece) | 1,01 | cumple |
| Cámara, instinto | iguales (ventaja no aparece; flexibilidad aparece) | 1,00 | cumple |

«INSTRUMENTO: NO VALE» sale igual en la rama y en `main`: falta el lote de sintéticos, como en el paso 0d. Los veredictos se leen por firma en `res_*/*.json`.

**Lo que dicen los datos** (cifras de `res_rama` y `res_main`):
- **Cámara, extinción:**
  - la adquisición es la conjunción de dos condiciones (`herramientas/laboratorio_estadistica.py:172-185`): responder más al dispensador que al control, y que la tasa suba a lo largo de A (A_fin − A_ini);
  - en la rama, A_ini = A_fin = 1,0 en las 60 vidas: IdA responde al máximo desde la primera ventana de A y la tasa no puede subir. En `main`, la subida es +0,275;
  - la discriminación frente al control es 1,0 en las dos.
- **Olvido (los dos mundos):**
  - T_ini en la condición «largo» es 1,0 en la rama, frente a 0,767 (MiniGrid) y 0,95 (cámara) en `main`: la rama no olvida en el intervalo largo;
  - L_A, los ensayos hasta el criterio en la adquisición, es 1,0 en la rama, frente a 1,75 y 2,55 en `main`: sin margen para el ahorro.
- **El origen:**
  - en la cámara no actúan ni el lector ni la comparación (contadores a 0);
  - con la memoria apagada, todo es idéntico a `main` (inventario, solo la comparación);
  - con las dos encendidas, el inventario es idéntico al de la iteración 1.
  
  El cambio viene, pues, de la memoria de trabajo de la iteración 1 (el registro y la lectura en `Valoracion`), no de lo añadido en las iteraciones 2 y 3. La regresión no se había medido antes porque las iteraciones 1 y 2 pararon en el hito.

**Interpretación (no verificada con trazas):**
- Lo activo no decae con el tiempo (`ida/nucleo/memoria/activo.py`, docstring: «Sin decaimiento en el tiempo»). Tras la primera comida, la entrada sube el `nutritivo` de esa pieza a v + (1 − v)·a, que con a = 1 vale 1.
- Eso daría la adquisición en un ensayo (A_ini = 1, L_A = 1).
- También daría la retención a lo largo del intervalo largo del olvido, si en él no hay sueño, efecto nulo ni desplazamiento.
- Una memoria de trabajo biológica decae en segundos (la actividad persistente prefrontal de Funahashi y colaboradores, 1989, que cita el propio Componente). Que retenga a lo largo del intervalo largo del olvido no es plausible.
- No he comprobado con una traza que la entrada siga viva al empezar T en la condición «largo».

### 10.7 D18 y D20

- **Componentes, estrategias, piezas propias y parámetros:** ninguno nuevo; `tests/test_trinquete_mundos.py` y `tests/test_mapa_componentes.py` pasan.
- **Lo nuevo:**
  - un método en la sección (`recordadas`);
  - una lectura en `Valoracion` (`recordadas` y `_nutritivo_sin_ambiguedad`);
  - una en `Alimentarse` (`_recordada`);
  - la separación de `_hacia_pos`.
  
  Reutiliza `DESEABLE`, `SATISFACE_MIN`, `alcance_gradiente` y `VALOR_NUTRITIVO`. Rasgo del arquetipo que lo modula: ninguno.
- **D20, la auditoría de generalidad:**
  - el código nuevo de la base (`ida/nucleo/memoria/activo.py`, `ida/s1/comun.py`, `ida/s1/sentir/valoracion.py` y `ida/s1/reaccionar/estrategias/alimentarse.py`; 77 líneas añadidas y 6 quitadas desde `75fee34`) no nombra ningún mundo;
  - el criterio de ambigüedad lee las necesidades que declara el `Perfil`. Lo que separa Crafter de MiniGrid es lo que el mundo declara, no un nombre;
  - `tests/test_pureza.py` pasa.

### 10.8 Preguntas para el director

1. **El hito pasa con el lector, pero la regresión de la fase 1 falla** por la memoria de trabajo de la iteración 1: la adquisición en un ensayo y la ausencia de olvido en el intervalo largo (§10.6). ¿Cómo sigue el paso? Decide el autor.
   - Una vía que no he medido es que lo activo decaiga con el tiempo, como la actividad persistente que lo fundamenta. Sería un cambio del mecanismo y, por tanto, una iteración nueva.
2. **Lo que queda sin ejecutar:** el humo, la variante reservada 5090–5099 (sin gastar) y el aprovechamiento en Crafter.
   - Para el aprovechamiento, la línea base C2 del paso 0b ya no vale para `main`: los pasos 0c y 0d, fusionados después, cambiaron la conducta. Habría que medir `main`, la rama y la ablación (9 corridas de 230 000 pasos, una noche).
   - En Crafter el lector actúa (727 latidos en la corrida corta), pero el borrado reaferente no, por falta de campo visual (§10.3).

## 11. Iteración 3, «opción B» (DISENO, H.14): pasan los pasos 1 a 10 del orden; Crafter, SIN MEJORA (18/12/2026)

> La memoria sesga la competición entre candidatos (orden: v + (1 − v)·a) y no el valor con el que se decide responder (umbral: v); decae con τ = 150 latidos como cota superior. Se midió una sola vez, en el orden del director, parando en el primer fallo. **No ha fallado nada:** el hito pasa en el laboratorio y en la variante reservada, la regresión de la fase 1 da resúmenes idénticos a `main` y el humo cumple. **Queda el paso 11** (el aprovechamiento en Crafter, unas 4 h, de noche): el lanzador y el análisis están escritos y en commit antes de medir. Me paro aquí, en un punto limpio, por el cambio de PC del mediodía. **Paso 11 (18/12/2026, PC2): SIN MEJORA en Crafter** (§11.17). La vida y la Score de la rama no se distinguen de las de `main` y las dos cumplen su no inferioridad. La atribución a la memoria no aplica.

### 11.1 Lo hecho, en el orden del encargo

| Paso | Qué | Resultado | Dónde |
|---|---|---|---|
| antes de medir | Simulación (`iter3/sim_mt3.py`, 20 réplicas × 60 vidas) | ΔK_R +2,222, (b) 20 de 20, C_demora aparece 20 de 20 (> 1,5: se sigue) | `iter3/sim/`; H.14.5 |
| 1 | Código y tests | pytest 2401 passed; ruff y mypy 2.5.0, sin errores | `5f02700`, `62b7332` |
| 2 | P1 (los dos interruptores apagados) y (e) | EQUIVALENCIA: OK; (e) idéntica a B1 en 40 de 40 vidas (10 por semilla y mundo) | `opcionB/medicion/p1`, `e` |
| 3 | Contadores (3 vidas por mundo; Crafter, 20 000 pasos) | cada regla actúa donde debe (§11.3) | `opcionB/medicion/contadores` |
| 4 | Identidad de las pruebas de la fase 1 (10 vidas por prueba y semilla, hashes) | **18 de 18 idénticas a `main`** | `opcionB/medicion/inventario` |
| 5 | Regresión rápida | no hay ninguna prueba que ejecutar: ninguna cambió en el paso 4 | — |
| 6 | Hito en el laboratorio (120 vidas pareadas con B1) | **pasa** (§11.4) | `opcionB/medicion/hito` |
| 7 | Cámara (información) | §11.5 | `opcionB/medicion/hito/camara.json` |
| 8 | Regresión completa de la fase 1 (30 vidas por semilla, 60 por prueba) | **los 8 resúmenes, idénticos a `main`** (§11.6) | `opcionB/medicion/regresion` |
| 9 | Humo (PUERTAS 8.4, modificado el 17/12/2026) | **cumple** (§11.7) | `opcionB/medicion/humo` |
| 10 | Variante reservada 5090–5099, una sola vez | **pasa (b) y (c)** (§11.8) | `opcionB/medicion/variante` |
| 11 | Aprovechamiento en Crafter (3 semillas × 230 000 pasos, `main` y la rama) | **SIN MEJORA** (§11.17): ninguna medida mejora ni empeora; la ablación no aplica | `opcionB/medicion/crafter` |

Todas las corridas: plazo lógico 40, **0 latidos cortados** y árbol limpio. Como mucho 3 procesos. pytest no se ejecutó a la vez que ninguna medición. `main` es el worktree en `38412e0`, sin cambios desde la iteración 1. Lo que se reutiliza de `main` (B1, el inventario de la iteración 1 y la regresión de la iteración del lector) es de ese mismo commit.

### 11.2 El código (DISENO, H.14.4)

- **`Activo`:** la activación es la de la recencia por exp(−edad/τ), con τ = `Proposicion.TAU_OLVIDO` = 150 (`ida/nucleo/memoria/proposiciones.py:378`). `activacion`, `activaciones` y `recordadas` reciben el latido.
- **`Valoracion`:**
  - las cosas vuelven a `nutritivo` = v;
  - el lector entra en el gradiente solo si hay algo deseable a la vista, y con su v;
  - `orden_cosa` y `orden_lugares`: con dos o más fuentes y alguna entrada activa entre ellas, el valor sesgado; si no, el rasgo. Por eso, con una sola fuente, la decisión es la de `main`.
- **Los puntos de orden de la tabla H.14.3:**
  - `_destino_comida`, `SeguirEnMovimiento` y `ComerLoNutritivo` eligen con el orden y exigen el umbral con el rasgo;
  - `Alimentarse` usa el orden al alcance, a la vista y en `_vale_mas_lejos`;
  - la rama por necesidad ordena con clave + (1 − clave)·a. En ella, lo recordado solo compite si hay algo visible que satisface el impulso: `_recordada` ya no hace elegible ACERCARSE.
- **`RecordarComida`:** sin nada deseable en la percepción, si decide ir con sus condiciones de `main`, compara su destino, v·(1 − d/alcance), con las entradas recordadas. Si gana una entrada, va hacia ella. La fuerza no cambia.
- **Tests nuevos:**
  - con un solo candidato, la decisión es la de `main`;
  - con varios, lo recordado gana a igual valor;
  - las piezas del lector pasan los umbrales con v;
  - sin nada a la vista, no hay destino;
  - `RecordarComida` solo ordena;
  - el decaimiento: a los 750 latidos ya no gana a lo visto una casilla más cerca;
  - en la cámara, lo activo no toca el umbral y decae con la edad real.

  `tests/test_valoracion.py` vuelve a su versión de `main`: la valoración de Crafter vuelve a ser idéntica a la de `main`.
- **Un fallo encontrado al medir y corregido antes de medir nada:** `laboratorio_rd.entrada_viva` (el registro de D6) llamaba a `activaciones` con la firma anterior. Las cuatro primeras corridas de (e) abortaron al arrancar y no dieron datos. Se corrigió en `62b7332`, con un test, y se repitieron.

### 11.3 Contadores (latidos en que actúa cada regla; semilla 31; 0 latidos cortados)

| Regla | Laboratorio (3 vidas) | Cámara (3 vidas) | Crafter (20 000 pasos, 72 episodios) |
|---|---|---|---|
| Comparación (`_vale_mas_lejos` da True) | 112 | 0 | 0 |
| Competición sesgada entre lugares (`_fuentes`) | 866 | 0 | 0 |
| `_destino_comida` elige otro lugar que con la clave de `main` | 228 | 0 | 0 |
| `orden_cosa` difiere del rasgo | 903 | 198 | 0 |
| El lector en el gradiente | 448 | 0 | 0 |
| El lector en la rama por necesidad (candidato / propuestas que ganan) | 0 / 0 | 0 / 0 | 604 / 216 |
| `RecordarComida` ordena su destino | 0 | 0 | 75 |
| Borrado reaferente (latidos / entradas) | 215 / 274 | 0 / 0 | 0 / 0 |

En Crafter, el borrado reaferente no actúa, porque no hay campo visual (PENDIENTES, F2-6). La comparación y el gradiente tampoco actúan, porque «nutritivo» es ambiguo.

### 11.4 El hito en el laboratorio (`hito/analiza_hito.py minigrid ... rd_minigrid_ob ... rd_minigrid_ida_b1 60`)

| Puerta | Predicción (H.14.5) | Medido |
|---|---|---|
| (a) K̄_R(1,0) | ≈ 1 | +0,997, aparece |
| **(b) ΔK_R > 1,25** | **+2,22** | **+2,467, p = 0,0: pasa** (K_R,med rama 2,469; `main` 0,003) |
| (c) C_carga / C_demora | +0,11 / +0,44 | +0,284 / +0,394, aparecen |
| (e) | idéntica a B1 | 40 de 40 (§11.1) |
| D6 | — | **cumple frente a B1**, sin estratificar (anulados medios: rama 0,009, `main` 0,016) |
| Curva de demora (información) | — | rama 0,985, 0,974 y 1,0 en D = 0, 4 y 48; `main` −0,012, 0,002 y 0,002 |
| PI (información) | +0,058 | +0,043, aparece |

- **D6.3:** 10 anulados en 1271 muestras con alguna W cebada con entrada viva, frente a 16 en 1609 sin ella.
- **Valor de W al abrir la respuesta:** rama 0,779, `main` 0,666.
- **Frente a la predicción:** C_carga sale mayor que lo simulado (+0,284 frente a +0,110). No lo he diagnosticado.

### 11.5 La cámara (información; `hito/camara.json`)

- ΔK_R +3,282 (iteración con el lector: +3,376); (a) +0,724.
- C_carga −0,035 y C_demora −0,081: no aparecen (antes, C +0,160). PI +0,252.
- **Anulados:** 0,089 en la rama frente a 0,255 en `main`, con D6 fuera en 7 celdas.
- **La previsión era que esta predicción secundaria probablemente desaparecería (H.14.6). No desaparece:** la rama sigue anulando menos.
- En la cámara la opción B sí actúa: `orden_cosa` difiere del rasgo en 198 latidos de 3 vidas, aunque ninguna prueba de la fase 1 cambia (§11.6).
- No he diagnosticado por qué anula menos. No es por el umbral, que ya no cambia. Queda como pregunta (§11.11).

### 11.6 La regresión de la fase 1

- **Cómo se midió:**
  - las 24 corridas de la rama de la iteración anterior, con la misma orden (`opcionB/medicion/regresion/lanzar.sh`), 30 vidas por semilla y la referencia al azar;
  - los resúmenes, con `laboratorio.py resumen` por prueba y mundo;
  - `main`: las corridas y los resúmenes de `iter3/medicion/regresion/` (`38412e0`).
- **Resultado:** los 8 resúmenes (MiniGrid: extinción, extinción con elección y olvido; cámara: extinción, extinción con elección, olvido, apetito específico e instinto) son **idénticos a los de `main`** en todos sus campos, salvo el commit y la fecha. Se comparan los JSON campo a campo.
- Por tanto, mismos veredictos y magnitud 1,0 en todo. **Se cumple la previsión de H.14.6:** identidad con `main` en las pruebas de una sola fuente, sin ninguna excepción de veredicto.

### 11.7 El humo (PUERTAS 8.4, modificado; `humo/`)

| Crafter, sin herencia, 20 000 pasos | Score rama | Score `main` | rama / `main` | Logros que `main` consigue en ≥ 3 episodios y la rama pierde |
|---|---|---|---|---|
| 31 | 19,86 | 20,27 | 0,980 | ninguno |
| 32 | 23,93 | 23,89 | 1,002 | ninguno |
| 33 | 19,07 | 19,53 | 0,976 | ninguno |

**MiniGrid** (niveles 1 a 3, semilla 31, 50 episodios, con y sin manual; 30 tareas): 0 pp de diferencia en todas. En 29 de ellas los episodios son iguales a los de `main`. Empty-8x8 con manual difiere en algún episodio, con el mismo 100 % de éxito. **Cumple.**

### 11.8 La variante reservada (5090–5099, 12 vidas por semilla, rama y `main`; una sola vez)

`analiza_hito.py minigrid ... rd_minigrid_var ... 12 ... --variante`; 120 vidas pareadas; 0 latidos cortados.

- (a) +0,992;
- **(b) ΔK_R +2,442, p = 0,0: pasa** (K_R,med rama 2,418; `main` −0,023);
- **(c) aparece:** C_carga +0,299, C_demora +0,411;
- D6 cumple; PI +0,056.

Las semillas 5090–5099 quedan gastadas.

### 11.9 El aprovechamiento en Crafter (paso 11): lo preparado antes de medir (resultado en §11.17)

- **Lanzador:** `opcionB/medicion/crafter/lanzar.sh` con `ordenes.txt`: `main` (worktree `38412e0`), la rama y la ablación (`interruptores.py 0 1`), en las semillas 31–33, 230 000 pasos, con la orden de C2 del 0b.
- **Corrección antes de medir (18/12/2026):** el análisis seguía el DISENO del 0b (§6.1); se alinea con la HOJA (fila 2, dos medidas con Holm). No se ha ejecutado ninguna orden del paso 11.
- **Análisis:** `analiza_crafter.py`, escrito antes de medir. Las puertas están en el DISENO, H.14.8.
- **Puertas (HOJA, fila 2; el margen de la vida, del 0b, §6.3):**
  - **dos medidas principales, rama frente a `main`:**
    - la duración de la vida: Mann–Whitney sobre el logaritmo, bilateral, con la diferencia de Hodges–Lehmann y su IC 95 % de Moses;
    - la Score: Δ con el IC 95 % del bootstrap pareado y estratificado de D17. Esa herramienta no tiene p para la Score ni permutación; la p bilateral sale del mismo bootstrap, con su `ee`: p = 2·(1 − Φ(|Δ| / ee));
    - Holm sobre las dos p, con α = 0,01 para la familia;
  - **no inferioridad:** la vida, límite inferior del IC de la diferencia en logaritmo ≥ log(0,96); la Score, Δ ≥ −0,3 pp e IC inferior ≥ −1,0 pp;
  - **veredicto:** EMPEORA si alguna no cumple su no inferioridad (el paso PARA); MEJORA si al menos una mejora (p de Holm < 0,01 y diferencia > 0) y la otra no empeora; SIN MEJORA si ninguna mejora y ninguna empeora;
  - **SIN MEJORA es un resultado posible que no es un fallo del mecanismo** (ya validado en el hito): la opción B solo ordena entre candidatos, el borrado reaferente no actúa en Crafter y el cuello de botella son los zombis (fase 3);
  - **atribución a la memoria:** si hay MEJORA, la misma prueba frente a la ablación; se atribuye a la memoria si también da MEJORA;
  - **información:** la razón geométrica, los logros con McNemar y Holm, las vidas en el límite y los latidos cortados.
- **Riesgo de la no inferioridad de la vida** (aproximado, con los supuestos del 0b, §6.3): si las dos versiones son iguales, la probabilidad de un EMPEORA por la vida es de unos 0,05; si la rama vive un 1 % menos, de unos 0,23 (DISENO, H.14.8).
- **Comprobación sin ejecutar Crafter:**
  - `test_analiza_crafter.py`: 9 casos con vidas inventadas, a la escala del 0b (800 vidas por semilla, desviación del logaritmo 0,385, logros emparejados), para MEJORA (por la vida y por la Score; atribuida y no atribuida), EMPEORA (por la vida, y por la Score con la vida mejor) y SIN MEJORA. Pasan los 9 (`python -m pytest -q datos/evaluacion/fase2_paso2/opcionB/medicion/crafter`, 103 s);
  - con los JSON del humo (unas 210 vidas por versión) el análisis funciona y da EMPEORA: con tan pocas vidas el IC de la vida es más ancho que el margen del 4 %. El humo no es la medición.
- **Tiempo:** unos 83 min por ejecución, a 435 s por cada 20 000 pasos en el humo. Son 3 tandas: unas 4,2 h.
- **Cómo lanzarlo:** desde la raíz, `bash datos/evaluacion/fase2_paso2/opcionB/medicion/crafter/lanzar.sh datos/evaluacion/fase2_paso2/opcionB/medicion/crafter/ordenes.txt`. Hace falta el worktree de `main` en `F:/code/tmp/encargo27/wt_main`. Después: `analiza_crafter.py F:/code/tmp/encargo27/opcionB/crafter <salida.json>`.

### 11.10 D18 y D20

- **Componentes, estrategias, piezas propias y parámetros:** ninguno nuevo; τ reutiliza `TAU_OLVIDO_LATIDOS`. `tests/test_trinquete_mundos.py`, `tests/test_mapa_componentes.py` y `tests/test_pureza.py` pasan.
- **Lo nuevo frente a la iteración con el lector** (`3a59a5e..HEAD`, `ida/`: 7 ficheros, 251 líneas añadidas y 87 quitadas):
  - en `Valoracion`: `sesgada`, `activacion_de`, `orden_cosa`, `_fuentes`, `orden_lugares` y `orden_lugar`;
  - en `Activo`: `_a`;
  - en `RecordarComida`: `_ordenar`.

  Rasgo del arquetipo que lo modula: ninguno.
- **D20, la auditoría de generalidad:** lo añadido en la base no nombra ningún mundo (búsqueda en el diff). La ambigüedad de «nutritivo» y el `nutritivo` hecho por el mundo se leen del `Perfil` (`necesidades` y `rasgos_declarados`).
- **Un cambio de estructura que conviene revisar:** por primera vez, S2 (`recordar_comida.py`) y S3 (`comer_lo_nutritivo.py`) importan de `ida.s1`: `Valoracion`, `_hacia_pos`, `Aliestesia` y `SATISFACE_MIN`. DISENO_COMPONENTES lo permite (S1–S3 al mismo nivel, línea 95), pero hasta ahora no se hacía.

### 11.11 Preguntas para el director

1. **El paso 11** (el aprovechamiento en Crafter, unas 4,2 h) está preparado. ¿Se lanza esta noche desde el PC nuevo, con el worktree de `main` en `38412e0`?
2. **La cámara:** la rama sigue anulando menos (0,089 frente a 0,255), aunque se preveía que esto desaparecería. Es información, no puerta. ¿Hace falta un diagnóstico de solo lectura antes de fusionar?

### 11.12 Diagnóstico de la cámara (respuesta del director, punto 1; solo lectura): la explicación es la legítima

**Pregunta:** la rama anula menos que `main` (255 frente a 734 de 2880 ensayos de prueba; en los previos, 43 frente a 43). ¿Se equivoca menos y devalúa menos W (legítimo), o algún punto de umbral lee el valor con la memoria (fallo de la opción B)?

**1. `main` con el registro.** B1 no guarda el valor de W al abrir la muestra. Se midió la ablación de la cámara (`interruptores.py 0 1`, 60 vidas por semilla; `diag_camara/ordenes_ablacion.txt`), que es idéntica a B1 en 120 de 120 vidas (`identidad_rd.py`).

**2. El valor de W ensayo a ensayo** (`diag_camara/valor_w.py` y `valor_w.txt`; 2880 ensayos de prueba pareados por semilla, vida y ensayo):

| Ensayos | n | W al abrir la muestra: rama / `main` | Por debajo de 0,5: rama / `main` |
|---|---|---|---|
| todos | 2880 | 0,488 / 0,247 | 993 / 2238 |
| la rama recoge y `main` anula | 617 | 0,435 / 0,190 | 153 de 226 / **617 de 617** |
| la rama anula y `main` recoge | 138 | 0,275 / 0,230 | 138 / 86 |

- En los 617 ensayos en que la rama recoge y `main` anula, `main` no cree nutritiva la W (confianza < 0,5). Así, `nutritivo` = 0 (`Valoracion.cree`) y la muestra pasa casi entera «sin candidatos»: 8290 latidos frente a 30 de Alimentarse (`latidos_muestra`).
- Al abrir la respuesta, el valor de W es 0,595 en la rama y 0,413 en `main`.

**3. Por qué la rama devalúa menos:** se equivoca menos en la respuesta. Son 906 errores frente a 2984, es decir 0,13 por elección frente a 0,51. Cada error es un COMER sin efecto que refuta NUTRITIVO (fase 1, paso 1). El valor de W al final de la vida es 0,48 en la rama y 0,20 en `main`. Menos errores salen del orden (la memoria elige la caja cebada), y eso protege la creencia de la que depende el umbral. Es un efecto indirecto, por la experiencia, no una lectura del valor con la memoria.

**4. La traza de solo lectura** (`diag_camara/traza_umbral.py`; 10 vidas de la cámara, semilla 31; las 10, idénticas a las medidas por `identidad_rd.py`; `traza/traza.json`):

- **El rasgo `nutritivo` de cada cosa es v en todos los latidos:** 9948 cosas comprobadas, 3545 con entrada en lo activo, **0 distintas** de v (`VALOR_NUTRITIVO` si `Valoracion.cree`, si no 0). Todo lo que decide si se responde lee ese rasgo: `_nutritivo` ≥ 0,3, `comestible` y `_destino_comida` > 0.
- **Quién lee lo activo**, sin contar la propia comprobación de la traza: solo `ida/s1/comun.py:148` (el orden de `_destino_comida`) y `ida/s1/reaccionar/estrategias/alimentarse.py:423` y `:441` (las claves de `mejor` entre lo que está al alcance). Los tres son puntos de orden.
- **Los sorteos:** 10 464 del hábito (p de 0,18 a 0,77, `valor_accion`), 36 del primer contacto (p = 1) y 3781 del olvido (p ≤ 0,09). **Ninguno lee lo activo.**
- **El camino de COMER en la muestra:** 252 «comer cuenco» (la W creída: el umbral con v), 99 «comer cuenco (hábito)» (el valor de la acción) y 1 «probar cuenco».
- Los 153 ensayos en que la rama recoge con la confianza por debajo de 0,5 van por el hábito o por el primer contacto: los dos leen la memoria procedural, no lo activo. El hábito de la rama es más alto porque ha comido más.

**Conclusión:** ningún punto de umbral lee el valor con la memoria. La cámara anula menos porque la rama se equivoca menos y conserva la creencia en W. **No es un fallo de la opción B.** La previsión de H.14.6 («probablemente desaparece») fallaba porque solo contaba el efecto directo del valor y no el de la experiencia.

### 11.13 Diagnóstico de C_carga (respuesta del director, punto 2; solo lectura e informativo)

**Las celdas** (K_R/k con D = 4), con C_carga = la media de las cargas 1 y 2 − la media de las cargas 4 y 6:

| Celda | (1,0) | (1,4) | (1,48) | (2,4)/2 | (4,4)/4 | (6,4)/6 | C_carga |
|---|---|---|---|---|---|---|---|
| Medido (`hito_laboratorio.json`) | 0,985 | 0,974 | 1,0 | 0,807 | 0,741 | 0,471 | **+0,284** |
| Simulado (`iter3/sim/lab_opcionB.txt`) | 0,53 | 0,71 | 1,00 | 0,63 | 0,67 | 0,45 | **+0,110** |

**La pendiente por carga del dato real** (`diag_carga.py` y `diag_carga.txt`):
- **La capacidad:** con carga 6 caben 4 de 6 entradas. El acierto por orden de recogida con carga 6 es 0,48, 0,55, 0,80, 0,89, 0,90 y 1,0 (`acierto_por_orden_recogida_carga6`): las dos primeras recogidas, desplazadas, se aciertan menos.
- **La recencia:** al abrir la respuesta, la entrada más antigua que cabe tiene una activación de 0,96 con carga 1, 0,67 con carga 2 y unos 0,20 con cargas 4 y 6.
- **El decaimiento con τ = 150 pesa poco con D = 4:** la edad de la primera recogida al abrir la respuesta va de 6 a 39 latidos según la carga, porque la muestra dura de 7,6 a 39,9. El factor exp(−edad/150) va de 0,96 a 0,77.

**Por qué la simulación da menos:**
- La diferencia con lo medido está en las celdas de carga baja y demora corta: (1,0), (1,4) y (2,4). En (1,48) las dos dan 1,0, y con cargas 4 y 6 la diferencia es pequeña (0,67 frente a 0,74; 0,45 frente a 0,47).
- Como la simulación acierta más con D = 48 que con D = 0, la causa no es el decaimiento. Algo de la simulación trata peor la carga baja con demora corta.
- **No verificado:** sospecho que es cómo la simulación da la marca de «vuelto a ver» y la vista al abrir la respuesta tras una demora corta (`iter2/sim_mt2.py`, líneas 204–260). No lo he comprobado y no lo arreglo: es informativo.

### 11.14 Nota de estructura: S2 y S3 importan de `ida.s1` por primera vez

- Desde la opción B:
  - `ida/s2/reaccionar/estrategias/recordar_comida.py` importa `Valoracion` y `DESEABLE`, `_hacia_pos` y `SATISFACE_MIN`, y `Aliestesia`;
  - `ida/s3/reaccionar/estrategias/comer_lo_nutritivo.py` importa `Valoracion`.
- Es la dirección de lo superior a lo básico: los sistemas que deliberan leen el valor que da la preatención de S1. DISENO_COMPONENTES la permite (S1–S3 al mismo nivel, `docs/DISENO_COMPONENTES.md:95`).
- En sentido contrario ya había, en `main`, 4 importaciones de S1 a S3, todas de `ida.s3.interpretar.requisito` (`Requisitos`): `ida/s1/comun.py:10`, `ida/s1/reaccionar/estrategias/afrontar.py:21`, `ida/s1/reaccionar/estrategias/proteger.py:14` e `ida/s1/sentir/amenaza.py:66`. Este paso no las cambia. `tests/test_pureza.py` pasa.
- Si el orden pasara a ser una utilidad común, su sitio natural sería `ida/sistemas/` (como `piezas.py`). No lo he movido: no lo pide el encargo.

### 11.15 Para lanzar el paso 11 desde otro PC

- **Todo está en el commit:** `opcionB/medicion/crafter/lanzar.sh`, `ordenes.txt`, `analiza_crafter.py` y su prueba `test_analiza_crafter.py`, y también `iter2/medicion/interruptores.py`, que usa la ablación.
- **`ordenes.txt` no lleva rutas:** cada línea es `CONF NOMBRE SEMILLA`.
- **Las rutas de esta máquina están en `lanzar.sh`. Hay que adaptarlas:**
  - `T=F:/code/tmp/encargo27/opcionB/crafter`: la carpeta temporal de los datos, fuera del repositorio;
  - `R=F:/code/tmp/encargo27/wt_main`: el worktree de `main`. Hace falta uno limpio en `38412e0`, el `main` medido en todo este encargo. Si se usa `origin/main` (`5f84f2b`), solo cambian documentos (§11, fusión) y la conducta es la misma;
  - `PY=/f/code/IdA/.venv/Scripts/python.exe` y `R=F:/code/IdA`: el intérprete y el repositorio de la rama.
- **El análisis** lee `<T>` con las subcarpetas `main/`, `rama/` y `ablacion/`: `analiza_crafter.py <T> <salida.json>`. Se copia a `opcionB/medicion/crafter/` al terminar.

### 11.16 El paso 11 en marcha en el PC2 (18/12/2026): pendiente de resultados

- **PC:** Intel Core i5-7400 a 3,00 GHz, 4 procesadores lógicos, 7,9 GB; Windows 10 Home 10.0.19045; Git Bash 5.3.15.
- **Versiones:** Python 3.15.2, crafter 1.8.3, numpy 2.5.4; mypy 2.4.1 (no 2.5.0; no se ejecutan tests en este paso y no se ha instalado nada). Las tres versiones que se comparan se miden en este mismo PC.
- **Código:** la rama en `d6c496b`; `main` en un worktree limpio en `38412e0`, `C:\Users\aline\Documents\diego\IdA\tmp\encargo27\wt_main`. Desde el worktree, el evaluador importa `ida` del worktree y no del paquete editable del venv: comprobado, y `ida.core.memoria.memoria_trabajo` no existe allí.
- **Lanzador:** copias de trabajo fuera del repositorio. Los ficheros del commit no se tocan.
  - `tmp\encargo27\lanzar_pc2.sh`: frente al blob de `lanzar.sh` solo cambian las 3 líneas de rutas (`T`, `PY` y la de `R`), comprobado con `diff`. La copia de trabajo del repositorio tiene CRLF por `core.autocrlf`, y la copia está en LF, como el blob;
  - `tmp\encargo27\ordenes_pc2.txt`: el blob de `ordenes.txt` sin las 3 órdenes de la ablación, comprobado con `diff`.
- **Comando:**
  - `C:\Program Files\Git\bin\bash.exe -l -c "bash C:/Users/aline/Documents/diego/IdA/tmp/encargo27/lanzar_fondo.sh"`, lanzado con `Win32_Process.Create` para que sobreviva a la terminal;
  - `lanzar_fondo.sh` ejecuta `bash lanzar_pc2.sh C:/Users/aline/Documents/diego/IdA/tmp/encargo27/ordenes_pc2.txt` y escribe en `T/lanzador.log` (`INICIO`, una línea por orden, `LOTE TERMINADO` y `FIN`);
  - cada orden es la del commit: `evaluar_crafter.py --pasos 230000 --semilla S --sin-herencia --vista oficial --manual estricto --perfil Equilibrado --plazo-logico 40 --quiet --salida T/<conf>/crafter_<conf>_S.json`, con `T = C:/Users/aline/Documents/diego/IdA/tmp/encargo27/opcionB/crafter`.
- **Lanzamiento:** 18/12/2026 a las 14:23:28. 6 ejecuciones (`main` y la rama, semillas 31–33) con 3 procesos.
  - Las 3 primeras (`main` 31, rama 31 y `main` 32) acumulan tiempo de CPU (unos 25 s cada 30 s por proceso). Con `--quiet`, el log de cada orden solo se escribe al terminar.
  - **Fin estimado: hacia las 17:10.** Son 2 tandas de unos 83 min con el ritmo del otro PC (435 s por cada 20 000 pasos). En este PC no se ha medido el ritmo de una ejecución larga: la estimación es aproximada.
- **Prueba de arranque** (carpeta aparte, 1 500 pasos, semilla 31; borrada, no cuenta): `main`, la rama y la ablación terminan con salida 0, `plazo_logico` 40,0 y 0 latidos cortados. La ablación registra `MemoriaTrabajo.ACTIVA=False Alimentarse.GANANCIA_NETA=True`.
- **Identidad de la ablación (regla a):** la ablación es idéntica a `main`.
  - Medido con la semilla 31, 3 000 pasos del entorno y las mismas opciones del lanzador, con `evaluar(..., traza=...)`, la traza que usa `--verificar-determinismo`: (episodio, latido, verbo, objetivo) de cada acción.
  - El envoltorio, fuera del repositorio: `tmp\encargo27\prueba\traza_hash.py`. La ablación se ejecuta con `interruptores.py 0 1`.
  - Resultado: `main` y la ablación dan 2 902 acciones, 14 episodios, 0 latidos cortados, el mismo sha256 de la traza (`ab5e1c7812fc6f78a06e4abaf1a8b1ca7b6d1f07a2d44ced4ee3a32f5a6e238f`) y el mismo de los episodios (pasos, Score y logros).
  - Es lo que predice H.12: en Crafter la comparación no actúa, y con la memoria apagada la rama se comporta como `main`. Por eso no se lanzan las 3 órdenes de la ablación, y `main` hace de ablación en el análisis.
  - Límite: la identidad está comprobada en 3 000 pasos de una semilla, no en las 230 000 de las tres.
- **Cómo recibirá `analiza_crafter.py` a `main` como ablación** (sin modificar el script):
  - el script carga cada versión con el glob `<T>/<conf>/crafter_<conf>_<S>.json*` (`cargar`), y la ablación desde `<T>/ablacion/crafter_ablacion_<S>.json*`;
  - se crea `<T>/ablacion/` con copias de los ficheros de `main`, renombradas: `crafter_main_<S>.json.gz` pasa a `crafter_ablacion_<S>.json.gz`, para S = 31, 32 y 33. El contenido no cambia;
  - después: `analiza_crafter.py <T> <salida.json>`. La comparación «rama frente a ablación» da entonces la misma cifra que «rama frente a `main`», y la atribución a la memoria, si hay MEJORA, es la de esa comparación. Las cuentas de `cortados` y `vidas_en_el_limite` de `ablacion` repiten las de `main`.
- **Cómo saber que ha terminado:**
  - `T/lanzador.log` termina con `LOTE TERMINADO` y `FIN`, y tiene 6 líneas `salida=0`;
  - en `T` hay 13 ficheros: en `main/` y en `rama/`, 3 `crafter_<conf>_<S>.json.gz` y 3 `log_crafter_<conf>_<S>.txt` en cada una, más `lanzador.log`;
  - ningún `python.exe` sigue en marcha.
- **Interrupción y relanzamiento (18/12/2026):**
  - la primera tanda terminó con salida 0 hacia las 15:37: `rama` 31 en 4 443 s, `main` 32 en 4 455 s y `main` 31 en 4 459 s. Las tres tienen 230 000 pasos, plazo lógico 40 y 0 latidos cortados;
  - a las 15:37:32–47 arrancó la segunda tanda (`main` 33, rama 32 y rama 33). Sus logs quedaron vacíos y se paró todo el árbol de procesos (bash, xargs y Python), sin `LOTE TERMINADO` en `lanzador.log`. No hubo reinicio, error de aplicación ni detección de Defender;
  - **causa probable (no verificada):** `bash.exe`, lanzado con `Win32_Process.Create`, abre su propia ventana de consola. El autor cerró una ventana de `bash.exe` sin saber que era la medición, y cerrarla termina el árbol;
  - **relanzamiento:** a las 16:42:49, solo las 3 órdenes que faltaban (`tmp\encargo27\ordenes_pc2_resto.txt`, comprobado con `diff` frente a `ordenes_pc2.txt`), con `lanzar_fondo2.sh`, que escribe en `T/lanzador_2.log`. `lanzador.log` se conserva. Las ejecuciones son independientes por semilla y deterministas, y las órdenes son las mismas;
  - **fin estimado:** hacia las 18:00 (una tanda; unos 74 min por ejecución en este PC);
  - **cómo saber que ha terminado:** en `lanzador_2.log`, 3 líneas `salida=0`, `LOTE TERMINADO` y `FIN`. Al terminar hay 14 ficheros en `T`: los 13 de antes y `lanzador_2.log`.

### 11.17 El aprovechamiento en Crafter (paso 11): SIN MEJORA (18/12/2026)

**Comando:** `analiza_crafter.py C:/Users/aline/Documents/diego/IdA/tmp/encargo27/opcionB/crafter <salida>`, el script del commit sin cambios. La salida está en `opcionB/medicion/crafter/analisis_crafter.json` y los datos, en `opcionB/medicion/crafter/datos/`.
- **Ejecuciones:** semillas 31–33, 230 000 pasos cada una, sin herencia, plazo lógico 40, PC2 (§11.16).
- **`main`:** `38412e0`.
- **La rama:** el código de `d6c496b`. Los JSON registran `06dbe58` (semilla 31) y `4d74cd4` (32 y 33) porque el evaluador guarda el HEAD al terminar, y entre medias se subieron los dos commits del §11.16. `git diff --stat d6c496b 4d74cd4` solo cambia `INFORME.md`.
- **Todas las ejecuciones:** árbol limpio, 0 latidos cortados y ninguna vida en el límite de 10 000 pasos. Cada una tardó entre 4 382 y 4 459 s (19,1–19,4 ms por paso).

**Comprobación del lote:**
- `lanzador.log` (la primera tanda: rama 31, `main` 31 y `main` 32) y `lanzador_2.log` (el relanzamiento de las 3 restantes, §11.16) suman 6 líneas `salida=0`, una por ejecución, sin ninguna repetida;
- cada log termina en `Guardado en …`, y cada JSON llega a 230 000 pasos;
- hay 2 logs del lanzador porque se relanzó solo la segunda tanda, no el lote: las 3 órdenes que se habían interrumpido antes de escribir nada.

**Veredicto: SIN MEJORA** (H.14.8). Las dos medidas cumplen su no inferioridad y ninguna mejora con Holm:

| Medida (rama frente a `main`) | Rama | `main` | Diferencia (IC 95 %) | p bilateral | p de Holm | No inferioridad |
|---|---|---|---|---|---|---|
| Duración de la vida (vidas sin la última) | n = 2366; media 291,5; mediana 239,5 pasos | n = 2356; media 292,6; mediana 239,0 pasos | Hodges–Lehmann en log 0,000 (−0,0170, +0,0150), razón 1,000 (0,983–1,015) | 0,914 | 1,000 | cumple: −0,0170 ≥ log(0,96) = −0,0408 |
| Score (bootstrap pareado y estratificado de D17) | 21,576 % | 21,503 % | Δ +0,073 pp (−0,312, +0,476); ee 0,203 | 0,720 | 1,000 | cumple: Δ ≥ −0,3 e IC inferior ≥ −1,0 |

- **SIN MEJORA no es un fallo del mecanismo** (H.14.8), que ya se validó en el hito (§11.4 y §11.8). La opción B solo ordena entre candidatos, el borrado reaferente no actúa en Crafter y el cuello de botella son los zombis (fase 3).
- **La ablación:**
  - con SIN MEJORA, la atribución a la memoria no aplica (`atribuible_a_la_memoria`: null) y no se lanzaron las 3 ejecuciones reales de la ablación;
  - para que el script corriera, la carpeta `ablacion/` llevaba copias byte a byte de los JSON de `main`, renombradas (§11.16). Por eso la comparación «rama frente a ablación» de `analisis_crafter.json` repite la de `main` y no cuenta;
  - la identidad de la ablación con `main` está comprobada solo en la semilla 31 con 3 000 pasos (§11.16), no con las ejecuciones completas.

**Información** (no son puertas):
- **La duración de la vida:**
  - razón de medias geométricas 0,997, con IC 95 % por bootstrap de 0,976 a 1,020;
  - media geométrica: 268,9 pasos en la rama y 269,6 en `main`.
- **La Score por semilla (%):**

  | | 31 | 32 | 33 |
  |---|---|---|---|
  | `main` | 21,55 | 21,58 | 21,33 |
  | rama | 21,50 | 21,61 | 21,57 |

- **Los logros** (22, McNemar con Holm, `evaluar_d17_conducta`):
  - ninguno cambia; la menor p de Holm es 0,660;
  - las menores p sin ajustar: `place_plant` −0,76 pp (0,030), `place_furnace` −0,76 pp (0,05), `make_stone_pickaxe` −0,76 pp (0,054), `collect_sapling` −0,68 pp (0,056) y `defeat_zombie` −1,02 pp (0,063).
- **Las causas de muerte** (`causa_muerte` de cada vida, sin la última):

  | Causa | Rama | `main` |
  |---|---|---|
  | zombi | 69,8 % | 69,2 % |
  | sed | 11,8 % | 11,9 % |
  | hambre | 10,3 % | 11,4 % |
  | flecha | 7,8 % | 7,2 % |
  | otras (lava, esqueleto, desgaste, sin causa) | 0,3 % | 0,4 % |

  Los zombis siguen siendo la causa principal, como en el 0b (71 %).
- **La diferencia mínima detectable y la potencia**, recalculadas con la desviación medida en `main`:
  - la desviación del logaritmo de la duración es 0,3866 en `main` (0,385 en el 0b) y 0,3831 en la rama;
  - con el método del 0b, §6.3 (Wilcoxon con la eficiencia 3/π, α 0,01 bilateral) y n = 2361 vidas por versión (la media de las dos), la diferencia mínima detectable con potencia 0,8 es **4,0 %** (4,01 %), la misma que se preveía;
  - potencia: 0,50 para un 3 %, 0,80 para un 4 % y 0,95 para un 5 %;
  - la diferencia observada (razón 1,000; IC de 0,983 a 1,015) excluye efectos del 4 % en los dos sentidos.
- **Entorno:** PC2. Python 3.15.2, crafter 1.8.3 y numpy 2.5.4; mypy 2.5.0, que instaló el autor tras el lanzamiento (al lanzar era la 2.4.1).
- **D18:** sin cambios en Componentes, estrategias, piezas propias ni parámetros respecto a §11.10. El paso 11 solo mide.
- **Ficheros movidos:** `test_analiza_crafter.py` pasa a `tests/test_analiza_crafter_fase2_paso2.py`, para que lo recoja la integración continua. Solo cambia la ruta del script.

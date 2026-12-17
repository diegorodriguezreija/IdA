# Fase 2 · paso 2 · Lo apagado y el diseño de la memoria de trabajo (encargo 27, con parada)

> Rama `conducta/memoria-trabajo`, desde `origin/main` `38412e0` (17/12/2026; contiene B1, PR #49, y la decisión del autor sobre la cámara, PR #50). Este encargo no escribe el mecanismo en `ida/`. Cada parte se escribe y se confirma antes de la siguiente; lo escrito antes de medir lo dice su commit.

## A. B2 para el laboratorio (antes de cualquier rama con mecanismo)

**Ramas remotas** (`git fetch` y `git branch -r`, 17/12/2026): ninguna tiene un mecanismo de memoria de trabajo de la fase 2. Las que llevan «memoria» en el nombre:

| Rama | Último commit | En `main` | Qué es |
|---|---|---|---|
| `origin/feature/memoria-apagada` | `9b2e440`, 17/11/2026 | sí | reglas de AGENTS para la memoria (bloques E y F apagados) |
| `origin/limpieza/memoria-a-componentes` | `50561a7`, 15/12/2026 | sí | paso 0 de la fase 2, sin cambio de conducta |
| `origin/reorg/a7b-memoria` | `b894107`, 24/11/2026 | sí | especificación de E7 y D7 |
| `origin/mundo/g4b-memoria` | `93c3283`, 06/12/2026 | no | el resolutor de MemoryEnv (G4b), aparcado: «no se fusiona» (HOJA, ramas aparcadas) |

**Regla** (DISENO del 0b, §3.3 y condición 0f; la misma función que dejó escrita `sobre_main/b1/analiza_b1.py` antes de medir B1):
- M = percentil 99 de la mayor diferencia por celda entre dos agentes sintéticos con el mismo proceso. Cada ensayo es un Bernoulli independiente con la tasa por celda de `main` en B1 y el número de ensayos por celda de B1 (120 vidas: 480 ensayos por celda para las anulaciones; los no anulados para las omisiones). 100 réplicas, semilla 0 (`herramientas/laboratorio_estadistica.py:1079-1098`, `rd_margen_tasas`).
- Recálculo: si la tasa de `main` supera la simulada en alguna celda (anulación 0,025; omisión 0,05), el margen se recalcula con las tasas de `main`; si no, se queda el de §3.3 (M_A = 0,031; M_O = 0,049).
- Es una simulación a nivel de ensayo equivalente a la de `sim_rd2.py` para este fin: en `sim_rd2.py` las anulaciones y las omisiones de los nulos también son independientes por ensayo (fallo de recogida 0,01 por posición; omisión de base 0,05).

**Datos:** B1 del laboratorio (`main` `c6ad37b`; `datos/evaluacion/fase2_paso0b/sobre_main/b1/datos/`; semillas 31 y 32, 60 vidas cada una; 0 latidos cortados). Entre `c6ad37b` y `38412e0`, `git diff --stat -- herramientas/ ida/` solo muestra `herramientas/laboratorio.py` (+2 líneas, F2-3), que esta prueba no usa.

**Orden** (17/12/2026, 3 s):

```
.venv/Scripts/python.exe datos/evaluacion/fase2_paso2/b2/margenes_b2.py datos/evaluacion/fase2_paso2/b2/margenes_b2.json
```

| Celda (k, D) | Anulados de `main` (sobre 480) | Omisiones de `main` (sobre los no anulados) |
|---|---|---|
| (1, 0) | 0,0292 | 0,0064 (466) |
| (1, 4) | 0,0229 | 0,0064 (469) |
| (1, 48) | 0,0437 | 0,0000 (459) |
| (2, 4) | 0,0021 | 0,0000 (479) |
| (4, 4) | 0,0000 | 0,0000 (480) |
| (6, 4) | 0,0000 | 0,0000 (480) |

**Resultado:**
- **M_A = 0,0333.** Se recalcula: la tasa de `main` (0,0437 en (1, 48); 0,0292 en (1, 0)) supera la simulada (0,025). Es algo mayor que el 0,031 de §3.3.
- **M_O = 0,049.** No se recalcula: la omisión de `main` (≤ 0,0064) no supera la simulada (0,05). Con las tasas de `main` saldría **0,0107**; se informa, no es la puerta. Que la regla deje un margen cinco veces más ancho que el que darían las tasas de `main` es una pregunta para el autor (§E).
- Lectura de la puerta (§3.2 del 0b): |rama − `main`| ≤ M_A y ≤ M_O en cada celda. En las celdas (4, 4) y (6, 4), donde `main` no anula, la rama puede anular hasta un 3,3 % sin salirse.

## B. Lo apagado (E1, E5 y E6)

### B.1 La elección que hay que alcanzar

En la fase de respuesta del laboratorio hay W de la misma clase («caja») en las 9 posiciones, a distancia de Manhattan 4 del inicio (proximidad 0,67, no al alcance; DISENO del 0b, §2.2). La elección entre ellas se hace así en `main` (lectura del código; el camino concreto en el laboratorio se traza en la parte C, D4):
- **`RecordarComida` está bloqueada:** se anula si hay a la vista algo con `nutritivo` ≥ 0,3 (`ida/s2/reaccionar/estrategias/recordar_comida.py:32`). W creída nutritiva recibe `nutritivo` = 0,6 de `Valoracion` (`ida/s1/sentir/valoracion.py:62,103`).
- **Quien elige es `Alimentarse`**, en el paso ACERCARSE (las W no están al alcance):
  - sin necesidades distinguidas (`_por_necesidad`, `alimentarse.py`, la rama de `actuar`): `_destino_comida` (`ida/s1/comun.py:139-141`), el lugar contiguo con más `nutritivo`; `vista` (`alimentarse.py:377`) solo interviene si hay rechazados al alcance;
  - con necesidades distinguidas: `vista = mejor(...)` sobre las W a la vista, con clave `max(deseo, valor de COMER) × proximidad − peligro` (`alimentarse.py:314-317`), y `_hacia` (`ida/s1/comun.py:121-130`).
- **El `nutritivo` de un lugar** es el gradiente de `Valoracion`: el máximo, entre las cosas con `nutritivo` > 0,1 a las que el lugar acerca, de `nutritivo · (1 − d / alcance)` (`valoracion.py:136-146`). Con todas las W de la misma clase y el mismo `nutritivo`, gana el lugar que más acerca a la W **más próxima**, y los empates los decide el orden de la percepción (`mejor` es un `max`: `ida/sistemas/piezas.py:39-41`; `lugares`: 17-27).
- **Ya al alcance**, COMER: `cerca = mejor(aceptables, nutritivo − peligro)` (`alimentarse.py:371`; con necesidades, 308-310): otra vez la primera en el orden de la percepción.
- Ninguna de estas claves lee la memoria por instancia ni por posición: `Valoracion.cree` y `valor_accion` van por clase (`valoracion.py:72-77,103`; `alimentarse.py:139`).

Así que, para llegar a la elección, un mecanismo tendría que cambiar alguna de estas claves de forma distinta para W iguales en distinta posición, o el orden de la percepción.

### B.2 Inventario de lo apagado (lectura del código)

Interruptores: `MecanismosMemoria` (`ida/nucleo/mundo.py:245-258`), todos apagados en `main`; el laboratorio no los declara (`ida/mundos/minigrid/adaptador.py:231-233`, que además tiene `duerme=False`).

| | E1 `buffer` | E5 `evocacion` | E6 `repaso` |
|---|---|---|---|
| **Qué guarda** | Las piezas de la experiencia reactiva de los canales que no son de sensores (tipo, id, clase, sistema, arousal), puntuadas con arousal + feedback del latido; y el resumen de cada latido (verbo, clase, éxito) en el «día» (`ida/core/latido.py:408-422`; `ida/nucleo/memoria/mecanismos.py:35-48`). Ninguna posición | Nada propio: cada latido emite piezas `Recuerdo` en la Onda (`ida/s2/sentir/recuerdo.py:46-67`): por cada clase a la vista demostrada PELIGROSA; con hambre ≥ 0,35 e impulso nutritivo, por cada clase creída NUTRITIVA (confianza ≥ 0,55), con `donde` = `donde_esta(clase)`, un lugar por clase. Reconsolida: refresca `actualizada` de la proposición y la mete en el búfer diurno (`mecanismos.py:206-219`) | Nada propio: en calma, con ≥ 50 % de potencia libre y sin `Recuerdo` evocados, trae los 2 nodos más fuertes del grafo semántico de los últimos 100 latidos o, si no hay grafo, lo mejor del búfer diurno (`recuerdo.py:32-44`; `mecanismos.py:188-194`), y sube 0,02 la confianza de las hipótesis de su clase (`mecanismos.py:196-204`) |
| **Clave** | Montículo por puntuación; el «día», por latido | `"{clase}\|{relación}"` (`ida/s2/comun.py:20-21`) | El nodo `"{tipo}:{clase}"` (`mecanismos.py:53-56`) |
| **Capacidad** | 256 piezas; entra una nueva si supera a la peor (`mecanismos.py:32,43-46`); 1000 latidos de «día» (33) | Una por clase y relación, solo durante el latido | 2 nodos por latido |
| **Cuándo se lee** | Solo por E2 al dormir (`consolidar_dia`, `mecanismos.py:58-86`; apagado, y el laboratorio no duerme) y por E6 como respaldo (`mecanismos.py:192-193`) | `Valor` (solo si la clase es peligrosa: `ida/s2/interpretar/valor.py:36-41`), `RecordarComida` (`recordar_comida.py:37-39`, después del bloqueo de la línea 32) y `Creencia` de S3 (las clases presentes: `ida/s3/interpretar/creencia.py:37`) | `recientes_para_repaso` lee el grafo (vacío sin E2) o el búfer diurno (vacío sin E1 ni E5) |
| **¿Puede llegar a la elección entre W de la misma clase?** | **No, por construcción.** Nadie lo lee durante la vigilia salvo E6, y lo que guarda no lleva posición; la clave es por pieza, no por instancia a la vista | **No, por construcción.** El único «dónde» es uno por clase (`lugares.py:96-105`, el de `main`) y su único lector con efecto en la navegación, `RecordarComida`, está bloqueado con W a la vista (línea 32). `Valor` solo usa lo peligroso. Puede cambiar la conducta por otras vías: las piezas `Recuerdo` gastan potencia de la Onda, la reconsolidación refresca la confianza de NUTRITIVO de W (y con ella el sorteo del hábito y `Valoracion.cree`), y `Creencia` de S3 ve la clase como presente | **No, por construcción.** Solo, no hace nada: sin E1 ni E2, `recientes_para_repaso` devuelve una lista vacía. Con E1 (o E5, que mete lo reconsolidado en el búfer), sube la confianza de las hipótesis de una clase: el mismo cambio para todas las W |

**Conclusión del inventario:** ninguno de los tres guarda la posición de una instancia ni entra en `_destino_comida`, en `Valoracion` ni en `mejor`. Ninguno puede, por construcción, hacer que IdA prefiera la W donde comió frente a otra W igual. Pero E5 y la combinación de los tres sí pueden cambiar los registros (la potencia, la confianza de W, la creencia de S3); E1 y E6 solos no deberían cambiar nada. Por la regla a, se demuestra ejecutando (B.3).

### B.3 La puerta, fijada antes de ejecutar nada

**Cómo se encienden** (sin cambiar código): `b/ejecutar_mecanismos.py` sustituye `m.perfil.mecanismos` en la instancia del mundo con `dataclasses.replace` tras `laboratorio_rd.crear_mundo`; el `Organismo` toma `mundo.perfil` al nacer (`ida/core/latido.py:64`). Es el precedente de `herramientas/benchmark.py:104`. Añade a cada vida un diagnóstico de solo lectura (`diag_mecanismos`: piezas `Recuerdo` evocadas y de repaso, tamaño del búfer y del día), fuera de `ensayos`. `main` se ejecuta con el mismo guion y `ninguno`.

**Condiciones:** `main`, E1, E5, E6 y E1+E5+E6 (`e156`). Laboratorio, agente `ida`, especificación de la iteración 2 (la de B1), semillas 31 y 32, plazo lógico 40, 3 procesos como máximo. Datos en `F:\code\tmp\encargo27\` y copia final en `b/`.

**Paso 1, identidad (regla a), 10 vidas por semilla:**
- **`main` frente a B1** (el punto 4 del encargo): SHA-256 de `ensayos` y `pasos` vida a vida (`b/identidad.py`) frente a las vidas 1–10 de `rd_minigrid_ida_b1_{31,32}`. Si son 20 de 20 idénticas, B1 vale como `main` para el emparejamiento (regla d). Si no, `main` se mide otra vez, con las mismas vidas que las condiciones, en la misma ejecución.
- **Cada condición frente a `main` del mismo paso:** si las 20 vidas son idénticas, el mecanismo no cambia los registros del aparato: se declara (B.2) y no se mide (su ΔK_R es 0 por identidad: no basta). Si alguna vida cambia, se mide (paso 2).
- El diagnóstico de activación debe mostrar que el interruptor actuó: E1, búfer > 0; E5, `Recuerdo` evocados > 0. Si un interruptor no actúa, se PARA (el montaje estaría mal).

**Paso 2, medida de las que cambian:** 30 vidas por semilla (60), pareadas por semilla y vida con `main` (vidas 1–30). Con `b/analiza_b.py` (`laboratorio_estadistica.rd_resumen`, la condición como agente y `main` como base): ΔK_R = K_R,med(condición) − K_R,med(`main`), con K_R,med la media de K̄_R(k, 4) para k = 2, 4, 6; (b) pasa si Wilcoxon sobre (ΔK_R − 1,25) da p < 0,01 con media > 0.
- **ΔK_R ≥ 1,25 y (b) pasa:** lo apagado basta, provisionalmente (lo confirma el hito con 120 vidas). Se PARA y se informa.
- **ΔK_R < 0,5:** no basta.
- **0,5 ≤ ΔK_R < 1,25:** se amplía esa condición a 120 vidas (60 por semilla) y se juzga con (b).
- **ΔK_R ≥ 1,25 sin que (b) pase con 60 vidas** (el encargo no lo dice; lo fijo aquí, antes de medir): como el caso anterior, se amplía a 120 y se juzga con (b).
- Se exigen 0 latidos cortados en todo el lote. Se informan, sin juzgar, las anulaciones y omisiones por celda frente a `main` con M_A y M_O de la parte A.
- La tabla secuencial de la regla c no está construida (HOJA, regla c: «PENDIENTE DE CONSTRUIR»): tamaño fijo, como dice el encargo.

**Coste estimado:** B1 tardó 372–376 s por cada 60 vidas del laboratorio (≈ 6,2 s por vida). Paso 1: 100 vidas, ≈ 4 min con 3 procesos. Paso 2: como mucho 4 × 60 vidas, ≈ 9 min.

*(Hasta aquí, el commit `022266f`, anterior a cualquier ejecución. Lo que sigue se escribió después de medir.)*

### B.4 Resultado

**Paso 1, identidad** (17/12/2026, de 13:20:34 a 13:25:00, 3 procesos, 10 órdenes con código 0; `b/identidad/`):

```
.venv/Scripts/python.exe datos/evaluacion/fase2_paso2/b/lanzar_b.py F:/code/tmp/encargo27/identidad 10 main,e1,e5,e6,e156 3
.venv/Scripts/python.exe datos/evaluacion/fase2_paso2/b/identidad.py <referencia> <candidato> [10]
```

| Comparación | Semilla 31 | Semilla 32 | Diagnóstico de activación (20 vidas) | Conclusión |
|---|---|---|---|---|
| `main` de hoy frente a B1 (vidas 1–10) | 10/10 idénticas | 10/10 idénticas | — | **B1 vale como `main`** (regla d), también tras F2-3 |
| E1 frente a `main` | 10/10 idénticas | 10/10 idénticas | búfer 256 piezas y día 1000 latidos por vida | Actúa y no cambia los registros: **no se mide** |
| E5 frente a `main` | 0/10 | 1/10 | 7329 y 8122 `Recuerdo` evocados; búfer 256 (lo reconsolidado) | Cambia: se mide |
| E6 frente a `main` | 10/10 idénticas | 10/10 idénticas | 0 repasos (nada que repasar, como predecía B.2) | No cambia: **no se mide** |
| E1+E5+E6 frente a `main` | 0/10 | 0/10 | 7783 y 8125 evocados; 2029 y 2111 repasos | Cambia: se mide |

- 0 latidos cortados en las 100 vidas. El interruptor de E6 actúa: en la combinación repasa.

**Paso 2, medida** (13:26:19–13:33:01, 3 procesos, 4 órdenes con código 0; `b/medida/`; 60 vidas por condición, pareadas con las vidas 1–30 de cada semilla de B1):

```
.venv/Scripts/python.exe datos/evaluacion/fase2_paso2/b/lanzar_b.py F:/code/tmp/encargo27/medida 30 e5,e156 3
.venv/Scripts/python.exe datos/evaluacion/fase2_paso2/b/analiza_b.py F:/code/tmp/encargo27/medida datos/evaluacion/fase2_paso0b/sobre_main/b1/datos 30 <salida>
```

| | `main` (B1, 60 vidas) | E5 | E1+E5+E6 |
|---|---|---|---|
| K_R,med | −0,009 | −0,009 | −0,002 |
| K_R por celda (1,0 · 1,4 · 1,48 · 2,4 · 4,4 · 6,4) | −0,01 · −0,01 · 0,01 · −0,02 · −0,02 · 0,01 | −0,01 · −0,01 · 0,01 · −0,02 · −0,02 · 0,01 | −0,02 · −0,01 · 0,02 · −0,01 · −0,02 · 0,02 |
| ΔK_R frente a `main` (n = 60) | — | **0,000** | **+0,007** |
| (b) | — | no pasa | no pasa |
| Regla de B.3 | — | **no basta** (< 0,5) | **no basta** (< 0,5) |
| Máx. \|Δ anulados\| por celda (M_A = 0,0333) | — | 0,0125 | 0,025 |
| Máx. \|Δ omisiones\| por celda (M_O = 0,049) | — | 0,0002 | 0,0045 |
| Latidos cortados | 0 | 0 | 0 |

- En E5 los registros cambian (las piezas `Recuerdo`, la potencia y la confianza de W), pero K̄_R de las celdas de (b) sale igual que en `main`: la elección entre W no cambia.

### B.5 Conclusión (regla 5.0): lo apagado no basta

- **E1 (búfer diurno)** no servía: guarda piezas por relevancia (arousal + feedback), sin posición, y en vigilia solo lo lee E6. Encendido, no cambia ningún registro del aparato (20/20 vidas idénticas).
- **E5 (evocación)** no servía: lo evocado es por clase (`"{clase}|{relación}"`), su único «dónde» es el de `registrar_donde` (uno por clase), y su único lector con efecto en la navegación, `RecordarComida`, está bloqueado con W a la vista (`recordar_comida.py:32`). Cambia otras cosas (potencia, confianza de W, creencia de S3), pero ΔK_R = 0,000.
- **E6 (repaso)** no servía: sin E1 ni E2 no tiene nada que repasar; con ellos, refuerza hipótesis de una clase, igual para todas las W. Solo no cambia nada; con E1 y E5, ΔK_R = +0,007.
- Lo que falta en los tres, y lo que la parte C tiene que añadir: **una entrada por instancia** (la pieza que evocó el recuerdo, no su clase) y **un camino desde esa entrada hasta la clave con que se elige entre piezas iguales**. Sigue la parte C.
- Coste de la parte B: ≈ 11 min de máquina (4 min 26 s + 6 min 42 s) y 19 s de traza.

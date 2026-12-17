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

## C. El diseño de la memoria de trabajo (lo apagado no basta)

> D1–D4 se escriben y se confirman **antes de simular**. `c/sim_mt.py` ya estaba escrito (commit `293c121`) con los valores de abajo y no se había ejecutado.

### D1. Qué es, dónde vive y qué reutiliza

**Qué es.** Un almacén de lo activo (VISION, §8, idea g): `[id de la pieza evocadora] → [relación evocada, datos]`. Una entrada se crea cuando una acción sobre una pieza tuvo un **efecto valioso**, con el mismo juicio con que el Core lo aprende para la clase (`valioso()`, `ida/nucleo/memoria/proposiciones.py:733-739`, llamado en 749-750 y 758: COMER que hace subir una necesidad nutritiva, u otro verbo que sacia). La entrada guarda la relación (NUTRITIVO; UTIL con el mismo criterio de «cambio observable» de COGER o USAR, `proposiciones.py:665-668`), la clase y el latido. La clave es el **id de la pieza**, no su clase ni un lugar:
- es lo que distingue instancias iguales en los tres mundos: MiniGrid `{clase}_{x}_{y}` en el marco de la odometría (`ida/mundos/minigrid/adaptador.py:376`), la cámara `{clase}_{r}` (`ida/mundos/camara/adaptador.py:129`), Crafter un id por objeto (`ida/mundos/crafter/adaptador.py:435-450`);
- vale para cualquier pieza que el organismo pueda actuar, sin leer `Memoria.donde` ni `MapaCuadricula`. No es un parche de la memoria de lugares (hito (d)): no guarda «dónde está una clase», guarda «esta pieza me dio esto hace poco».
- Índice en los dos sentidos (idea g): por id (para la evocación por lo percibido) y por relación (qué piezas activas prometen NUTRITIVO), este último sin lector en este paso.

**Dónde vive (D7, D6).**
- **Sección nueva de la `Memoria`**, `activo`, con dueño el Componente **`MemoriaTrabajo`** (`CORE.Memoria`, como `Localizacion`: en todos los mundos, sin pasar por `Modulo.ejecutar`, sin coste de plazo ni guillotina; D6). Escribe solo su dueño.
- **Fase `efecto` del gancho `aprender`** (D6): «el dueño de lo que se aprende del efecto de la acción anterior», como `Apetencia` y `Requisito`. Corre solo si hubo acción y con experiencia.
- **Quién la lee: `Valoracion`** (S1 · Sentir, preatentivo; `ida/s1/sentir/valoracion.py`), al valorar cada cosa (98-107). Es el único sitio donde se forma un valor **por pieza percibida**, y de ahí lo toman todas las elecciones entre piezas (D4). Leer es libre (D7). Coste: lineal en lo percibido (una búsqueda por id), como pide la preatención (AGENTS).

**Qué reutiliza y qué no sustituye.**
- **`Localizacion` y `registrar_donde`** (`ida/core/memoria/localizacion.py:34-61`; `ida/nucleo/memoria/lugares.py:96-109`) se quedan como están: siguen siendo el «dónde» por clase de `RecordarComida` y de `acercarse_a_clase` (S3). Sustituirlos ahora cambiaría Crafter por un camino ajeno a la prueba. La HOJA dice que la memoria de trabajo «lo absorbe o lo sustituye»: propongo absorberlo en el paso 4 (la consolidación, de «dónde está» a «dónde suele haber»), con el índice por relación de este almacén como fuente. **Lo decide el autor** (§E).
- **`RecordarComida`** no cambia: con W a la vista está bloqueada (`recordar_comida.py:32`) y no es el camino de la elección (D4).
- **E1, E5 y E6** siguen apagados: B.5 dice por qué no servían. No se reutiliza el búfer diurno (E1) como almacén: su criterio es el de la consolidación nocturna (arousal + feedback, 256 piezas, sin lector en vigilia), no el de lo activo.
- **No se crean piezas** (D18; `tests/test_trinquete_mundos.py`): la evocación modifica el rasgo de la pieza percibida, no emite piezas `Recuerdo`.

**Biología.** Actividad persistente de la corteza prefrontal que mantiene durante la demora la posición recién relevante (Funahashi, Bruce y Goldman-Rakic, 1989, ya citado en la HOJA); lo que se mantiene en la memoria de trabajo sesga la competición entre estímulos a favor de lo que coincide con ello (competición sesgada: Desimone y Duncan, 1995, *Annual Review of Neuroscience*, 18, 193–222; referencia verificada el 17/12/2026; que el sesgo venga de la memoria de trabajo prefrontal consta en fuentes secundarias, no lo he leído en el artículo).

**Rasgo del arquetipo que lo modula (5.0, punto 4):** ninguno en este paso. La capacidad sale de la arquitectura (D2), no de un rasgo; no hay en el arquetipo de IdA un rasgo con referente biológico claro para la amplitud de la memoria de trabajo.

### D2. Capacidad limitada y desplazamiento

**Capacidad C = 4, desde la arquitectura de IdA.**
- IdA ya tiene fijado su foco en 4 elementos: `Regulacion.AMPLITUD_ACCION` = 4, aprobado en G3 (D14, 2/12/2026) con el criterio «memoria de trabajo de unos 4 elementos, Cowan, 2001». La memoria de trabajo es, en el modelo de Cowan, el foco de la atención; usar el mismo número no introduce una cifra nueva.
- Coste: cada entrada se consulta por cada cosa percibida en cada latido (preatención lineal en lo percibido × C); la capacidad acota ese coste.
- **Organismo de referencia: el humano** (el foco de unos 4 fragmentos). Cita verificada el 17/12/2026: Cowan, N. (2001). The magical number 4 in short-term memory: a reconsideration of mental storage capacity. *Behavioral and Brain Sciences*, 24(1), 87–114.
- **La alternativa de la rata** (el radial de 8 brazos, Olton y Samuelson, 1976, título sin verificar, DISENO del 0b §1.4) daría C ≥ 8: por encima de la carga máxima, (c) no se vería. No la propongo.
- Propuesta de implementación: `MemoriaTrabajo.CAPACIDAD` = `Regulacion.AMPLITUD_ACCION` (referencia, no un número nuevo). **Si deben ir atados o ser dos parámetros con el mismo valor lo decide el autor** (§E).

**Comprobación aritmética frente a la carga máxima del aparato (6), antes de simular.**
- C = 4 < 6: la condición se cumple. Con memoria perfecta dentro de la capacidad, K_R = k para k ≤ 4 y K_R ≈ 4 para k = 6 (las 2 primeras recogidas desplazadas), así que K/k(6, 4) ≈ 0,667 y K/k = 1 en las demás celdas.
- C_carga ≈ ½(1 + 1) − ½(1 + 0,667) = **0,167**, frente a un margen de 0,10: se vería, con poco sobrante (0,067). C_demora ≈ 1 − 0,833 = **0,167**, igual.
- La simulación `capacidad_4` del 0b (§3.3) dio C_carga +0,167, (c) «aparece» en 100 de 100 réplicas con 120 vidas. Cualquier pérdida que añada la geometría o la motivación lo acerca al margen: es el riesgo principal de (c) (D5 lo cuantifica).

**Desplazamiento: sale lo menos reciente.** Una entrada se refresca (pasa a ser la más reciente) cuando su pieza vuelve a dar un efecto valioso; ver la pieza no la refresca (si no, en la respuesta, con todas las W a la vista, todas se refrescarían igual). Con el almacén lleno, una entrada nueva desplaza a la de efecto más antiguo.
- Justificación por la selección de lo relevante: entre lo que acaba de dar un efecto valioso, lo más reciente es lo que mejor predice el presente (las fuentes se agotan o se mueven). Es la admisión por relevancia de D14 con la recencia como relevancia: a igual arousal, D14 conserva lo admitido (`ida/nucleo/onda.py:31-35`), lo que aquí daría primacía y dejaría lo viejo; por eso la relevancia es la recencia del efecto.
- **Activación por recencia:** a = (C − rango)/C, con rango 0 la más reciente: 1; 0,75; 0,5; 0,25. Sin parámetro: sale de C.

### D3. El olvido en el tiempo y la interferencia proactiva

- **Sin decaimiento temporal propio** (ningún τ nuevo). Lo que se olvida, se olvida por desplazamiento (interferencia), no por el paso del tiempo. Es la elección más sobria (D18) y es la que no fabrica la curva de demora.
- **Consecuencia, dicha antes de simular:** en el aparato no pasa nada valioso durante la demora (la reubicación no es un efecto valioso), así que la predicción es **una curva de demora plana**: K/k(1, 48) ≈ K/k(1, 4). La curva de demora se informará tal cual sale; si sale plana, es lo que predice la función.
- **Interferencia proactiva:** las entradas de ensayos anteriores sobreviven hasta que las desplazan C efectos más recientes, con menos activación (0,25–0,75). Agotadas las entradas del ensayo actual, la elección siguiente va antes a una posición del ensayo anterior que a una no recordada. Si sale PI > 0, sale de esa función, no de una regla escrita para ello.

### D4. Por dónde entra la memoria en la conducta

**El camino en `main`, trazado** (`c/traza_eleccion.py`, solo lectura; semilla 31, 3 vidas, 17/12/2026, 19 s; las 3 vidas idénticas a B1; `c/traza/traza_31.json.gz`). Latidos de la fase de respuesta de los ensayos de prueba, por motivo de la Acción:

| Motivo | Latidos | Estrategia y rama | Clave con que elige entre W |
|---|---|---|---|
| «sin opción mejor: seguir en movimiento» | 535 | `SeguirEnMovimiento` (`seguir_en_movimiento.py:29-52`) | `nutritivo − 1,5·peligro` del **lugar** (el gradiente de `Valoracion`) |
| «acercarse a la comida» | 529 | `Alimentarse`, ACERCARSE, `_destino_comida` (`alimentarse.py:383-386`; `ida/s1/comun.py:139-141`) | `nutritivo − 1,5·peligro` del lugar |
| «acercarse a caja (hábito)» | 211 | `Alimentarse`, ACERCARSE, `habitual` (`alimentarse.py:387-393`) | `proximidad − peligro` de la W |
| «comer caja» | 81 | `Alimentarse`, COMER, `cerca` (`alimentarse.py:369-374`) | `nutritivo − peligro` de la W |
| «comer caja (hábito)» | 27 | ídem, comestible por el hábito | ídem |

- En ningún latido hubo piezas `Apetencia`: la rama es la de «sin necesidades distinguidas» (`_por_necesidad` falso), no la de `vista` con `max(deseo, valor)`.
- El `nutritivo` de un lugar es el gradiente: el máximo, entre las cosas con `nutritivo` > 0,1 a las que el lugar acerca, de `nutritivo · (1 − d/16)` (`valoracion.py:136-146`). **Lee el `nutritivo` de cada W**, que hoy es 0,6 o 0 por clase (`valoracion.py:98-107`).

**Dónde entra: en el valor de cada pieza percibida, en `Valoracion`** (`valoracion.py:98-107`). Para cada cosa con una entrada activa de NUTRITIVO (o UTIL) bajo su id:

  nutritivo(pieza) = v + (1 − v) · a,

con v el valor por clase que hoy da `Valoracion` (0,6 si se cree, 0 si no; `VALOR_NUTRITIVO`, línea 62) y a la activación de la entrada (D2). Lo mismo con `recurso` y UTIL. Sin entrada, el valor de hoy.
- **Llega a la elección por todos los caminos de la tabla:** el gradiente de los lugares (`SeguirEnMovimiento` y `_destino_comida`: 1064 de 1383 latidos), `cerca` en COMER (108) y `vista` en la rama por necesidad (lee `nutritivo × proximidad` en la rama sin necesidad, 377). El camino del hábito (`habitual`, 238 latidos) solo se usa cuando `_destino_comida` no da nada (`alimentarse.py:383` va antes); con v = 0, una W recordada con a ≥ 0,25 da `nutritivo` > 0,1 y el gradiente la toma, así que también lo cubre.
- **Es un criterio general,** no un caso del aparato: vale para cualquier elección entre piezas que lea su valor percibido (comer, acercarse, recoger un recurso), en cualquier mundo que no declare el rasgo hecho. No toca `mejor()` (`ida/sistemas/piezas.py:39-41`), que sigue decidiendo los empates por el orden de la percepción.
- **Límite:** en los mundos que entregan `nutritivo` o `recurso` hechos (`Perfil.rasgos_declarados`: ajedrez, archivos, mínimo y snake), `Valoracion` no escribe esos rasgos y la memoria de trabajo no actúa. MiniGrid, la cámara y Crafter no los declaran.
- **Por qué no basta con llegar a `RecordarComida` o a la navegación:** con W a la vista, `RecordarComida` no se activa, y la navegación por el mapa no interviene en la respuesta (no aparece en la traza). Una memoria que solo llegara ahí dejaría K_R en 0, como E5.

**Opción a decidir: el valor con la clase no creída (v = 0).** Con la fórmula de arriba, una pieza recordada vale a aunque su clase no se crea nutritiva (confianza neta < 0,5): lo que acaba de alimentar atrae por sí mismo. Alternativa: solo si v > 0 (la memoria ordena, pero no hace comestible). Con la alternativa, el 17 % de los latidos de elección de la traza (el hábito: 238 de 1383) quedaría fuera de la memoria. Recomiendo la fórmula general (v = 0 incluido); **lo decide el autor** (§E). Tiene un efecto motivacional que trata D6.

**Interacciones.**
- **El sorteo del 0d** (`alimentarse.py:96-121`): sigue por clase (`("habito", clase)`) y con la misma τ; la memoria no cambia ni p ni la clave. Con v = 0 y a ≥ 0,5, la W recordada es comestible sin sorteo (`_nutritivo`: ≥ 0,3, `ida/s1/comun.py:98-99`); con a = 0,25 no (0,25 < 0,3), pero el gradiente la atrae.
- **El valor de W y su devaluación por los errores** (R2, `proposiciones.py:741-745`): no cambian; si la rama se equivoca menos, devalúa menos (predicción secundaria de la cámara).
- **Los umbrales de `RecordarComida`** (`recordar_comida.py:32,43`): se bloquea antes si una pieza recordada a la vista pasa de 0,3; es el caso en que hay comida recordada delante, y entonces no tiene sentido ir a buscarla a otro sitio.
- **La persistencia del 0c** (`ida/sistemas/piezas.py:17-27`): solo ordena empates de lugares; la memoria cambia valores, no el orden.
- **La seguridad:** el Tribunal no se toca. La memoria solo sube `nutritivo` y `recurso`, nunca baja `peligro`, y el gradiente sigue restando 1,5·peligro (`ida/s1/comun.py:140`; `seguir_en_movimiento.py:30`). Una entrada no se crea con un efecto de daño.

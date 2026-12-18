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

*(Hasta aquí, el commit `a591653`. Lo que sigue se escribió después de ejecutar `c/sim_mt.py`; ninguna de estas cifras vuelve a la capacidad ni a D1–D4.)*

### D5. Predicciones (simulación a nivel de ensayo, sin IdA)

**Modelo** (`c/sim_mt.py`, sobre el aparato, las medidas y la estadística de `sim_rd2.py` del 0b): el mecanismo de D1–D4 con C = 4, desplazamiento de lo menos reciente y activación por recencia; valor V = 0,6 para la W no recordada (la clase creída; el caso v = 0 no está modelado); elección por el gradiente v·(1 − d/16) en el semidiamante del laboratorio (empates por índice) y por `mejor` con clave v en la cámara (empates por ranura). La base pareada es el mismo agente con C = 0 (la ablación), que en este modelo es la conducta de `main`: K_R,med −0,01, como B1 (−0,009 en el laboratorio). «Motivado»: el envoltorio `Motivado` de `sim_rd2.py` (el valor de W baja con cada error y sube al comer).

**Órdenes** (17/12/2026; 32 s cada una, 3 procesos; 100 réplicas × 120 vidas; semillas internas 3000 + réplica):

```
IDA_HERRAMIENTAS=herramientas .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/c/sim_mt.py {lab|camara} 100 120 4 {0|1}
```

Salidas: `c/mt_lab_c4.txt`, `c/mt_lab_c4_motiv.txt`, `c/mt_camara_c4.txt`, `c/mt_camara_c4_motiv.txt`.

| | Laboratorio | Laboratorio, motivado | Cámara | Cámara, motivada |
|---|---|---|---|---|
| K_R,med rama / ablación | 2,67 / −0,01 | 2,67 / −0,01 | 3,59 / −0,01 | 3,59 / −0,01 |
| (b) ΔK_R; pasa | +2,68; 100/100 | +2,67; 100/100 | +3,60; 100/100 | +3,60; 100/100 |
| K_R por celda (1,0 · 1,4 · 1,D_L · 2,4 · 4,4 · 6,4) | 1,00 · 1,00 · 1,00 · 1,44 · 2,82 · 3,75 | 1,00 · 1,00 · 1,00 · 1,43 · 2,83 · 3,75 | 1,00 · 1,00 · 1,00 · 2,00 · 4,00 · 4,77 | ídem |
| (c); C_carga; C_demora | aparece 100/100; +0,193; +0,334 | aparece 100/100; +0,192; +0,335 | aparece 100/100; **+0,102**; +0,102 | aparece 100/100; **+0,103**; +0,103 |
| PI | +0,077, aparece 100/100 | +0,081, aparece 100/100 | +0,001, no aparece 100/100 | +0,002, no aparece 98/100 |
| Anulados medios rama / ablación | 0,025 / 0,025 | 0,076 / 0,157 | 0,025 / 0,025 | 0,042 / 0,157 |
| p99 de la mayor \|Δ\| por celda: anulados; omisiones | 0,000; 0,000 | **0,213; 0,235** | 0,000; 0,000 | **0,290; 0,299** |
| Valor de W al abrir la respuesta, rama / ablación | — | 0,904 / 0,752 | — | 0,964 / 0,752 |
| Carga 6, elegida según el orden de recogida (1.ª…6.ª) | 0,26 · 0,82 · 1 · 1 · 1 · 1 | 0,26 · 0,72 · 0,91 · 0,98 · 1 · 1 | 0,92 · 0,41 · 1 · 1 · 1 · 1 | 0,85 · 0,41 · 1 · 1 · 1 · 1 |

**Lectura:**
- **(b)** pasa con margen en los dos mundos: ΔK_R +2,7 en el laboratorio, el doble de U.
- **La geometría cuesta** en el laboratorio: K_R(2, 4) = 1,44 y no 2, y K_R(4, 4) = 2,82 y no 4. Tras comer una W recordada, otra recordada a distancia 8 (0,9 · 0,5 = 0,45) pierde frente a una no recordada vecina a distancia 2 (0,6 · 0,875 = 0,525). Es el compromiso entre valor y distancia del gradiente, no un parámetro nuevo.
- **(c), la capacidad visible:** en el laboratorio, C_carga +0,193 frente al margen de 0,10 (la geometría añade caída con la carga). En la cámara, **+0,102**: en el límite. El orden fijo de las ranuras recupera las 2 entradas desplazadas en la carga 6 (K_R 4,77 > 4: se recogen en orden de ranura y, agotado lo recordado, se elige otra vez en ese orden). Como la cámara es predicción secundaria, no cambia el hito; se informa como riesgo.
- **La demora:** K_R(1, D_L) = K_R(1, 4) = 1,00 en los dos mundos. **La curva de demora sale plana**, como dijo D3; C_demora «aparece» solo por la carga.
- **PI:** +0,08 en el laboratorio, de la función (las entradas del ensayo anterior atraen antes que las no recordadas cuando la geometría hace fallar); 0 en la cámara.
- **El confusor motivacional** (D6): con la motivación del modelo, la rama anula y omite mucho menos que su ablación (p99 de la diferencia por celda: 0,21–0,30), muy por encima de M_A = 0,0333 y M_O = 0,049. En el laboratorio real `main` anula ≤ 4,4 % y omite ≤ 0,6 % (B1), muy por debajo del 15,7 % de la ablación motivada del modelo: el modelo exagera el riesgo, pero la regla de D6 hace falta.

**Predicción secundaria de la cámara (información, decisión del autor del 17/12):** la rama se equivoca menos, devalúa menos W y anula menos. Cualitativa: menos anulados que `main` (B1: 38–41 % con cargas 1, 26 % con carga 2) y valor de W al abrir la respuesta mayor que el de `main` (0,41 en B1). En la cámara real los anulados vienen del sorteo del hábito con el valor inhibido (INFORME_B1, §4), que el modelo no reproduce; con la opción v = 0 de D4 hay además un efecto directo: una W cebada cuya ranura tiene una entrada viva es comestible sin sorteo. No doy una cifra: el modelo no es el de la cámara.

### D6. M_A y la memoria: separar el beneficio del confusor motivacional (regla escrita antes de medir)

1. La puerta de §3.2 del 0b no cambia: en cada celda, |rama − `main`| ≤ M_A (0,0333) en anulados y ≤ M_O (0,049) en omisiones.
2. **Si una celda se sale**, se estratifica por el valor de W registrado (al empezar la muestra para los anulados; al abrir la respuesta para las omisiones) en tramos de 0,1, y se calcula la diferencia estandarizada: la media de las diferencias por tramo, ponderada por los ensayos de `main` en cada tramo.
   - Si la diferencia estandarizada queda dentro del margen en esa celda, la diferencia bruta se atribuye a que la rama tiene W más valorada (se equivoca menos): se informa como beneficio de la memoria, con esa cautela escrita, y no falla la puerta.
   - Si se sale también a igual valor de W, no lo explica la motivación: la puerta falla y se PARA.
3. **El efecto directo de la opción v = 0** (si el autor la aprueba): se informan aparte los anulados de las muestras en las que alguna W cebada tenía una entrada viva frente a las que no.
4. En el laboratorio, `main` anula ≤ 4,4 % y omite ≤ 0,6 %: el riesgo es pequeño.
5. Para estratificar, el aparato debe registrar el valor de W **al empezar la muestra**; hoy solo lo registra al abrir la respuesta (`herramientas/laboratorio_rd.py:188-189`). Es un registro de solo lectura que se añade en la implementación; no cambia la conducta, y se demuestra con los hashes de `ensayos` sin el campo nuevo.

### D7. Ablación

- Interruptor de clase `MemoriaTrabajo.ACTIVA` (como `Alimentarse.PRIMER_CONTACTO` y `TASA_POR_LATIDO`, `alimentarse.py:86,93`). Apagado: no escribe entradas y `Valoracion` no encuentra ninguna, así que lee lo de hoy.
- **Apagado = `main`, por identidad (regla a):** `herramientas/equivalencia.py` en `EQUIVALENCIA: OK` y hashes de los registros de la respuesta demorada (laboratorio y cámara), de la extinción con elección y de la adquisición por elección, semillas 31 y 32, 10 vidas, idénticos a `main`. Si hay identidad, (e) se cumple por construcción: la firma de la ablación es la de `main` (B1), y se declara así de antemano.

### D8. Qué cambia y las puertas (fijadas antes de implementar)

**Inventario de lo que cambia, por el código** (se confirma ejecutando con el arnés de equivalencia e invariancia y los hashes, regla a): cambia todo mundo que no declare `nutritivo` o `recurso` y en el que una acción tenga un efecto valioso sobre una pieza con id: MiniGrid (laboratorio y tareas: comer en el comedero, coger una llave con efecto), la cámara y Crafter. No deberían cambiar el ajedrez, archivos, mínimo y snake (declaran los rasgos): se demuestra por identidad.

**Puertas del hito, en el laboratorio** (decisión del autor del 17/12):
- (a) K̄_R(1, 0) de la rama frente a `main`, margen 0,15 (§3.2 del 0b). Predicción: 1,00 frente a 0.
- **(b)** ΔK_R = K_R,med(rama) − K_R,med(`main`) > U = 1,25: Wilcoxon sobre (ΔK_R − 1,25), p < 0,01 con media > 0; 120 vidas (semillas 31 y 32, 60 cada una), pareadas con `main` de B1 si la clave de la regla d no cambia o si la identidad se demuestra otra vez por ejecución (como en B.4). Predicción: +2,7.
- (c) C_carga y C_demora «aparecen» (K_R), con la regla de la demora efectiva. Predicción: +0,19 y +0,33.
- (d) por diseño (D1, D4): el mecanismo es general y no lee la memoria de lugares; lo revisa el revisor.
- (e) la ablación, por identidad (D7).
- (f) la variante reservada del laboratorio (5090–5099), una sola vez, al final, con las mismas puertas (b) y (c).
- M_A = 0,0333 y M_O = 0,049 por celda, con la regla de D6.
- Se informan, sin ser puerta: la curva de demora (predicción: plana), la PI (predicción: +0,08), la primacía y la recencia, la distribución de m.

**La cámara, predicción secundaria (información):** 120 vidas, anulados por celda y valor de W frente a B1 de la cámara (D5).

**Regresión de la fase 1** (regla b): la extinción con elección en los dos mundos, 60 vidas, mismos veredictos y al menos el 50 % de cada magnitud (HOJA, presupuesto de medición). Las demás pruebas animales, por identidad si el arnés no las cambia; las que cambien, se miden con el mismo criterio.

**Humo** (PUERTAS 8.4, sin relajar, regla f):
- Crafter: `evaluar_crafter.py` sin herencia, semillas 31, 32 y 33, 20 000 pasos, plazo lógico 40; para si en alguna semilla la Score baja del 80 % de la de `main` o desaparece un logro que `main` consigue en esa semilla en 3 episodios o más. La duración de la vida (el aprovechamiento) solo en el hito.
- MiniGrid: `evaluar_minigrid.py`, niveles 1 a 3, semilla 31, 50 episodios, con y sin manual; para si alguna tarea baja más de 20 puntos.

**Tiempo estimado** (de las mediciones de este encargo y del 0d):

| Medición | Base de la estimación | Estimado |
|---|---|---|
| Identidad de la ablación (equivalencia + hashes, 10 vidas) | B.4: 4 min 26 s para 100 vidas | ≈ 10 min |
| Hito, laboratorio: rama, 120 vidas | 6,2–6,9 s por vida (B1, B.4) | ≈ 7 min con 2 procesos |
| Cámara, 120 vidas | 56 s por 60 vidas (B1) | ≈ 1 min |
| Regresión: extinción con elección, 60 vidas, dos mundos | sin cifra propia en este encargo | no verificado; ≈ 10–20 min |
| Variante reservada del laboratorio | depende de las vidas de su especificación | no verificado; ≈ 10–20 min |
| Humo de Crafter (6 corridas de 20 000 pasos, 3 procesos) | 0d: 7 min 47 s a 15 min 22 s por corrida | ≈ 30–45 min, de noche |
| Humo de MiniGrid | 0d, P5 | no verificado |

Total: unas 1,5–2 horas de máquina, con Crafter de noche (regla h).

### D9. D18: lo nuevo y por qué

| | Antes | Después | Por qué |
|---|---|---|---|
| Componentes | — | **+1**: `MemoriaTrabajo` (`CORE.Memoria`, fase `efecto`) | El dueño de la sección (D7). Lo existente no sirve (B.5): E1 es el búfer de la consolidación nocturna y `Localizacion` es el «dónde» por clase, que el hito (d) no admite parchear |
| Componentes modificados | — | `Valoracion` (lee la sección) | Es donde se forma el valor de cada pieza percibida (D4) |
| Secciones de la `Memoria` | — | +1: `activo` | D7: una sección por dueño |
| Estrategias | — | 0 | — |
| Piezas (tipos) | — | 0 | La evocación modifica el rasgo de la pieza percibida; `tests/test_trinquete_mundos.py` |
| Parámetros | — | `CAPACIDAD` (= `Regulacion.AMPLITUD_ACCION`, 4: ningún número nuevo si se ata) y el interruptor `ACTIVA` (ablación) | La activación sale de C; no hay τ (D3) ni peso nuevo (el valor usa `VALOR_NUTRITIVO` y el tope 1) |

- Paquetes base que tocará la implementación: `ida/nucleo/memoria/` (la sección), `ida/core/` (montar el Componente en `memoria_core`), `ida/s1/sentir/valoracion.py`. Necesita el permiso del encargo de implementación (AGENTS, no negociable 5) y una decisión nueva en `docs/DISENO_COMPONENTES.md` (D7, la sección y su dueño) para `doc-repositorio/componentes.toml` (`destino`).

## E. Preguntas para el autor

1. **M_O.** La regla de §3.3 deja M_O = 0,049 porque `main` omite menos que lo simulado; con las tasas de `main` saldría 0,0107. ¿Se queda 0,049 (la regla escrita) o se recalcula con las tasas de `main`?
2. **La capacidad.** C = 4 desde el foco de D14 (Cowan, 2001; organismo de referencia, el humano). ¿Se acepta? ¿Atada a `Regulacion.AMPLITUD_ACCION` o como parámetro propio con el mismo valor?
3. **El valor con la clase no creída (D4).** ¿La memoria también hace valiosa una pieza cuya clase no se cree nutritiva (v = 0 → a), o solo ordena entre piezas ya valoradas? Recomiendo lo primero: sin ello, el 17 % de los latidos de elección de la traza (el hábito) queda fuera.
4. **UTIL.** ¿Entra ya la relación UTIL (COGER o USAR con efecto) o solo NUTRITIVO en este paso? UTIL hace el mecanismo más general y cambia más Crafter.
5. **`registrar_donde`.** ¿Se queda como está en este paso y se absorbe en el paso 4, o se sustituye ya?
6. **D7 y el mapa de Componentes.** La sección `activo` y su dueño necesitan una decisión en `docs/DISENO_COMPONENTES.md` antes de tocar `componentes.toml`.
7. **B.3.** Fijé, antes de medir, el caso que el encargo no decía (ΔK_R ≥ 1,25 sin que (b) pase con 60 vidas: ampliar a 120). No se dio; ¿se ratifica para el hito?
8. **La curva de demora** sale plana por diseño (sin decaimiento temporal). ¿Se acepta que la firma de la demora no aparezca, o se quiere un decaimiento con un criterio independiente (que sería un parámetro nuevo)?

## F. Decisiones del director y del revisor (17/12/2026) y cambios al diseño, antes del código

**Decisiones** (respuesta a las preguntas de §E):
1. M_O = 0,049, por la regla escrita. M_A = 0,0333.
2. **C = 4, atada a `Regulacion.AMPLITUD_ACCION`** (D14): una sola constante de foco con una sola razón (Cowan, 2001). Esa constante gobierna dos cosas, el foco de la etapa de Actuar y la capacidad de la memoria de trabajo: quien la cambie debe mirar las dos. Anotado en `docs/PENDIENTES.md` para el registro de constantes de antes de la fase 3.
3. La memoria también vale con v = 0 (D4), con las reglas a) y b).
4. **Solo NUTRITIVO en este paso.** El almacén guarda cualquier pieza con efecto valioso (hito (d)); solo lo lee la valoración de `nutritivo`.
5. `registrar_donde` se queda; se ordena en el paso 4.
6. D7: la sección `activo` y su dueño `MemoriaTrabajo` se escriben en `docs/DISENO_COMPONENTES.md` (aprobado por el autor el 17/12/2026); después, `componentes.toml`.
7. La regla de ampliar a 120 vidas vale solo para lo apagado. En el hito, (b) se juzga con 120 vidas pareadas, sin ampliar.
8. La curva de demora, plana por diseño, sin parámetro de decaimiento.

**Cambio a) — qué borra una entrada, además del desplazamiento** (se añade a D1 y D3):
- **Un efecto nulo sobre la misma pieza:** el mismo juicio que ya usa el aprendizaje del Core, `sin_valor()` (`ida/nucleo/memoria/proposiciones.py:741-747`; un COMER ejecutado sin que suba una necesidad nutritiva, también sin éxito con el objeto delante, `proposiciones.py:756-760`). Sin esta regla, durante una extinción no entraría nada nuevo y las últimas 4 piezas que dieron comida quedarían activas para siempre, con `nutritivo` ≥ a: la extinción se frenaría.
- **El sueño vacía el almacén:** la memoria de trabajo no sobrevive al sueño. En Crafter es la única regla que quita lo valioso de hace horas. Lo que deba sobrevivir a la noche es lo consolidado (paso 4).

**Cambio b) — misma clase:** una entrada solo actúa sobre una pieza de la misma clase que la que la evocó. Si con ese id aparece otra clase, la entrada no se aplica y se borra. En MiniGrid y la cámara ya pasa por construcción (el id lleva la clase); protege a cualquier mundo que asigne el id solo por lugar.

**Cómo se implementa sin duplicar el juicio del efecto** (precisión de D1):
- `Memoria.aprender` anota en su `Aprendizaje` los pares a los que aplicó `valioso()` y `sin_valor()` (hoy solo deja textos). El Core deja ese `Aprendizaje` en `ctx.extra["aprendizaje"]` (`ida/core/latido.py`, `_aprender`).
- `MemoriaTrabajo` aprende en la **fase `general`** (D6), que corre después de `_aprender` en cada latido, también dormido (`latido.py:143-149`), en lugar de la fase `efecto` de D1: la fase `efecto` corre **antes** de que el Core juzgue (`latido.py:285-288`). Con la Acción anterior (su `objetivo`, el id de la pieza) y ese `Aprendizaje`: entrada nueva o refresco con `valioso`; borrado con `sin_valor`; con `soma.dormido`, vacía el almacén. Un Componente tiene una sola fase (D6, «un solo gancho»): vaciar en el primer latido dormido de la fase `general` es el mismo momento que la fase `descanso` «dormir», que corre tras ese latido (`latido.py:467-470`).
- Regla b): `Valoracion` no aplica una entrada de otra clase; `MemoriaTrabajo` la borra en su `aprender` del mismo latido (escribe solo el dueño, D7).

**Cambio c) — los ids, comprobados ejecutando** (`c/traza_ids.py`, solo lectura; 17/12/2026; `c/ids/`):

| Mundo | Asignación (código) | Ejecución | Resultado |
|---|---|---|---|
| Laboratorio | `f"{clase}_{pos[0]}_{pos[1]}"`, posición en el marco de la odometría (`ida/mundos/minigrid/adaptador.py:376`) | semilla 31, 3 vidas: 328 recogidas y elecciones, cada una con el id del objetivo del COMER de ese latido | cada posición tiene un solo id y cada id una sola posición (p. ej. 0 → `caja_-4_0` … 8 → `caja_4_0`); 125 elecciones de la respuesta sobre un id comido en una muestra anterior: **la W conserva el id al reaparecer** |
| Cámara | `f"{clase}_{r}"` (`ida/mundos/camara/adaptador.py:129`) | semilla 31, 5 vidas: 488 eventos | ranura r → `cuenco_r`, un id por ranura; 190 reapariciones con el mismo id: **conserva el id** |
| Crafter | criaturas y plantas: `_id(obj)`, `f"{tipo}_{n}"` por identidad del objeto, al verlo por primera vez (`ida/mundos/crafter/adaptador.py:398-403`); materiales: `f"{nombre}_{fx}_{fy}"` en el marco propio (445) | `evaluar_crafter.py`, semilla 31, 3000 pasos, 14 episodios | 772 ids, **ninguno visto con más de una clase**; COMER con éxito sobre `vaca_1`…`vaca_8` (13; varios sobre la misma vaca) y sobre `agua_x_y` (21) |

- 0 latidos cortados en las trazas de la respuesta demorada. Laboratorio y cámara conservan el id: la clave de D1 vale y no hay que parar.
- En Crafter el agua tiene id por casilla y las vacas por objeto: una vaca que se mueve conserva su entrada. Una planta conserva el id al madurar (`adaptador.py:399-400`) y cambia de clase vista (`_clase_vista`): ahí actúa la regla b).

**D5 con la regla a)** (17/12/2026; mismas órdenes con `MT_NULO_BORRA`=1, por defecto; salidas `c/mt2_*.txt`): **las cifras son las mismas que en la v1** en los cuatro casos (laboratorio: ΔK_R +2,68, (b) 100/100, C_carga +0,193, (c) 100/100, PI +0,077; cámara: ΔK_R +3,60, C_carga +0,102). La regla sí actúa: en 50 vidas del laboratorio borra 64 entradas de 392 errores. Pero borra **después** del error, y las entradas borradas son de ensayos anteriores, que solo se eligen agotadas las del ensayo actual: no cambia la racha (K_R) ni la PI contada. Ninguna predicción cambia de veredicto, así que se sigue sin parar.

## G. Iteración de diseño 1: resultado y causa

El diseño de C (D1–D9, con los cambios de F) se implementó (`e966a14`) y se midió (`aeacb8b`; `INFORME.md`). **El hito falló (b) en el laboratorio:** ΔK_R = +1,008 frente a U = 1,25 (K_R,med rama 1,010, `main` 0,003; predicción de D5: +2,68). Cumplieron (a) (+1,012), (c) (C_carga +0,555, C_demora +0,794) y D6. En la cámara, (b) pasó (+3,376). Se paró sin gastar la variante reservada.

**La causa dada en la parada** (INFORME, §6): la rama acierta la primera elección y se equivoca en la segunda, en 948 de 950 casos en la posición vecina; D4 y D5 suponían todas las W a la vista. **La simulación de H.2 corrige esa causa:** la vista parcial no explica el hueco; lo explica el coste de la distancia (H.3). La primera parte del diagnóstico sigue en pie: la segunda elección es la vecina. Lo que cambia es el porqué: tras comer la primera W, las vecinas quedan al alcance sin andar, y `Alimentarse.paso` come lo que está al alcance antes de mirar a ningún destino (`ida/s1/reaccionar/estrategias/alimentarse.py:353-354`), aunque la W recordada se vea.

## H. Iteración de diseño 2 (respuesta del director a la parada del hito, 17/12/2026)

Es la última iteración (modo rápido). El aparato no cambia. Los tres cambios fuera del mecanismo de la iteración 1 (test de valoración, catálogo y citas) quedan aprobados. Lo que sigue se escribió antes de tocar `ida/`; **ninguna cifra de la simulación vuelve al diseño** (punto 5 del director): los valores del mecanismo (C = 4, la fórmula, el alcance del gradiente) son los de la iteración 1 o del código.

### H.1 Lo que dicen las trazas del laboratorio (solo lectura)

`iter2/traza_vista.py` (código de la iteración 1, interruptor encendido, sin cambiar nada; semillas 31 y 32, 10 vidas cada una, 17/12/2026, unos 55 s cada una, 0 latidos cortados; `iter2/datos/vista_{31,32}.json.gz`). En cada latido de los ensayos de prueba registra la fase, las cebadas, las elecciones, las W a la vista, las posiciones del semidiamante dentro de la vista (`espacio.percibidas`, `ida/cuerpos/cuadricula/__init__.py:96-100`), la casilla, la confianza de W y la Acción.

- **La vista es la de MiniGrid, sin oclusión:** 8 casillas por delante y 4 a cada lado (`agent_view_size` = 9). Con la orientación del cuerpo explica las 23 120 vistas de la traza, cada una con una sola orientación posible (`sim_mt2.py`, `comprobar_vista`).
- **Las primitivas:** COMER come la W que tiene delante y, si no, gira 90°; MOVER avanza si mira a la casilla y, si no, gira. Siguen esta regla el 96,9 % de las 20 912 transiciones de la traza con COMER o MOVER fuera de los traslados (20 254); el resto son avances o giros que no corresponden a la Acción (por ejemplo, 183 avances con la casilla de destino detrás).
- **Lo que se ve:** media de posiciones del semidiamante a la vista: 5,2 en la muestra, 4,6 en la demora y 5,4 en la respuesta. En la demora, alguna posición cebada ya vacía está a la vista en el 100 % de los ensayos (236/236 con la semilla 31; 235/235 con la 32).
- **La segunda elección:** tras comer la W 4 desde `celda_0_-3`, las W 3 y 5 están a distancia 1. La siguiente Acción es «comer caja» sin moverse.
- **v cae a 0 tras un error:** un error con la confianza en 0,9186 la deja en 0,4596 (inhibición += 0,5 × 0,9186; `proposiciones.py:265-281`). Por debajo de 0,5, `Valoracion.cree` da v = 0 (`valoracion.py:82`), y lo siguiente es «comer caja (hábito)».

### H.2 La simulación de D5, rehecha

`iter2/sim_mt2.py` (sin IdA y sin mundos). Reutiliza el programa de ensayos, las medidas y la estadística de `sim_rd2.py` del 0b.

**El modelo:**
- **El espacio:** las 16 casillas interiores, las 9 W del semidiamante, el traslado pasivo al inicio y la ventana 26·k + 8 de la especificación de MiniGrid. Un latido es una primitiva.
- **La vista:** la geométrica de H.1, con la orientación del cuerpo.
- **La dinámica de v**, la de IdA:
  - exc += 0,15·(1 − exc) por cada comida con ración;
  - inhibición += 0,5 × neta por cada efecto nulo, o exc = 0,7·exc − 0,05 si no hay nada aprendido;
  - decaimiento ×exp(−Δt/100) en latidos;
  - v = 0,6 si neta ≥ 0,5, y 0 si no; previo 0,3.

  El decaimiento entre un error y la confirmación siguiente cuadra con la traza contada en latidos: 0,4596 → 0,4945 en 5 latidos.
- **La conducta de la iteración 1**, por este orden:
  1. COMER lo que está al alcance, lo de más nutritivo; se acepta por hábito.
  2. ACERCARSE por el gradiente: nut·(1 − d(L,q)/16), con d(L,q) < d(aquí,q).
  3. Si no, el hábito: hacia la W más cercana.
  4. Si no se ve ninguna W, seguir en movimiento.

**Órdenes** (17/12/2026; 20 réplicas × 60 vidas pareadas con la base C = 0; semillas internas 3000 + réplica; unos 30 s cada una; salidas en `iter2/sim/`):

```
.venv/Scripts/python.exe datos/evaluacion/fase2_paso2/iter2/sim_mt2.py lab 20 60 <escenario> [iter2/datos/vista_31.json.gz iter2/datos/vista_32.json.gz]
.venv/Scripts/python.exe datos/evaluacion/fase2_paso2/iter2/sim_mt2.py camara 20 60 {0|1}
```

**Validación frente a lo medido en el hito** (escenario `iter1`):

| | Hito (medido, 120 vidas) | Simulación |
|---|---|---|
| ΔK_R | +1,008 | +1,061 |
| K_R,med rama / base | 1,010 / 0,003 | 1,058 / −0,003 |
| K_R por celda, rama (1,0 · 1,4 · 1,48 · 2,4 · 4,4 · 6,4) | 1 · 1 · 1 · 1,05 · 0,99 · 1,00 | 1,00 · 1,00 · 1,00 · 1,04 · 1,05 · 1,08 |
| C_carga; C_demora | +0,555; +0,794 | +0,540; +0,779 |
| PI | −0,006 | −0,002 |
| Respuestas con v < 0,5 al abrir, rama | 20,5 % | 18,2 % |
| Respuestas con v < 0,5 al abrir, base | 11,4 % (`main`) | 50,4 % |

El modelo reproduce la rama. **No reproduce la confianza de `main`:** con la base, la confianza cae más que en `main`. No pesa en K_R, que es ≈ 0 en las dos. Es un límite del modelo: no sé qué parte de `main` falta en él (no verificado).

### H.3 La descomposición del hueco (punto 4 del director)

Contrafactuales: se quita cada causa por separado y después todas juntas. Las salidas están en `iter2/sim/lab_iter1*.txt`.
- **La vista parcial:** se ven las 9 siempre (`vista_total`).
- **La dinámica de v:** v = 0,6 siempre (`v_fija`).
- **El coste de la distancia** (`sin_distancia`): se elige por el valor. El gradiente pierde el factor de la distancia y se COME lo que está al alcance solo si es lo de más valor a la vista.

| Escenario | ΔK_R | (b) pasa | K_R(4,4) · K_R(6,4) | C_carga |
|---|---|---|---|---|
| Iteración 1 (todo) | +1,061 | 0/20 | 1,05 · 1,08 | +0,540 |
| Sin la vista parcial | +1,049 | 0/20 | 1,05 · 1,04 | +0,544 |
| Sin la dinámica de v | +1,053 | 0/20 | 1,05 · 1,06 | +0,541 |
| Sin la vista parcial ni la dinámica de v | +1,042 | 0/20 | 1,05 · 1,01 | +0,545 |
| **Sin el coste de la distancia** | **+2,965** | 20/20 | 3,49 · 3,55 | +0,225 |
| Sin la distancia ni la vista parcial | +3,352 | 20/20 | 4,00 · 4,06 | +0,161 |
| Sin la distancia ni la dinámica de v | +2,941 | 20/20 | 3,47 · 3,55 | +0,226 |
| Sin las tres | +3,322 | 20/20 | 4,00 · 4,06 | +0,161 |

**Lectura:**
- **El hueco lo explica el coste de la distancia:** +1,9 de los +1,9–2,3.
- **La dinámica de v no explica nada:** −0,01, dentro del ruido.
- **La vista parcial solo cuenta cuando ya no se come lo vecino:** +0,39 sin la distancia; nada con ella.

Por eso, **la fórmula v + (1 − v)·a no se cambia** (punto 4). La dinámica de v no explica una parte importante, y el techo tampoco: con v = 0,6 la entrada más reciente ya vale 1.

El +2,68 de D5 (iteración 1) quedaba entre las dos cosas. Ese modelo no tenía la regla de comer lo que está al alcance, pero sí la distancia en el gradiente.

### H.4 El lector y la regla de comparación: dónde viven y por qué

**Un solo criterio para lo visto y lo recordado: el valor neto de la navegación.** El gradiente de `Valoracion` ya da a cada lugar el valor de la mejor cosa deseable a la que acerca, descontado por la distancia que queda: nut·(1 − d/alcance) (`valoracion.py:156-166`; `alcance_gradiente` del `Perfil`). Es la ganancia neta del forrajeo óptimo: cuánto vale el recurso menos lo que cuesta llegar (Stephens, D. W. y Krebs, J. R., 1986, *Foraging Theory*, Princeton University Press, Monographs in Behavior and Ecology; ISBN 0-691-08441-6, comprobado en press.princeton.edu y WorldCat el 17/12/2026). Hoy hay dos criterios:
- la navegación compara por valor neto;
- COMER no compara nada: come lo que está al alcance si es aceptable (`alimentarse.py:353`, y `cerca` en la rama por necesidad, `alimentarse.py:307-312`).

**La propuesta, en dos cambios:**

1. **COMER, con el mismo criterio** (`ida/s1/reaccionar/estrategias/alimentarse.py`):
   - Se come lo que está al alcance (`cerca`) solo si su valor neto, `cerca.nutritivo · (1 − d(aquí, cerca)/alcance)`, no es menor que el `nutritivo` del mejor destino de comida (`_destino_comida(ctx)`, `ida/s1/comun.py:139-141`).
   - Si no, ACERCARSE a ese destino.
   - Sin destino (gradiente 0) o sin espacio (la cámara), como hoy, hábito incluido.
   - Va en una función común que usan las dos ramas: `paso` (línea 353) y la rama por necesidad (líneas 307-312), donde es la condición previa a COMER `cerca`.
   - La seguridad no se toca: `_destino_comida` ya resta 1,5·peligro y descarta los lugares con peligro ≥ 0,8, así que el peligro solo puede hacer que se coma lo cercano, como hoy.
   - Con un solo valor por clase (todo lo creído vale 0,6, `VALOR_NUTRITIVO`), el criterio no cambia nada: un lugar vecino a distancia d ≥ 1 de lo que acerca nunca vale más que lo que está al alcance (0,6 · (1 − 1/16) frente a 0,6 · (1 − d/16)). Cambia solo cuando los valores de las piezas difieren (H.7).
2. **El lector, en el gradiente de `Valoracion`** (`ida/s1/sentir/valoracion.py`, `_lugares`):
   - Las entradas activas de NUTRITIVO cuya pieza **no** está en la percepción entran en `deseables`, junto a las cosas vistas, con la posición recordada de su pieza y nutritivo = v + (1 − v)·a. Es el índice por relación en el otro sentido (idea g): de NUTRITIVO a las piezas, y de ahí a su posición.
   - La posición la guarda el dueño (`MemoriaTrabajo`) cada vez que ve la pieza (`datos["pos"]`, en el marco del espacio del cuerpo: odometría en MiniGrid, `adaptador.py:369`; `_marco` en Crafter, `adaptador.py:474`).
   - **Con hambre:** solo si `ctx.soma.hambre()` > 0, el mismo umbral con el que `Alimentarse` prueba lo nuevo (`alimentarse.py:359`). Sin número nuevo.
   - Así llega a la conducta por los caminos que ya leen el gradiente, sin tocarlos: `_destino_comida` (Alimentarse, ACERCARSE y el criterio de COMER) y `SeguirEnMovimiento` (`seguir_en_movimiento.py:29-30`).
   - Es general: vale para cualquier relación del índice (`Activo.activaciones(relacion)`, `activo.py:69-73`; hoy solo se lee NUTRITIVO, decisión 4 de F) y para cualquier mundo con espacio y posiciones. Sin espacio, `_lugares` no corre (`valoracion.py:127`) y el lector no actúa: la cámara queda como en la iteración 1.

**Por qué no en `RecordarComida`:**
- Lee `Memoria.donde` (clase → ubicación, `lugares.py:96-110`) y va por la ruta del hipocampo. Darle el almacén de piezas mezclaría las dos memorias que el hito (d) pide separar.
- Se bloquea si hay algo nutritivo a la vista (`recordar_comida.py:32`). Cambiar esa condición a «lo visto vale más que lo recordado» exigiría calcular allí el mismo valor neto que ya calcula el gradiente: serían dos sitios con el mismo criterio.
- Con el lector en el gradiente, `RecordarComida` no cambia de código. Se ordena en el paso 4, con `registrar_donde` (decisión 5 de F).

**Por qué no en el destino de comida de `Alimentarse`:** `_destino_comida` elige entre lugares por su `nutritivo`, que escribe `Valoracion`. Poner allí el lector duplicaría la cuenta del gradiente y dejaría fuera a `SeguirEnMovimiento`, que hoy sigue a la comida vista por ese mismo rasgo.

**Las entradas siguen las reglas de la iteración 1:** desplazamiento (C = 4), borrado por efecto nulo, vaciado en el sueño, misma clase. Se añade la regla de borrado por ausencia de H.5.

### H.5 La regla de borrado por ausencia: la escrita vacía el almacén en el laboratorio

**La regla del director:** «una entrada se borra cuando la posición recordada está DENTRO DE LA VISTA y no hay ninguna pieza de esa clase en ella; acercarse no basta».

**Con las trazas** (`iter2/supervivencia.py` sobre las de H.1; `iter2/supervivencia.txt`): fracción de las W comidas en la muestra cuya entrada sigue al abrir la respuesta, con cada regla de borrado por ausencia.

| Regla | k = 1 | k = 2 | k = 4 | k = 6 | Total |
|---|---|---|---|---|---|
| **Literal** (la del director) | 0,000 | 0,000 | 0,000 | 0,000 | **0,000** (1191 W) |
| Al volver a entrar en la vista, vacía | 0,355 | 0,131 | 0,137 | 0,085 | 0,158 |
| Al volver al alcance tras alejarse, vacía | 0,000 | 0,550 | 0,434 | 0,396 | 0,350 |

La W comida desaparece al comerla (`respuesta_demorada.py:189`) y su posición sigue a la vista en el latido siguiente. **Con la regla literal no queda nada que leer al abrir la respuesta, ni siquiera para la iteración 1.**

**Con la simulación** (escenarios `iter2-*`; la regla de comparación de H.4 en todos):

| Lector y borrado | ΔK_R | (b) pasa | K_R por celda (1,0 · 1,4 · 1,48 · 2,4 · 4,4 · 6,4) | (c); C_carga; C_demora | PI | Anulados rama / base |
|---|---|---|---|---|---|---|
| Sin lector (solo la comparación) | +2,293 | 20/20 | 1 · 1 · 1 · 1,56 · 2,72 · 2,59 | aparece 20/20; +0,335; +0,444 | +0,052 | 0,000 / 0,000 |
| **Literal** | **0,000** | 0/20 | 0 · 0 · 0 · 0 · −0,02 · 0,01 | no aparece; +0,001; +0,001 | +0,002 | 0,000 / 0,000 |
| Llegar y no encontrar (borra si es el destino, está al alcance y está vacía) | +0,933 | 0/20 | 1 · 1 · **0** · 1,07 · 0,93 · 0,79 | no aparece; +0,586; −0,185 | −0,023 | 0,002 / 0,000 |
| Solo el efecto nulo (ningún borrado por ausencia) | — | 0/20 | 1 · 1 · 1 · 2 · sin datos · sin datos | — | — | **0,872** / 0,000 |
| **Reaferente (propuesta)** | **+2,482** | **20/20** | 1 · 1 · 1 · 1,64 · 3,00 · 2,80 | aparece 20/20; +0,300; +0,391 | +0,057 | 0,000 / 0,000 |

**Qué pasa con cada regla:**
- **Sin borrar por ausencia,** el lector persevera: vuelve a donde comió durante la muestra y la ventana se agota. Anula el 87 %.
- **Con «llegar y no encontrar»,** en la demora larga va a lo recordado, lo encuentra vacío y lo borra. Con demora 48, K_R = 0.
- **Con la regla literal,** el almacén se vacía antes de la respuesta.

**La propuesta, la regla literal sin lo reaferente:**
- **Qué se descuenta:** que desaparezca la pieza sobre la que uno acaba de actuar es la consecuencia esperada de la propia acción, no una ausencia que haya que aprender. Es la reaferencia: el organismo separa los cambios que causa él de los que vienen de fuera (von Holst, E. y Mittelstaedt, H., 1950, «Das Reafferenzprinzip», *Naturwissenschaften* 37, 464-476; DOI 10.1007/BF00622503, comprobado en el DOI el 17/12/2026). IdA ya usa el principio: la copia eferente de `Anticipacion` (`docs/DISENO_COMPONENTES.md:231`).
- **Qué cambia en la entrada:** cada entrada lleva una marca, «su pieza se ha visto desde su último efecto». Registrarla o refrescarla la pone en falso, porque la pieza puede haberse consumido. Ver la pieza la pone en verdadero y guarda su posición.
- **Cuándo se borra:** solo una entrada marcada, si su posición está dentro de la vista (`espacio.percibidas`) y su pieza no está. Es la regla del director, sin lo que causó el propio organismo.
- **Qué lee el lector:** las mismas entradas marcadas cuya pieza no está a la vista.
- **Qué no cambia:** una entrada sin marcar sigue actuando sobre su pieza si reaparece, como en la iteración 1.

En el laboratorio:
- **En la muestra y en la demora,** lo comido no se borra ni se persigue.
- **Al abrir la respuesta,** desde el inicio se ven las 9 W: las entradas quedan marcadas con su posición.
- **Tras la primera elección,** las recordadas que salen de la vista atraen por su posición. La que se ve vacía (porque se eligió) es la que se acaba de comer: se refresca y queda sin marcar.

En Crafter:
- El agua no se consume: tras beber se sigue viendo, se marca y, al alejarse, el lector la lee.
- Una vaca comida desaparece: su entrada queda sin marcar.
- Una vaca que se ve y luego se aleja de la vista atrae por la última posición en que se vio. Se borra si esa posición vuelve a la vista sin ella.

**Es una decisión del director** (pregunta 1 de H.10): la regla escrita, tal cual, deja el lector sin nada que leer en el laboratorio.

### H.6 Por qué cumple el hito (d): no es una lista de lugares por clase

| | Lista de lugares por clase (lo prohibido; hoy `Memoria.donde`) | El almacén con el lector |
|---|---|---|
| Clave | la clase (`donde[clase]`, `lugares.py:96-99`) | el id de la pieza que dio el efecto (`activo.py:33-34`, `registrar`, 38-48) |
| Cuántas por clase | una ubicación por clase | hasta C piezas de la misma clase a la vez, cada una con su activación |
| Capacidad | sin límite de clases | C = 4 en total, todas las relaciones juntas; la nueva desplaza a la menos reciente (`activo.py:46-47`) |
| Peso | ninguno | por recencia, a = (C − rango)/C (`activo.py:60-73`); entra en el valor de la pieza, v + (1 − v)·a |
| Cómo se olvida | `olvidar_donde` al llegar y no encontrar (`recordar_comida.py:48,98`) | desplazamiento, efecto nulo, sueño, otra clase con el mismo id (`memoria_trabajo.py:52-73`) y la ausencia exaferente (H.5) |
| Qué se lee | el lugar de una clase | por relación (`activaciones(relacion)`, `activo.py:69`): lo que prometió esa relación, sea de la clase que sea; la posición es la de la pieza, no la de la clase |
| Quién lo lee | `RecordarComida` (una ruta a un destino) | el valor de cada pieza percibida y el gradiente (`Valoracion`): compite con lo visto en el mismo criterio |

Dos W de la misma clase, una recordada y otra no, valen distinto. Una lista por clase no puede distinguirlas.

La posición no se guarda por la clase ni por el lugar: es un atributo de la pieza, guardado al verla, que se pierde con la pieza.

El lector no tiene ningún caso del aparato: no lee la fase, el reloj ni el semidiamante.

### H.7 Qué estrategias existentes cambian, y en qué casos

| Estrategia o lugar | Cambia cuando | Mundos y pruebas que lo tienen |
|---|---|---|
| `Alimentarse`, COMER (`alimentarse.py:353` y 307-312) | un destino de comida vale más que lo que está al alcance. (1) Una pieza recordada, a la vista o fuera de ella (marcada), vale más que la del alcance. (2) Lo del alcance se come por hábito o sin creérselo (nutritivo 0), y se ve o se recuerda otra cosa creída: ahora se va a lo creído en lugar de comer lo cercano por hábito | MiniGrid: laboratorio, extinción con elección (la clase extinguida se come por hábito; con la otra a la vista, ahora se va a la otra), tareas con comida. Crafter: agua por casilla (va a la casilla recordada si vale más que la de al lado), vacas recordadas. La cámara no (sin espacio) |
| `Valoracion`, gradiente (`valoracion.py:156-166`) | hay entradas marcadas cuya pieza no se ve, con hambre | MiniGrid, Crafter (agua, vacas que salen de la vista). No en la cámara |
| `Alimentarse`, ACERCARSE (`_destino_comida`) y su elegibilidad (`alimentarse.py:346`) | el gradiente es > 0 por lo recordado sin nada visto: `Alimentarse` pasa a ser elegible donde antes no lo era | ídem |
| `SeguirEnMovimiento` (`seguir_en_movimiento.py:29-30`) | ídem: deja de ir a lo nuevo y va hacia lo recordado | ídem |
| `RecordarComida` | sin cambio de código; compite con `Alimentarse`, que ahora es elegible en casos en que no lo era | MiniGrid y Crafter, cuando hay hambre y nada a la vista |

El cambio de conducta general es el que dice el director: **IdA a veces dejará comida visible y cercana por otra recordada que vale más.** En el laboratorio es lo que se busca. Fuera, cambia la extinción con elección y Crafter. Entra en el inventario por ejecución (arnés y pruebas animales de la fase 1) y en la regresión, con las puertas de D8.

### H.8 Predicciones (simulación; ninguna cifra vuelve al diseño)

Laboratorio, con la regla de comparación, el lector y el borrado reaferente (`iter2/sim/lab_iter2-reaf.txt`; 20 réplicas × 60 vidas):

| | Predicción |
|---|---|
| (a) K_R(1, 0) | 1,00 frente a 0,00 |
| **(b) ΔK_R** | **+2,48**; pasa 20/20 |
| K_R por celda (1,0 · 1,4 · 1,48 · 2,4 · 4,4 · 6,4) | 1,00 · 1,00 · 1,00 · 1,64 · 3,00 · 2,80 |
| (c) | aparece 20/20; C_carga +0,300; C_demora +0,391 |
| La curva de demora | plana: K_R(1,0) = K_R(1,4) = K_R(1,48) = 1,00 |
| PI | +0,057; aparece en 14/20 réplicas |
| Anulados rama / base; p99 de la mayor diferencia por celda | 0,000 / 0,000; 0,004 (anulados), 0,000 (omisiones) |
| Respuestas con v < 0,5 al abrir, rama / base | 5,9 % / 50,4 % |

La predicción de ΔK_R está por encima de 1,5, así que no se dice nada en la parada por ese motivo.

Con v fija, +2,47 (`lab_iter2-reaf+v_fija.txt`): la dinámica de v tampoco pesa aquí.

Sin el lector (solo la regla de comparación), +2,29. El lector suma +0,19 y sube la carga 4 de 2,72 a 3,00.

**Cámara** (`iter2/sim/camara_v{0,1}.txt`; sin espacio, la iteración 2 no cambia nada allí): ΔK_R +3,33, (b) 20/20; K_R por celda 1 · 1 · 1 · 2 · 4 · 4,01; (c) aparece, C_carga +0,166, C_demora +0,166; PI 0,000. Lo mismo con v fija: la cámara ordena por nutritivo y una entrada viva (a > 0) va delante de las demás con v = 0 o con v = 0,6.

Lo medido en el hito de la cámara fue ΔK_R +3,376 y C_carga +0,160.

**Límites del modelo:**
- No reproduce la confianza de `main` (H.2).
- No tiene la rama por necesidad ni la elegibilidad del Tribunal: supone que `Alimentarse` gana siempre con hambre, como en la traza.
- No modela el olor ni `RecordarComida`, que no aparecen en la traza de la respuesta (D4).

### H.9 Puertas (las de D8, con la variante reservada precisada)

- (a), (b), (c), (d), (e), M_A y M_O, la regresión y el humo: como en D8 y F, sin cambios. Mismas semillas (31 y 32, 60 vidas cada una, pareadas con `main` de B1).
- (d) la revisa el revisor con H.6.
- **(f) La variante reservada del laboratorio (5090–5099):**
  - Una sola vez, al final, y solo si todo lo anterior cumple.
  - **Se juzga con (b) ΔK_R > 1,25** (Wilcoxon sobre ΔK_R − 1,25, p < 0,01, media > 0) **y con (c)** («aparecen» C_carga y C_demora, margen 0,10). No basta con que aparezca la firma.
  - **Mismo tamaño que el hito:** 120 vidas, 12 por semilla. Se parean con `main` en las mismas semillas y vidas; `main` se ejecuta también allí, porque B1 no las tiene.
  - **Si (b) no pasa en la variante, el hito no se cumple, aunque pase con 31 y 32.**
- La ablación sigue siendo por identidad: con `MemoriaTrabajo.ACTIVA` apagado, `Valoracion` no encuentra entradas, el gradiente no cambia y el criterio de COMER es el de hoy, porque sin entradas los valores por clase son iguales (H.4). Se demuestra como en la iteración 1 (P1 con `EQUIVALENCIA: OK` y hashes de la respuesta demorada).
- **Un riesgo para la identidad:** el criterio de COMER cambia la conducta sin memoria si dos clases visibles tienen distinto valor (H.7, caso 2). Para que la ablación siga siendo `main`, el criterio solo se aplica con `ACTIVA` encendido.

  **Pregunta 3 de H.10:** ¿el criterio de COMER es parte del mecanismo (bajo el interruptor) o una regla general siempre encendida? Si es general, la ablación ya no es `main`, y la puerta (e) se juzga contra `main` con el criterio encendido.

### H.10 D18 y las preguntas para el director

| | Iteración 1 | Iteración 2 | Por qué |
|---|---|---|---|
| Componentes | +1 (`MemoriaTrabajo`) | +0 | El dueño guarda además la marca y la posición |
| Componentes modificados | `Valoracion` | `Valoracion` (lector en `_lugares`), `Alimentarse` (criterio de COMER), `MemoriaTrabajo` (marca, posición, borrado por ausencia) | H.4, H.5 |
| Secciones | +1 (`activo`) | +0 | La entrada pasa de (clase, relación, latido) a (clase, relación, latido, marca, posición) |
| Estrategias | 0 | 0 | — |
| Piezas | 0 | 0 | — |
| Parámetros | `CAPACIDAD` (atada), `ACTIVA` | +0 | Alcance (`alcance_gradiente`, del `Perfil`), hambre > 0 (el umbral de `Alimentarse`) y el campo visual (`espacio.percibidas`): todo existe |

Paquetes base que tocará la implementación: `ida/nucleo/memoria/activo.py`, `ida/core/memoria/memoria_trabajo.py`, `ida/s1/sentir/valoracion.py` e `ida/s1/reaccionar/estrategias/alimentarse.py`. Rasgo del arquetipo que lo modula: ninguno nuevo.

**Preguntas:**
1. **La regla de borrado (H.5).** Tal como está escrita, vacía el almacén en el laboratorio: 0,000 de supervivencia en las trazas, ΔK_R 0 en la simulación. Propongo la versión reaferente: borra solo las entradas cuya pieza se ha visto desde su último efecto, y el lector solo lee esas. ¿Se acepta, o se prefiere otra?
2. **El hambre en el lector:** `hambre() > 0` en `Valoracion`, que hoy no lee el soma. Alternativa: sin la condición, como la comida vista, que también guía a `SeguirEnMovimiento` sin hambre. ¿Cuál?
3. **El criterio de COMER**, ¿bajo el interruptor `ACTIVA` (la ablación es `main` por identidad) o siempre encendido (regla general; cambia la extinción con elección también sin memoria)? Recomiendo el interruptor para este paso, y anotar en PENDIENTES que el criterio único vale por sí mismo.

### H.11 Decisiones del director, del revisor y del autor (17/12/2026): el diseño que se implementa

1. **El borrado reaferente, aprobado** (H.5). Una ausencia causada por la propia acción no borra. La regla literal se aplica solo a las entradas cuya pieza se ha vuelto a ver desde su último efecto. Fundamento: la reaferencia (von Holst y Mittelstaedt, 1950) y la copia eferente que IdA ya usa en `Anticipacion` (`docs/DISENO_COMPONENTES.md:231`).
   - La entrada guarda una marca («su pieza se ha visto desde su último efecto») y la posición de la pieza la última vez que se vio.
   - Registrar o refrescar la entrada pone la marca en falso.
   - El dueño (`MemoriaTrabajo`) la pone en verdadero al ver la pieza, y borra una entrada marcada cuya posición está en el campo visual (`espacio.percibidas`) sin su pieza.
2. **El lector, fuera de este paso.** Por D18 y por ser la última iteración, se implementa el diseño más pequeño que cumple: la comparación sola da +2,29, con (b) en 20/20 (H.5). El índice por relación sigue existiendo, sin lector. El lector va a `docs/PENDIENTES.md`, F2-5, con sus cifras y su regla.
3. **La regla de comparación, con su propio interruptor:** `Alimentarse.GANANCIA_NETA`, encendido por defecto y no bajo `MemoriaTrabajo.ACTIVA`. Es una regla general de forrajeo (Stephens y Krebs, 1986), no memoria.
   - **Qué hace:** se come lo que está al alcance solo si su valor neto no es menor que el del mejor destino de comida.
   - **El descuento es el gradiente que ya existe:** v·(1 − d/alcance) (`ida/s1/sentir/valoracion.py:164`), con alcance = `perfil.escala.alcance_gradiente` (`valoracion.py:149`; D15). **No es un parámetro nuevo para D18.**
   - **Las claves con las que se compara:**
     - lo que está al alcance, con la de COMER (`nutritivo − peligro`, `alimentarse.py:371`), descontada por su distancia con el mismo gradiente: nutritivo·(1 − d/alcance) − peligro;
     - el destino, con la de `_destino_comida` (`nutritivo − 1,5·peligro`, `ida/s1/comun.py:140`).

     El peligro solo puede bajar el destino, y entonces se come lo cercano, como hoy.
   - **Dónde se aplica:** en las dos ramas de `Alimentarse` (`paso`, línea 353, y la rama por necesidad, líneas 307-312).
   - **P1 (equivalencia):** con los dos interruptores apagados, idéntico a `main`.
   - **La ablación (e):** con la memoria apagada y la comparación encendida. Predicción: idéntica a `main` en la respuesta demorada, porque sin memoria todas las W valen lo mismo. En la simulación, la base con la comparación encendida da las mismas vidas que la base de la iteración 1 (`iter2/sim/lab_iter2-reafsin+base_comp.txt`). Se demuestra ejecutando.
   - **Lo que la comparación cambie sin memoria** (la extinción con elección de MiniGrid, el agua y las vacas de Crafter; H.7, caso 2) es un cambio de conducta real: entra en el inventario por ejecución y en la regresión.
4. **El alcance de lo que demuestra el hito.** Sin el lector, el hito demuestra que **la memoria de lo reciente y valioso orienta la elección entre lo que se percibe** (con capacidad, desplazamiento, borrado, firma, ablación y variante reservada). **No demuestra que IdA recuerde dónde está lo que no ve.** Así se escribe también en el INFORME y en la HOJA.
5. **Crafter en este paso: solo el control de humo** (no empeorar). La medida del aprovechamiento (la duración de la vida y la Score con Holm) pasa al paso que añada el lector (F2-5), porque depende de recordar lo que no se ve. Escrito en la HOJA (fila 2 de la fase 2) y en F2-5 antes de medir.

Lo que cambia de H.10:
- No se modifica `Valoracion`.
- Los Componentes modificados son `Alimentarse` (la comparación y su interruptor) y `MemoriaTrabajo` (la marca, la posición y el borrado reaferente), y la sección `activo` (la entrada con su marca y su posición).
- Parámetros nuevos: solo el interruptor `GANANCIA_NETA`, que sirve para la ablación.
- Preguntas de H.10: la 1, aprobada; la 2 no aplica (sin lector); la 3, con interruptor propio.

**Predicciones del diseño que se implementa** (comparación más borrado reaferente, sin lector: `iter2/sim/lab_iter2-reafsin.txt`; 20 réplicas × 60 vidas; 17/12/2026; ninguna cifra vuelve al diseño):

| | Predicción |
|---|---|
| (a) K_R(1, 0) | 1,00 frente a 0,00 |
| **(b) ΔK_R** | **+2,29**; pasa 20/20 (≥ 1,5) |
| K_R por celda (1,0 · 1,4 · 1,48 · 2,4 · 4,4 · 6,4) | 1,00 · 1,00 · 1,00 · 1,56 · 2,77 · 2,53 |
| (c) | aparece 20/20; C_carga +0,333; C_demora +0,443 |
| La curva de demora | plana (1,00 en las tres demoras) |
| PI | +0,056; aparece en 17/20 |
| Anulados y omisiones, rama / base | 0,000 / 0,000; p99 de la mayor diferencia por celda: 0,000 y 0,000 |
| (e) ablación (memoria apagada, comparación encendida) | idéntica a la base de `main` |
| Con v fija (`lab_iter2-reafsin+v_fija.txt`) | +2,29 |

El borrado reaferente sin el lector no cambia el veredicto: frente a la comparación sola, +2,290 frente a +2,293, y PI +0,056 frente a +0,052. En el laboratorio, lo único que borra son las entradas de ensayos anteriores que se vieron en la respuesta y faltan en la muestra siguiente.

**La cámara**, sin espacio, no cambia respecto a H.8: +3,33, C_carga +0,166.

### H.12 Notas de la implementación (17/12/2026, antes de medir)

1. **La comparación va solo en la rama sin necesidades distinguidas** (`Alimentarse.paso`), no en la rama por necesidad (`_paso_por_necesidad`). Es una desviación de H.11, punto 3 («las dos ramas»). La forma del descuento y el alcance son los aprobados.
   - **El motivo:** el gradiente de `Valoracion` no dice qué necesidad satisface el destino. En la rama por necesidad (Crafter y la cámara con apetito específico), comparar lo que está al alcance con `_destino_comida` haría que IdA, con sed y agua al alcance, fuera hacia una comida recordada.
   - **Además, la rama por necesidad no es coherente con la regla:** su ACERCARSE va primero a lo aceptable visible por deseo × proximidad, que es lo mismo que está al alcance, y no a `_destino_comida`.
   - **Hacerlo bien exige** un destino por necesidad, que no existe.
   - **Consecuencia:** la comparación no cambia la conducta de Crafter cuando hay piezas `Apetencia`, que es lo habitual; lo dirá el inventario por ejecución. Va a PENDIENTES con F2-5.
   - El laboratorio usa la rama sin necesidades (D4: ninguna pieza `Apetencia` en la traza), así que las predicciones de H.11 no cambian.
2. **El peligro, con la clave de cada lado** (corrige H.11, punto 3):
   - el destino, con `nutritivo − 1,5·peligro`;
   - lo que está al alcance, con `nutritivo·(1 − d/alcance) − peligro`.

   El peligro del destino hace comer lo cercano. El peligro de lo cercano puede hacer que IdA vaya a un destino seguro que valga lo mismo, porque el peligro ya resta en la clave de COMER. En los dos casos, el peligro solo aleja de lo peligroso.
3. **El borrado reaferente.**
   - **Qué guarda la sección:** junto a las entradas, la marca con la posición (`Activo.vistas`).
   - **Cuándo borra el dueño:** en su `aprender`, después de la regla b). Marca las entradas cuyas piezas ve y borra las marcadas que faltan en el campo visual del cuerpo (`espacio.percibidas`).
   - **Sin espacio o sin campo visual,** solo marca: la cámara no borra por ausencia.
   - **Una entrada marcada que se refresca en el mismo latido** (se acaba de comer su pieza) se borra primero y se registra después como nueva. El resultado es el mismo que el de un refresco: la más reciente y sin marca.
4. **Tests nuevos:**
   - `tests/test_ganancia_neta.py`: empate exacto con un solo valor por clase, lo que vale más lejos, el peligro, y sin espacio o con la regla apagada;
   - en `tests/test_memoria_trabajo.py`: la marca de la sección, el borrado reaferente y una vida del laboratorio con la memoria apagada, idéntica con la comparación encendida y apagada (semilla 31, vida 1).

### H.13 El fallo de implementación, la simulación corregida y el lector (17/12/2026, antes de medir)

**1. El fallo de implementación.**
- En la medición de la iteración 2 (INFORME, §8), `_vale_mas_lejos` leía la posición de la pieza al alcance en `datos["pos"]` de las piezas de `objetos()`, que no la llevan. La regla devolvía siempre False y la comparación no actuó: (b) +1,005, la cifra de la iteración 1.
- Corregido en `75fee34`: la posición se lee de la exterocepción (`_posicion`, `ida/s1/comun.py:114`).
- El test nuevo (`tests/test_ganancia_neta.py`) usa piezas como las entrega el mundo: falla con el código anterior y pasa con el corregido.
- El diseño aprobado no llegó a probarse, así que no cuenta como fallo del diseño (respuesta del director).

**2. La simulación corregida: COMER gira y come en el mismo latido.**
- Lo que suponía la simulación de H.8 y H.11: que girar hacia una W de lado ocupa un latido con una decisión nueva.
- Lo que dicen las trazas de la medición fallida (`iter2/traza_vista.py`): los 1069 COMER de la respuesta comen su W en su latido, 358 de ellos con la W de lado. Es la sinergia de la locomoción por giro: la acción incluye el giro.
- La corrección (`RD_SINERGIA=1` en `iter2/sim_mt2.py`) describe cómo actúa IdA. No ajusta ningún parámetro del mecanismo: alcance, capacidad, v, el 1,5 del peligro y la forma del descuento son los de H.11.
- Aun así, se apoya en datos del laboratorio vistos después de diseñar. La garantía es la variante reservada 5090–5099, juzgada con (b) y (c) (paso 9 del orden de la medición).

Predicciones con la sinergia (20 réplicas × 60 vidas):

| Escenario | ΔK_R | (b) pasa |
|---|---|---|
| iteración 1 | +1,08 | — |
| sin lector | +1,51 | 16 de 20 |
| con lector | +2,50 | 20 de 20 |

**3. La decisión (autor, director y revisor, 17/12/2026).**
- Se añade el lector del índice por relación (F2-5) a este paso: es una de las dos variantes de H.11, no una iteración nueva.
- No se mide la variante sin lector. Se mide una sola vez.
- Se deshace el recorte del alcance: el hito vuelve a demostrar la memoria de lo reciente y valioso, también de lo que no se ve, y la medida del aprovechamiento en Crafter vuelve a este paso (HOJA, fila 2, y F2-5, nota fechada).
- La desviación H.12 (la comparación solo en la rama sin necesidades) queda aprobada con su motivo.
- Si (b) vuelve a fallar, no hay más iteraciones.

**4. La condición de «vuelto a ver» y su equivalencia con el código.**

La condición: el lector solo lee las entradas marcadas (su pieza se vio después de su último efecto; `Activo.vistas`) cuya pieza no está en la percepción actual.

El orden del código importa:
- `Valoracion` es preatentiva y la preatención corre antes de `aprender` (`ida/core/latido.py`, pasos 3b y 4).
- Así, el gradiente del latido t+2 lee lo que dejó el `aprender` de t+1: marcas con la percepción de t+1 y la comida de t ya registrada, porque el efecto de comer en t se juzga en t+1, después de marcar (`ida/core/memoria/memoria_trabajo.py`, `aprender`: regla b), `_reaferente` y registro, en ese orden).

En la simulación:
- **Primer modelo del retraso:** marcaba con la percepción de t y registraba la comida antes de marcar. Marcaba así la W recién comida, que aún estaba en la percepción de t, y la borraba en el latido siguiente. Daba −0,01 (0 de 20) y no corresponde al código: se descartó.
- **El modelo que reproduce el orden del código** (`RD_MARCA_TRAS=1` en el commit `ec1591a`) marca con la percepción del latido anterior y registra la comida un latido después, tras marcar.

| Escenario, con la sinergia y el orden del código | ΔK_R | (b) pasa | C_carga | C_demora | PI |
|---|---|---|---|---|---|
| con lector (`iter2-reaf`) | **+2,54** | 20 de 20 | +0,292 | +0,380 | +0,118 |
| sin lector (`iter2-reafsin`), no se mide | +1,50 | 14 de 20 | +0,474 | +0,664 | +0,066 |

- K_R por celda, con lector: (1, 0) 0,74; (1, 4) 1,00; (1, 48) 1,00; (2, 4) 1,65; (4, 4) 3,04; (6, 4) 2,87.
- Anulados: 0,000 en la rama y en la base. La base (C = 0) da −0,014.
- Salidas: `iter2/sim/sinergia_tras2_lab_*.txt`.
- **Esta es la predicción del hito.** Supera 1,5. (c) se predice con los dos contrastes positivos.

**5. El lector, en las dos ramas de `Alimentarse`.** Va bajo `MemoriaTrabajo.ACTIVA`: con el interruptor apagado, el dueño no registra nada (`aprender` vuelve al principio), el almacén está vacío y el lector no tiene qué leer. La comparación conserva su propio interruptor (`Alimentarse.GANANCIA_NETA`).
- **La sección** (`Activo.recordadas(relacion, vistas)`, nueva) da, para las entradas de `relacion` marcadas con posición cuya pieza no está entre `vistas`: el id, la clase, la activación y la posición recordada.
- **Rama sin necesidades: el gradiente de `Valoracion._lugares`.**
  - Las entradas recordadas entran en `deseables`, junto a las piezas vistas, con su posición recordada y `nutritivo` = v + (1 − v)·a. Su v es `VALOR_NUTRITIVO` si `cree(clase, NUTRITIVO)`, y 0 si no (la fórmula de la iteración 1).
  - Condiciones: hambre (`ctx.soma.hambre() > 0`), el `nutritivo` sin declarar, y el rasgo «nutritivo» sin ambigüedad entre las necesidades declaradas (el criterio de `Alimentarse._olor_sin_ambiguedad`).
  - Desde ahí llega, sin cambiar su código, a `_destino_comida` (`Alimentarse.paso` y `actuar`) y a `SeguirEnMovimiento`.
  - En Crafter las dos necesidades declaradas comparten «nutritivo», así que el gradiente no lleva recordadas: un lugar que huele a «nutritivo» no dice si es comida o agua (el motivo de H.12).
- **Rama por necesidad: `Alimentarse._actuar_por_necesidad`, paso ACERCARSE.**
  - Después de lo visible (`vista`) y antes del gradiente (`_destino_olor`), entra la mejor entrada recordada que satisface el impulso, por v·(1 − d/alcance).
  - IdA se mueve hacia ella con el lugar que más acerca a la posición recordada: `_hacia` de `ida/s1/comun.py`, separado en `_hacia_pos` sin cambiar su resultado.
  - `_paso_por_necesidad` y `_elegible_por_necesidad` cuentan con ella, para que ACERCARSE sea elegible sin nada a la vista.
  - Que una entrada satisface el impulso se lee en la sección «satisface» (`Aliestesia.satisfaccion(clase)`) con el mismo umbral que lo visible (`SATISFACE_MIN`). Sin la sección, o si la sección no sabe nada de la clase, no atrae.
  - Es la lectura de F1-4: una comida recordada atrae con hambre y nunca con sed; un agua recordada, al revés. **Nota para el director:** «NUTRITIVO, con hambre» se ha leído como «lo que la clase satisface según lo aprendido». En Crafter, el agua también se guarda con NUTRITIVO, y atarla al hambre repetiría el error de F1-4.
- **El borrado, la seguridad y el Tribunal no cambian:**
  - el borrado, con las reglas de siempre (desplazamiento, efecto nulo, sueño, misma clase y reaferente);
  - la seguridad: los lugares peligrosos siguen fuera de `_hacia` (peligro ≥ 0,8) y de `_destino_comida`;
  - el Tribunal: el lector solo propone por las vías que ya existen.

**6. Qué se espera en cada mundo, y la comprobación de que actúa.**
- **En el laboratorio** manda la rama sin necesidades (no hay piezas `Apetencia`): el lector actúa por el gradiente.
- **En la cámara** no hay espacio: el lector no actúa.
- **En Crafter** solo puede actuar por la rama por necesidad (gradiente ambiguo).
- Contadores de solo lectura de los latidos en que actúa cada regla nueva: la comparación, el lector (en el gradiente y en ACERCARSE por necesidad) y el borrado reaferente.
  - Si una regla da 0 donde este apartado dice que debe actuar, PARA.
  - Si el lector da 0 en Crafter, no se mide el aprovechamiento: se informa y decide el autor.

**7. D18.** No hay Componentes, estrategias ni parámetros nuevos. Hay un método nuevo en la sección (`recordadas`), una lectura nueva en `Valoracion` y en `Alimentarse`, y la separación de `_hacia`. Rasgo del arquetipo que lo modula: ninguno.

## H.14 Iteración 3, «opción B»: la memoria sesga la competición (18/12/2026, antes de medir)

Respuesta del director a la parada de la regresión (iteración 3, excepcional), y a la parada de la clasificación, aprobada por el autor. Se mide una sola vez. Si (b) falla, o la regresión cambia algún veredicto, no hay más iteraciones.

### H.14.1 Por qué

La regresión de la §10 del INFORME encontró dos causas, según el director:
- **La duración.** Sin decaimiento, en las pruebas del olvido nada desplaza la entrada durante el intervalo de retención: la memoria de trabajo dura más que la de largo plazo.
- **El alcance, que es la causa de fondo.** v + (1 − v)·a sube el valor absoluto de la pieza recordada. Con una sola fuente, la memoria sustituye a R11 tras el primer premio: responde al máximo en A y en la readquisición, y el ahorro no puede verse.

### H.14.2 El diseño

1. **La memoria sesga la competición entre candidatos** (competición sesgada: Desimone y Duncan, 1995). No sube el valor con el que se decide si responder.
   - **Orden.** Entre dos o más candidatos de la misma relación (varias W a la vista, destinos vistos y recordados, entradas recordadas, o lo que está al alcance frente a un destino en la regla de comparación), lo recordado se ordena con v + (1 − v)·a.
   - **Umbral.** La decisión de responder o no se toma con v, como en `main`: el sorteo del hábito y del primer contacto, la elegibilidad de las estrategias, los umbrales de `nutritivo` y la fuerza de las propuestas en el Tribunal.
   - Las piezas recordadas que inyecta el lector pasan los umbrales con v, como las vistas.
2. **El decaimiento, como cota superior:** a = (C − rango)/C · exp(−edad/τ), con la edad en latidos desde el último efecto de la entrada.
   - τ es `Proposicion.TAU_OLVIDO` = `TAU_OLVIDO_LATIDOS` = 150 latidos (`ida/nucleo/memoria/proposiciones.py:378`): la constante de R10 para una huella sin confirmaciones.
   - Una entrada de la memoria de trabajo es una huella sin consolidar y no puede durar más que ella. Es una cota, no su valor biológico (como τ = 6 en el paso 0d).
   - No es un parámetro nuevo. A los 750 latidos, a ≤ exp(−5) < 0,007.
3. **Lo demás no cambia:**
   - la capacidad 4;
   - los borrados: desplazamiento, efecto nulo, sueño, misma clase y reaferente;
   - la comparación, con su propio interruptor (`Alimentarse.GANANCIA_NETA`);
   - el lector y su condición de «vuelto a ver».
4. **Las dos clases de «dónde».**
   - La memoria de trabajo decide entre dos o más opciones, vistas o recordadas.
   - Con una sola opción recordada y nada a la vista, decide `RecordarComida`; en el futuro, lo consolidado del paso 4.
   - El lector no crea por sí solo un destino que `RecordarComida` no habría creado. «Por sí solo» significa sin nada de la misma relación a la vista. Con algo a la vista, el lector sigue metiendo en la competición las entradas recordadas no vistas, como en la iteración 2.

### H.14.3 La clasificación de cada lectura de `nutritivo` (aprobada por el director, 18/12/2026)

| Dónde | Qué hace | Clase | ¿Lee la percepción completa? |
|---|---|---|---|
| `ida/s1/sentir/saliencia.py:36` → `ida/s1/sentir/imagen.py:10` → `ida/s1/interpretar/objeto.py:17` | la saliencia y el cuello de botella de la atención (7 cosas) | **umbral** (decisión del director): el mismo arousal decide la atención frente a cualquier clase, el desplazamiento de la Onda, la memoria rápida y el indicador de peligro | — |
| `ida/s1/sentir/valoracion.py:145-148` | el `nutritivo` de las cosas | **umbral**: vuelve a ser v, como en `main` | — |
| `ida/s1/sentir/valoracion.py:180-192` | el gradiente de los lugares | se divide: el valor del lugar (> 0 habilita un destino) es **umbral**, con v; cuál de los lugares, entre fuentes vistas y recordadas, es **orden** (`Valoracion.orden_lugar`) | sí: las cosas de la percepción completa (`ctx.onda.ev("Exterocepcion")`), no las 7 atendidas. En el laboratorio, la elección del destino lee las 9 cajas |
| `ida/s1/comun.py:99` (`_nutritivo` ≥ 0,3) | si algo cuenta como comida | umbral | — |
| `ida/s1/comun.py:143-144` (`_destino_comida`) | elegir el mejor lugar, y exigir valor > 0 | orden para elegir; umbral para el > 0 | sí (`lugares`, `ida/sistemas/piezas.py:17-27`, de la exterocepción) |
| `ida/s1/reaccionar/estrategias/alimentarse.py:410, 428, 434` | elegir entre las W al alcance o a la vista | orden (`Valoracion.orden_cosa`) | **no: leen `objetos(ctx)`, las 7 atendidas.** Lo que está al alcance siempre está entre lo atendido (la saliencia crece con la proximidad), pero una W a la vista lejana puede quedar fuera |
| `ida/s1/reaccionar/estrategias/alimentarse.py:402-403` (`_vale_mas_lejos`) | lo que está al alcance frente al destino | orden, con los dos valores ordenados | lo de al alcance, de las atendidas; el destino, de la percepción completa |
| `ida/s1/reaccionar/estrategias/alimentarse.py:365, 438, 442` | la fuerza de las propuestas en el Tribunal | umbral (decisión 1 del director) | — |
| `ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:30` | elegir entre lugares | orden | sí (`lugares`) |
| `ida/s3/reaccionar/estrategias/comer_lo_nutritivo.py:31-32` | elegir el mejor lugar, y exigir valor > 0 | orden para elegir; umbral para el > 0 | sí (`lugares`) |
| `ida/s2/reaccionar/estrategias/recordar_comida.py:32, 63`; `ida/s3/reaccionar/impulso.py:34`; `ida/s3/reaccionar/estrategias/perseguir_metas.py:141` | si hay comida a la vista | umbral | — |
| `ida/s1/interpretar/supervivencia.py:54-64` (y `:33`) | si algo es un recurso, y su arousal | umbral. El objeto más atractivo que calcula no lo lee nadie | — |
| `ida/s2/interpretar/valor.py:31`, y de ahí `ida/s1/comun.py:79` y `ida/s3/interpretar/creencia.py:31` | el rechazo por valencia negativa; las creencias | umbral | — |
| `ida/s1/interpretar/apetencia.py:75, 215` | si parece comestible; el previo de cuánto satisface | umbral | — |
| `ida/s1/interpretar/objeto.py:22` | lo que aprenden los conceptos (bloque E3, apagado en los mundos medidos) | aprendizaje, con v | — |
| Rama por necesidad: `ida/s1/reaccionar/estrategias/alimentarse.py`, `_actuar_por_necesidad` (`cerca` y `vista`) | elegir entre lo que satisface el impulso | orden: clave + (1 − clave)·a, con clave = max(deseo, valor de la acción) (decisión 2 del director) | no: lee `objetos(ctx)`, las 7 atendidas |

**Mejora futura, no de este paso (PENDIENTES):** la versión más fiel a la teoría. Separar la saliencia en dos valores, para que la memoria también compita por la atención.

### H.14.4 Dónde actúa en el código

- **`Activo`** (`ida/nucleo/memoria/activo.py`): la activación con el decaimiento. `activaciones`, `activacion` y `recordadas` reciben `ahora`.
- **`Valoracion`** (`ida/s1/sentir/valoracion.py`):
  - **Las cosas** llevan `nutritivo` = v, como en `main`.
  - **El gradiente (umbral):** lo deseable visto (v > 0,1) y, solo si hay algo visto, las entradas recordadas, con su v. El lector conserva sus condiciones de la iteración 2: hambre y «nutritivo» sin ambigüedad.
  - **`orden_cosa(ctx, o)`:** v + (1 − v)·a si `o` tiene una entrada de su misma clase; si no, v.
  - **`orden_lugar(ctx, lugar)`:** con dos o más fuentes (vistas que pasan el umbral, más las recordadas si hay algo visto) y alguna entrada activa entre ellas, el máximo, sobre las fuentes a las que el lugar acerca, de (v + (1 − v)·a)·(1 − d/alcance). Si no, el `nutritivo` del lugar. Con una sola fuente, el orden es el de `main`.
  - En los mundos que entregan `nutritivo` hecho, los dos devuelven el rasgo.
  - Se calculan al decidir, en la cognición, después de `aprender`. La preatención solo puede cambiar los rasgos de una pieza (`ida/nucleo/onda.py:376`) y no se añade un rasgo nuevo.
- **Los puntos de orden de la tabla** usan `orden_cosa` u `orden_lugar`. Los de umbral leen el rasgo, como en `main`.
- **La rama por necesidad** (`Alimentarse._actuar_por_necesidad`):
  - `cerca` y `vista` se ordenan con clave + (1 − clave)·a.
  - Si hay algo a la vista que satisface el impulso, las entradas recordadas que lo satisfacen («satisface», `SATISFACE_MIN`) compiten con lo visible: su clave es el valor de COMER de su clase para la necesidad, sesgada igual, por (1 − d/alcance). Lo visible usa su proximidad.
  - Sin nada a la vista, el lector no actúa: ya no hace elegible ACERCARSE ni decide el paso.
- **`RecordarComida`** (`ida/s2/reaccionar/estrategias/recordar_comida.py`) lee la sección `activo`. D7 lo permite: escribir solo lo hace el dueño.
  - Si decide ir (sus condiciones con v, sin cambios) y no hay en la percepción nada de la relación que pase el umbral (el lector está inactivo), compara su destino, v·(1 − d/alcance), con las entradas recordadas, (v + (1 − v)·a)·(1 − d/alcance).
  - Si gana una entrada, su propuesta va al lugar que más acerca a la posición recordada.
  - La fuerza de la propuesta no cambia (es umbral).
  - En los mundos con «nutritivo» ambiguo, solo cuentan las entradas que satisfacen el impulso de la estrategia.
  - Con el plan del bloque F (`mecanismos.plan`, apagado en los mundos medidos), no ordena: queda anotado.
- **El reparto, para que no haya dos propuestas para lo mismo:**
  - Con algo de la relación en la percepción que pase el umbral, las entradas recordadas entran por el gradiente (`Alimentarse`), y `RecordarComida` no las mira.
  - Sin nada, solo `RecordarComida` las mira.
  - `RecordarComida` solo propone si no hay comida entre lo atendido (`recordar_comida.py:32`). Si la hay en la percepción pero no entre lo atendido, puede proponer su propio destino de `main`, sin entradas, como hoy.

### H.14.5 La simulación, antes de medir (`iter3/sim_mt3.py`; 20 réplicas × 60 vidas)

Es la opción B sobre la simulación de H.13: vista parcial, dinámica de v, giro y comida en el mismo latido, decaimiento y `RecordarComida`. `RecordarComida` se modela así: sin nada a la vista va si la confianza neta es ≥ 0,55 y, si hay entradas, hacia la mejor.

| Escenario | ΔK_R | (b) | K_R por celda (1,0) · (1,4) · (1,48) · (2,4) · (4,4) · (6,4) | C_carga / C_demora | PI |
|---|---|---|---|---|---|
| **opción B** (con el retraso de la preatención) | **+2,22** | 20 de 20 | 0,53 · 0,71 · 1,00 · 1,26 · 2,69 · 2,68 | +0,110 / +0,441, aparece 20 de 20 | +0,058, aparece 18 de 20 |
| sin el retraso | +2,19 | 20 de 20 | 0,71 · 0,72 · 1,00 · 1,25 · 2,63 · 2,64 | +0,122 / +0,452 | +0,029 |
| sin decaimiento | +2,33 | 20 de 20 | | +0,104 / +0,412 | |
| sin `RecordarComida` | +2,21 | 20 de 20 | | +0,115 / +0,444 | |

- La base (C = 0) da −0,014. Anulados: 0,000 en la rama y en la base.
- Con v = 0 al abrir la respuesta (18 % de las respuestas de la rama), la memoria ya no actúa: de ahí K_R(1,0) 0,53, frente a 0,74 en H.13.
- Salidas: `iter3/sim/`.

### H.14.6 Previsiones, escritas antes de medir

- **Pruebas de la fase 1 con una sola fuente** (sin competición): identidad con `main`.
- **Ninguna excepción de veredicto:** se retira la de la adquisición de la cámara.
- **La predicción secundaria de la cámara** (anular menos) probablemente desaparece, porque salía del valor absoluto. Se mide igualmente, como información.
- **Hito:** (b) ≈ +2,2; (c) aparece.

### H.14.7 D18

No hay Componentes, estrategias ni parámetros nuevos: τ es la constante de R10. Hay dos funciones nuevas en `Valoracion` (`orden_cosa` y `orden_lugar`) y una lectura de la sección en `RecordarComida`. Rasgo del arquetipo que lo modula: ninguno.

### H.14.8 Las puertas de Crafter (paso 11), fijadas antes de medir

Corrección antes de medir (18/12/2026): el análisis seguía el DISENO del 0b (§6.1); se alinea con la HOJA (fila 2, dos medidas con Holm). No se ha ejecutado ninguna orden del paso 11.

- **Dos medidas principales, rama frente a `main`** (semillas 31–33, 230 000 pasos, la orden de C2 del 0b):
  - **la duración de la vida** (pasos del entorno; la última vida de cada ejecución, censurada, fuera): Wilcoxon de rangos (Mann–Whitney) sobre el logaritmo, bilateral; diferencia de Hodges–Lehmann en logaritmo con su IC 95 %. El IC es el de Moses, que invierte la misma prueba: los estadísticos de orden k y nm − k + 1 de las nm diferencias, con k por la aproximación normal;
  - **la Score:** Δ (rama − `main`, pp) con el IC 95 % del bootstrap pareado por episodio y estratificado por semilla de la herramienta de D17 (`resumen_evaluacion.comparar_pareado_conjunto`, 2000 réplicas, semilla 42). Esa herramienta no calcula ninguna p para la Score ni usa permutación. La p bilateral sale del mismo bootstrap, con su error típico `ee`: p = 2·(1 − Φ(|Δ| / ee));
  - **Holm** sobre las dos p, con α = 0,01 para la familia.
- **No inferioridad:**
  - la vida no empeora si el límite inferior del IC 95 % de la diferencia en logaritmo es ≥ log(0,96) (−4,0 %, la diferencia mínima detectable del 0b, §6.3; no es un número nuevo);
  - la Score no empeora con D17: Δ ≥ −0,3 pp y límite inferior del IC ≥ −1,0 pp.
- **Veredicto:**
  - **EMPEORA** si cualquiera de las dos no cumple su no inferioridad. Entonces el paso PARA;
  - **MEJORA** si al menos una mejora (p de Holm < 0,01 y diferencia > 0) y la otra no empeora;
  - **SIN MEJORA** si ninguna mejora y ninguna empeora. Es un resultado posible que no es un fallo del mecanismo (ya validado en el hito): la opción B solo ordena entre candidatos, el borrado reaferente no actúa en Crafter y el cuello de botella son los zombis (fase 3).
- **Atribución a la memoria:** si hay MEJORA, la misma prueba frente a la ablación (memoria apagada, comparación encendida, `interruptores.py 0 1`); se atribuye a la memoria si también da MEJORA.
- **Información:** la razón de medias geométricas con IC por bootstrap estratificado; los 22 logros con McNemar y Holm (`evaluar_d17_conducta`); las vidas en el límite de 10 000 pasos; los latidos cortados.
- **Riesgo de la no inferioridad de la vida (cálculo aproximado, con los supuestos del 0b, §6.3: desviación 0,385, unas 2390 vidas por versión, eficiencia 3/π):** el error típico de la diferencia en logaritmo es de unos 0,0114. El límite inferior queda por debajo de log(0,96) si la diferencia estimada es < −0,0185. Si las dos versiones son iguales, eso pasa con una probabilidad de unos 0,05; si la rama vive un 1 % menos, de unos 0,23; si vive un 2 % menos, de unos 0,55.
- **Implementación:** `opcionB/medicion/crafter/analiza_crafter.py` (funciones `comparar_duracion`, `comparar_score`, `veredicto` y `analizar`), comprobado con vidas inventadas para los tres veredictos en `test_analiza_crafter.py` (9 casos, sin ejecutar Crafter).

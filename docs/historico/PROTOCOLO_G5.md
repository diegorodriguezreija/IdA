# Protocolo de G5: evaluación reservada, ablación del manual y herencia

> **ESTADO: REVISADO** por el arquitecto principal y con revisión doble del segundo arquitecto (6/12/2026), sobre el borrador de la rama `docs/borrador-protocolo-g5` (`6b2508e`). Pendiente de la aprobación explícita del autor. Ninguna medición de G5 se ejecuta antes.
>
> **Regla de oro:** ninguna semilla reservada (`3000–3009` en MiniGrid; `4000–4009` en Crafter) ni ninguna tarea reservada (`--reservada`) se ejecuta antes de la aprobación de este protocolo y del cumplimiento de todas las precondiciones del apartado 1.2. Cada medición reservada se ejecuta **una sola vez**, tal como está escrita aquí.

**Cambios frente al borrador** (decisiones del autor y de los arquitectos, 6/12/2026):
- G4b (memoria) **no se fusiona**: su mecanismo resuelve la geometría de MemoryEnv y no es una memoria de trabajo general. El nivel 4 queda fuera de G5. `MemoryS7` sale de los bloques A y B, y `MemoryS13Random` **sigue reservada** hasta después del paso de memoria (una tarea reservada solo se usa una vez).
- Cada bloque lleva su **regla de afirmación**, fijada antes de medir: qué resultado permite afirmar qué. Sin regla cumplida no se afirma nada (se informa la cifra).
- 1000 episodios por tarea (100 × 10 semillas) en los bloques A y B.
- Coste de la herencia calculado **antes** de medir, con una regla para reducir `G` si no cabe.
- Comprobación de que las evaluaciones de Crafter comparadas usan las mismas opciones.
- Política de datos comprimidos vigente antes de medir.

---

## 1. Objeto y precondiciones

### 1.1. Objeto

Paso 7 de [`HOJA_DE_RUTA.md`](../HOJA_DE_RUTA.md). Cierra la línea de MiniGrid con cuatro bloques medidos en condiciones prefijadas:

1. **Bloque A.** Evaluación reservada de MiniGrid (semillas `3000–3009`) en las tareas de desarrollo de los niveles 1–3 y en las tareas reservadas de los niveles 1, 2, 3 y 5 ([`PROTOCOLO_MINIGRID.md`](../PROTOCOLO_MINIGRID.md), apartado 4).
2. **Bloque B.** Curva de ablación del manual de MiniGrid (D19, no negociable 15): 100 %, 50 %, 0 % y un hecho falso.
3. **Bloque C.** Medición con herencia en MiniGrid: aprendizaje del linaje sin manual (la meta, los objetos y, en especial, la lava por trauma heredado).
4. **Bloque D.** Evaluación final reservada de Crafter (semillas `4000–4009`, [`PUERTAS_CONDUCTA.md`](../PUERTAS_CONDUCTA.md) §7.6).

### 1.2. Precondiciones obligatorias antes de medir

- `mundo/g4a-peligro`, con su limpieza, fusionada en `main`; rebase explícito y autorizado de equivalencia e invariancia (no negociable 14), con `herramientas/equivalencia.py` en `EQUIVALENCIA: OK`, Snake simulado incluido.
- Arreglo del adaptador para contar el éxito de las metas `MOVER` fusionado, si el autor lo aprueba (no afecta a ninguna tarea de G5; si cambia alguna firma de los niveles 1–3, no se fusiona).
- **Cambio de adaptador de la regla 4.3** para `M09` (`LockedRoom`: marcadores `{lockedroom_color}`, `{keyroom_color}`, `{door_color}`): implementado y probado **sin ejecutar `LockedRoom`** (tests unitarios sobre la cadena de misión, tomada del código de `minigrid`), congelado y anotado como cambio para una tarea no trabajada, antes de cualquier ejecución reservada.
- **Política de datos** vigente: los JSON de episodios se escriben comprimidos (`.json.gz`) y las herramientas de resumen leen los dos formatos.
- **Coste calculado** (apartado 4.2) y regla de `G` aplicada antes de medir el bloque C.
- **Comparabilidad de Crafter** comprobada (apartado 5.1).
- El commit exacto de `main` que se mide, anotado en el apartado 7 antes de la primera ejecución.
- **0 latidos cortados** en todas las mediciones; todas con `--plazo-logico 40`. Paralelismo solo si todas terminan con 0 latidos cortados; `pytest` nunca en paralelo con mediciones. Para cancelar, primero el lanzador y después los hijos (`PUERTAS_CONDUCTA.md` §7.5).

---

## 2. Bloque A · Evaluación reservada de MiniGrid (`3000–3009`)

### 2.1. Configuración fija

- `herramientas/evaluar_minigrid.py`, con el desbloqueo de `3000–3009` mediante una bandera dedicada que deje rastro en el JSON.
- `--plazo-logico 40`, `--latidos-por-paso 20`, arquetipo `Equilibrado`, sin herencia.
- Configuraciones: con manual, sin manual (`--sin-manual`) y azar (`--azar`).
- Semillas `3000` a `3009`, **100 episodios por semilla y tarea** (1000 episodios por tarea).

### 2.2. Tareas

| Grupo | Nivel | Tareas |
|---|---|---|
| Desarrollo | 1 · Navegación | `Empty-5x5`, `Empty-8x8`, `Empty-16x16`, `FourRooms` |
| Desarrollo | 2 · Objetos | `DoorKey-5x5`, `DoorKey-6x6`, `DoorKey-8x8`, `Unlock`, `UnlockPickup`, `KeyCorridorS3R1`, `KeyCorridorS3R2` |
| Desarrollo | 3 · Peligro | `LavaGapS7`, `DistShift1`, `DistShift2`, `Dynamic-Obstacles-8x8` |
| Reservadas | 1 · Navegación | `MiniGrid-MultiRoom-N2-S4-v0` (`M07`, sin pasos) |
| Reservadas | 2 · Objetos | `MiniGrid-DoorKey-16x16-v0` (escala), `MiniGrid-KeyCorridorS3R3-v0` (profundidad) |
| Reservadas | 3 · Peligro | `MiniGrid-LavaCrossingS9N1-v0` (`M08`, sin pasos) |
| Reservadas | 5 · Difícil | `MiniGrid-ObstructedMaze-1Dl-v0`, `MiniGrid-BlockedUnlockPickup-v0`, `MiniGrid-LockedRoom-v0` (`M09`, regla 4.3). Misión sin plantilla: «misión no reconocida» (regla 4.2) |

**Fuera de G5:** `MemoryS7` (desarrollo, nivel 4) y `MemoryS13Random` (reservada, nivel 4), hasta el paso de memoria.

### 2.3. Cifras a informar

Por tarea y configuración:
- tasa de éxito sobre los 1000 episodios, con IC 95 % de Wilson;
- media y desviación típica entre las 10 semillas;
- pasos medios en los éxitos, causa de fin en los fallos, latidos cortados (0);
- en las tareas de desarrollo, la diferencia frente a la última validación de desarrollo (descriptiva).

### 2.4. Regla de afirmación

- **«IdA resuelve la tarea por encima del azar»** solo si el límite inferior del IC 95 % de Wilson de IdA supera el límite superior del IC del azar, en esa tarea y configuración.
- **«Transfiere a una tarea no trabajada»** solo para una tarea reservada que cumpla la regla anterior. Las tareas del nivel 5 y `LockedRoom` (por la regla 4.3) se informan con su nota.
- Una tarea de desarrollo cuya tasa caiga más de 5 pp frente a su última validación, con el IC de la diferencia (Newcombe, no pareada) por debajo de 0, se informa como **caída de generalización**. No bloquea nada; se explica en el informe.

---

## 3. Bloque B · Curva de ablación del manual de MiniGrid (D19)

### 3.1. Las cuatro condiciones (fijadas antes de medir)

| Condición | Contenido del manual | Qué mide |
|---|---|---|
| **100 %** | Todos los hechos del manual de `main` | Línea base (se reutilizan los JSON del bloque A con manual) |
| **50 %** (corte semántico) | `P01`, `P02` y las misiones `M01`–`M09` **sin el campo `pasos`**; se retiran `R01`–`R04` | Señal de misión e invariantes frente a conocimiento instrumental (D19) |
| **0 %** | Sin manual | Solo experiencia y M6 (se reutiliza el bloque A sin manual) |
| **Hecho falso** | Manual al 100 % con un único hecho invertido: `P02` declara que la lava **no** es peligrosa | Vulnerabilidad a un hecho falso en una vida (la refutación por herencia se mide en el bloque C) |

### 3.2. Tareas, semillas y herramienta

- **Tareas:** las 15 de desarrollo de los niveles 1–3, para reutilizar íntegros los JSON del 100 % y del 0 %.
- **Semillas:** `3000–3009`, 100 episodios por semilla, pareadas con el bloque A.
- `--manual-ablacion {50,falso}` en `herramientas/evaluar_minigrid.py` (sin tocar `ida/`), con el hash y los IDs de los hechos aplicados en la cabecera del JSON.

### 3.3. Regla de afirmación

Comparaciones pareadas (McNemar exacto y Newcombe 1998b), con **Holm sobre las 15 tareas** en cada comparación:
- **«El conocimiento instrumental aporta»** en una tarea si 100 % > 50 % con p de Holm < 0,05.
- **«La señal de misión y los invariantes aportan»** en una tarea si 50 % > 0 % con p de Holm < 0,05.
- **«Un hecho falso perjudica»** en una tarea si falso < 100 % con p de Holm < 0,05. Se espera en las tareas con lava. Si una tarea sin lava cambia, se informa como efecto inesperado.
- Las demás diferencias se informan sin afirmación.

---

## 4. Bloque C · Medición con herencia en MiniGrid

En una sola vida no se puede descubrir que la meta alimenta (la vida termina al llegar) ni aprovechar el trauma letal de la lava (termina al pisarla). La herencia pasa la memoria consolidada al morir al siguiente episodio del linaje.

### 4.1. Diseño

- `--herencia --generaciones G` en `herramientas/evaluar_minigrid.py` (un `Linaje` en un directorio temporal limpio por semilla; `Equilibrado`, `--plazo-logico 40`, `--latidos-por-paso 20`; sin tocar `ida/`).
- Cada generación juega un episodio con la semilla derivada `Azar(semilla).derivar(g)`.
- **10 linajes** por tarea y condición, uno por semilla `3000–3009`.
- Condiciones:
  1. **Sin manual + herencia:** `Empty-16x16`, `FourRooms`, `DoorKey-8x8`, `Unlock`, `LavaGapS7`, `DistShift1` y la reservada `LavaCrossingS9N1`.
  2. **Hecho falso (`P02` invertido) + herencia:** `LavaGapS7`.

### 4.2. Coste y longitud del linaje (antes de medir)

Antes de cualquier ejecución reservada, se mide en desarrollo (semilla 31) un linaje completo de `G = 20` en `FourRooms` y otro en `DoorKey-8x8`, y se extrapola el coste total del bloque. Si cabe en **24 horas de máquina** con el paralelismo permitido, `G = 20`; si no, `G = 10`. La `G` elegida y el cálculo se anotan en el apartado 7 antes de medir. Esos linajes de desarrollo no cuentan para ninguna afirmación.

### 4.2b. Comprobación funcional (antes de medir, junto a 4.2)

En desarrollo (semilla 31), un linaje de `LavaGapS7` sin manual y otro con `P02` invertido. En el legado final se verifica que existen:
- (a) la lava como `PELIGROSO` tras morir en ella;
- (b) la meta como `NUTRITIVO` tras alcanzarla, aunque la vida termine al llegar;
- (c) en el linaje con `P02` invertido, la refutación del hecho falso.

Si falta alguna, la condición que depende de ella **sale del bloque C** y pasa a un paso de conducta propio; no se arregla dentro de G5. Así no se gasta `LavaCrossingS9N1` en una medición que no puede funcionar. Si sale la condición de la lava, `LavaCrossingS9N1` se mide solo en el bloque A.

### 4.3. Cifras a informar

- Tasa de éxito por tramos de generación (`g = 1`, `2–5`, `6–10`, y `11–20` si `G = 20`), con IC 95 % de Wilson.
- Muertes por lava por tramo.
- Proposiciones y requisitos del legado al final de cada linaje (conteo y confianza).

### 4.4. Regla de afirmación

Estadístico por linaje: éxitos en la segunda mitad del linaje menos éxitos en la primera mitad.
- **«El linaje aprende la tarea sin manual»** si la prueba de rangos con signo de Wilcoxon (unilateral, 10 linajes) da p < 0,05 tras Holm sobre las tareas de la condición 1.
- **«El trauma heredado evita la lava»** (LavaGapS7, DistShift1 y LavaCrossingS9N1) con el mismo contraste aplicado a las muertes por lava (primera mitad menos segunda), y además muertes por lava en la segunda mitad por debajo del 50 % (límite superior del IC de Wilson).
- **«El linaje refuta el hecho falso»** (condición 2) con el contraste de muertes por lava de la línea anterior.
- Sin regla cumplida, se informa la curva sin afirmación.

---

## 5. Bloque D · Evaluación final reservada de Crafter (`4000–4009`)

### 5.1. Comparabilidad (antes de medir)

Se comprueba, en las cabeceras de los JSON de `crafter-m7` (`1000–1009`) y de `reservada_2000` (`2000–2009`), que las dos usan las mismas opciones (vista, herencia, manual, perfil, plazo lógico, pasos). Si difieren, la comparación con M7 se informa con la diferencia de opciones, y el +3,3 pp **no** se publica como mejora hasta aclararlo.

### 5.1b. ¿Hace falta medir? (antes de medir)

G4a no cambió Crafter (Δ = 0,00 en 101–103). Con `comparar_episodios.py`, en las semillas de desarrollo 31, 32 y 33 (100 000 pasos), se compara el `main` de G5 con el commit evaluado en `2000–2009`. Si los episodios son idénticos en las tres, **el bloque D se omite**: la cifra vigente sigue siendo la de `reservada_2000`, y `4000–4009` se conservan para cuando cambie la conducta de Crafter. Si alguna difiere, el bloque D se mide como está escrito.

### 5.2. Configuración fija

`evaluar_crafter.py --pasos 100000 --semilla <S> --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`, para `S` de `4000` a `4009`, con 0 latidos cortados.

### 5.3. Cifras a informar

Score global, con IC 95 % (bootstrap estratificado por semilla) y la media entre semillas con su IC t; reward; los 22 logros; comparación descriptiva (no pareada) con `crafter-m7` y `reservada_2000`.

### 5.4. Regla de afirmación

- **«Mejora sobre la publicación M7»** solo si las opciones coinciden (5.1) y el límite inferior del IC de G5 supera el límite superior del de M7.
- **«Se mantiene frente al cierre de la fase B»** si los IC de G5 y de `reservada_2000` se solapan. Si el de G5 queda por debajo sin solaparse, se informa como caída y se explica.

---

## 6. Roles, informes y trazabilidad

- Flash ejecuta las mediciones y guarda los JSON; los resúmenes salen de `resumen_minigrid.py` y `resumen_evaluacion.py`. El arquitecto principal redacta `docs/historico/CIERRE_G5.md`; el segundo arquitecto hace la revisión doble.
- **Publicación íntegra** (no negociable 7): todos los JSON, también los negativos, con comando, fecha, commit y latidos cortados.
- **Sin cambios a posteriori:** si una tarea reservada falla, no se ajusta ni se vuelve a medir en `3000–3009`. Toda mejora posterior se mide en una fase nueva con semillas nuevas.
- **Coste total antes de empezar:** con las mediciones de 4.2 y el tiempo por episodio de las validaciones recientes, se estima el coste de A, B, C y D (este último solo si 5.1b obliga) y se reparte en noches, anotándolo en el apartado 7.
- Orden sugerido: el bloque D, si se mide, puede correr en paralelo con A (plazo lógico); B tras A; C al final, cuando su coste esté calculado.

---

## 7. Registro de aprobación (a rellenar antes de medir)

- Commit de `main` que se mide: `6914c29` (fijado por el autor el 7/12/2026)
- Bloque C fuera de G5 por 4.2b (legado vacío en los cuatro linajes de prueba); la causa (herramienta o IdA) se diagnostica aparte.
- Bloque C: pasa a la evaluación reservada del linaje (3100–3109, LavaCrossingS9N2), con protocolo propio tras los pasos T y M.
- Bloque D no se mide por 5.1b.
- Referencia de la caída de generalización (regla 2.4), fijada antes de medir: niveles 1 y 2 frente al cierre de la fase B, B2 (semillas 81–84; G4a dejó esos niveles idénticos); nivel 3 frente a la validación de G4a (semillas 53–54).
- `G` del bloque C y cálculo del coste: `G = 20`. Linajes de desarrollo (semilla 31, commit 6213953, 0 latidos cortados, `datos/evaluacion/minigrid/g5_preparacion/`): `FourRooms` 2,8 s y `DoorKey-8x8` 19,2 s por linaje de 20 generaciones. Extrapolado a 10 linajes por tarea y condición, el bloque C entero queda por debajo de 0,25 h de máquina, lejos de las 24 h.
- Comprobación funcional del bloque C (4.2b) y condiciones que salen, si alguna: en los cuatro linajes (`FourRooms`, `DoorKey-8x8` y `LavaGapS7` sin manual; `LavaGapS7` con `P02` invertido) el legado final no tiene ninguna proposición. Falta (a), la lava `PELIGROSO`, en los dos linajes de `LavaGapS7` (20 de 20 muertes por lava en cada uno). Falta (b), la meta `NUTRITIVO`, en los cuatro (8 metas en `FourRooms`, 1 en `DoorKey-8x8`). Falta (c) en el linaje con `P02` invertido: «lava PELIGROSO» sigue en HIPOTESIS 0,25 en las 20 generaciones, sin refutación. **Salen del bloque C la condición 1 (sin manual + herencia) y la condición 2 (hecho falso + herencia)**: el bloque C no se mide en G5 y pasa a un paso de conducta propio. `LavaCrossingS9N1` se mide solo en el bloque A.
- Comparabilidad de Crafter (5.1): las cabeceras de `m7_1000`–`m7_1009` y de `reservada_2000_2000`–`2009` coinciden en vista `oficial`, `sin_herencia`, manual `estricto`, perfil `Equilibrado`, `plazo_logico` 40, contabilidad `entorno` y 100 000 pasos pedidos. La única diferencia es que `m7_1004` registra 100 001 pasos, por la segunda primitiva de una sinergia (P0). Las cabeceras de M7 no llevan el campo `commit`. Verificación de la reservada (regla de este apartado): las vidas de 2000 y 2001 repetidas con f4e3318 en un árbol limpio dan episodios idénticos a los publicados (348 de 348 y 339 de 339 con `comparar_episodios.py`, 0 latidos cortados). La regla no se activa. Los JSON publicados registran el commit 2c0313a, pero `git diff f4e3318 2c0313a -- ida/ herramientas/evaluar_crafter.py` sale vacío.
- ¿Se mide el bloque D? (5.1b): **no**. Entre `main` 42ef0e5 y f4e3318 (árbol limpio, 100 000 pasos, opciones de 5.2) los episodios son idénticos en 31, 32 y 33 (347 de 347, 329 de 329 y 348 de 348; 0 latidos cortados; `datos/evaluacion/g5_preparacion/`). La cifra vigente sigue siendo la de `reservada_2000`, y `4000–4009` se conservan.
- Coste total estimado y reparto en noches: el tiempo por episodio sale de la validación G4a (53–54), medida con 4 en paralelo; Crafter (8 vidas de 7/12/2026, 4 en paralelo) dio unos 1830 s por vida y 3684 s de reloj. Estimaciones:
  - Bloque A de desarrollo: 15 tareas × 1000 episodios × (1,40 + 3,24 + 0,62 s sumados por tarea) ≈ 5300 s.
  - Bloque A reservado: 7 tareas × 1000 × (0,367 + 0,523 + 0,143 s, el máximo por tarea de desarrollo) × 4 de margen por las rejillas mayores ≈ 28 900 s. Es una cota, no una medición.
  - Bloque B: 2 × 1000 × 1,40 s ≈ 2800 s.
  - Bloque C: 0, porque sale entero (4.2b).
  - Bloque D: 0, porque no se mide.
  - Total: unas 10,3 h de máquina, unas 2,6 h de reloj con 4 en paralelo (plazo lógico, 0 latidos cortados).

  Reparto: noche 1, el bloque A (desarrollo y reservadas). Noche 2, el bloque B, tras revisar los JSON del A, que reutiliza.
- Revisión del arquitecto principal: hecha (6/12/2026)
- Revisión doble del segundo arquitecto: hecha (6/12/2026), con los añadidos 4.2b, 5.1b y el coste total
- Aprobación del autor: 6/12/2026
- Cambio para una tarea no trabajada (regla 4.3, 7/12/2026, commit 6213953): las plantillas de misión del adaptador de MiniGrid generalizan los marcadores `{...}` (`obj_type` → tipos de misión; `color` y `*_color` → colores; un marcador repetido debe coincidir), para que `M09` reconozca la misión de `LockedRoom`. Se prueba con la cadena de misión del código de minigrid (`tests/test_mision_m09.py`), sin ejecutar `LockedRoom` ni ninguna tarea reservada. Equivalencia OK; firmas de MiniGrid de los niveles 1–3 (semilla 31, 50 episodios, con y sin manual) idénticas a `main` 42ef0e5 en 30 de 30 tareas y configuraciones.
- Regla de la verificación de la reservada de Crafter (fijada antes de medir, 7/12/2026): si las firmas de 2000 y 2001 repetidas con f4e3318 limpio no salen idénticas a las publicadas, la comparación con M7 (+3,3 pp) no se publica hasta aclarar la diferencia.

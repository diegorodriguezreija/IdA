# Protocolo de G5: evaluación reservada, ablación del manual y herencia

> **ESTADO: BORRADOR** (6/12/2026, rama `docs/borrador-protocolo-g5`). Pendiente de revisión por el arquitecto principal, revisión doble por el segundo arquitecto y aprobación explícita del autor antes de ejecutar ninguna medición de G5.
>
> **Regla de oro:** ninguna semilla reservada (`3000–3009` en MiniGrid; `4000–4009` en Crafter) ni ninguna tarea reservada (`--reservada`) se ejecuta antes de la aprobación de este protocolo y de la fusión previa de G4a y G4b en `main`.

---

## 1. Objeto y precondiciones

Paso 7 de [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md). Cierra la línea de MiniGrid (fase B) con tres bloques medidos en condiciones prefijadas y una evaluación final de Crafter:

1. **Evaluación reservada de MiniGrid** (semillas `3000–3009`) en las tareas de desarrollo (niveles 1–4) y en las **tareas reservadas** (niveles 1–5) de [`PROTOCOLO_MINIGRID.md`](PROTOCOLO_MINIGRID.md), apartado 4.
2. **Curva de ablación del manual de MiniGrid** (D19, no negociable 15): 100 %, 50 %, 0 % y 1 hecho falso controlado.
3. **Medición con herencia en MiniGrid** ([`PENDIENTES.md`](PENDIENTES.md), fila `G5 · Medición publicable`): aprendizaje intergeneracional sin manual (en particular, evitación de lava por trauma y aprendizaje de meta/objetos a lo largo de un linaje).
4. **Evaluación final reservada de Crafter** (semillas `4000–4009`, [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) §7.6) con el `main` resultante tras G4a + G4b.

### Precondiciones obligatorias antes de medir

- `mundo/g4a-peligro` y `mundo/g4b-memoria` revisadas, aprobadas y fusionadas en `main`, con su commit exacto anotado en este documento (sección 7).
- Rebase explícito y autorizado de equivalencia e invariancia al nuevo `main` (no negociable 14), con `herramientas/equivalencia.py` en `EQUIVALENCIA: OK` (incluyendo Snake simulado si T0 se fusiona antes).
- Cambio de adaptador autorizado por la regla 4.3 de [`PROTOCOLO_MINIGRID.md`](PROTOCOLO_MINIGRID.md) aplicado y probado antes de medir: generalización de marcadores `{...}` en plantillas de misión para `M09` (`LockedRoom`, `{lockedroom_color}`, `{keyroom_color}`, `{door_color}`), anotado explícitamente como cambio para tarea no trabajada.
- **0 latidos cortados** en todas las mediciones; todas con `--plazo-logico 40`. Las mediciones en paralelo solo se admiten si todas terminan con 0 latidos cortados (`AGENTS.md`); `pytest` nunca corre en paralelo con mediciones.

---

## 2. Bloque A · Evaluación reservada de MiniGrid (`3000–3009`)

### 2.1. Configuración fija

- Herramienta: `herramientas/evaluar_minigrid.py` (habilitando el desbloqueo explícito de `3000–3009` solo tras aprobar este protocolo, mediante bandera dedicada `--semilla-reservada` o equivalente que deje rastro en el JSON).
- Parámetros fijos: `--plazo-logico 40`, `--latidos-por-paso 20`, arquetipo `Equilibrado`, sin herencia.
- Configuraciones: **con manual**, **sin manual** (`--sin-manual`) y **azar** (`--azar`).
- **Semillas:** `3000` a `3009` (10 semillas independientes, nunca vistas).
- **Episodios por semilla y tarea:** **100 episodios** por semilla (1000 episodios por tarea en el agregado de las 10 semillas). *(A confirmar por el arquitecto: 100 ep × 10 semillas = 1000 ep da IC de Wilson ≤ ±3,1 pp en el peor caso p = 0,5 y ≤ 0,4 pp en p = 1,0; si se prefiere 50 ep × 10 = 500 ep para reducir tiempo de máquina, fijarlo antes de medir.)*

### 2.2. Tareas incluidas

| Grupo | Nivel | Tareas | Observaciones |
|---|---|---|---|
| Desarrollo | 1 · Navegación | `Empty-5x5`, `Empty-8x8`, `Empty-16x16`, `FourRooms` | — |
| Desarrollo | 2 · Objetos | `DoorKey-5x5`, `DoorKey-6x6`, `DoorKey-8x8`, `Unlock`, `UnlockPickup`, `KeyCorridorS3R1`, `KeyCorridorS3R2` | — |
| Desarrollo | 3 · Peligro | `LavaGapS7`, `DistShift1`, `DistShift2`, `Dynamic-Obstacles-8x8` | Añadidas en G4a |
| Desarrollo | 4 · Memoria | `MemoryS7` | Añadida en G4b |
| **Reservadas** | 1 · Navegación | `MiniGrid-MultiRoom-N2-S4-v0` | Misión `M07` (sin pasos) |
| **Reservadas** | 2 · Objetos | `MiniGrid-DoorKey-16x16-v0`, `MiniGrid-KeyCorridorS3R3-v0` | Escala y profundidad |
| **Reservadas** | 3 · Peligro | `MiniGrid-LavaCrossingS9N1-v0` | Misión `M08` (sin pasos); transferencia de peligro |
| **Reservadas** | 4 · Memoria | `MiniGrid-MemoryS13Random-v0` | Misión `M10` (G4b); escala y posición inicial al azar |
| **Reservadas** | 5 · Difícil | `MiniGrid-ObstructedMaze-1Dl-v0`, `MiniGrid-BlockedUnlockPickup-v0`, `MiniGrid-LockedRoom-v0` | `LockedRoom` usa `M09` (regla 4.3); si alguna misión de nivel 5 no tiene plantilla, se informa como «misión no reconocida» (regla 4.2) |

### 2.3. Cifras a informar

Por cada tarea y configuración (`manual`, `sin_manual`, `azar`):
- Tasa global de éxito sobre los 1000 episodios con IC 95 % de Wilson.
- Media ± desviación estándar entre las 10 semillas (para ver dispersión entre semillas).
- Pasos medios en episodios con éxito, causa de fin predominante en fallos y latidos cortados (debe ser 0).
- Comparación frente a azar: si el límite inferior del IC 95 % de Wilson supera el límite superior del azar.
- Contraste con la última validación de desarrollo (para detectar cualquier caída de generalización en las tareas de desarrollo y cuantificar la transferencia real en las reservadas).

---

## 3. Bloque B · Curva de ablación del manual de MiniGrid (D19)

Exigida por el no negociable 15 (`AGENTS.md`, D19) antes de publicar cifras con manual. Mide cuánto aporta cada parte del manual y si el organismo se deja engañar o corrige un hecho falso.

### 3.1. Los cuatro niveles de ablación (fijados antes de medir)

El manual de MiniGrid (`ida/mundos/minigrid/minigrid_manual.json`, tras G4b) contiene:
- **Invariantes del nicho:** `P01` (`meta` es `NUTRITIVO`/`hambre`), `P02` (`lava` es `PELIGROSO`).
- **Reglas instrumentales de tarea:** `R01` (`USAR puerta_con_llave` requiere `llave`), `R02`–`R04` (`COGER llave/caja/bola` da ese objeto).
- **Plantillas de misión:** `M01`–`M10` (con `pasos` en `M03`, `M05`, `M06`).

Se miden exactamente **4 condiciones**, sobre las mismas semillas y episodios (emparejados por semilla de episodio):

| Condición | Contenido del manual | Qué mide |
|---|---|---|
| **100 % (completo)** | Todos los hechos (`P01`, `P02`, `R01`–`R04`, `M01`–`M10` completos) | Línea base con manual estricto (se reutilizan los JSON del Bloque A si coinciden semillas/episodios) |
| **50 % (solo objetivos e invariantes, sin reglas instrumentales ni pasos)** | `P01`, `P02` y `M01`–`M10` **sin el campo `pasos`**, retirando `R01`–`R04` | Separa el efecto de conocer la señal de misión + homeostasis frente al conocimiento instrumental (`R01`–`R04` y `pasos`) |
| **0 % (`--sin-manual`)** | Manual vacío | Rendimiento puramente por experiencia / M6 (se reutiliza del Bloque A) |
| **Hecho falso controlado** | Manual al 100 % con **un único hecho invertido**: `P02` cambiado a `veredicto: "refuta"` (declara que `lava` NO es peligrosa) | Mide la vulnerabilidad a desinformación y la capacidad de refutación (sin herencia en un episodio vs. con herencia en Bloque C) |

> **Nota para revisión del arquitecto:** se propone definir el 50 % por corte semántico (invariantes + misiones sin pasos vs. reglas instrumentales `R01`–`R04` + pasos) en lugar de un subconjunto aleatorio de filas, porque el corte semántico es reproducible y responde a la distinción de D19 (invariante vs. regla de tarea). Como alternativa, si se prefiere un segundo corte de 50 % (p. ej. solo `P01` + `R01`–`R04` sin `P02`, o un segundo hecho falso en `R01` en nivel 2), se decide antes de medir.

### 3.2. Tareas y semillas de la ablación

- **Tareas:** subconjunto representativo de los 4 niveles de desarrollo (o todas las de desarrollo): `Empty-16x16`, `FourRooms`, `DoorKey-8x8`, `UnlockPickup`, `KeyCorridorS3R2`, `LavaGapS7`, `DistShift1`, `Dynamic-Obstacles-8x8`, `MemoryS7`. *(O bien todas las tareas de desarrollo del Bloque A para que 100 % y 0 % se reutilicen íntegros.)*
- **Semillas:** `3000–3009` (mismas que Bloque A, 100 ep/semilla = 1000 pares por tarea) para evitar gastar otro bloque de semillas y permitir comparaciones pareadas directas (Newcombe 1998b + McNemar) entre 100 %, 50 %, 0 % y hecho falso.
- **Implementación en herramienta:** añadir `--manual-ablacion {completo,50,falso}` a `herramientas/evaluar_minigrid.py` (sin tocar `ida/`), registrando el hash y los IDs exactos de hechos aplicados en la cabecera del JSON.

---

## 4. Bloque C · Medición con herencia en MiniGrid

Según [`PENDIENTES.md`](PENDIENTES.md) (decisión del arquitecto en revisión de G1): dentro de una sola vida no se puede descubrir que la meta alimenta (la vida termina al llegar) ni aprovechar el trauma letal de la lava (la vida termina al pisarla). La herencia permite que la memoria consolidada al morir pase al siguiente episodio del mismo linaje.

### 4.1. Diseño del experimento

- **Herramienta:** añadir soporte `--herencia --generaciones G` en `herramientas/evaluar_minigrid.py` (con `Linaje` en directorio temporal limpio por semilla, arquetipo `Equilibrado`, `--plazo-logico 40`, `--latidos-por-paso 20`, sin tocar `ida/`).
- **Longitud de cada linaje:** `G = 20` generaciones consecutivas por semilla (cada generación juega un episodio con semilla derivada `Azar(semilla).derivar(g)`).
- **Linajes independientes:** 10 linajes por tarea en las semillas `3000–3009` (200 episodios por tarea en total, agrupados por generación `g = 1..20` para trazar la curva de aprendizaje por generación).
- **Condiciones:**
  1. **Sin manual + herencia** en:
     - `Empty-16x16` y `FourRooms` (¿aprende y transfiere que `meta` alimenta?)
     - `DoorKey-8x8` y `Unlock` (¿transfiere `R01` aprendida por M6?)
     - `LavaGapS7` y `DistShift1` (¿el trauma mortal en la generación 1 hace que las generaciones 2–20 eviten la lava sin manual?)
     - `LavaCrossingS9N1` (reservada, ¿transfiere evitación de lava sin manual en tarea no vista?)
  2. **Hecho falso (`P02` invertido) + herencia** en `LavaGapS7`: comprueba si el trauma real en generaciones tempranas refuta el hecho falso del manual en el linaje.

### 4.2. Métricas a informar

- Curva de tasa de éxito por generación (`g = 1`, `g = 2..5`, `g = 6..10`, `g = 11..20`) con IC 95 % de Wilson.
- Tasa de muerte por lava por generación (esperado: caída brusca de `g = 1` a `g ≥ 2` si el trauma se hereda correctamente).
- Proposiciones y requisitos presentes en el legado al final de cada linaje (conteo y confianza).

---

## 5. Bloque D · Evaluación final reservada de Crafter (`4000–4009`)

Según [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) §7.6, la evaluación final de G5 en Crafter usa el bloque reservado **`4000–4009`** (10 semillas × 100 000 pasos del entorno = 1 000 000 pasos totales), sin haber sido usado nunca antes.

### 5.1. Configuración fija

Idéntica a M7 y a `reservada_2000` (`docs/CIERRE_FASE.md`):

```bash
python herramientas/evaluar_crafter.py \
  --pasos 100000 --semilla <S> \
  --vista oficial --sin-herencia --manual estricto \
  --perfil Equilibrado --plazo-logico 40 --quiet \
  --salida datos/evaluacion/g5_crafter_<S>.json
```

Para `S` en `4000..4009`, con **0 latidos cortados** en las 10 semillas.

### 5.2. Cifras a informar

- Score global (22 logros sobre todos los episodios) y media ± std entre las 10 semillas con IC 95 % (bootstrap sobre episodios / semillas).
- Reward medio ± std.
- Tabla de los 22 logros.
- Comparación descriptiva (no pareada, pues son semillas distintas) frente a `crafter-m7` (`1000–1009`: 17,49 % ± 0,79) y `reservada_2000` (`2000–2009`: 20,80 % ± 0,60).

---

## 6. Revisión ciega, informes y trazabilidad

- **Separación de roles (`HOJA_DE_RUTA.md`):** Flash ejecuta las mediciones y guarda los JSON en `datos/evaluacion/` y `datos/evaluacion/minigrid/`; los resúmenes estadísticos salen de `herramientas/resumen_minigrid.py` y `herramientas/resumen_evaluacion.py`. El arquitecto principal redacta el informe final `docs/CIERRE_G5.md`; el segundo arquitecto realiza la revisión doble independiente.
- **Publicación íntegra (no negociable 7):** todos los JSON (incluidos los resultados negativos, fallos en nivel 5 o caídas en ablación) se suben al repositorio con su comando exacto, fecha, commit y latidos cortados.
- **Sin cambios post-hoc:** si una tarea reservada falla en G5, **no** se ajusta ni se vuelve a medir sobre `3000–3009`. Se documenta el resultado tal cual y cualquier mejora posterior pasará a una fase nueva con semillas nuevas.

---

## 7. Registro de aprobación (a rellenar antes de medir)

- Commit de `main` que se mide en G5 (tras fusionar G4a + G4b + regla 4.3): *(pendiente)*
- Revisión del arquitecto principal: *(pendiente)*
- Revisión doble del segundo arquitecto: *(pendiente)*
- Aprobación del autor: *(pendiente)*

# Paso 6b (G4b) · Memoria de trabajo (igualación demorada a la muestra)

Rama `mundo/g4b-memoria`, desde `mundo/g4a-peligro` (`9353c91`), 6/12/2026. Criterio fijado en `docs/HOJA_DE_RUTA.md` antes de medir en validación (`847b6fb`). Código medido: `85f1e50` (`847b6fb` solo añade el criterio en `HOJA_DE_RUTA.md`).

## 1. Problema y diseño bioinspirado

En `MiniGrid-MemoryS7-v0` (y su reservada `MemoryS13Random`), el organismo debe observar un objeto de muestra en una sala inicial, recorrer un pasillo y elegir al final la rama con el objeto coincidente (evitando el distractor). Hasta ahora `MemoryS7` daba **0,0 %** porque la misión no estaba declarada en el manual y S3 carecía de un mecanismo de **igualación demorada a la muestra** (*delayed match-to-sample*, DMTS; corteza prefrontal dorsolateral, Fuster 1973; Miller y colaboradores 1996).

Tres cambios mínimos, generales y sin conocimiento de mundo en la base:

1. **Señal de misión y objetivo (D19, autorizado por el autor):**
   - Plantilla `M10` en `ida/mundos/minigrid/minigrid_manual.json` (`"go to the matching object at the end of the hallway"`, `verbo: "MOVER"`, `objetivo: "igual"`, `emparejar: true`, clase `tarea`, cita literal de `minigrid/envs/memory.py`). Sirve también para la reservada `MemoryS13Random` (`PROTOCOLO_MINIGRID.md` §4.2).
   - `MundoMiniGrid._cumple_objetivo` (`ida/mundos/minigrid/adaptador.py`): reconoce el cumplimiento de una meta `MOVER` usando solo el estado del mundo (`despues == self._base.success_pos`, sin leer recompensa ni romper `test_sin_andamio_g1`).
2. **Interfaz espacial del cuerpo (D10):**
   - `Cuerpo.recordados(ctx, clases)` en `ida/nucleo/mundo.py` e implementado en `Cuadricula` (`ida/cuerpos/cuadricula/__init__.py`) leyendo `MapaCuadricula.casillas`.
   - Parámetro opcional `evitar: FrozenSet[Pos] = frozenset()` en `ir_por_el_mapa` e `ir_a_la_frontera` (`ida/cuerpos/cuadricula/mapa.py`).
3. **Memoria de trabajo e inhibición prefrontal en S3 (`ida/s3/interpretar/requisito.py` y `ida/s3/reaccionar/estrategias/perseguir_metas.py`):**
   - `Meta.emparejar: bool = False` en `Requisitos`.
   - `PerseguirMetas._resolver_emparejar`: consulta `ctx.espacio.recordados(ctx, req.claves_inventario)` para mantener en memoria de trabajo las clases y posiciones de objetos observados en esta vida.
   - **Inhibición de elección prematura:** si detecta un par de elección (dos objetos de clases distintas próximos entre sí, distancia ≤ 4) antes de haber observado una coincidencia (dos instancias de la misma clase en posiciones distintas), añade sus casillas contiguas a `evitar` y explora la frontera no vista (`ir_a_la_frontera`) para encontrar la muestra. Sirve tanto a `saber` (búsqueda de información desde el primer latido, cuando `hambre == 0`) como a `hambre`.
   - **Selección y aproximación al coincidente:** al registrar dos instancias de una misma clase, navega por el mapa cognitivo (`ir_por_el_mapa`) hacia la instancia del par de elección evitando las casillas contiguas al distractor.

### Sobriedad (D18)

| Elemento | Antes (`mundo/g4a-peligro`) | Después (`85f1e50`) | Cambio |
|---|---|---|---|
| Componentes | 22 generales + 4 opcionales | 22 generales + 4 opcionales | **0** |
| Piezas propias de MiniGrid | 0 | 0 | **0** |
| Secciones de Memoria | las existentes | las existentes | **0** |
| Parámetros nuevos | — | — | **0** |

**Las tres preguntas de D18:**
1. *¿Sirve al objetivo de un sistema?* Sí: S3 (verdad / intención `saber` y planificación dirigida a metas `PerseguirMetas`).
2. *¿Se probó primero modificar lo existente?* Sí: se amplió `PerseguirMetas` y `Meta` sin añadir Componentes, estrategias ni secciones de memoria.
3. *¿Es general y sin conocimiento de mundo?* Sí (ver D20).

### Límites honestos del diseño actual

- La distinción entre par de elección y muestra usa una proximidad fija de distancia Manhattan ≤ 4 entre dos objetos de clases distintas y supone que hay una única clase con ≥ 2 instancias en el episodio (cubre `MemoryS7` y `MemoryS13Random`, pero no variantes con múltiples distractores repetidos).
- Sin manual (`--sin-manual`), la señal de misión no tiene significado para el organismo: el 27,3 % en `MemoryS7` sin manual se debe a exploración/azar (frente al 21,0 % del azar), ya que el adaptador ahora reconoce el éxito del episodio.

## 2. Auditoría de generalidad (D20)

- Ningún fichero de la base (`ida/nucleo/`, `ida/core/`, `ida/s1/`–`ida/s3/`, `ida/cuerpos/`) nombra MiniGrid, Crafter ni clases de mundo (`llave`, `bola`, `pasillo`, `memory`); verificado con `tests/test_pureza.py`, `tests/test_criterios.py`, `tests/test_mapa_componentes.py` y `tests/test_trinquete_mundos.py`.
- En cualquier mundo sin metas `emparejar` (Crafter, mínimo, archivos, ajedrez y niveles 1–3 de MiniGrid), la lógica de igualación no se ejecuta nunca (`herramientas/equivalencia.py`: `EQUIVALENCIA: OK`).

## 3. Resultados en validación (`847b6fb` frente a `mundo/g4a-peligro` `9353c91`)

### 3.1 MiniGrid (semillas `55` y `56`, 200 episodios/semilla = 400 pares/tarea, plazo lógico 40)

Datos: `datos/evaluacion/minigrid/g4b/{g4a,g4b}_n{1,2,3,4}_{con,sin}_{55,56}.json`, `azar_n4_{55,56}.json` y tabla completa en `datos/evaluacion/minigrid/g4b/g4b_pareada.md`. Latidos cortados: **0** en los 34 ficheros.

**Nivel 4 (G4b, memoria):**

| Tarea | Con manual: `g4a` → `g4b` | Δ (pp) [IC 95 % Newcombe] | Veredicto | Sin manual: `g4a` → `g4b` | Veredicto | Azar |
|---|---|---|---|---|---|---|
| `MemoryS7` | 0,0 % → **100,0 %** (400/400) | +100,0 [98,7; 100,0] | **MEJORA** | 0,0 % → 27,3 % (109/400, +27,3 [23,0; 31,8]) | **MEJORA** | 21,0 % (84/400) |

McNemar exacto `p < 0,0001` y `c = 0` en ambas configuraciones.

**Niveles 1, 2 y 3 (regresión, 15 tareas × 2 configuraciones = 30 combinaciones):**
Todas salen **`NO INFERIOR`** con **`b = 0`, `c = 0`, Δ = 0,0 pp** (idénticas a `mundo/g4a-peligro` episodio a episodio): con manual, `Empty ×3`, `DoorKey ×3`, `Unlock`, `UnlockPickup`, `KeyCorridorS3R1`, `LavaGapS7`, `DistShift1` y `DistShift2` al **100,0 %**, `Dynamic-Obstacles-8x8` **94,0 %**, `FourRooms` 75,8 %, `KeyCorridorS3R2` 38,5 %; sin manual, `Empty ×3` 100,0 %, `Dynamic-Obstacles-8x8` **94,0 %**, `FourRooms` 53,8 %, `DoorKey-5x5` 66,5 %, `DoorKey-6x6` 86,2 %, `DoorKey-8x8` 85,0 %, `Unlock` 43,2 %, resto 0,0 %.

**Veredicto puerta MiniGrid (`resumen_minigrid.py pareada`): CUMPLE.**

### 3.2 Crafter, D17 de conducta (bloque nuevo `104–106`, `PUERTAS_CONDUCTA.md` §7.1–7.2)

Comando: `evaluar_crafter.py --pasos 100000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`. Datos: `datos/evaluacion/g4b_{g4a,g4b}_{104..106}.json`. Latidos cortados: **0** en los 6 ficheros.

| Semilla | Score `g4a` (%) | Score `g4b` (%) | Diferencia (pp) | Episodios pareados |
|---|---|---|---|---|
| 104 | 22,18 | 22,18 | +0,00 | 347 |
| 105 | 21,55 | 21,55 | +0,00 | 341 |
| 106 | 21,26 | 21,26 | +0,00 | 339 |

- **Bootstrap estratificado (`resumen_evaluacion.py --d17-conducta --alcance paso`, 1027 episodios pareados, 2000 réplicas):** Score 21,74 % frente a 21,74 %, **Δ = 0,00 pp**, IC 95 % pareado **`[0,00; 0,00]` pp** → **CUMPLE**.
- **Por semilla (§7.2):** media de diferencias **+0,00 pp**, DE 0,00, IC 95 % *t* (2 gl) **`[+0,00; +0,00]` pp**.
- **Logros (22) y constantes O22:** `b = 0`, `c = 0`, diferencia `0,000` en los 22 logros y en todas las constantes O22 (`core.cortados` 0,000, `core.amplitud_agotada` 37,470, `s1.muerte_necesidad` 36,319, `s3.acierto_requisitos` 84,147).

## 4. Veredicto global de G4b

**CUMPLE todas las puertas** (MiniGrid niveles 1–4 en `55–56`, Crafter D17 en `104–106`, `EQUIVALENCIA: OK`, pureza, criterios, `ruff`, `mypy` y `pytest`). **G4 completo (G4a + G4b)** listo para revisión del arquitecto jefe y autorización del autor antes de fusionar a `main` y pasar a **G5**.

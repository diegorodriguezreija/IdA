# Paso 6a (G4a) · Peligro en el espacio (estático y móvil)

Rama `mundo/g4a-peligro`, desde `main` (`62e0ab5`), 6/12/2026. Criterio fijado en `docs/HOJA_DE_RUTA.md` antes de medir en validación (`a0b6e33`). Código medido en el intento final: `610c053`.

## 1. Diagnóstico (desarrollo, semillas 31 y 32)

- **Peligro estático (`LavaGapS7`, `DistShift1`, `DistShift2`):** el diagnóstico previo (`docs/historico/DIAG_ATRIBUCION.md`, §3) mostró que con manual la lava estaba vista y constaba en memoria (`memoria.peligrosa("lava") == True`) en el 100 % de las muertes, pero:
  1. `Valoracion._lugares` (`ida/s1/sentir/valoracion.py`) no anotaba `peligro` en los `LUGAR` ocupados por una clase peligrosa (y `MundoMiniGrid` no monta `Amenaza`), de modo que `alimentarse`, `explorar` y `seguir_en_movimiento` veían `peligro = 0,0` sobre la lava.
  2. El mapa cognitivo (`ir_por_el_mapa`, `ir_a_la_frontera` en `ida/cuerpos/cuadricula/mapa.py` y `vecinos_de_lugar` en `ida/cuerpos/cuadricula/memoria.py`) solo comprobaba `mem.transitable(clase) is True` sin excluir clases peligrosas (`memoria.peligrosa`), trazando rutas a través de la lava.
- **Peligro móvil (`Dynamic-Obstacles-8x8`):** en semilla 31 (50 episodios), el 100 % de los choques (`otra`: 43/50 con manual, 40/50 sin manual) ocurrían al ejecutar sinergias de giro + avance (`['right', 'forward']`, `['left', 'forward']`, `['right', 'right', 'forward']`) en un solo latido: al girar, los obstáculos se movían y el organismo ejecutaba `forward` a ciegas sin observar antes.

## 2. Solución biológica y sobriedad (D18)

Tres mecanismos generales en el código existente:

1. **Valoración preatentiva de lugares peligrosos (`ida/s1/sentir/valoracion.py`):** en `Valoracion._lugares`, si `"peligro"` no está declarado por el mundo, todo `LUGAR` en la posición de una entidad cuya clase la memoria sabe peligrosa recibe `peligro = max(peligro, PELIGRO_LUGAR)` (`0,8`, mismo nivel calibrado que `PELIGRO_PREVIO` de `Amenaza`). Las casillas seguras contiguas mantienen `peligro = 0,0`, permitiendo cruzar pasos estrechos (como el hueco de `LavaGapS7`) sin falsa alarma.
2. **Mapa cognitivo aversivo (`ida/cuerpos/cuadricula/mapa.py`, `memoria.py`, `ida/nucleo/memoria/lugares.py`, `secciones.py`):** `ir_por_el_mapa`, `ir_a_la_frontera` y `vecinos_de_lugar` no expanden como paso intermedio casillas cuya clase la memoria sabe peligrosa (hipocampo + etiquetado aversivo).
3. **Control sensoriomotor de lazo cerrado en entornos dinámicos (`ida/cuerpos/cuadricula/motor.py`, `__init__.py`, `mapa_local.py`, `modelo_directo.py`, `ida/mundos/minigrid/adaptador.py`):** `MapaLocal` anota `MapaCuadricula.dinamico = True` si alguna casilla vista cambia de clase sin acción propia de interacción sobre ella (contraste entre exaferencia y reaferencia por copia eferente, von Holst y Mittelstaedt). Con locomoción por giro, el cuerpo `Cuadricula` observa al girar (`MotorCuadricula.observar_al_girar`, deducido de la locomoción desde la limpieza, §7): `MotorCuadricula._por_giro` pasa de control balístico (*open-loop*) a control de lazo cerrado (*closed-loop*): en `MOVER` ejecuta solo los giros cuando `mapa.dinamico` es cierto, observando el entorno antes de avanzar (`forward`), y `ModeloDirecto` no anota `avanza = False` en un giro puro de orientación.

### Límites honestos del diseño actual

- `MapaCuadricula.dinamico` es un conmutador binario de vida entera (sin decaimiento temporal): si el entorno cambia una sola vez por sí solo, el cuerpo mantiene la cautela de lazo cerrado el resto del episodio aunque el entorno volviera a quedarse quieto.
- `observar_al_girar` era un parámetro booleano de `Cuadricula` activado en `MundoMiniGrid`; desde la limpieza (§7) el cuerpo lo deduce de su locomoción por giro (con locomoción directa no aplica) y el mundo no declara nada.

### Sobriedad (D18)

| Elemento | Antes (`main`) | Después (`610c053`) | Cambio |
|---|---|---|---|
| Componentes | 22 generales + 4 opcionales | 22 generales + 4 opcionales | **0** |
| Piezas propias de MiniGrid | 0 | 0 | **0** |
| Constantes nuevas | — | 1: `Valoracion.PELIGRO_LUGAR` = 0,8 (dueño `Valoracion`; razón en `componentes.toml`: igual a `PELIGRO_PREVIO` de `Amenaza`) | **+1** |
| Parámetros por mundo | — | 0 (`observar_al_girar` lo deduce el cuerpo de su locomoción, §7) | **0** |

**Las tres preguntas de D18:**
1. *¿Sirve al objetivo de un sistema?* Sí: S1 (supervivencia/seguridad: evitar daños letales en terreno peligroso y colisiones con obstáculos móviles) y S3/cuerpo (planificación espacial segura).
2. *¿Se probó primero modificar lo existente?* Sí: se modificaron `Valoracion`, `MapaCuadricula`/`mapa.py` y `MotorCuadricula` sin crear Componentes ni estrategias nuevas.
3. *¿Es general y sin conocimiento de mundo?* Sí (ver auditoría D20).

## 3. Auditoría de generalidad (D20)

- Ningún fichero de la base (`ida/nucleo/`, `ida/core/`, `ida/s1/`–`ida/s3/`, `ida/cuerpos/`) nombra MiniGrid, Crafter ni clases de mundo (`lava`, `bola`, etc.); verificado con `tests/test_pureza.py`, `tests/test_criterios.py`, `tests/test_mapa_componentes.py` y `tests/test_trinquete_mundos.py`.
- `Valoracion._lugares` usa exclusivamente `ctx.memoria.peligrosa` y posiciones del cuerpo; el mapa cognitivo aversivo usa `memoria.peligrosa`; la detección de dinamismo en `MapaLocal` compara clases percibidas consecutivas excluyendo casillas sobre las que el organismo actuó.
- En Crafter, mínimo, archivos y ajedrez la conducta no cambia (`herramientas/equivalencia.py`: `EQUIVALENCIA: OK`).

## 4. Primer intento en validación y corrección (`PROTOCOLO_MINIGRID.md` §3.3)

En el primer intento (`3abd9a2`), `observar_al_girar` separaba el giro del avance tanto ante `mapa.dinamico` como ante casillas `por_ver` (no vistas en entornos estáticos). En validación MiniGrid (`53–54`), el nivel 3 cumplió (`100 %` en `LavaGapS7`, `DistShift1`, `DistShift2`, `96,8 % / 96,5 %` en `Dynamic-Obstacles-8x8`), pero `DoorKey-6x6` sin manual salió `INFERIOR` (`88,8 % → 81,2 %`, −7,5 pp `[−12,3; −2,7]`, McNemar p = 0,0029). Sin mirar episodios de `53–54` (§3.1), se diagnosticó en desarrollo (`31–32`) que `por_ver` alteraba las secuencias de M6 en mundos estáticos sin ser necesario para las tareas de peligro; restringiendo `observar_al_girar` a `mapa.dinamico` (`610c053`), desarrollo (`31–32`) mantuvo 100 % en lava y 92 % en `Dynamic-Obstacles-8x8` con conducta idéntica a `main` en niveles 1 y 2.

## 5. Resultados en validación (intento final, `610c053`)

### 5.1 MiniGrid (semillas `53` y `54`, 200 episodios/semilla = 400 pares/tarea, plazo lógico 40)

Datos: `datos/evaluacion/minigrid/g4a/{main,g4a}_n{1,2,3}_{con,sin}_{53,54}.json`, `azar_n3_{53,54}.json` y tabla completa en `datos/evaluacion/minigrid/g4a/g4a_pareada.md`. Latidos cortados: **0** en los 26 ficheros.

**Nivel 3 (G4a, peligro):**

| Tarea | Con manual: `main` → `g4a` | Δ (pp) [IC 95 % Newcombe] | Veredicto | Sin manual: `main` → `g4a` | Veredicto | Azar |
|---|---|---|---|---|---|---|
| `LavaGapS7` | 1,2 % → **100,0 %** (400/400) | +98,8 [96,9; 99,5] | **MEJORA** | 0,0 % → 0,0 % | NO INFERIOR | 1,5 % |
| `DistShift1` | 1,0 % → **100,0 %** (400/400) | +99,0 [97,2; 99,6] | **MEJORA** | 0,0 % → 0,0 % | NO INFERIOR | 1,0 % |
| `DistShift2` | 2,2 % → **100,0 %** (400/400) | +97,8 [95,6; 98,8] | **MEJORA** | 0,0 % → 0,0 % | NO INFERIOR | 1,0 % |
| `Dynamic-Obstacles-8x8` | 22,5 % → **96,5 %** (386/400) | +74,0 [69,3; 78,0] | **MEJORA** | 26,5 % → **96,2 %** (385/400, +69,8 [64,9; 73,9]) | **MEJORA** | 0,0 % |

McNemar exacto `p < 0,0001` y `c = 0` en las cinco `MEJORA`. Sin manual en tareas de lava (sin herencia), ningún organismo puede saber que la lava es letal antes del primer contacto mortal (ver G5 para herencia).

**Niveles 1 y 2 (regresión, 11 tareas × 2 configuraciones = 22 combinaciones):**
Todas salen **`NO INFERIOR`** con **`b = 0`, `c = 0`, Δ = 0,0 pp** (idénticas a `main` episodio a episodio): con manual, `Empty ×3`, `DoorKey ×3`, `Unlock`, `UnlockPickup` y `KeyCorridorS3R1` al 100,0 %, `FourRooms` 74,8 %, `KeyCorridorS3R2` 39,8 %; sin manual, `Empty ×3` 100,0 %, `FourRooms` 51,2 %, `DoorKey-5x5` 67,0 %, `DoorKey-6x6` 88,8 %, `DoorKey-8x8` 88,5 %, `Unlock` 43,5 %, resto 0,0 %.

**Veredicto puerta MiniGrid (`resumen_minigrid.py pareada`): CUMPLE.**

### 5.2 Crafter, D17 de conducta (bloque nuevo `101–103`, `PUERTAS_CONDUCTA.md` §7.1–7.2)

Comando: `evaluar_crafter.py --pasos 100000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40`. Datos: `datos/evaluacion/g4a_{main,g4a}_{101..103}.json`. Latidos cortados: **0** en los 6 ficheros.

| Semilla | Score `main` (%) | Score `g4a` (%) | Diferencia (pp) | Episodios pareados |
|---|---|---|---|---|
| 101 | 20,65 | 20,65 | +0,00 | 342 |
| 102 | 22,44 | 22,44 | +0,00 | 341 |
| 103 | 19,83 | 19,83 | +0,00 | 350 |

- **Bootstrap estratificado (`resumen_evaluacion.py --d17-conducta --alcance paso`, 1033 episodios pareados, 2000 réplicas):** Score 21,02 % frente a 21,02 %, **Δ = 0,00 pp**, IC 95 % pareado **`[0,00; 0,00]` pp** → **CUMPLE**.
- **Por semilla (§7.2):** media de diferencias **+0,00 pp**, DE 0,00, IC 95 % *t* (2 gl) **`[+0,00; +0,00]` pp**.
- **Logros (22) y constantes O22:** `b = 0`, `c = 0`, diferencia `0,000` en los 22 logros y en todas las constantes O22 (`core.cortados` 0,000, `core.amplitud_agotada` 36,966, `s1.muerte_necesidad` 37,464, `s3.acierto_requisitos` 84,177).

## 6. Veredicto global de G4a

**CUMPLE todas las puertas** (MiniGrid niveles 1, 2 y 3 en `53–54`, Crafter D17 en `101–103`, `EQUIVALENCIA: OK`, pureza, criterios, `ruff`, `mypy` y `pytest`). Listo para revisión del autor antes de fusionar a `main` y abordar G4b (`MemoryS7`).

## 7. Limpieza sin cambio de conducta (6/12/2026)

- `observar_al_girar` deja de ser una opción que declara el mundo: `MotorCuadricula` la deduce de la locomoción (`locomocion == "giro"`; con locomoción directa no aplica) y `MundoMiniGrid.registro` ya no la pasa. El único test que dependía del valor por defecto (`test_motor_giro_juzga_el_avance`: un giro puro sin avance) ahora espera éxito, como en MiniGrid.
- `Lugares._vecinos` (`ida/nucleo/memoria/lugares.py`) llama a `self.peligrosa` directamente (declarada con su tipo para `mypy`, de `Proposiciones`, la misma fachada `Memoria`) en lugar de `getattr(self, "peligrosa", None)`.
- `PELIGRO_LUGAR` (0,8) consta con su dueño y su razón en la entrada de `Valoracion` de `doc-repositorio/componentes.toml`, junto a los demás valores de `Valoracion` (D18.3).
- Comprobación: `EQUIVALENCIA: OK` y MiniGrid (semillas 31 y 32, niveles 1, 2 y 3, 50 episodios, con y sin manual) con firmas idénticas a `9353c91` (`comparar_episodios.py`).

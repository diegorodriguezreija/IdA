# Fase 2, paso 0b sobre `main` (encargo 23): el instrumento de la respuesta demorada, la identidad del piloto y el aparato ajustado

> 17/12/2026. Rama `mundo/respuesta-demorada-sobre-main`, desde `main` `bee7898` (contiene #44, #46 y #47). Implementación: Opus. Sin medir B1, B2 ni los sintéticos. Sin merge.

## 1. Commits

| Commit | Contenido |
|---|---|
| `60e0660` | Merge de `origin/mundo/respuesta-demorada` (`382fd1c`), sin rebase |
| `19e2d98` | Medición: equivalencia, R0 y la identidad del piloto de P2c (esta carpeta) |
| `a55358b` | El aparato ajustado (iteración 2 de las dos especificaciones) |
| (siguiente) | Documentación: la fila 0b de la HOJA, las notas de los documentos del 0b y este informe |

## 2. Conflictos

Tres, los previstos: `.gitignore`, `docs/HOJA_DE_RUTA.md` y `herramientas/laboratorio_estadistica.py`. Se resolvieron con `datos/evaluacion/fase2_paso0d/resuelve_p2c.py` (los dos lados en `.gitignore`; los dos bloques uno tras otro, sin cambiar ninguna línea, en `laboratorio_estadistica.py`; el lado de `main` en la HOJA). El diff combinado de cada fichero coincide con `resolucion_main.patch` y con `resolucion_rama.patch` (comparados con `diff`). En `.gitignore` y la HOJA ese diff está vacío porque la resolución es un lado entero; los índices de la HOJA y de `.gitignore` difieren de los del parche porque `main` ha cambiado (#44).

**HOJA, revisión a mano.** La rama del 0b solo cambiaba en la HOJA la línea de semillas (variantes reservadas: laboratorio 5090–5099 y cámara 5100–5109). Gana `main` («variantes reservadas desde 5090»). El reparto por mundo sigue en `DISENO.md:371` del 0b. La rama no traía filas ni notas del paso 0b en la HOJA: no hubo más cambios a mano.

## 3. Compatibilidad

- Los trazadores del 0b (`diagnostico/traza_camara.py:44-45`, `traza_eleccion_camara.py:60,70`, `traza_laboratorio.py:57,76`) leen `v[0]` (el último latido) y `v[1]` (la decisión) de `_encuentros`. La tupla del 0d es `(latido, decision, t_sorteo, soltado)` (`ida/s1/reaccionar/estrategias/alimentarse.py:110-121`). Leen el campo correcto: sin cambios.
- `ida/` frente a `main`: 9 ficheros, los del aparato (`ida/mundos/respuesta_demorada.py`; cámara: `adaptador.py`, `cuerpo.py`, `respuesta_demorada.py` y su especificación; laboratorio: `adaptador.py`, `entornos.py`, `respuesta_demorada.py` y su especificación). El delta de cada uno es el mismo que el de la rama del 0b frente a su base `db8e8d1`. Después, `a55358b` cambia solo las dos especificaciones y tres docstrings de esos ficheros.

## 4. Tests e identidad de lo existente

| Comprobación | Resultado | Tiempo |
|---|---|---|
| `pytest -q` (en `60e0660`) | 2361 pasan | 5 min 05 s |
| `ruff check ida tests` / `mypy ida` | sin errores / sin errores en 201 ficheros | — |
| `herramientas/equivalencia.py` | **EQUIVALENCIA: OK** (`equivalencia.txt`) | 3 min 54 s |
| R0, opción apagada: las pruebas animales de la fase 1, los dos mundos, semillas 31 y 32, 10 vidas por prueba y semilla, plazo lógico 40, `main` `bee7898` y la rama `60e0660` en worktrees y en la misma ejecución (3 procesos cada uno) | **3220/3220 vidas idénticas** (SHA-256 de los ensayos y de la vida, sin `t_segundos`) en 104 ficheros; legados idénticos; 0 latidos cortados en los dos árboles. 4 órdenes por árbol (extinción con elección asistida, los dos mundos y semillas) terminan con `KeyError: 'asistida'` en los dos, como en el 0b | 22 min 28 s |

R0 por prueba y semilla (vidas idénticas / comparadas, todas las condiciones): cámara: extinción 250/250 y 250/250; extinción con elección 210/210 y 210/210; apetito específico 40/40 y 40/40; olvido 150/150 y 150/150; instinto 150/150 y 150/150. MiniGrid: extinción 250/250 y 250/250; extinción con elección 210/210 y 210/210; olvido 150/150 y 150/150; instinto 200/200 y 200/200 (semillas 31 y 32). Detalle: `r0_comparacion.json.gz`.

Nota: un `git checkout main` mío cambió el directorio de trabajo a `main` mientras corría una primera ejecución de pytest. Se paró, se volvió a la rama y pytest se repitió entero; la cifra de arriba es la de la repetición. Las mediciones corrieron en worktrees fijados a un commit.

## 5. Identidad del piloto de P2c

Las órdenes de `fase2_paso0d/medicion/p2c/ordenes.txt` (lado rama), con 10 vidas en lugar de 30, en el árbol `60e0660` (`ordenes_piloto.txt`, `lanzar_piloto.sh`; 9 s). Comparadas con hash, vida a vida, con las 10 primeras de `p2c/datos_rama/` (`comparar_piloto.py`):

| Fichero | Vidas idénticas | Cabecera |
|---|---|---|
| piloto cámara, 31 / 32 | 10/10 / 10/10 | igual / igual |
| piloto laboratorio, 31 / 32 | 10/10 / 10/10 | igual / igual |
| traza de la cámara, 31 / 32 | 10/10 / 10/10 | igual / igual |

0 latidos cortados. Cada vida tiene 8 ensayos y un hash distinto (la comparación no es vacía). **El piloto de P2c vale por identidad** y no se repite.

## 6. El aparato ajustado (`a55358b`)

- Regla: `datos/evaluacion/fase2_paso0b/DISENO.md:157-162`: ventana de muestra y de respuesta = k × p90 + c, con c = 8 en el laboratorio y 4 en la cámara (`herramientas/laboratorio_rd.py:64`); se escribe `ventana` = (p90, c); tope p90 ≤ D_L.
- p90: rango más próximo, posición ⌈0,9 · 480⌉ = 432 de las latencias ordenadas de los 480 previos (latencia = campo `latencia` + 1; anulados como infinito; `herramientas/laboratorio_rd.py:345-352`). Del resumen de P2c (`p2c/datos_rama/resumen_piloto.json`) y recalculado aquí desde los datos crudos con la misma función: cámara 7 (0 anulados), laboratorio 26 (1 anulado).
- Tope: cámara 7 ≤ 24; laboratorio 26 ≤ 48. En las variantes reservadas (D_L 32 y 56) también se cumple.

| Mundo | Alimentación | Ventana antes | Ventana nueva | k = 1, 2, 4, 6 (pasos) |
|---|---|---|---|---|
| Cámara | 50 → 20 | (4, 4) | (7, 4) | 11, 18, 32, 46 |
| Laboratorio | 50 → 20 | (12, 8) | (26, 8) | 34, 60, 112, 164 |

Las dos especificaciones pasan a `iteracion_diseno` 2, con `historial_diseno`; su hash cambia (R0–R2 y B1 son de la iteración 1). `tests/test_respuesta_demorada.py`: 31 pasan con las especificaciones nuevas. La comprobación del instrumento con el aparato ajustado (5 réplicas) va al principio del encargo de B1.

## 7. Auditoría de generalidad (D20) y sobriedad (D18)

No se toca la base (`ida/nucleo`, `ida/core`, `ida/sistemas`, `ida/s1`–`ida/s3`): `git diff --stat main -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3` vacío. Sin Componentes, estrategias, piezas ni parámetros de IdA nuevos; el aparato es de los mundos y su ajuste son valores de su especificación.

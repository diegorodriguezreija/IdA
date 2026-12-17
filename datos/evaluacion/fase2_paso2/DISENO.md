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

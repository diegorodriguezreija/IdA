# Encargo 46: medición de techos, sintéticos y confirmación de FourRooms

> **Fecha:** 21/12/2026. **Rama:** `diseno/fase3-paso2` (sobre `origin/main` `945a3572`).
> **Integridad:** plazo lógico 40 en todas las ejecuciones de IdA; **0 latidos cortados** en todo el lote.
> **Reproducción:** [`analiza_e46.py`](analiza_e46.py) sobre [`resultados/`](resultados/) → [`resultados_e46.json`](resultados_e46.json).

---

## Parte A. Agentes de techo frente a IdA (`main`)

### 1. Crafter (semillas de desarrollo `31, 32, 33`, 20 000 pasos/semilla = 60 000 pasos)

| Agente | Episodios | Vida media | Vida mediana | Score (%) | Muertes por zombi | Cortados |
|---|---:|---:|---:|---:|---:|---:|
| **IdA (`main`, sin herencia)** | 210 | **285,7** | **236,5** | **20,62 %** | 152 (72,4 %) | 0 |
| **Techo 1 (logros)** | 241 | 249,0 | 228,0 | 10,35 % | 132 (54,8 %) | — |
| **Techo 2 (anticipar noche)** | 258 | 232,6 | 226,0 | 4,67 % | 182 (70,5 %) | — |

- **Diferencias:** Techo 2 − Techo 1 = **−16,4 pasos** de vida media (−2,0 mediana) y −5,68 pp de Score; Techo 2 − IdA `main` = **−53,1 pasos** de vida media (−10,5 mediana); Techo 1 − IdA `main` = **−36,7 pasos** (−8,5 mediana) y −10,27 pp de Score.
- **Decisión (`DISENO.md`, §D):** ninguno de los dos guiones sencillos supera a IdA `main` (que ya combina `Recinto`, `Proteger`, `Afrontar` y `PerseguirMetas`). El Techo 2 falla en el intento de construir un recinto de 4 piedras en campo abierto antes de la primera noche sin espada, por lo que **esta medición no confirma que anticipar la noche con un refugio nuevo supere a la estrategia actual**. Para estimar el verdadero techo de anticipación en Crafter haría falta un techo que aproveche recintos naturales/cavar (como `Recinto`) sin quedarse indefenso, o evaluar la anticipación directamente sobre la decisión de no dormir/exponerse fuera del recinto de IdA.

### 2. Ajedrez (semillas `31, 32`, 30 partidas/semilla = 60 partidas, `RivalLocal(dificultad=2)`, `apertura=4`)

| Agente | Victorias | Tablas | Derrotas | Sin terminar | Puntos (%) | Jugadas medias | Cortados |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Techo 1 ply (`max(nutritivo − peligro)`)** | **23** | 35 | **2** | 0 | **67,50 %** | 38,9 | — |
| **IdA (`main`)** | 19 | 29 | 11 | 1 | 55,83 % | 39,5 | 0 |

- **Diferencia (Techo − IdA):** **+11,67 pp** en puntuación (+4 victorias, **−9 derrotas**: 11 → 2).
- **Decisión (`DISENO.md`, §D):** aunque el adaptador ya calcula 1 ply + `perdida_inmediata`, IdA `main` pierde **9 partidas más** por ruido de arbitraje/exploración sobre esos mismos rasgos. Mejorar la selección proactiva en el Tribunal tiene margen real en ajedrez incluso a 1 ply, pero la previsión genuina del organismo (sin sensor oráculo) sigue esperando a B8 y al paso 3.

### 3. MiniGrid (semillas `31, 32`, 50 episodios/semilla = 100 episodios/tarea, con manual)

| Tarea | Techo (éxito · pasos) | IdA `main` (éxito · pasos) | Diferencia | Cortados IdA |
|---|---|---|---|---:|
| `BlockedUnlockPickup` | **99/100 (99,0 %)** · 33,2 | 0/100 (0,0 %) · 576,0 | **+99,0 pp** | 0 |
| `UnlockPickup` | 100/100 (100,0 %) · 19,3 | 100/100 (100,0 %) · 27,0 | 0,0 pp (−7,7 pasos) | 0 |
| `ObstructedMaze-1Dl` | 100/100 (100,0 %) · 20,1 | 100/100 (100,0 %) · 28,0 | 0,0 pp (−7,9 pasos) | 0 |

- **Decisión (`DISENO.md`, §D):** confirma que `BlockedUnlockPickup` es resoluble casi al 100 % (99/100) solo encadenando subobjetivos sin oráculo (`soltar → apartar obstáculo → coger llave → abrir → coger`), y confirma que `UnlockPickup` y `ObstructedMaze-1Dl` están en el techo con manual (deben medirse **sin manual** o en eficiencia de pasos en la fase 3).

---

## Parte B. Sintéticos de las pruebas animales (`INSTRUMENTO: OK`)

Semillas `31, 32`, 30 vidas/semilla (`n = 60` por agente). Nota: en el primer test unitario, `devaluacion` daba `sin_potencia` en `habito` y `azar` por medir solo 4 ensayos en fase C; se ajustó a medir los 8 ensayos de fase C sin cambiar márgenes (±0,15) ni α (0,01).

| Prueba animal | Agente | Media [IC 95 %] | p | Veredicto | Esperado | Cumple |
|---|---|---|---:|---|---|---|
| **1. Devaluación** (cámara, 2 pasos) | `positivo` | +0,8875 [+0,8448; +0,9302] | 0,0 | `aparece` | `aparece` | sí |
| | `habito` | −0,0375 [−0,0838; +0,0088] | 0,117 | `no_aparece` | `no_aparece` | sí |
| | `azar` | +0,0542 [−0,0283; +0,1366] | 0,199 | `no_aparece` | `no_aparece` | sí |
| **2. Aprendizaje latente** (T con puerta) | `positivo` | +16,07 [+12,63; +19,50] pasos | 0,0 | `aparece` | `aparece` | sí |
| | `solo_recompensa` | −0,07 [−0,82; +0,69] pasos | 0,949 | `no_aparece` | `no_aparece` | sí |
| | `azar` | −0,07 [−0,82; +0,69] pasos | 0,949 | `no_aparece` | `no_aparece` | sí |
| **3. Medios y fines** (llave + distractor) | `positivo` | +0,9056 [+0,8614; +0,9497] | 0,0 | `aparece` | `aparece` | sí |
| | `miope` | −0,0083 [−0,0346; +0,0179] | 0,536 | `no_aparece` | `no_aparece` | sí |
| | `azar` | +0,0111 [−0,0617; +0,0839] | 0,705 | `no_aparece` | `no_aparece` | sí |

---

## Parte C. Confirmación de FourRooms (semillas `65–66`, 200 episodios/condición)

Worktrees limpios de `origin/conducta/buscar` (`26a106d2`) frente a `origin/main` (`945a3572`), 100 episodios por semilla (`65` y `66`), plazo lógico 40, **0 latidos cortados** en las 8 ejecuciones. Semillas `65–66` marcadas como gastadas en [`docs/HOJA_DE_RUTA.md`](../../../docs/HOJA_DE_RUTA.md).

| Condición | Rama (`26a106d2`) | `main` (`945a3572`) | Diferencia [IC 95 % Newcombe] | Discordantes (solo rama / solo main) | Predicción (≥ +10 pp) |
|---|---|---|---|---|---|
| **Con manual** | **180/200 (90,0 %)** | 144/200 (72,0 %) | **+18,0 pp [+12,59; +23,72]** | 37 / 1 | **Confirmada** |
| **Sin manual** | **156/200 (78,0 %)** | 96/200 (48,0 %) | **+30,0 pp [+23,32; +36,25]** | 61 / 1 | **Confirmada** |

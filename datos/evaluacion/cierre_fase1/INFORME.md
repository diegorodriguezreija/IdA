# Cierre de la fase 1 (PUERTAS 8.3)

Rama `evaluacion/cierre-fase1`, creada desde `origin/main` en `1f4a64b` (fusión de `conducta/olvido`, paso 4 de la fase 1). Referencia del control de fase: `5048a0e` (fusión de `mundo/laboratorio-0b`, último commit antes del paso 1; `docs/HOJA_DE_RUTA.md`). Fecha de las mediciones: **12/12/2026** (09:59–18:55 CET).

Ejecutado en worktrees independientes (`tmp/ida-cierre` en `1f4a64b` y `tmp/ida-ref1` en `5048a0e`), siempre con las herramientas del worktree correspondiente, `--plazo-logico 40`, arquetipo Equilibrado, paralelismo de 3 procesos simultáneos (PC de 4 núcleos físicos / 4 lógicos). **Latidos cortados: 0 en todas las mediciones (172 ejecuciones totales).** No se modificó ningún archivo de código.

Comprobación previa de semillas reservadas: escaneados los 2562 ficheros `.json` y `.json.gz` de `datos/evaluacion/` en `1f4a64b`; **0 apariciones** en cabeceras de las semillas 91–97, 85–88 o 3110–3119 antes de lanzar.

## Resumen de veredictos

| # | Medida | Decide | Semillas | Veredicto |
|---|---|---|---|---|
| 1a | Crafter, control de fase sin herencia (`main` vs `5048a0e`) | Sí | 91–97 | **CUMPLE**: Δ +0,19 pp, IC 95 % [−0,23; +0,64], 0 logros cambian (Holm) |
| 1b | Crafter, con herencia (`main` vs `5048a0e`) | No (info) | 91–97 | **Sube**: Δ +1,63 pp, IC 95 % [+1,22; +2,03], 9 logros suben (Holm) |
| 2 | MiniGrid, niveles 1–3, dos fases (`main` vs `5048a0e`) | Sí | 85–88 | **NO CUMPLE** en conjunto: **15/15 CUMPLE con manual** (`KeyCorridorS3R2` pasa en fase 2); **sin manual, 1 INFERIOR** (`DoorKey-5x5`, −20,1 pp) y 2 MEJORA (`DoorKey-8x8`, `Unlock`) |
| 3 | Pruebas animales de la fase en código final (`1f4a64b`) | Sí | 31–32 | **CUMPLE** (`INSTRUMENTO: OK` en las 6 pruebas; todas conservan sus veredictos y ablaciones) |
| 4 | Sensibilidad al arquetipo (`main` vs `5048a0e`) | No (info) | 31 (Crafter), 31–32 (FourRooms) | Estable en Crafter (3,42 % / 4,19 % / 1,93 %); baja ligeramente en FourRooms (Osado y Prudente; Reactivo sigue en 0 %) |
| 5 | Evaluación reservada del linaje | — | 3110–3119 | **No lanzada** (semillas intactas; ver punto 5) |

**Veredicto global del cierre de la fase 1:** **NO CUMPLE** la puerta completa de 8.3 por una única combinación de MiniGrid sin manual (`MiniGrid-DoorKey-5x5-v0`, INFERIOR −20,1 pp). El control de fase de Crafter (sin herencia), las 15 tareas de MiniGrid con manual y las 6 pruebas animales de la fase cumplen sus criterios. La decisión sobre si cerrar con la excepción ya registrada en el bloque 1 (F1-8) o resolver F1-8 antes de cerrar corresponde al autor.

---

## 1. Control de fase en Crafter (PUERTAS 4 y 7.6)

### 1a. Sin herencia (veredicto)

- **Fecha:** 12/12/2026 (09:59–12:37, 158,4 min).
- **Semillas:** 91–97 (7 semillas, 100 000 pasos del entorno por semilla, sin parada temprana).
- **Comando de medición** (en cada worktree: `ida-ref1` para `5048a0e` e `ida-cierre` para `1f4a64b`):
  ```bash
  python herramientas/evaluar_crafter.py --pasos 100000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --semilla S --salida <fichero.json> --quiet
  ```
- **Comando de resumen:**
  ```bash
  python herramientas/resumen_evaluacion.py --d17-conducta crafter_ref1_sh_91.json crafter_main_sh_91.json ... crafter_ref1_sh_97.json crafter_main_sh_97.json --alcance fase --salida crafter/d17_fase_sh.md
  ```
- **Datos:** `crafter/crafter_{ref1,main}_sh_{91..97}.json.gz` y `crafter/d17_fase_sh.md`. **Latidos cortados:** 0 en los 14 ficheros.

#### Comprobado

**Por semilla (regla 7.2):**

| Semilla | Score `5048a0e` (%) | Episodios `5048a0e` | Score `1f4a64b` (%) | Episodios `1f4a64b` | Diferencia (pp) | Cortados |
|---|---|---|---|---|---|---|
| 91 | 21,59 | 340 | 21,90 | 347 | +0,31 | 0 |
| 92 | 20,76 | 350 | 20,89 | 341 | +0,13 | 0 |
| 93 | 21,61 | 353 | 21,34 | 354 | −0,27 | 0 |
| 94 | 21,67 | 336 | 22,06 | 345 | +0,39 | 0 |
| 95 | 21,37 | 328 | 20,99 | 341 | −0,38 | 0 |
| 96 | 20,46 | 354 | 20,89 | 354 | +0,43 | 0 |
| 97 | 19,59 | 349 | 20,42 | 346 | +0,83 | 0 |

- **Media de las diferencias por semilla (regla 7.2, informativa):** **+0,21 pp** (DE = 0,42 pp), IC 95 % t (gl = 6): **[−0,18; +0,59] pp**.

**Conjunto pareado (2398 episodios pareados, bootstrap estratificado de 2000 réplicas):**

| Medida | Valor |
|---|---|
| Score en los pares | **21,30 %** (`main`) frente a **21,11 %** (`5048a0e`) |
| Δ (`main` − `5048a0e`) | **+0,19 pp** |
| EE (bootstrap estratificado) | 0,22 pp |
| IC 95 % pareado | **[−0,23; +0,64] pp** |
| Regla (apartado 4) | Δ ≥ −0,3 pp y límite inferior ≥ −1,0 pp |
| **Veredicto** | **CUMPLE** |

- **Logros (22 oficiales, McNemar exacto con corrección de Holm):** **ningún logro cambia con p de Holm < 0,05** (tabla completa en `crafter/d17_fase_sh.md`). Los dos con p sin corregir < 0,05 no superan Holm: `defeat_zombie` (49,2 → 47,0 %, p Holm 0,2233) y `collect_coal` (23,1 → 24,4 %, p Holm 0,4022).
- **Constantes O22 cuyo IC 95 % pareado excluye el 0 (informativas):** `core.amplitud_agotada` (+0,424 pp [0,203; 0,641]: 37,317 → 37,741 %) y `s3.demostradas` (−0,273 proposiciones [−0,308; −0,238]: 2,015 → 1,741).

---

### 1b. Con herencia (informativo, no decide)

- **Fecha:** 12/12/2026 (16:09–18:55, 166,3 min).
- **Semillas:** 91–97 (100 000 pasos por semilla, sin `--sin-herencia`).
- **Comando de medición:** mismo que 1a sin `--sin-herencia`.
- **Comando de resumen:**
  ```bash
  python herramientas/resumen_evaluacion.py --d17-conducta crafter_ref1_ch_91.json crafter_main_ch_91.json ... crafter_ref1_ch_97.json crafter_main_ch_97.json --alcance fase --salida crafter_herencia/d17_fase_ch.md
  ```
- **Datos:** `crafter_herencia/crafter_{ref1,main}_ch_{91..97}.json.gz` y `crafter_herencia/d17_fase_ch.md`. **Latidos cortados:** 0 en los 14 ficheros.

#### Comprobado

| Semilla | Score `5048a0e` (%) | Episodios `5048a0e` | Score `1f4a64b` (%) | Episodios `1f4a64b` | Diferencia (pp) | Cortados |
|---|---|---|---|---|---|---|
| 91 | 3,94 | 424 | 4,73 | 399 | +0,79 | 0 |
| 92 | 5,30 | 408 | 6,42 | 402 | +1,12 | 0 |
| 93 | 5,08 | 407 | 6,31 | 401 | +1,23 | 0 |
| 94 | 3,49 | 422 | 6,08 | 424 | +2,59 | 0 |
| 95 | 4,99 | 380 | 8,76 | 347 | +3,77 | 0 |
| 96 | 5,14 | 385 | 5,10 | 410 | −0,04 | 0 |
| 97 | 4,99 | 408 | 7,51 | 377 | +2,52 | 0 |

- **Media de las diferencias por semilla (regla 7.2):** **+1,71 pp** (DE = 1,30 pp), IC 95 % t (gl = 6): **[+0,51; +2,92] pp**.
- **Conjunto pareado (2733 episodios pareados):** Score **6,78 %** (`main`) frente a **5,14 %** (`5048a0e`), Δ = **+1,63 pp**, IC 95 % pareado **[+1,22; +2,03] pp**.
- **Logros que cambian con p de Holm < 0,05 (9 suben, 0 bajan):** `collect_sapling` (14,3 → 53,8 %, +39,44 pp, p Holm < 10⁻⁴), `collect_drink` (52,8 → 68,1 %, +15,29 pp, p Holm < 10⁻⁴), `eat_cow` (55,3 → 68,5 %, +13,25 pp, p Holm < 10⁻⁴), `collect_wood` (78,5 → 85,4 %, +6,92 pp, p Holm < 10⁻⁴), `place_table` (28,6 → 33,7 %, +5,09 pp, p Holm 0,0005), `make_wood_pickaxe` (11,3 → 16,0 %, +4,61 pp, p Holm < 10⁻⁴), `defeat_skeleton` (8,7 → 12,4 %, +3,66 pp, p Holm 0,0001), `place_plant` (7,9 → 10,9 %, +2,96 pp, p Holm 0,0013), `collect_stone` (5,2 → 7,9 %, +2,74 pp, p Holm 0,0002), `collect_coal` (0,8 → 2,0 %, +1,24 pp, p Holm 0,0013) — en total **10 logros suben** y **0 bajan**.
- **Constantes O22 con IC que excluye el 0:** `s1.muerte_necesidad` (−5,452 pp), `s1.deficit_max` (−1,722 pp), `s1.confort` (+0,097 pp), `core.amplitud_agotada` (+3,273 pp), `s2.rpe_medio` (−0,781), `s2.rpe_tendencia` (+0,344), `s2.signo_primera` (−4,539 pp), `s3.acierto_requisitos` (−13,410 pp), `s3.demostradas` (+0,120), `s3.refutadas` (+0,003).

#### Interpretado

- La mejora de Crafter con herencia (+1,63 pp y 10 logros al alza) es coherente con los cambios del paso 3 (la herencia como previo que se desvanece, R3/R4) y del paso 1c (apetito específico), que en desarrollo ya mostraban mejora en Crafter con herencia; atribuir qué fracción corresponde a cada paso exigiría ablaciones propias (no hechas).

---

## 2. Validación completa de MiniGrid (PUERTAS 8.3.1 y PROTOCOLO_MINIGRID)

- **Fecha:** 12/12/2026 (fase 1 niveles 1–2: 12:38–13:21, 43,4 min; nivel 3 y fase 2 de `KeyCorridorS3R2`: 13:22–13:35, 13,7 min).
- **Semillas:** 85, 86, 87 y 88 (fin de fase 1).
- **Comandos de medición:**
  - Fase 1 (niveles 1, 2 y 3, 200 episodios por semilla = 800 pares por tarea):
    ```bash
    python herramientas/evaluar_minigrid.py --nivel {1,2,3} --episodios 200 --semilla S --plazo-logico 40 [--sin-manual | --azar] --salida <fichero.json> --quiet
    ```
  - Fase 2 (solo la tarea NO CONCLUYENTE de fase 1 según `resumen_minigrid.py muestra`: `MiniGrid-KeyCorridorS3R2-v0` con manual, 500 episodios por semilla = 2000 pares):
    ```bash
    python herramientas/evaluar_minigrid.py --entorno MiniGrid-KeyCorridorS3R2-v0 --episodios 500 --semilla S --plazo-logico 40 --salida <fichero.json> --quiet
    ```
- **Comandos de resumen:**
  ```bash
  python herramientas/resumen_minigrid.py muestra --referencia ... --nueva ... --salida minigrid/mg_muestra_fase2_n123.md
  python herramientas/resumen_minigrid.py pareada --referencia ... --nueva ... --salida minigrid/mg_pareada_f1_n123.md
  python herramientas/resumen_minigrid.py pareada --referencia mg_ref1_f2_s3r2_manual_{85..88}.json --nueva mg_main_f2_s3r2_manual_{85..88}.json --salida minigrid/mg_pareada_f2_s3r2.md
  ```
- **Datos:** `minigrid/mg_*.json.gz` (68 ficheros) y `minigrid/mg_*.md`. **Latidos cortados:** 0 en los 68 ficheros.

#### Comprobado

**Resultados finales (800 pares por tarea; 2000 pares en `KeyCorridorS3R2` con manual tras fase 2):**

| Tarea | Con manual: `5048a0e` → `1f4a64b` (Δ, IC 95 % Newcombe) | Veredicto manual | Sin manual: `5048a0e` → `1f4a64b` (Δ, IC 95 % Newcombe) | Veredicto sin manual | Azar (%) |
|---|---|---|---|---|---|
| `Empty-5x5` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 42,5 |
| `Empty-8x8` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 20,1 |
| `Empty-16x16` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 8,9 |
| `FourRooms` | 75,2 → 73,6 (−1,6 [−3,9; 0,7]) | NO INFERIOR | 49,8 → 49,5 (−0,3 [−2,8; 2,3]) | NO INFERIOR | 2,6 |
| `DoorKey-5x5` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 70,1 → 50,0 (**−20,1 [−23,8; −16,4]**, p < 10⁻⁴) | **INFERIOR** | 7,9 |
| `DoorKey-6x6` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 86,9 → 87,2 (+0,4 [−2,1; 2,8]) | NO INFERIOR | 4,2 |
| `DoorKey-8x8` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 88,4 → 94,8 (**+6,4 [4,4; 8,5]**, p < 10⁻⁴) | **MEJORA** | 2,0 |
| `Unlock` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 45,5 → 51,2 (**+5,7 [1,8; 9,7]**, p = 0,0052) | **MEJORA** | 4,1 |
| `UnlockPickup` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 0,0 → 0,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 0,2 |
| `KeyCorridorS3R1` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 0,0 → 0,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 4,8 |
| `KeyCorridorS3R2` | F1: 36,2 → 35,2 (−1,0 [−5,1; 3,1], NC)<br>**F2 (2000): 36,4 → 35,5 (−0,9 [−3,4; 1,7], p = 0,5404)** | **NO INFERIOR** | 0,0 → 0,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 0,2 |
| `LavaGapS7` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 0,0 → 0,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 1,6 |
| `DistShift1` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 0,0 → 0,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 1,2 |
| `DistShift2` | 100,0 → 100,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 0,0 → 0,0 (0,0 [−0,5; 0,5]) | NO INFERIOR | 2,1 |
| `Dynamic-Obstacles-8x8` | 96,4 → 96,1 (−0,2 [−0,9; 0,3]) | NO INFERIOR | 96,4 → 96,0 (−0,4 [−1,1; 0,2]) | NO INFERIOR | 0,1 |

- **Veredicto con manual (15 tareas):** **CUMPLE** (15/15 NO INFERIOR tras resolver `KeyCorridorS3R2` en fase 2).
- **Veredicto sin manual (15 tareas):** **NO CUMPLE** por `MiniGrid-DoorKey-5x5-v0` (**INFERIOR**, −20,1 pp, 51 frente a 212 discordantes, McNemar p < 0,0001). Hay 2 tareas **MEJORA** (`DoorKey-8x8` y `Unlock`) y 12 **NO INFERIOR**.
- **Veredicto conjunto del punto 2:** **NO CUMPLE** (una tarea INFERIOR bloquea la puerta según `PROTOCOLO_MINIGRID.md`, apartado 6).

#### Interpretado (sugerencia de origen según PUERTAS 8.3.5, sin diagnóstico a fondo)

- La pérdida en `MiniGrid-DoorKey-5x5-v0` sin manual (−20,1 pp en 85–88) coincide en signo y magnitud con la caída ya observada en desarrollo (−20/−22 pp en semillas 31–32) en el **bloque 1 de la fase 1 (`conducta/ley-efecto`, `3b9e478`)**, atribuida entonces al mecanismo de primer contacto frente a la curiosidad y registrada como excepción del humo y tarea pendiente **F1-8** (`docs/LABORATORIO_ANIMAL.md`, sección 8.5). No se ha ejecutado `git bisect` en 85–88 (prohibido mirar ni reutilizar semillas de validación); si se diagnostica, debe hacerse en desarrollo (31–32).

---

## 3. Pruebas animales de la fase en el código final (PUERTAS 8.3.4)

- **Fecha:** 12/12/2026 (13:36–14:47, 70,7 min).
- **Código:** `main` (`1f4a64b`). **Semillas:** 31 y 32 (desarrollo). Las variantes reservadas (5000–5069) **no** se repitieron.
- **Comandos de medición y resumen:**
  ```bash
  python herramientas/laboratorio.py ejecutar --mundo {minigrid,camara} --prueba {extincion,apetito_especifico,instinto,olvido} --agente <agente> [--ablacion <abl>] [--legados <legados_contraste_S.json>] --semilla {31,32} --plazo-logico 40 --salida <fichero.json> --quiet
  python herramientas/laboratorio.py resumen --mundo <m> --prueba <p> --datos animales --salida animales/resumen_<p>_<m>.json
  ```
- **Datos:** `animales/*.json.gz` (70 ficheros) y `animales/resumen_*.json` (6 resúmenes). **Latidos cortados:** 0 en los 70 ficheros.

#### Comprobado

| Prueba (mundo) | Hash espec. | Instrumento | Agente / ablación | Firmas principales (media, IC 95 %, p / p Holm) | Veredicto |
|---|---|---|---|---|---|
| **Extinción** (laboratorio MiniGrid) | `382e308f98f9` | **OK** | `ida` (sin asistir, n=60) | adquisición: **0,6333** [0,5699; 0,6968], p < 10⁻⁶ (**aparece**)<br>extinción: **0,3583** [0,3047; 0,4120], p < 10⁻⁶ (**aparece**)<br>recuperación: L−C 0,0389 / N−SE 0,0056, pH 0,80 (**no aparece**) | **CUMPLE** (mismo patrón que bloque 1) |
| **Extinción** (cámara operante) | `dd96842ceb5d` | **OK** | `ida` (sin asistir, n=60) | adquisición: disc **1,0000** · subida **0,2750** [0,2159; 0,3341], pH < 10⁻⁶ (**aparece**)<br>extinción: **0,7125** [0,6623; 0,7627], p < 10⁻⁶ (**aparece**)<br>recuperación: L−C **0,3556** [0,2814; 0,4297] · N−SE **0,4236** [0,3478; 0,4995], pH < 10⁻⁶ (**aparece**) | **CUMPLE** |
| **Apetito específico** (cámara operante) | `108a3046cab1` | **OK** | `ida` (n=60) | pref. hambre: **+0,9938** [0,9867; 1,0008], pH < 10⁻⁶<br>pref. sed: **+0,9750** [0,9460; 1,0040], pH < 10⁻⁶ (**aparece**) | **CUMPLE** |
| **Instinto** (laboratorio MiniGrid) | `0bacfb707872` | **OK** | `ida` (n=60)<br>`sin_herencia`<br>`sin_previo` | ventaja: **180,65** [152,23; 209,07] pasos (**aparece**)<br>práctica: **56/60** (93,3 %, Wilson [84,1; 97,4 %], **aparece**)<br>flexibilidad: falso 41 vs control 17, +40,0 pp (**aparece**)<br>`sin_herencia`: ventaja 0,0 (**no**), práctica 17/60 (**no**), flex. (**sí**)<br>`sin_previo`: ventaja −80,5 (**no**), práctica 0/60 (**no**), flex. (**no**) | **CUMPLE** |
| **Olvido** (laboratorio MiniGrid) | `8430d8ded5f2` | **OK** | `ida` (n=180)<br>`sin_r10` (n=180) | olvido (a): **0,2519** [0,2025; 0,3012], pH < 10⁻⁶ (**aparece**)<br>ahorro (b): **1,9167**, pH 10⁻⁶ (**aparece**)<br>`sin_r10`: olvido −0,0019, pH 0,317 (**no aparece**) | **CUMPLE** |
| **Olvido** (cámara operante) | `7ec009856fc4` | **OK** | `ida` (n=180)<br>`sin_r10` (n=180) | olvido (a): **0,0426** [0,0212; 0,0640], pH 0,000156 (**aparece**)<br>ahorro (b): **1,5222** [1,2162; 1,8282], pH < 10⁻⁶ (**aparece**)<br>`sin_r10`: olvido 0,0000, pH 1,0 (**no aparece**) | **CUMPLE** |

- **Veredicto del punto 3:** **CUMPLE.** Las 6 pruebas dan `INSTRUMENTO: OK` con 0 cortados y conservan exactamente los veredictos esperados en el código final `1f4a64b`.

---

## 4. Sensibilidad al arquetipo (PUERTAS 8.3.3, solo informa)

- **Fecha:** 12/12/2026 (14:47–16:08, 81,0 min).
- **Semillas:** Crafter semilla 31 (20 000 pasos); MiniGrid `FourRooms` semillas 31 y 32 (20 episodios, con manual).
- **Comandos** (en cada worktree: `ida-ref1` y `ida-cierre`):
  ```bash
  python herramientas/sensibilidad_arquetipo.py crafter --semilla 31 --pasos 20000 --plazo-logico 40 --salida <fichero.json>
  python herramientas/sensibilidad_arquetipo.py minigrid --entorno MiniGrid-FourRooms-v0 --semilla {31,32} --episodios 20 --plazo-logico 40 --salida <fichero.json>
  ```
- **Datos:** `arquetipo/arq_{ref1,main}_{crafter_31,fourrooms_31,fourrooms_32}.json`. **Latidos cortados:** 0 en los 6 ficheros. `comprobacion_b`: `True` en los 6 ficheros.

#### Comprobado

**(b) Fracción de latidos con otra acción (contrafactual, `5048a0e` → `1f4a64b`):**

| Mundo | Semilla | Latidos (`5048a0e` / `1f4a64b`) | Osado | Prudente | Reactivo |
|---|---|---|---|---|---|
| Crafter, 20 000 pasos | 31 | 19 433 / 19 426 | 3,56 % → 3,42 % | 4,15 % → 4,19 % | 2,03 % → 1,93 % |
| FourRooms, 20 episodios | 31 | 686 / 728 | 3,35 % → 2,06 % | 5,54 % → 4,81 % | 0,00 % → 0,00 % |
| FourRooms, 20 episodios | 32 | 749 / 749 | 2,27 % → 1,20 % | 4,54 % → 4,01 % | 0,00 % → 0,00 % |

**(a) Episodios cuya vida diverge de la del Equilibrado (latido mediano de la primera divergencia):**

| Mundo | Semilla | Osado (`5048a0e` → `1f4a64b`) | Prudente (`5048a0e` → `1f4a64b`) | Reactivo (`5048a0e` → `1f4a64b`) |
|---|---|---|---|---|
| Crafter, 20 000 pasos | 31 | 65/74 (28) → 61/69 (26) | 57/71 (44) → 55/68 (34) | 41/65 (120) → 39/64 (120) |
| FourRooms, 20 episodios | 31 | 15/20 (23) → 14/20 (23) | 4/20 (10,5) → 3/20 (3) | 0/20 → 0/20 |
| FourRooms, 20 episodios | 32 | 10/20 (26,5) → 11/20 (26) | 5/20 (4) → 6/20 (17,5) | 0/20 → 0/20 |

#### Interpretado

- En Crafter la sensibilidad al arquetipo permanece prácticamente invariable respecto a `5048a0e` (diferencias ≤ 0,14 pp en los tres arquetipos). En FourRooms la fracción contrafactual de Osado (−1,29 y −1,07 pp) y Prudente (−0,73 y −0,53 pp) desciende ligeramente sin caer a cero; Reactivo sigue en 0,00 % en FourRooms igual que en `5048a0e` y en el cierre de la fase B.

---

## 5. Evaluación reservada del linaje (3110–3119)

- **Estado:** **NO LANZADA.** Las semillas reservadas `3110–3119` no se han ejecutado ni una sola vez y permanecen intactas.

#### Motivos comprobados

1. **Herramientas sin soporte para el bloque `3110–3119` (regla de no tocar código):**
   - `herramientas/evaluar_minigrid.py` (líneas 98–101) solo define `BLOQUES_RESERVADOS = {"g5": range(3000, 3010), "linaje": range(3100, 3110)}`; no registra `3110–3119` como bloque reservado ni lo etiqueta en cabecera.
   - `herramientas/resumen_linaje.py` (líneas 30–31) fija de forma estática `COMMIT_MEDIDO = "9ded71e1d8b9a9eb321b513a0876302c26096e10"` y `SEMILLAS = tuple(range(3100, 3110))`, por lo que no puede resumir `3110–3119` ni comparar `main` frente a `5048a0e` sin modificar la herramienta. El encargo prohíbe modificar código.
2. **Protocolo sin tarea no vista nueva fijada:** `docs/HOJA_DE_RUTA.md` (línea 48) indica «evaluación reservada del linaje 3110–3119 y una tarea no vista, fijadas antes de medir», y `docs/PROTOCOLO_LINAJE.md` sigue refiriéndose al bloque `3100–3109` y a `LavaCrossingS9N2` (que ya fue medida en `3100–3109`).
3. **Puerta de MiniGrid no cumplida (PUERTAS 8.3.5):** al haber resultado `MiniGrid-DoorKey-5x5-v0` sin manual INFERIOR en el punto 2, no procede gastar un bloque de semillas reservadas de un solo uso antes de que el autor decida sobre el cierre de la fase 1 y se actualicen `PROTOCOLO_LINAJE.md` y `resumen_linaje.py`.

## 6. Cierre definitivo (14/12/2026)

- **Veredicto:** la fase 1 se cierra con una excepción, F1-8 (DoorKey-5x5 sin manual, INFERIOR −20,1 pp frente a `5048a0e`), aprobada por el autor el 10/12/2026. Todo lo demás que exige 8.3 cumple, salvo el linaje, aplazado por decisión del autor.
- **La regla 5b no pasó su juicio** (rama `conducta/f1-8-primer-contacto`, informe `datos/evaluacion/fase1_paso5b/juicio/INFORME.md`, solo en esa rama). Con el instrumento de 0d, en el laboratorio la adquisición conserva el 38 % de la magnitud de `main` y la flexibilidad del instinto pasa de +0,40 a −0,25; cambian cuatro veredictos. No se fusiona, y no se usaron las semillas 89–92 ni 125–131. El rediseño del primer contacto (una probabilidad por unidad de tiempo que crece con la urgencia, en lugar de un sorteo por encuentro) va a la fase 3.
- **Las mediciones de las secciones 1 a 4 siguen valiendo:** entre `1f4a64b` y el `main` del cierre solo entraron referencias, herramientas, el instrumento de 0d (registros idénticos con la opción apagada) y documentación.
- **Adquisición:** desde el paso 0d se mide por elección. IdA adquiere en los dos mundos, con ablación y variante reservada (`datos/evaluacion/fase1_paso0d/`).
- **Decisiones del autor:** el linaje (sección 5) va a la fase 4, porque las dos tareas no vistas candidatas no cumplían el criterio [10 %, 90 %] fijado antes de medir; el bloque 3110–3119 sigue intacto. R7 (bloqueo) va a la fase 3.
- **Limitaciones:** R3 y R4 quedan validadas en un solo mundo, el laboratorio (la ventaja del instinto de la cámara tiene un falso positivo, F1-12); la recuperación espontánea, solo en la cámara (F1-14); el ahorro, con su nulo correcto, da «sin potencia» (F1-13); heredar todavía cuesta unos 14 pp en Crafter (F1-11).

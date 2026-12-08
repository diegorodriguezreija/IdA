# Resultados de evaluación M7 (Crafter)

Protocolo: [`docs/historico/M7_PROTOCOLO.md`](M7_PROTOCOLO.md) (aprobado por el autor, 1/12/2026).

## 1. Registro de ejecución

- **Commit:** `9e7abbf2bd12eade448d9ae02b182b3a6f4ebc31` (`9e7abbf`)
- **Etiqueta:** `crafter-m7`
- **Inicio (C1):** `2026-12-01 20:01:51`
- **Fin (C2):** `2026-12-02 04:01:09`
- **Sistema operativo:** `Windows-10-10.0.19045-SP0`
- **CPU:** `Intel(R) Core(TM) i5-6400 CPU @ 2.70GHz`
- **Python:** `3.15.1`
- **numpy:** `2.5.4`
- **crafter:** `1.8.3`
- **Incidentes:** ninguno (las 20 ejecuciones terminaron con código de salida `0` y `0` latidos cortados).

### Paso 0 (previo a las mediciones, sobre `crafter-m7`)

- `ruff check ida tests`: `All checks passed!`
- `mypy ida`: `Success: no issues found in 188 source files`
- `pytest -q`: `1498 passed, 1 warning in 217.77s (0:03:37)`
- `herramientas/equivalencia.py`: `31: IDÉNTICO`, `32: IDÉNTICO`, `31h: IDÉNTICO`, `31h legado: IDÉNTICO`, `minimo: OK`, `archivos: OK`, `crafter: OK`, `ajedrez: OK`, `EQUIVALENCIA: OK`
- Verificación de determinismo (`2000` pasos del entorno, semilla `31`): `1947 y 1947 acciones; latidos cortados 0 y 0`, `OK: las dos ejecuciones coinciden.`

## 2. Comandos ejecutados

### Verificación de determinismo

```bash
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --verificar-determinismo 2000 --semilla 31 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40
```

### Medición 1 · Principal (semillas 1000–1009)

```bash
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla <S> --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida datos/evaluacion/m7_<S>.json
```

### Medición 2 · Secundaria sin piezas de mundo (semillas 1000–1009)

```bash
.venv\Scripts\python.exe herramientas/evaluar_crafter.py --pasos 100000 --semilla <S> --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --sin-piezas-de-mundo --salida datos/evaluacion/m7_<S>_sin_mundo.json
```

### Resúmenes

```bash
.venv\Scripts\python.exe herramientas/resumen_m7.py datos/evaluacion/m7_100?.json
.venv\Scripts\python.exe herramientas/resumen_m7.py datos/evaluacion/m7_100?_sin_mundo.json
.venv\Scripts\python.exe herramientas/resumen_evaluacion.py --pareada-conjunta datos/evaluacion/m7_1000.json datos/evaluacion/m7_1000_sin_mundo.json ... datos/evaluacion/m7_1009.json datos/evaluacion/m7_1009_sin_mundo.json
```

## 3. Tiempo por semilla

| Semilla | Principal (s) | Principal inicio – fin | Sin piezas de mundo (s) | Sin piezas de mundo inicio – fin |
|---:|---:|---|---:|---|
| 1000 | 1508.78 | `20:01:51` – `20:27:00` | 1346.85 | `00:15:08` – `00:37:35` |
| 1001 | 1515.32 | `20:27:00` – `20:52:16` | 1350.35 | `00:37:35` – `01:00:05` |
| 1002 | 1521.92 | `20:52:16` – `21:17:37` | 1360.36 | `01:00:05` – `01:22:45` |
| 1003 | 1495.82 | `21:17:37` – `21:42:33` | 1354.37 | `01:22:45` – `01:45:20` |
| 1004 | 1513.10 | `21:42:33` – `22:07:46` | 1359.01 | `01:45:20` – `02:07:59` |
| 1005 | 1519.32 | `22:07:46` – `22:33:06` | 1360.53 | `02:07:59` – `02:30:39` |
| 1006 | 1521.13 | `22:33:06` – `22:58:27` | 1358.96 | `02:30:39` – `02:53:18` |
| 1007 | 1511.05 | `22:58:27` – `23:23:38` | 1353.48 | `02:53:18` – `03:15:52` |
| 1008 | 1556.04 | `23:23:38` – `23:49:34` | 1342.30 | `03:15:52` – `03:38:14` |
| 1009 | 1519.15 | `23:49:34` – `00:14:53` | 1375.18 | `03:38:14` – `04:01:09` |
| **Total** | **15181.63** | `20:01:51` – `00:14:53` | **13561.39** | `00:15:08` – `04:01:09` |

## 4. Salida D1 · Principal (`resumen_m7.py`)

```text
======================================================================
 RESUMEN M7 CRAFTER · IdA (10 semillas: [1000, 1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009])
======================================================================
Episodios totales : 3523  (1,000,001 pasos del entorno, 981,331 latidos)
Longitud media    : 283.85 pasos/ep (278.55 latidos/ep)
Latidos cortados  : 0
----------------------------------------------------------------------
Score (todos ep.) : 17.53 % ± 0.79 %  (std semillas)
IC 95 % (boot)    : [17.13, 17.93] %
Reward            : 7.4947 ± 0.1790  (std semillas)
----------------------------------------------------------------------
Por semilla:
  Semilla  1000: Score 17.26 % · Reward 7.4265 · 355 ep · cortados 0
  Semilla  1001: Score 16.44 % · Reward 7.2269 · 357 ep · cortados 0
  Semilla  1002: Score 16.60 % · Reward 7.3602 · 357 ep · cortados 0
  Semilla  1003: Score 17.97 % · Reward 7.5606 · 345 ep · cortados 0
  Semilla  1004: Score 18.21 % · Reward 7.6514 · 350 ep · cortados 0
  Semilla  1005: Score 16.65 % · Reward 7.2673 · 358 ep · cortados 0
  Semilla  1006: Score 18.18 % · Reward 7.5847 · 354 ep · cortados 0
  Semilla  1007: Score 17.57 % · Reward 7.5340 · 353 ep · cortados 0
  Semilla  1008: Score 18.77 % · Reward 7.8124 · 338 ep · cortados 0
  Semilla  1009: Score 17.25 % · Reward 7.5463 · 356 ep · cortados 0
----------------------------------------------------------------------
Tasa de éxito por logro (22 oficiales, todos los episodios):
  collect_wood            95.40 %  ███████████████████
  place_table             90.41 %  ██████████████████
  collect_drink           80.67 %  ████████████████
  make_wood_pickaxe       74.68 %  ██████████████
  eat_cow                 66.42 %  █████████████
  collect_sapling         63.36 %  ████████████
  place_plant             61.48 %  ████████████
  make_wood_sword         57.05 %  ███████████
  collect_stone           52.23 %  ██████████
  place_stone             48.03 %  █████████
  defeat_zombie           45.50 %  █████████
  wake_up                 26.11 %  █████
  place_furnace           25.60 %  █████
  collect_coal            15.24 %  ███
  make_stone_pickaxe      14.93 %  ██
  make_stone_sword        11.47 %  ██
  defeat_skeleton          8.88 %  █
  collect_iron             1.48 %  
  eat_plant                0.26 %  
  make_iron_pickaxe        0.06 %  
  collect_diamond          0.00 %  
  make_iron_sword          0.00 %  
----------------------------------------------------------------------
Causas de muerte / finalización (diagnóstico del mundo):
  zombi                      2504 episodios ( 71.1 %)
  sed                         415 episodios ( 11.8 %)
  hambre                      339 episodios (  9.6 %)
  flecha                      239 episodios (  6.8 %)
  cortado por presupuesto      11 episodios (  0.3 %)
  esqueleto                     5 episodios (  0.1 %)
  lava                          5 episodios (  0.1 %)
  desgaste                      4 episodios (  0.1 %)
  cansancio                     1 episodios (  0.0 %)
----------------------------------------------------------------------
Constantes por sistema (O22, informativas; media por episodio):
  core.cortados                    0.000  [0.000, 0.000]  % latidos despiertos (n = 3523)
  core.amplitud_agotada           40.170  [39.847, 40.493]  % latidos despiertos (n = 3523)
  core.uso_plazo                   0.449  [0.448, 0.450]  % del plazo (n = 3523)
  s1.confort                       0.208  [0.185, 0.232]  % latidos (n = 3523)
  s1.deficit_max                  50.298  [49.871, 50.724]  % (n = 3523)
  s1.dano_100                     49.481  [48.910, 50.053]  vitalidad / 100 latidos (n = 3523)
  s1.muerte_necesidad             32.699  [31.150, 34.249]  % vidas (n = 3523)
  s2.rpe_medio                     3.053  [2.952, 3.154]  balance (n = 3381)
  s2.rpe_tendencia                 1.509  [1.349, 1.669]  balance (n = 2609)
  s2.signo_primera                71.243  [70.390, 72.096]  % clases (n = 3477)
  s3.acierto_modelo            sin datos
  s3.acierto_requisitos           84.175  [83.884, 84.466]  % (n = 3448)
  s3.estrategias_completadas     100.000  [100.000, 100.000]  % (n = 2645)
  s3.demostradas                   1.933  [1.897, 1.968]  proposiciones (n = 3523)
  s3.refutadas                     0.000  [0.000, 0.000]  proposiciones (n = 3523)
======================================================================
```

## 5. Salida D1 · Secundaria `--sin-piezas-de-mundo` (`resumen_m7.py`)

```text
======================================================================
 RESUMEN M7 CRAFTER · IdA (10 semillas: [1000, 1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009])
======================================================================
Episodios totales : 3966  (1,000,000 pasos del entorno, 970,135 latidos)
Longitud media    : 252.14 pasos/ep (244.61 latidos/ep)
Latidos cortados  : 0
----------------------------------------------------------------------
Score (todos ep.) : 15.63 % ± 0.64 %  (std semillas)
IC 95 % (boot)    : [15.28, 15.97] %
Reward            : 7.1844 ± 0.1441  (std semillas)
----------------------------------------------------------------------
Por semilla:
  Semilla  1000: Score 15.62 % · Reward 7.2117 · 393 ep · cortados 0
  Semilla  1001: Score 14.59 % · Reward 6.9945 · 399 ep · cortados 0
  Semilla  1002: Score 15.03 % · Reward 7.1171 · 403 ep · cortados 0
  Semilla  1003: Score 16.04 % · Reward 7.2614 · 399 ep · cortados 0
  Semilla  1004: Score 15.50 % · Reward 7.1629 · 396 ep · cortados 0
  Semilla  1005: Score 14.90 % · Reward 6.9693 · 394 ep · cortados 0
  Semilla  1006: Score 16.10 % · Reward 7.2919 · 394 ep · cortados 0
  Semilla  1007: Score 15.03 % · Reward 7.1099 · 392 ep · cortados 0
  Semilla  1008: Score 16.24 % · Reward 7.4391 · 389 ep · cortados 0
  Semilla  1009: Score 16.43 % · Reward 7.2889 · 407 ep · cortados 0
----------------------------------------------------------------------
Tasa de éxito por logro (22 oficiales, todos los episodios):
  collect_wood            95.34 %  ███████████████████
  place_table             89.89 %  █████████████████
  collect_drink           81.74 %  ████████████████
  make_wood_pickaxe       74.36 %  ██████████████
  eat_cow                 67.32 %  █████████████
  collect_sapling         64.07 %  ████████████
  place_plant             62.23 %  ████████████
  make_wood_sword         58.30 %  ███████████
  collect_stone           49.70 %  █████████
  place_stone             45.99 %  █████████
  defeat_zombie           44.88 %  ████████
  place_furnace           22.87 %  ████
  make_stone_pickaxe      14.25 %  ██
  collect_coal            13.04 %  ██
  make_stone_sword        10.64 %  ██
  defeat_skeleton          7.61 %  █
  wake_up                  4.74 %  
  collect_iron             1.13 %  
  eat_plant                0.13 %  
  make_iron_pickaxe        0.03 %  
  collect_diamond          0.00 %  
  make_iron_sword          0.00 %  
----------------------------------------------------------------------
Causas de muerte / finalización (diagnóstico del mundo):
  zombi                      3237 episodios ( 81.6 %)
  flecha                      257 episodios (  6.5 %)
  hambre                      231 episodios (  5.8 %)
  sed                         215 episodios (  5.4 %)
  cortado por presupuesto      11 episodios (  0.3 %)
  esqueleto                     5 episodios (  0.1 %)
  lava                          5 episodios (  0.1 %)
  desgaste                      4 episodios (  0.1 %)
  cansancio                     1 episodios (  0.0 %)
----------------------------------------------------------------------
Constantes por sistema (O22, informativas; media por episodio):
  core.cortados                    0.000  [0.000, 0.000]  % latidos despiertos (n = 3966)
  core.amplitud_agotada           41.438  [41.110, 41.765]  % latidos despiertos (n = 3966)
  core.uso_plazo                   0.438  [0.437, 0.439]  % del plazo (n = 3966)
  s1.confort                       0.219  [0.196, 0.242]  % latidos (n = 3966)
  s1.deficit_max                  47.619  [47.272, 47.966]  % (n = 3966)
  s1.dano_100                     52.533  [52.067, 53.000]  vitalidad / 100 latidos (n = 3966)
  s1.muerte_necesidad             22.668  [21.364, 23.971]  % vidas (n = 3966)
  s2.rpe_medio                     3.133  [3.039, 3.227]  balance (n = 3816)
  s2.rpe_tendencia                 1.848  [1.689, 2.007]  balance (n = 2939)
  s2.signo_primera                72.385  [71.584, 73.185]  % clases (n = 3927)
  s3.acierto_modelo            sin datos
  s3.acierto_requisitos           82.524  [82.252, 82.797]  % (n = 3883)
  s3.estrategias_completadas     100.000  [100.000, 100.000]  % (n = 3025)
  s3.demostradas                   1.850  [1.819, 1.881]  proposiciones (n = 3966)
  s3.refutadas                     0.000  [0.000, 0.000]  proposiciones (n = 3966)
======================================================================
```

## 6. Salida D2 · Aporte de las 2 piezas de Crafter (`resumen_evaluacion.py --pareada-conjunta`)

### Comparación pareada conjunta (3523 episodios pareados, 2000 réplicas estratificadas por semilla)

Pares: m7_1000 frente a m7_1000_sin_mundo (semilla base 1000, 355 pareados de 355 y 393); m7_1001 frente a m7_1001_sin_mundo (semilla base 1001, 357 pareados de 357 y 399); m7_1002 frente a m7_1002_sin_mundo (semilla base 1002, 357 pareados de 357 y 403); m7_1003 frente a m7_1003_sin_mundo (semilla base 1003, 345 pareados de 345 y 399); m7_1004 frente a m7_1004_sin_mundo (semilla base 1004, 350 pareados de 350 y 396); m7_1005 frente a m7_1005_sin_mundo (semilla base 1005, 358 pareados de 358 y 394); m7_1006 frente a m7_1006_sin_mundo (semilla base 1006, 354 pareados de 354 y 394); m7_1007 frente a m7_1007_sin_mundo (semilla base 1007, 353 pareados de 353 y 392); m7_1008 frente a m7_1008_sin_mundo (semilla base 1008, 338 pareados de 338 y 389); m7_1009 frente a m7_1009_sin_mundo (semilla base 1009, 356 pareados de 356 y 407).

Score en los episodios pareados: 17,53 % frente a 15,74 %.

| Medida | Diferencia (pp) | IC 95 % pareado (pp) | ¿Excluye el 0? |
|---|---|---|---|
| **Score** | 1,80 | [1,42, 2,17] | **Sí** |
| `collect_coal` | 1,79 | [0,77, 2,84] | **Sí** |
| `collect_diamond` | 0,00 | [0,00, 0,00] | No |
| `collect_drink` | -1,19 | [-1,87, -0,51] | **Sí** |
| `collect_iron` | 0,28 | [-0,11, 0,71] | No |
| `collect_sapling` | -0,68 | [-1,59, 0,28] | No |
| `collect_stone` | 2,50 | [1,36, 3,69] | **Sí** |
| `collect_wood` | -0,03 | [-0,09, 0,00] | No |
| `defeat_skeleton` | 1,05 | [0,34, 1,70] | **Sí** |
| `defeat_zombie` | 0,11 | [-1,62, 1,79] | No |
| `eat_cow` | -1,22 | [-1,96, -0,48] | **Sí** |
| `eat_plant` | 0,17 | [0,00, 0,34] | No |
| `make_iron_pickaxe` | 0,03 | [-0,06, 0,14] | No |
| `make_iron_sword` | 0,00 | [0,00, 0,00] | No |
| `make_stone_pickaxe` | 0,45 | [-0,60, 1,56] | No |
| `make_stone_sword` | 0,65 | [-0,34, 1,67] | No |
| `make_wood_pickaxe` | 0,48 | [-0,28, 1,22] | No |
| `make_wood_sword` | -1,28 | [-2,21, -0,34] | **Sí** |
| `place_furnace` | 2,58 | [1,33, 3,92] | **Sí** |
| `place_plant` | -0,74 | [-1,62, 0,17] | No |
| `place_stone` | 1,93 | [0,85, 3,04] | **Sí** |
| `place_table` | 0,31 | [-0,06, 0,71] | No |
| `wake_up` | 21,12 | [19,64, 22,62] | **Sí** |

Constantes por sistema (O22; A − B, media por episodio en los pares con dato; informativo, no entra en el veredicto de D17):

| Constante | Unidad | A | B | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 3523 |
| `core.amplitud_agotada` | % latidos despiertos | 40,170 | 41,497 | -1,327 | [-1,593, -1,062] | **Sí** | 3523 |
| `core.uso_plazo` | % del plazo | 0,449 | 0,438 | 0,011 | [0,011, 0,012] | **Sí** | 3523 |
| `s1.confort` | % latidos | 0,209 | 0,222 | -0,013 | [-0,025, -0,002] | **Sí** | 3523 |
| `s1.deficit_max` | % | 50,298 | 47,769 | 2,529 | [2,179, 2,893] | **Sí** | 3523 |
| `s1.dano_100` | vitalidad / 100 latidos | 49,481 | 52,603 | -3,122 | [-3,524, -2,730] | **Sí** | 3523 |
| `s1.muerte_necesidad` | % vidas | 32,699 | 22,935 | 9,764 | [8,118, 11,382] | **Sí** | 3523 |
| `s2.rpe_medio` | balance | 3,038 | 3,133 | -0,095 | [-0,173, -0,015] | **Sí** | 3349 |
| `s2.rpe_tendencia` | balance | 1,497 | 1,789 | -0,291 | [-0,453, -0,127] | **Sí** | 2404 |
| `s2.signo_primera` | % clases | 71,256 | 72,543 | -1,287 | [-1,828, -0,711] | **Sí** | 3469 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 84,175 | 82,501 | 1,674 | [1,487, 1,860] | **Sí** | 3448 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 2438 |
| `s3.demostradas` | proposiciones | 1,933 | 1,861 | 0,071 | [0,041, 0,103] | **Sí** | 3523 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 3523 |

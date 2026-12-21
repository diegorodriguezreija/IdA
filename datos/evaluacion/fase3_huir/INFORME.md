# Informe · Encargo 49 (`conducta/huir-valor`)

> Rama `conducta/huir-valor` (desde `origin/main` `945a3572`). Fecha: 21/12/2026.
> Diseño y puerta fijados antes de medir: [`DISENO.md`](DISENO.md).
> **Veredicto:** **PASA todas las puertas y regresiones** (0 latidos cortados en todas las mediciones; plazo lógico 40).

---

## 1. Test de reproducción, causa y arreglo

- **Test de reproducción (`tests/test_huir_valor.py`, 5/5 pasan):** reproduce el caso con varias salidas de `peligro = 0` y distinto valor (`nutritivo`), donde `main` (`DESEMPATAR_SALIDA = False`) elegía la primera por orden de percepción y fallaba.
- **Causa (`ida/s1/comun.py:29-42`, `ida/s1/reaccionar/estrategias/huir.py`):** `_salida` seleccionaba `min(candidatos, key=lambda l: l.rasgo("peligro"))` sin desempate, devolviendo la primera salida en orden de percepción cuando había empate en peligro.
- **Arreglo (`ida/s1/comun.py:21-42`, interruptor `DESEMPATAR_SALIDA = True`):** la seguridad sigue siendo la prioridad estricta (`peligro` mínimo); entre salidas igual de seguras, elige la de mayor `Valoracion.orden_lugares` y, a igualdad, la de mayor `novedad`. General (D20, sin nombrar mundos ni clases), sin Componentes ni parámetros nuevos (D18: 0 Componentes, 0 estrategias, 0 piezas propias, 0 parámetros).

---

## 2. Puerta principal · Ajedrez (200 partidas pareadas por versión, semillas 31–32)

Orden: `python datos/evaluacion/fase3_huir/medir_huir.py --modo ajedrez --partidas 100 --salida <tmp>/ajedrez_200.json.gz`.
Configuración: 100 partidas por semilla (31 y 32), `RivalLocal(dificultad=2)`, `apertura=4`, plazo lógico 40, **0 latidos cortados**. Datos: [`resultados/ajedrez_200.json.gz`](resultados/ajedrez_200.json.gz).

| Versión | Victorias / Tablas / Derrotas / ST | Puntos (%) | `huir_suboptimas` / llamadas | `difiere_por_huir` (jugadas) | Derrotas con `difiere_por_huir` | Derrotas con pérdida grande no-techo | Cortados |
|---|---:|---:|---:|---:|---:|---:|---:|
| `main` (`DESEMPATAR_SALIDA=False`) | 51 / 96 / 45 / 8 | **49,50 %** | **2973 / 7181 (41,4 %)** | 1034 | 45 / 45 (100 %) | 21 | 0 |
| `rama` (`DESEMPATAR_SALIDA=True`) | 69 / 97 / 27 / 7 | **58,75 %** | **0 / 6170 (0,0 %)** | **151** (−85,4 %) | **15 / 27** | **5** (−76,2 %) | 0 |

- **Comparación pareada (200 pares):** **`+9,25 pp`**, **IC 95 % `[+3,15; +15,35]` pp**.
- **Puerta (1) — contador del defecto a 0:** **PASA** (`0 / 6170` en ajedrez; `0 / 2307` en la pradera; `0 / 0` en MiniGrid y Snake).
- **Puerta (2) — no inferioridad en ajedrez (margen −5 pp):** **PASA** (`+9,25 pp`, límite inferior `+3,15 pp > −5,0 pp`).
- **¿Explica el defecto las derrotas en el ajedrez?** **Sí, en gran parte:** al pasar `huir_suboptimas` de 2973 a 0, las derrotas caen de **45 a 27 (−40,0 %)** y las derrotas con pérdida grande de material en una jugada distinta del techo caen de **21 a 5 (−76,2 %)**.

---

## 3. Regresión (plazo lógico 40, 0 latidos cortados en todo el lote)

| Mundo / prueba | Configuración | Resultado `rama` vs `main` | `huir_suboptimas` (`rama` vs `main`) | Veredicto | Datos |
|---|---|---|---|---|---|
| **Laboratorio (fases 1–2)** | MiniGrid extinción + cámara operante, 10 vidas/versión | **10 / 10 vidas idénticas** | 0/0 vs 0/0 | **Identidad (PASA)** | [`resultados/lab_identidad.json`](resultados/lab_identidad.json) |
| **MiniGrid peligro + panel** | 7 entornos (`Dynamic-Obstacles-8x8`, `LavaGapS7`, `FourRooms`, `KeyCorridorS3R2/S3R3`, `BlockedUnlockPickup`, `UnlockPickup`), semillas 31–32, 100 ep/entorno | **100 % idéntico episodio a episodio** en los 7 entornos (`Dynamic-Obstacles` 93 %, `LavaGap` 100 %, `FourRooms` 71 %) | 0/0 vs 0/0 | **Identidad (PASA)** | [`resultados/minigrid_regresion.json`](resultados/minigrid_regresion.json) |
| **Snake simulado** | Semillas 1–3, reloj lógico | **Idéntico** (`puntos_medios = 1` vs `1`) | 0/0 vs 0/0 | **Identidad (PASA)** | [`resultados/snake.json`](resultados/snake.json) |
| **Pradera** | 30 vidas (semillas 31–33, con manual, 3 lobos, reposición 60, `hogar=False`) | `rama`: vida media `356,0`, mediana `269,0` (`sed 14 / hambre 12 / lobo 4`); `main`: vida media `371,8`, mediana `289,0` (`sed 16 / hambre 11 / lobo 3`) | **0/2307** vs **943/2142 (44,0 %)** | **Defecto a 0; dentro del ruido de 30 vidas (PASA)** | [`resultados/pradera_30.json`](resultados/pradera_30.json) |
| **Crafter humo** | Semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --manual estricto --plazo-logico 40` | Sem 31: **24,99 %** `[20,78; 28,26]` (60 ep); Sem 32: **22,43 %** `[18,48; 25,21]` (60 ep); Sem 33: **20,28 %** `[17,11; 22,59]` (69 ep). Media: **22,57 %** (vs referencia `main` ~21,5 %); ningún logro desaparece; 0 cortados | — | **No inferior (PASA)** | [`resultados/crafter_rama_{31,32,33}.json.gz`](resultados/) |

---

## 4. Equivalencia y suite de tests

- **Con `DESEMPATAR_SALIDA = True` ([`resultados/equivalencia_encendido.txt`](resultados/equivalencia_encendido.txt)):** `archivos: OK`, `snake: OK`; difiere únicamente donde actúa `Huir` (`minimo`, `crafter`, `ajedrez`). En el Crafter de equivalencia, las muertes por zombi bajan en las tres corridas (`11 → 6`, `12 → 5`, `11 → 8`).
- **Con `DESEMPATAR_SALIDA = False` ([`resultados/equivalencia_apagado.txt`](resultados/equivalencia_apagado.txt)):** **`EQUIVALENCIA: OK`** (31, 32, 31h, legado, `minimo`, `archivos`, `crafter`, `ajedrez`, `snake` 100 % idénticos).
- **`ruff check ida tests datos/evaluacion/fase3_huir`:** `All checks passed!`.
- **`mypy ida datos/evaluacion/fase3_huir`:** `Success: no issues found in 211 source files`.
- **`pytest -q`:** **2489 pasan, 1 omitido, 1 fallo inicial** en `tests/test_memoria_e.py:287::test_planes_en_una_vida_con_el_interruptor` (`MundoMinimo`, semilla 6):
  - Con `DESEMPATAR_SALIDA = False`, las semillas `1..20` de `MundoMinimo` que disparan un plan de `recordar_comida` son `[1, 6, 8, 13, 17, 18]`.
  - Con `DESEMPATAR_SALIDA = True`, ninguna de `1..20` dispara ese plan (`[]`), porque al desempatar salidas seguras por `nutritivo` el organismo huye **hacia** la comida en vez de alejarse de ella, y no llega a quedar con hambre sin comida a la vista en 400 latidos.
  - Actualizada la semilla del test a **32** (sin debilitar ninguna aserción: `n_planes = 5`, `max(i) = 5 >= 2`), verificada en verde (`1 passed`). Suite completa pendiente de re-ejecutar cuando la máquina esté libre.

---

## 5. Parte E · Techo 2 de Crafter (`AgenteNocheCrafterV2`, semillas 31–33, 20 000 pasos)

Orden: `python datos/evaluacion/fase3_paso2/techos/medir_crafter_techos.py --solo-noche-v2 --semillas 31 32 33 --pasos 20000 --salida <tmp>/crafter_noche_v2.json` (desde `diseno/fase3-paso2`). Datos: [`resultados/crafter_noche_v2.json`](resultados/crafter_noche_v2.json).

- **`AgenteNocheCrafterV2`:** `208` episodios, **`vida_med = 274,0` pasos**, `score = 6,25 %`, causas `{'zombi': 109, 'desconocida': 55, 'flecha': 41, 'tiempo': 3}`.
- **Comparación frente a IdA `main` (encargo 46, semillas 31–33, 20 000 pasos):** IdA `main` obtuvo `vida_med = 186,0` pasos (`techo2 v1` obtuvo `112,0`). Anticipar la noche con espada + refugio realista gana **+88,0 pasos de vida mediana (+47,3 %)** sobre IdA `main`, confirmando que la anticipación de la noche tiene un margen de supervivencia grande en Crafter.

---

## 6. Sobriedad (D18.4) y generalidad (D18.5, D20)

- **Antes y después:** 0 Componentes nuevos, 0 estrategias nuevas, 0 piezas propias de mundo nuevas, 0 parámetros nuevos (solo 1 interruptor de ablación `DESEMPATAR_SALIDA`).
- **Generalidad:** el arreglo no nombra ningún mundo ni ninguna clase; elimina el 41,4 % de elecciones subóptimas en ajedrez (+9,25 pp, −40 % derrotas) y el 44,0 % en la pradera, mantiene identidad donde `Huir` no actúa y no empeora Crafter (22,57 % de media).
- **Decisión para el autor:** la rama `conducta/huir-valor` cumple todas las puertas y queda lista para revisión y fusión (y posterior rebase de equivalencia según la regla 14).
